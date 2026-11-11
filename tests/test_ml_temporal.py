"""Bloco 3B — testes sintéticos locais. Sem leitura/escrita Oracle ou TensorFlow."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch
import sys

import numpy as np
import pandas as pd

from src.modelo import validacao_temporal as temporal
from src.tratamento.painel import PainelInvalidoError

CODIGOS = (4101002, 4102604)


def painel_sintetico(n=36, valores=None):
    meses = pd.period_range("2024-01", periods=n, freq="M")
    linhas = []
    for indice, codigo in enumerate(CODIGOS):
        for i, mes in enumerate(meses):
            quantidade = (20 + i * 2 + indice * 10) if valores is None else valores[indice][i]
            linhas.append({
                "codigo_ibge": codigo, "municipio": f"Município {indice}",
                "ano_mes": str(mes), "atendimentos": quantidade,
                "lat": -25.0, "lon": -52.0, "populacao": 1000,
                "pct_idosos": 0.15, "fisioterapeutas": 1,
                "fisios_por_10k": 10.0, "simulado": 0,
            })
    return pd.DataFrame(linhas)


def calcular(entrada, **parametros):
    return temporal.avaliar_e_prever(
        entrada, codigos_esperados=CODIGOS, usar_lstm=False, **parametros,
    )


class TestHoldoutTemporal(unittest.TestCase):
    def test_36_meses_disjuncao_temporal_e_previsoes_futuras(self):
        painel = painel_sintetico()
        copiado = painel.copy(deep=True)
        resultado = calcular(painel)
        m, pred = resultado.metricas, resultado.predicoes
        self.assertEqual(m["treino_ate"], "2026-09")
        self.assertEqual(m["meses_teste"], ["2026-10", "2026-11", "2026-12"])
        self.assertEqual(m["meses_previstos"], ["2027-01", "2027-02", "2027-03"])
        self.assertEqual(m["n_competencias_observadas"], 36)
        self.assertEqual(m["n_municipios_teste"], 2)
        self.assertEqual(m["n_amostras_treino_retrospectivo"], 2 * 28)
        self.assertEqual(m["n_amostras_treino_final"], 2 * 31)
        self.assertEqual(len(pred), 6)
        self.assertTrue(set(pred["ano_mes"]).isdisjoint(set(painel["ano_mes"])))
        self.assertTrue(set(pred["ano_mes"]) == set(m["meses_previstos"]))
        self.assertTrue((pred[["previsto", "previsto_baseline"]] >= 0).all().all())
        pd.testing.assert_frame_equal(painel, copiado)

    def test_perturbar_alvos_de_teste_nao_altera_previsoes_retrospectivas(self):
        base = painel_sintetico()
        alterado = base.copy(deep=True)
        alterado.loc[alterado["ano_mes"].isin(["2026-10", "2026-11", "2026-12"]),
                     "atendimentos"] += 50_000
        previsoes = []
        original = temporal._ajustar_e_prever

        def registrar(series, *, usar_lstm):
            retorno = original(series, usar_lstm=usar_lstm)
            previsoes.append((tuple(len(s) for s in series), retorno["ridge"].copy()))
            return retorno

        with patch.object(temporal, "_ajustar_e_prever", side_effect=registrar):
            original_result = calcular(base)
            alterado_result = calcular(alterado)
        self.assertEqual(previsoes[0][0], (33, 33))
        self.assertEqual(previsoes[1][0], (36, 36))
        self.assertEqual(previsoes[2][0], (33, 33))
        self.assertEqual(previsoes[3][0], (36, 36))
        np.testing.assert_allclose(previsoes[0][1], previsoes[2][1], rtol=0, atol=0)
        self.assertNotEqual(original_result.metricas["baseline_ridge"]["mae"],
                            alterado_result.metricas["baseline_ridge"]["mae"])

    def test_scalers_retrospectivos_nao_enxergam_teste(self):
        base = painel_sintetico()
        vistos = []
        original = temporal.StandardScaler.fit

        def verificar(escalador, x, *args, **kwargs):
            matriz = np.asarray(x)
            vistos.append(matriz.copy())
            return original(escalador, x, *args, **kwargs)

        with patch.object(temporal.StandardScaler, "fit", verificar):
            calcular(base)
        # 2 scalers municipais + 1 Ridge na avaliação; depois o reajuste final.
        np.testing.assert_equal(vistos[0].shape, (33, 1))
        np.testing.assert_equal(vistos[1].shape, (33, 1))
        np.testing.assert_equal(vistos[3].shape, (36, 1))
        np.testing.assert_equal(vistos[4].shape, (36, 1))

    def test_399_municipios_36_meses_sinteticos_sem_inventar_registros(self):
        referencia = painel_sintetico().iloc[:36]
        blocos = []
        for codigo in range(4100001, 4100400):
            bloco = referencia.copy()
            bloco["codigo_ibge"] = codigo
            bloco["municipio"] = f"Município fictício {codigo}"
            blocos.append(bloco)
        entrada = pd.concat(blocos, ignore_index=True)
        resultado = temporal.avaliar_e_prever(
            entrada, minimo_municipios=399, usar_lstm=False,
        )
        self.assertEqual(resultado.metricas["n_municipios_teste"], 399)
        self.assertEqual(resultado.metricas["n_competencias_observadas"], 36)
        self.assertEqual(len(resultado.predicoes), 399 * 3)
        self.assertEqual(resultado.metricas["n_amostras_treino_retrospectivo"], 399 * 28)
        self.assertEqual(resultado.metricas["procedencia_oficial"], "nao_verificada")

    def test_9_meses_e_limite_minimo_valido(self):
        resultado = calcular(painel_sintetico(9))
        self.assertEqual(resultado.metricas["n_amostras_treino_retrospectivo"], 2)
        self.assertEqual(resultado.metricas["meses_teste"], ["2024-07", "2024-08", "2024-09"])
        self.assertEqual(resultado.metricas["meses_previstos"], ["2024-10", "2024-11", "2024-12"])

    def test_8_meses_bloqueia_treino_sem_comparacao_vazia(self):
        with self.assertRaisesRegex(ValueError, "pelo menos 9"):
            calcular(painel_sintetico(8))

    def test_modelo_nao_e_rotulado_como_lstm_quando_desabilitada(self):
        resultado = calcular(painel_sintetico())
        m = resultado.metricas
        self.assertEqual(m["modelo_principal"], "ridge")
        self.assertEqual(m["estado_lstm"], "desabilitada_explicitamente")
        self.assertIsNone(m["lstm"])
        self.assertIsNone(m["lstm_vence_media_movel_mae"])
        self.assertEqual(m["lstm_ou_equivalente"], m["baseline_ridge"])
        self.assertEqual(m["procedencia_oficial"], "nao_verificada")
        json.dumps(m, allow_nan=False)

    def test_lstm_ausente_e_explicitamente_identificada(self):
        with patch.dict(sys.modules, {"tensorflow": None}):
            resultado = temporal.avaliar_e_prever(
                painel_sintetico(), codigos_esperados=CODIGOS, usar_lstm=True,
            )
        self.assertEqual(resultado.metricas["modelo_principal"], "ridge")
        self.assertEqual(resultado.metricas["estado_lstm"], "tensorflow_ausente")
        self.assertIsNone(resultado.metricas["lstm"])

    def test_lstm_simulada_caminho_de_reajuste_final(self):
        modelo_sintetico = object()

        def lstm_falsa(x, y, xp, usar_lstm):
            self.assertTrue(usar_lstm)
            self.assertEqual(x.shape[1], 3)
            self.assertEqual(y.shape[1], 3)
            return np.zeros((len(xp), 3)), modelo_sintetico, "treinada"

        with patch.object(temporal, "_tentar_lstm", side_effect=lstm_falsa) as mock:
            resultado = temporal.avaliar_e_prever(
                painel_sintetico(), codigos_esperados=CODIGOS, usar_lstm=True,
            )
        self.assertEqual(mock.call_count, 2)  # avaliação e reajuste são independentes
        self.assertEqual(resultado.metricas["modelo_principal"], "lstm")
        self.assertIsNotNone(resultado.metricas["lstm"])
        self.assertIs(resultado.artefatos["modelo_lstm"], modelo_sintetico)
        self.assertEqual(set(resultado.artefatos["scalers_municipais_por_codigo"]), set(CODIGOS))
        self.assertEqual(set(resultado.predicoes["ano_mes"]),
                         {"2027-01", "2027-02", "2027-03"})

    def test_mape_sem_divisao_por_zero_usa_null(self):
        resultado = calcular(painel_sintetico(valores=[[0] * 36, [0] * 36]))
        self.assertIsNone(resultado.metricas["baseline_ridge"]["mape"])
        self.assertEqual(resultado.metricas["baseline_ridge"]["observacoes_mape"], 0)
        self.assertTrue((resultado.predicoes["previsto"] == 0).all())
        json.dumps(resultado.metricas, allow_nan=False)


class TestIntegridadeAntesDeML(unittest.TestCase):
    def test_lacuna_temporal_nao_gera_janela_ficticia(self):
        base = painel_sintetico().query('not (codigo_ibge == 4101002 and ano_mes == "2025-05")')
        with self.assertRaises(PainelInvalidoError):
            calcular(base)

    def test_duplicidade_impede_treino(self):
        base = painel_sintetico()
        base = pd.concat([base, base.iloc[[0]]], ignore_index=True)
        with self.assertRaises(PainelInvalidoError):
            calcular(base)

    def test_ausencia_nao_vira_zero(self):
        base = painel_sintetico()
        base.loc[0, "atendimentos"] = None
        with self.assertRaises(PainelInvalidoError):
            calcular(base)

    def test_negativos_e_fracionarios_impedem_treino(self):
        for valor in (-1, 1.5):
            with self.subTest(valor=valor):
                base = painel_sintetico()
                base["atendimentos"] = base["atendimentos"].astype(float)
                base.loc[0, "atendimentos"] = valor
                with self.assertRaises(PainelInvalidoError):
                    calcular(base)

    def test_simulado_impede_treino(self):
        base = painel_sintetico()
        base.loc[0, "simulado"] = 1
        with self.assertRaises(PainelInvalidoError):
            calcular(base)

    def test_cobertura_minima_e_catalogo_explicito(self):
        with self.assertRaises(PainelInvalidoError):
            temporal.avaliar_e_prever(painel_sintetico(), minimo_municipios=399, usar_lstm=False)
        with self.assertRaises(PainelInvalidoError):
            temporal.avaliar_e_prever(
                painel_sintetico(), codigos_esperados=CODIGOS + (4106902,), usar_lstm=False,
            )


class TestAdaptadorSeguro(unittest.TestCase):
    def test_dry_run_nao_chama_leitura_ou_escrita_oracle(self):
        from src.modelo import treino
        bloqueio = Mock(side_effect=AssertionError("Oracle proibido"))
        persistencia_falsa = ModuleType("src.db.persistencia")
        persistencia_falsa.ler_painel = bloqueio
        persistencia_falsa.gravar_predicoes = bloqueio
        persistencia_falsa.registrar_log = bloqueio
        with patch.dict(sys.modules, {"src.db.persistencia": persistencia_falsa}):
            m = treino.executar(
                painel_sintetico(), persistir=False, usar_lstm=False,
                codigos_esperados=CODIGOS,
            )
        bloqueio.assert_not_called()
        self.assertEqual(m["modelo_principal"], "ridge")

    def test_persistencia_e_simulada_com_arquivo_temporario(self):
        from src.modelo import treino
        with tempfile.TemporaryDirectory() as pasta:
            caminhos = ModuleType("src.caminhos")
            caminhos.MODELS_DIR = Path(pasta)
            persistencia = ModuleType("src.db.persistencia")
            persistencia.gravar_predicoes = Mock(return_value=6)
            persistencia.registrar_log = Mock()
            persistencia.ler_painel = Mock(side_effect=AssertionError("Oracle proibido"))
            with patch.dict(sys.modules, {
                "src.caminhos": caminhos, "src.db.persistencia": persistencia,
            }):
                metrica = treino.executar(
                    painel_sintetico(), persistir=True, usar_lstm=False,
                    codigos_esperados=CODIGOS,
                )
            salvo = persistencia.gravar_predicoes.call_args.args[0]
            self.assertEqual(len(salvo), 6)
            self.assertEqual(set(salvo["ano_mes"]), {"2027-01", "2027-02", "2027-03"})
            self.assertTrue((Path(pasta) / "modelo_baseline.joblib").is_file())
            self.assertTrue((Path(pasta) / "metricas.json").is_file())
            self.assertFalse((Path(pasta) / "modelo_lstm.keras").exists())
            self.assertEqual(metrica["modelo_principal"], "ridge")
            persistencia.registrar_log.assert_called_once()
            persistencia.ler_painel.assert_not_called()

    def test_painel_invalido_falha_antes_de_tentar_escrever(self):
        from src.modelo import treino
        base = painel_sintetico()
        base.loc[0, "atendimentos"] = -1
        with self.assertRaises(PainelInvalidoError):
            treino.executar(base, persistir=True, usar_lstm=False,
                          codigos_esperados=CODIGOS)


if __name__ == "__main__":
    unittest.main()
