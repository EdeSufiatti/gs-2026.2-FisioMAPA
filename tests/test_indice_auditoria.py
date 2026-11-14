"""Regressões sintéticas do Bloco 3C; não usar Oracle ou conexão externa."""
from __future__ import annotations

from unittest import TestCase
from unittest.mock import patch

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal

from src.indice import IndiceInvalidoError, calcular_indice, executar, _z
from src.tratamento.painel import PainelInvalidoError

CODIGOS = (4101002, 4102604, 4103008)
MESES = ("2026-01", "2026-02", "2026-03")
FUTUROS = ("2026-04", "2026-05", "2026-06")


def fontes(codigos=CODIGOS):
    cadastro, historico, previsoes = [], [], []
    for i, codigo in enumerate(codigos):
        atributos = {
            "codigo_ibge": codigo, "municipio": f"Municipio {codigo}",
            "lat": -25.0, "lon": -52.0,
            "populacao": 1000 * (i + 1), "fisioterapeutas": i + 1,
            "fisios_por_10k": 10.0, "pct_idosos": 0.1 + (i % 6) * 0.1,
            "simulado": 0,
        }
        cadastro.append(atributos)
        for mes in MESES:
            historico.append(dict(atributos, ano_mes=mes, atendimentos=0 if mes == MESES[-1] else i + 3))
        for j, mes in enumerate(FUTUROS):
            previsoes.append({"codigo_ibge": codigo, "municipio": atributos["municipio"],
                              "ano_mes": mes, "previsto": float((i + 1) * (j + 1)),
                              "previsto_baseline": float((i + 1) * (j + 1)), "simulado": 0})
    return pd.DataFrame(previsoes), pd.DataFrame(cadastro), pd.DataFrame(historico)


def calcular(pred=None, mun=None, historico=None, codigos=CODIGOS):
    if pred is None or mun is None or historico is None:
        pred, mun, historico = fontes(codigos)
    return calcular_indice(pred, mun, historico,
                          codigos_esperados=codigos,
                          competencias_esperadas=MESES,
                          minimo_municipios=len(codigos))


class TestCalculoIndice(TestCase):
    def test_calculo_reproduzivel_e_schema_api(self):
        pred, mun, hist = fontes()
        original = [f.copy(deep=True) for f in (pred, mun, hist)]
        resultado = calcular(pred, mun, hist)
        self.assertEqual(len(resultado), 3)
        self.assertEqual(set(resultado["prioridade"]).issubset({"baixa", "media", "alta"}), True)
        self.assertEqual(resultado["indice_vazio"].min(), 0)
        self.assertEqual(resultado["indice_vazio"].max(), 100)
        self.assertEqual(set(resultado["codigo_ibge"]), set(CODIGOS))
        self.assertFalse(resultado["simulado"].any())
        self.assertEqual(resultado.attrs["auditoria_indice"]["meses_previstos"], FUTUROS)
        for depois, antes in zip((pred, mun, hist), original):
            assert_frame_equal(depois, antes)

    def test_soma_three_meses_e_taxa_sem_arredondar(self):
        r = calcular().set_index("codigo_ibge")
        self.assertEqual(r.loc[CODIGOS[0], "demanda_3m"], 6)
        self.assertEqual(r.loc[CODIGOS[0], "demanda_por_10k"], 60.0)
        self.assertAlmostEqual(r.loc[CODIGOS[2], "pct_idosos"], 0.3)

    def test_399_municipios_36_meses_sinteticos(self):
        codigos = tuple(range(4100001, 4100400))
        pred, mun, hist = fontes(codigos)
        historico_36 = tuple(str(m) for m in pd.period_range("2024-01", periods=36, freq="M"))
        base = hist.loc[hist["ano_mes"] == MESES[0]].copy()
        hist = pd.concat([
            base.assign(ano_mes=mes, atendimentos=i % 4)
            for i, mes in enumerate(historico_36)
        ], ignore_index=True)
        pred["ano_mes"] = pred["ano_mes"].replace({
            "2026-04": "2027-01", "2026-05": "2027-02", "2026-06": "2027-03",
        })
        resultado = calcular_indice(
            pred, mun, hist, codigos_esperados=codigos,
            competencias_esperadas=historico_36, minimo_municipios=399,
        )
        self.assertEqual(len(resultado), 399)
        self.assertEqual(resultado.attrs["auditoria_indice"]["meses_previstos"],
                         ("2027-01", "2027-02", "2027-03"))
        self.assertEqual(resultado.attrs["auditoria_indice"]["procedencia_oficial"],
                         "nao_verificada")

    def test_zero_previsto_e_zero_observado_sao_validos(self):
        pred, mun, hist = fontes()
        pred.loc[pred["codigo_ibge"] == CODIGOS[0], "previsto"] = 0.0
        r = calcular(pred, mun, hist)
        self.assertEqual(r.set_index("codigo_ibge").loc[CODIGOS[0], "demanda_3m"], 0)

    def test_series_constantes_sao_50(self):
        pred, mun, hist = fontes()
        mun["populacao"] = 1000
        mun["fisioterapeutas"] = 1
        mun["pct_idosos"] = 0.2
        # Harmonizar atributos com o painel, como ocorreria em um único snapshot.
        for campo in ("populacao", "fisioterapeutas", "pct_idosos"):
            hist[campo] = hist["codigo_ibge"].map(mun.set_index("codigo_ibge")[campo])
        pred["previsto"] = 1.0
        r = calcular(pred, mun, hist)
        self.assertTrue((r["indice_vazio"] == 50).all())
        self.assertTrue((r["prioridade"] == "media").all())

    def test_z_score_herdado_preservado(self):
        r = _z(pd.Series([1., 2., 3.]))
        self.assertAlmostEqual(r.mean(), 0)
        self.assertGreater(r.max(), 0)

    def test_prioridade_limites(self):
        from src.indice import HORIZONTE_INDICE
        self.assertEqual(HORIZONTE_INDICE, 3)
        self.assertEqual(list(pd.cut([33., 66., 66.1], bins=[-0.1, 33, 66, 100.1],
                                     labels=["baixa", "media", "alta"]).astype(str)),
                         ["baixa", "media", "alta"])


class TestValidacaoPrevisoes(TestCase):
    def setUp(self):
        self.pred, self.mun, self.hist = fontes()

    def _bloqueia(self):
        with self.assertRaises((IndiceInvalidoError, PainelInvalidoError, ValueError)):
            calcular(self.pred, self.mun, self.hist)

    def test_sem_previsao_nao_imputa_zero(self):
        self.pred = self.pred.drop(index=[0]); self._bloqueia()

    def test_previsao_duplicada_bloqueia(self):
        self.pred = pd.concat([self.pred, self.pred.iloc[[0]]], ignore_index=True)
        self._bloqueia()

    def test_previsao_historica_nao_e_futura(self):
        self.pred.loc[0, "ano_mes"] = "2026-03"; self._bloqueia()

    def test_mes_futuro_incorreto(self):
        self.pred.loc[0, "ano_mes"] = "2026-08"; self._bloqueia()

    def test_competencia_formato_invalido(self):
        self.pred.loc[0, "ano_mes"] = "2026-13"; self._bloqueia()

    def test_municipio_predito_ausente(self):
        self.pred = self.pred[self.pred["codigo_ibge"] != CODIGOS[0]]
        self._bloqueia()

    def test_predicao_municipio_fora_catalogo(self):
        self.pred.loc[0, "codigo_ibge"] = 4199999; self._bloqueia()

    def test_codigo_de_outra_uf_bloqueia(self):
        self.pred.loc[0, "codigo_ibge"] = 3509502
        self._bloqueia()

    def test_predicao_nome_divergente(self):
        self.pred.loc[0, "municipio"] = "Outro nome"; self._bloqueia()

    def test_predicao_fracionaria_e_permitida(self):
        self.pred.loc[0, "previsto"] = 1.5
        self.assertEqual(len(calcular(self.pred, self.mun, self.hist)), 3)

    def test_previsao_ausente_negativa_ou_nao_finita_bloqueia(self):
        for invalido in (None, np.nan, np.inf, -0.5, "invalido"):
            with self.subTest(invalido=invalido):
                p = self.pred.copy()
                p["previsto"] = p["previsto"].astype(object)
                p.at[0, "previsto"] = invalido
                with self.assertRaises(IndiceInvalidoError):
                    calcular(p, self.mun, self.hist)

    def test_baseline_nulo_permitido_mas_negativo_nao(self):
        self.pred.loc[0, "previsto_baseline"] = None
        calcular(self.pred, self.mun, self.hist)
        self.pred.loc[0, "previsto_baseline"] = -1
        self._bloqueia()

    def test_flag_simulada_ou_invalida_bloqueia(self):
        for invalido in (1, 0.5, None, "0"):
            with self.subTest(invalido=invalido):
                p = self.pred.copy()
                p["simulado"] = p["simulado"].astype(object)
                p.at[0, "simulado"] = invalido
                with self.assertRaises(IndiceInvalidoError):
                    calcular(p, self.mun, self.hist)


class TestValidacaoCadastro(TestCase):
    def setUp(self):
        self.pred, self.mun, self.hist = fontes()

    def _bloqueia(self):
        with self.assertRaises((IndiceInvalidoError, PainelInvalidoError)):
            calcular(self.pred, self.mun, self.hist)

    def test_cadastro_faltante_sem_zero(self):
        self.mun = self.mun.drop(index=[0]); self._bloqueia()

    def test_cadastro_duplicado(self):
        self.mun = pd.concat([self.mun, self.mun.iloc[[0]]], ignore_index=True)
        self._bloqueia()

    def test_cadastro_divergente(self):
        self.mun.loc[0, "populacao"] = 1; self._bloqueia()

    def test_cadastro_nulo_nao_virar_zero(self):
        self.mun.loc[0, "fisios_por_10k"] = np.nan; self._bloqueia()

    def test_populacao_nao_pode_ser_zero_ou_fracionaria(self):
        for invalido in (0, -1, 1.5):
            with self.subTest(invalido=invalido):
                m = self.mun.copy(); m["populacao"] = m["populacao"].astype(object)
                m.at[0, "populacao"] = invalido
                with self.assertRaises(IndiceInvalidoError):
                    calcular(self.pred, m, self.hist)

    def test_dados_historicos_com_lacuna_bloqueiam(self):
        self.hist = self.hist.drop(index=[0]); self._bloqueia()

    def test_dados_historicos_simulados_bloqueiam(self):
        self.hist.loc[0, "simulado"] = 1; self._bloqueia()

    def test_nao_comprova_399_municipios_com_tres(self):
        with self.assertRaises(PainelInvalidoError):
            calcular_indice(self.pred, self.mun, self.hist, minimo_municipios=399)


class TestAdaptadorSemOracle(TestCase):
    def setUp(self):
        self.pred, self.mun, self.hist = fontes()

    def test_injecao_em_dry_run_nao_le_ou_grava_oracle(self):
        with patch("src.db.persistencia", create=True) as persistencia_falsa:
            persistencia_falsa.conectar.side_effect = AssertionError("Oracle proibido")
            persistencia_falsa.gravar_indice.side_effect = AssertionError("gravação proibida")
            result = executar(self.pred, self.mun, self.hist, persistir=False,
                              codigos_esperados=CODIGOS,
                              competencias_esperadas=MESES, minimo_municipios=3)
        self.assertEqual(len(result), 3)

    def test_dry_run_sem_fontes_bloqueia(self):
        with self.assertRaises(ValueError):
            executar(persistir=False)

    def test_injecao_nao_pode_persistir(self):
        with self.assertRaises(ValueError):
            executar(self.pred, self.mun, self.hist)

    def test_injecao_parcial_bloqueia(self):
        with self.assertRaises(ValueError):
            executar(self.pred, self.mun, None, persistir=False)
