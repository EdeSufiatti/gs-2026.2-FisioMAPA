"""QD-01: perguntas distintas, ausências, fronteiras e regressão real offline."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.auditoria import suficiencia_eda as qd


class TestSuficienciaEDA(unittest.TestCase):
    def setUp(self):
        self.meses = pd.period_range("2023-09", "2026-07", freq="M").astype(str).tolist()
        self.matriz = pd.DataFrame(1.0, index=["410010", "410690"], columns=self.meses)
        self.nomes = pd.Series({"410010":"A", "410690":"B"})
        self.associacao = pd.DataFrame({"mesorregiao":["R", "R"]}, index=self.matriz.index)
        self.catalogo = pd.DataFrame({"municipios_catalogo":[3]}, index=["R"])

    def avaliar(self):
        return qd.avaliar_suficiencia(self.matriz,self.nomes,self.associacao,self.catalogo)

    def classe(self, dados, codigo, analise, periodo=None):
        m = dados.codigo_ibge6.eq(codigo) & dados.analise_avaliada.eq(analise)
        if periodo: m &= dados.periodo.eq(periodo)
        return dados.loc[m,"classificacao"].item()

    def test_mesma_cidade_anual_apta_historia_parcial_e_denominador_ausente(self):
        self.matriz.loc["410010","2024-01"] = np.nan
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.ANUAL),qd.APTO)
        self.assertEqual(self.classe(d,"410010",qd.HISTORICO),qd.CAUTELA)
        self.assertEqual(self.classe(d,"410010",qd.AUXILIARES),qd.NAO_CONCLUSIVO)

    def test_falta_essencial_bloqueia_contraste_anual_sem_imputar(self):
        self.matriz.loc["410010","2026-03"] = np.nan
        antes = self.matriz.copy(deep=True)
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.ANUAL),qd.NAO_CONCLUSIVO)
        self.assertEqual(self.classe(d,"410010",qd.ADJACENTE,"2026-02 versus 2026-03"),qd.NAO_CONCLUSIVO)
        pd.testing.assert_frame_equal(self.matriz,antes)

    def test_zero_observado_vale_no_anual_percentual_adjacente_indefinido(self):
        self.matriz.loc["410010","2025-12"] = 0
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.ANUAL),qd.APTO)
        self.assertEqual(self.classe(d,"410010",qd.ADJACENTE,"2025-12 versus 2026-01"),qd.CAUTELA)

    def test_zero_observacoes_nao_conclusivo_sem_total_zero(self):
        self.matriz.loc["410010"] = np.nan
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.HISTORICO),qd.NAO_CONCLUSIVO)
        self.assertEqual(self.classe(d,"410010",qd.PREDITIVA),qd.NAO_CONCLUSIVO)

    def test_coorte_regional_completa_nao_certifica_universo(self):
        d,r = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.REGIONAL),qd.CAUTELA)
        self.assertEqual(r.loc[r.escopo.eq("Coorte fixa comparável"),"classificacao"].item(),qd.APTO)
        self.assertEqual(r.loc[r.escopo.eq("Total do universo regional"),"classificacao"].item(),qd.NAO_CONCLUSIVO)

    def test_sete_versus_oito_janelas_historicas_sem_contar_meses_futuros(self):
        self.matriz.loc["410010"] = np.nan
        # Onze meses consecutivos geram seis janelas; adicionar dois gera oito.
        self.matriz.loc["410010",self.meses[:12]] = 1
        self.matriz.loc["410010",[f"2026-{m:02}" for m in range(2,8)]] = 1
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.PREDITIVA),qd.CAUTELA) # 7
        self.matriz.loc["410010",self.meses[12]] = 1
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.PREDITIVA),qd.APTO) # 8
        self.matriz.loc["410010","2026-07"] = np.nan
        d,_ = self.avaliar()
        self.assertEqual(self.classe(d,"410010",qd.PREDITIVA),qd.NAO_CONCLUSIVO)

    def test_grade_deslocada_duplicada_ou_quantidade_invalida_bloqueia(self):
        for valor in [-1,0.5,np.inf]:
            with self.subTest(valor=valor):
                self.matriz.iloc[0,0] = valor
                with self.assertRaises(ValueError): self.avaliar()
        self.matriz.iloc[0,0] = 1
        self.matriz.columns = self.meses[:-1]+["2026-08"]
        with self.assertRaises(ValueError): self.avaliar()
        self.matriz.columns = self.meses[:-1]+[self.meses[0]]
        with self.assertRaises(ValueError): self.avaliar()

    def test_regressao_397_reais_e_coortes_por_pergunta(self):
        raiz = Path(__file__).resolve().parents[1]
        fonte = pd.read_csv(raiz/'data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv',sep=';',dtype={'codigo_ibge6':str})
        matriz = fonte.pivot(index='codigo_ibge6',columns='mes_processamento',values='qtd_aprovada').reindex(columns=self.meses)
        nomes = fonte.drop_duplicates('codigo_ibge6').set_index('codigo_ibge6').municipio
        from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO,CONTAGEM_POR_MESO
        associacao = pd.DataFrame({'mesorregiao':{str(k)[:6]:v for k,v in MESORREGIAO_POR_CODIGO.items()}})
        catalogo = pd.DataFrame({'municipios_catalogo':CONTAGEM_POR_MESO})
        d,r = qd.avaliar_suficiencia(matriz,nomes,associacao,catalogo)
        for analise,esperado in [(qd.ANUAL,{qd.APTO:172,qd.NAO_CONCLUSIVO:225}),
            (qd.HISTORICO,{qd.APTO:130,qd.CAUTELA:267}),
            (qd.PREDITIVA,{qd.APTO:197,qd.CAUTELA:18,qd.NAO_CONCLUSIVO:182}),
            (qd.AUXILIARES,{qd.NAO_CONCLUSIVO:397})]:
            self.assertEqual(d[d.analise_avaliada.eq(analise)].classificacao.value_counts().to_dict(),esperado)
        self.assertEqual(len(d),397*39)
        self.assertEqual(len(r),20)
        self.assertFalse(d.duplicated(['codigo_ibge6','analise_avaliada','periodo']).any())


if __name__ == '__main__': unittest.main()
