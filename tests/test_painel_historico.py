"""Capacidade temporal do software, com dados inteiramente sinteticos.

Estas fixtures nao representam um catalogo municipal nem comprovam que ha
36 competencias disponiveis ou dados oficiais aprovados na VAL-01.
"""
import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from src.tratamento.painel import (
    PainelInvalidoError,
    auditar_painel,
    preparar_painel,
)


CODIGOS = (4101002, 4102604)
COLUNAS = [
    "codigo_ibge", "municipio", "ano_mes", "atendimentos", "lat", "lon",
    "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k", "simulado",
]
CAMPOS_COBERTURA_MUNICIPAL = (
    "competencias_com_registro", "competencias_esperadas",
    "competencias_ausentes", "suficiente",
)


def meses_sinteticos(quantidade=36):
    return tuple(str(mes) for mes in pd.period_range("2023-02", periods=quantidade, freq="M"))


def historico_sintetico(codigos=CODIGOS, competencias=None):
    competencias = meses_sinteticos() if competencias is None else competencias
    return pd.DataFrame([
        {
            "codigo_ibge": codigo,
            "municipio": f"Municipio sintetico {codigo}",
            "ano_mes": mes,
            "atendimentos": 0 if posicao == 0 else posicao + 10,
            "lat": -25.0,
            "lon": -52.0,
            "populacao": 1000,
            "pct_idosos": 0.15,
            "fisioterapeutas": 1,
            "fisios_por_10k": 10.0,
            "simulado": 0,
        }
        for codigo in codigos
        for posicao, mes in enumerate(competencias)
    ], columns=COLUNAS)


class TestPainelHistorico(unittest.TestCase):
    def assertBloqueiaSemAlterar(self, entrada, **criterios):
        original = entrada.copy(deep=True)
        with self.assertRaises(PainelInvalidoError) as contexto:
            preparar_painel(entrada, **criterios)
        assert_frame_equal(entrada, original)
        self.assertFalse(contexto.exception.relatorio["valido"])
        return contexto.exception.relatorio

    def test_series_de_um_a_36_meses_sao_preparadas_sem_ampliar_periodo(self):
        for quantidade in range(1, 37):
            with self.subTest(meses=quantidade):
                competencias = meses_sinteticos(quantidade)
                entrada = historico_sintetico(competencias=competencias)
                saida = preparar_painel(
                    entrada, codigos_esperados=CODIGOS,
                    competencias_esperadas=competencias,
                )
                self.assertEqual(len(saida), len(CODIGOS) * quantidade)
                self.assertEqual(tuple(sorted(saida["ano_mes"].unique())), competencias)
                relatorio = saida.attrs["validacao_painel"]
                self.assertEqual(relatorio["historico"]["meses_observados"], quantidade)
                self.assertEqual(relatorio["historico"]["meses_esperados"], quantidade)
                self.assertEqual(relatorio["historico"]["capacidade_testada_meses"], 36)
                self.assertEqual(relatorio["historico"]["disponibilidade_real"], "nao_verificada")

    def test_36_meses_com_399_municipios_preservam_todas_as_observacoes(self):
        # Codigos sao apenas chaves sinteticas canonicas, nao um catalogo IBGE.
        codigos = tuple(range(4101000, 4101399))
        competencias = meses_sinteticos()
        entrada = historico_sintetico(codigos, competencias).sample(frac=1, random_state=73)
        original = entrada.copy(deep=True)
        saida = preparar_painel(
            entrada, codigos_esperados=codigos,
            competencias_esperadas=competencias, minimo_municipios=399,
        )
        self.assertEqual(len(saida), 399 * 36)
        self.assertEqual(list(saida.columns), COLUNAS)
        self.assertEqual(
            list(saida[["codigo_ibge", "ano_mes"]].itertuples(index=False, name=None)),
            [(codigo, mes) for codigo in codigos for mes in competencias],
        )
        assert_frame_equal(entrada, original)
        relatorio = saida.attrs["validacao_painel"]
        self.assertEqual(relatorio["pares_ausentes"], {})
        self.assertTrue(all(
            dados["municipios_com_registro"] == 399 and dados["suficiente"]
            for dados in relatorio["cobertura_por_competencia"].values()
        ))
        self.assertEqual(len(relatorio["cobertura_por_municipio"]), 399)
        self.assertTrue(all(
            {campo: dados[campo] for campo in CAMPOS_COBERTURA_MUNICIPAL} == {
                "competencias_com_registro": 36, "competencias_esperadas": 36,
                "competencias_ausentes": (), "suficiente": True,
            }
            for dados in relatorio["cobertura_por_municipio"].values()
        ))

    def test_zeros_armazenados_sao_preservados_em_36_meses(self):
        entrada = historico_sintetico()
        entrada.loc[entrada["ano_mes"] == "2024-02", "atendimentos"] = 0
        saida = preparar_painel(entrada, codigos_esperados=CODIGOS)
        self.assertEqual(int((saida["atendimentos"] == 0).sum()), 4)
        self.assertEqual(saida.attrs["validacao_painel"]["contadores"]["zeros_armazenados"], 4)
        self.assertEqual(saida["atendimentos"].sum(), entrada["atendimentos"].sum())

    def test_calendario_de_36_meses_atravessa_anos_e_preserva_fevereiro_bissexto(self):
        competencias = meses_sinteticos()
        self.assertEqual((competencias[0], competencias[-1]), ("2023-02", "2026-01"))
        self.assertIn("2024-02", competencias)
        self.assertIn("2024-12", competencias)
        self.assertIn("2025-01", competencias)
        saida = preparar_painel(historico_sintetico(), competencias_esperadas=competencias)
        self.assertEqual(saida["ano_mes"].nunique(), 36)
        self.assertEqual(saida.attrs["validacao_painel"]["contadores"]["pares_ausentes"], 0)

    def test_referencia_de_36_meses_detecta_bordas_ausentes_sem_criar_linhas(self):
        competencias = meses_sinteticos()
        entrada = historico_sintetico(competencias=competencias[6:30])
        relatorio = self.assertBloqueiaSemAlterar(
            entrada, codigos_esperados=CODIGOS, competencias_esperadas=competencias,
        )
        ausentes = competencias[:6] + competencias[30:]
        self.assertEqual(relatorio["pares_ausentes"], {codigo: ausentes for codigo in CODIGOS})
        self.assertEqual(relatorio["contadores"]["pares_ausentes"], len(CODIGOS) * 12)
        self.assertEqual(relatorio["historico"]["meses_observados"], 24)
        self.assertEqual(relatorio["historico"]["meses_esperados"], 36)
        for codigo in CODIGOS:
            cobertura = relatorio["cobertura_por_municipio"][codigo]
            self.assertEqual({campo: cobertura[campo] for campo in CAMPOS_COBERTURA_MUNICIPAL}, {
                "competencias_com_registro": 24, "competencias_esperadas": 36,
                "competencias_ausentes": ausentes, "suficiente": False,
            })
        for competencia in ausentes:
            self.assertEqual(
                relatorio["cobertura_por_competencia"][competencia]["municipios_com_registro"], 0,
            )
            self.assertFalse(relatorio["cobertura_por_competencia"][competencia]["suficiente"])
        self.assertEqual(len(entrada), 48)

    def test_lacuna_interna_de_um_municipio_em_36_meses_e_identificada(self):
        entrada = historico_sintetico()
        falta = (entrada["codigo_ibge"] == CODIGOS[1]) & (entrada["ano_mes"] == "2024-07")
        entrada = entrada.loc[~falta].copy()
        relatorio = self.assertBloqueiaSemAlterar(
            entrada, codigos_esperados=CODIGOS, competencias_esperadas=meses_sinteticos(),
        )
        self.assertEqual(relatorio["pares_ausentes"], {CODIGOS[1]: ("2024-07",)})
        cobertura = relatorio["cobertura_por_municipio"][CODIGOS[1]]
        self.assertEqual({campo: cobertura[campo] for campo in CAMPOS_COBERTURA_MUNICIPAL}, {
            "competencias_com_registro": 35, "competencias_esperadas": 36,
            "competencias_ausentes": ("2024-07",), "suficiente": False,
        })
        self.assertTrue(relatorio["cobertura_por_municipio"][CODIGOS[0]]["suficiente"])

    def test_mes_inteiro_ausente_e_detectado_sem_referencia_mensal_explicita(self):
        entrada = historico_sintetico()
        entrada = entrada.loc[entrada["ano_mes"] != "2024-02"].copy()
        relatorio = self.assertBloqueiaSemAlterar(entrada, codigos_esperados=CODIGOS)
        self.assertTrue(relatorio["periodo_inferido"])
        self.assertEqual(relatorio["historico"]["meses_observados"], 35)
        self.assertEqual(relatorio["historico"]["meses_esperados"], 36)
        self.assertEqual(relatorio["pares_ausentes"], {codigo: ("2024-02",) for codigo in CODIGOS})

    def test_duplicata_em_historico_de_36_meses_bloqueia_sem_soma(self):
        entrada = historico_sintetico()
        duplicada = entrada.iloc[[20]].copy()
        duplicada["atendimentos"] = 999
        entrada = pd.concat([entrada, duplicada], ignore_index=True)
        relatorio = self.assertBloqueiaSemAlterar(
            entrada, codigos_esperados=CODIGOS, competencias_esperadas=meses_sinteticos(),
        )
        self.assertEqual(relatorio["duplicidades"], ({
            "codigo_ibge": CODIGOS[0], "ano_mes": meses_sinteticos()[20], "registros": 2,
        },))
        self.assertEqual(relatorio["contadores"]["duplicidades"], 1)
        self.assertEqual(relatorio["cobertura_por_municipio"][CODIGOS[0]]["competencias_com_registro"], 36)
        self.assertEqual(entrada.iloc[-1]["atendimentos"], 999)

    def test_um_mes_observado_nao_e_convertido_em_historico_de_36_meses(self):
        entrada = historico_sintetico(competencias=("2026-01",))
        saida = preparar_painel(entrada, codigos_esperados=CODIGOS)
        relatorio = saida.attrs["validacao_painel"]
        self.assertEqual(len(saida), 2)
        self.assertEqual(relatorio["competencias_esperadas"], ("2026-01",))
        self.assertEqual(relatorio["historico"]["meses_observados"], 1)
        self.assertEqual(relatorio["historico"]["meses_esperados"], 1)
        self.assertEqual(relatorio["pares_ausentes"], {})
        self.assertEqual(relatorio["historico"]["disponibilidade_real"], "nao_verificada")

    def test_painel_vazio_com_referencia_de_36_meses_nao_inventa_disponibilidade(self):
        competencias = meses_sinteticos()
        entrada = historico_sintetico(competencias=())
        relatorio = self.assertBloqueiaSemAlterar(
            entrada, codigos_esperados=CODIGOS, competencias_esperadas=competencias,
        )
        self.assertEqual(relatorio["historico"]["meses_observados"], 0)
        self.assertEqual(relatorio["historico"]["meses_esperados"], 36)
        self.assertEqual(relatorio["contadores"]["pares_ausentes"], 72)
        for codigo in CODIGOS:
            self.assertEqual(relatorio["cobertura_por_municipio"][codigo]["competencias_com_registro"], 0)
            self.assertEqual(relatorio["cobertura_por_municipio"][codigo]["competencias_ausentes"], competencias)
            self.assertFalse(relatorio["cobertura_por_municipio"][codigo]["suficiente"])
        self.assertTrue(entrada.empty)

    def test_flags_nao_simuladas_e_36_meses_nao_comprovam_origem_ou_completude(self):
        relatorio = auditar_painel(
            historico_sintetico(), codigos_esperados=CODIGOS,
            competencias_esperadas=meses_sinteticos(),
        )
        self.assertTrue(relatorio["valido"])
        self.assertEqual(relatorio["procedencia_oficial"], "nao_verificada")
        self.assertEqual(relatorio["completude_oficial"], "nao_verificada")
        self.assertEqual(relatorio["historico"]["disponibilidade_real"], "nao_verificada")


if __name__ == "__main__":
    unittest.main()
