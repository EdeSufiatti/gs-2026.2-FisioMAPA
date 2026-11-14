"""Contratos sinteticos da preparacao pura, sem Oracle, rede ou treino.

As entradas verificam o software; nao comprovam procedencia oficial,
completude de competencias ou validade empirica de dados e modelos.
"""
from datetime import date, datetime
from decimal import Decimal
import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from src.ingestao.sia_qualidade import MAX_ATENDIMENTOS
from src.tratamento.painel import (
    PainelInvalidoError,
    auditar_painel,
    preparar_painel,
)


COLUNAS = [
    "codigo_ibge", "municipio", "ano_mes", "atendimentos", "lat", "lon",
    "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k", "simulado",
]
CODIGOS = (4101002, 4102604)
COMPETENCIAS = ("2026-01", "2026-02", "2026-03")


def painel_sintetico(codigos=CODIGOS, competencias=COMPETENCIAS):
    linhas = []
    for codigo in codigos:
        for competencia in competencias:
            linhas.append({
                "codigo_ibge": codigo,
                "municipio": f"Municipio sintetico {codigo}",
                "ano_mes": competencia,
                "atendimentos": 0 if competencia == "2026-01" else 12,
                "lat": -25.0,
                "lon": -52.0,
                "populacao": 1000,
                "pct_idosos": 0.10,
                "fisioterapeutas": 1,
                "fisios_por_10k": 10.0,
                "simulado": False,
            })
    return pd.DataFrame(linhas, columns=COLUNAS)


class TestPreparacaoPainel(unittest.TestCase):
    def assertBloqueia(self, painel, **parametros):
        original = painel.copy(deep=True)
        relatorio = auditar_painel(painel, **parametros)
        self.assertIsInstance(relatorio, dict)
        with self.assertRaises(PainelInvalidoError) as contexto:
            preparar_painel(painel, **parametros)
        self.assertEqual(contexto.exception.relatorio, relatorio)
        assert_frame_equal(painel, original)
        return relatorio

    def test_painel_valido_preserva_contrato_zero_e_anexa_relatorio(self):
        entrada = painel_sintetico()
        original = entrada.copy(deep=True)
        saida = preparar_painel(
            entrada, codigos_esperados=CODIGOS,
            competencias_esperadas=COMPETENCIAS, minimo_municipios=2,
        )
        self.assertIsNot(saida, entrada)
        self.assertEqual(list(saida.columns), COLUNAS)
        self.assertEqual(saida["ano_mes"].tolist(), list(COMPETENCIAS) * 2)
        self.assertEqual(saida["atendimentos"].tolist(), [0, 12, 12, 0, 12, 12])
        self.assertEqual(saida.attrs["validacao_painel"], auditar_painel(
            entrada, codigos_esperados=CODIGOS,
            competencias_esperadas=COMPETENCIAS, minimo_municipios=2,
        ))
        assert_frame_equal(entrada, original)
        saida.loc[0, "atendimentos"] = 100
        self.assertEqual(entrada.loc[0, "atendimentos"], 0)
        self.assertNotIn("validacao_painel", entrada.attrs)

    def test_ordenacao_e_deterministica_sem_depender_do_indice_de_entrada(self):
        entrada = painel_sintetico().iloc[[5, 0, 4, 2, 1, 3]].copy()
        entrada.index = [7, 7, 1, 1, 0, 0]
        saida = preparar_painel(entrada)
        self.assertEqual(saida.index.tolist(), list(range(6)))
        self.assertEqual(
            list(saida[["codigo_ibge", "ano_mes"]].itertuples(index=False, name=None)),
            [(codigo, mes) for codigo in CODIGOS for mes in COMPETENCIAS],
        )

    def test_quantidades_integrais_normalizam_sem_criar_zeros(self):
        entrada = painel_sintetico()
        entrada["atendimentos"] = pd.Series(
            ["0", "12", Decimal("3"), 5.0, Decimal("0.00"), MAX_ATENDIMENTOS],
            dtype=object,
        )
        saida = preparar_painel(entrada)
        self.assertEqual(saida["atendimentos"].tolist(), [0, 12, 3, 5, 0, MAX_ATENDIMENTOS])
        self.assertFalse(saida["atendimentos"].isna().any())

    def test_quantidade_ausente_nao_vira_zero(self):
        for valor in (None, pd.NA, float("nan"), "", " "):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["atendimentos"] = entrada["atendimentos"].astype(object)
                entrada.loc[0, "atendimentos"] = valor
                self.assertBloqueia(entrada)

    def test_quantidade_invalida_nao_e_corrigida_silenciosamente(self):
        for valor in (-1, "-1", True, False, 1.5, "1.5", "abc", float("inf"),
                      float("-inf"), MAX_ATENDIMENTOS + 1):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["atendimentos"] = entrada["atendimentos"].astype(object)
                entrada.loc[0, "atendimentos"] = valor
                self.assertBloqueia(entrada)

    def test_codigo_ibge_invalido_bloqueia(self):
        for valor in (None, pd.NA, True, 410100, 41010020, -4101002, 4101002.5, "abc", ""):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["codigo_ibge"] = entrada["codigo_ibge"].astype(object)
                entrada.loc[0, "codigo_ibge"] = valor
                self.assertBloqueia(entrada)

    def test_datas_precisam_ser_competencias_canonicas(self):
        for valor in (None, pd.NA, "", "2026-1", "202601", "2026-00", "2026-13",
                      "0000-01", "2026-01-01", " 2026-01", "2026-01 ",
                      date(2026, 1, 1), datetime(2026, 1, 15), pd.Timestamp("2026-01-01")):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["ano_mes"] = entrada["ano_mes"].astype(object)
                entrada.loc[0, "ano_mes"] = valor
                self.assertBloqueia(entrada)

    def test_simulacao_declarada_bloqueia(self):
        for valor in (True, 1):
            with self.subTest(valor=valor):
                entrada = painel_sintetico()
                entrada["simulado"] = entrada["simulado"].astype(object)
                entrada.loc[0, "simulado"] = valor
                self.assertBloqueia(entrada)

    def test_flag_ambigua_nao_e_coagida_para_falso(self):
        for valor in (None, pd.NA, float("nan"), 0.5, 2, -1, "0", "False", "", " "):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["simulado"] = entrada["simulado"].astype(object)
                entrada.loc[0, "simulado"] = valor
                self.assertBloqueia(entrada)

    def test_flag_zero_numerico_preserva_painel_valido(self):
        entrada = painel_sintetico()
        entrada["simulado"] = 0
        saida = preparar_painel(entrada)
        self.assertFalse(saida["simulado"].any())

    def test_codigo_ibge_textual_canonico_normaliza_sem_alterar_municipio(self):
        entrada = painel_sintetico()
        entrada["codigo_ibge"] = entrada["codigo_ibge"].astype(str)
        saida = preparar_painel(entrada, codigos_esperados=CODIGOS)
        self.assertEqual(saida["codigo_ibge"].tolist(), [CODIGOS[0]] * 3 + [CODIGOS[1]] * 3)
        self.assertEqual(saida["municipio"].tolist(), entrada["municipio"].tolist())

    def test_municipio_ausente_preserva_orfao_no_diagnostico_e_bloqueia(self):
        for valor in (None, pd.NA, "", " "):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada.loc[0, "municipio"] = valor
                self.assertBloqueia(entrada)

    def test_cadastro_municipal_incompleto_bloqueia_sem_imputacao(self):
        for coluna in ("lat", "lon", "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k"):
            with self.subTest(coluna=coluna):
                entrada = painel_sintetico()
                entrada[coluna] = entrada[coluna].astype(object)
                entrada.loc[0, coluna] = None
                self.assertBloqueia(entrada)

    def test_duplicata_identica_nao_e_deduplicada_automaticamente(self):
        entrada = pd.concat([painel_sintetico(), painel_sintetico().iloc[[0]]], ignore_index=True)
        self.assertBloqueia(entrada)

    def test_duplicata_com_quantidades_distintas_nao_e_somada(self):
        entrada = painel_sintetico()
        duplicada = entrada.iloc[[0]].copy()
        duplicada["atendimentos"] = 99
        self.assertBloqueia(pd.concat([entrada, duplicada], ignore_index=True))

    def test_ausencia_de_par_municipio_mes_nao_e_zero(self):
        entrada = painel_sintetico().drop(index=1)
        self.assertBloqueia(entrada, codigos_esperados=CODIGOS, competencias_esperadas=COMPETENCIAS)

    def test_lacuna_de_mes_inteiro_tambem_e_identificada(self):
        entrada = painel_sintetico(competencias=("2026-01", "2026-03"))
        self.assertBloqueia(entrada)

    def test_intervalo_global_detecta_series_desalinhadas_nas_bordas(self):
        entrada = painel_sintetico().drop(index=[0, 5])
        self.assertBloqueia(entrada)

    def test_calendario_explicito_detecta_ausencia_fora_dos_extremos_observados(self):
        entrada = painel_sintetico(competencias=("2026-02",))
        self.assertBloqueia(entrada, codigos_esperados=CODIGOS, competencias_esperadas=COMPETENCIAS)

    def test_calendario_explicito_nao_exclui_silenciosamente_meses_extras(self):
        self.assertBloqueia(painel_sintetico(), competencias_esperadas=("2026-01", "2026-02"))

    def test_cobertura_municipal_baixa_bloqueia_por_competencia(self):
        self.assertBloqueia(painel_sintetico(codigos=(CODIGOS[0],)), minimo_municipios=2)

    def test_minimo_nao_considera_uniao_de_municipios_de_meses_distintos(self):
        entrada = painel_sintetico().iloc[[0, 4, 5]].copy()
        self.assertBloqueia(entrada, minimo_municipios=2)

    def test_referencia_exata_detecta_municipio_totalmente_ausente(self):
        self.assertBloqueia(painel_sintetico(codigos=(CODIGOS[0],)), codigos_esperados=CODIGOS)

    def test_referencia_exata_nao_confunde_contagem_igual_com_municipios_corretos(self):
        entrada = painel_sintetico(codigos=(CODIGOS[0], 4102752))
        self.assertBloqueia(entrada, codigos_esperados=CODIGOS, minimo_municipios=2)

    def test_vazio_e_diagnosticavel_sem_ser_publicavel(self):
        entrada = pd.DataFrame(columns=COLUNAS)
        self.assertBloqueia(entrada, codigos_esperados=CODIGOS, competencias_esperadas=COMPETENCIAS)

    def test_vazio_com_referencias_relata_todos_os_pares_ausentes(self):
        relatorio = auditar_painel(
            pd.DataFrame(columns=COLUNAS), codigos_esperados=CODIGOS,
            competencias_esperadas=COMPETENCIAS,
        )
        self.assertFalse(relatorio["valido"])
        self.assertEqual(relatorio["municipios_ausentes"], CODIGOS)
        self.assertEqual(relatorio["pares_ausentes"], {codigo: COMPETENCIAS for codigo in CODIGOS})
        self.assertEqual(relatorio["contadores"]["pares_ausentes"], 6)
        for competencia in COMPETENCIAS:
            self.assertEqual(
                relatorio["cobertura_por_competencia"][competencia]["municipios_com_registro"], 0,
            )
            self.assertFalse(relatorio["cobertura_por_competencia"][competencia]["suficiente"])

    def test_coluna_obrigatoria_ausente_e_diagnosticavel(self):
        for coluna in COLUNAS:
            with self.subTest(coluna=coluna):
                self.assertBloqueia(painel_sintetico().drop(columns=coluna))

    def test_colunas_duplicadas_nao_podem_ocultar_a_entrada_auditada(self):
        entrada = painel_sintetico()
        entrada = pd.concat([entrada, entrada[["atendimentos"]]], axis=1)
        self.assertBloqueia(entrada)

    def test_uma_competencia_observada_nao_exige_periodo_inventado(self):
        entrada = painel_sintetico(competencias=("2026-02",))
        saida = preparar_painel(entrada, codigos_esperados=CODIGOS)
        self.assertEqual(len(saida), 2)
        self.assertEqual(saida["ano_mes"].tolist(), ["2026-02", "2026-02"])

    def test_continuidade_entre_anos_e_valida(self):
        entrada = painel_sintetico(competencias=("2025-12", "2026-01", "2026-02"))
        saida = preparar_painel(entrada)
        self.assertEqual(len(saida), len(entrada))

    def test_relatorio_separa_guarda_local_de_completude_oficial(self):
        relatorio = auditar_painel(
            painel_sintetico(), codigos_esperados=CODIGOS,
            competencias_esperadas=COMPETENCIAS, minimo_municipios=2,
        )
        self.assertTrue(relatorio["valido"])
        self.assertFalse(relatorio["periodo_inferido"])
        self.assertEqual(relatorio["codigos_esperados"], CODIGOS)
        self.assertEqual(relatorio["competencias_esperadas"], COMPETENCIAS)
        self.assertEqual(relatorio["completude_oficial"], "nao_verificada")
        self.assertEqual(relatorio["contadores"]["zeros_armazenados"], 2)
        self.assertEqual(relatorio["contadores"]["quantidades_ausentes"], 0)
        self.assertEqual(relatorio["contadores"]["quantidades_invalidas"], 0)
        for competencia in COMPETENCIAS:
            self.assertEqual(relatorio["cobertura_por_competencia"][competencia], {
                "municipios_com_registro": 2,
                "municipios_com_quantidade_valida": 2,
                "minimo_esperado": 2,
                "suficiente": True,
            })

    def test_relatorio_avisa_que_periodo_foi_inferido(self):
        relatorio = auditar_painel(painel_sintetico())
        self.assertTrue(relatorio["periodo_inferido"])
        self.assertEqual(relatorio["competencias_esperadas"], COMPETENCIAS)
        self.assertEqual(relatorio["completude_oficial"], "nao_verificada")

    def test_copia_preserva_metadados_sem_compartilhar_objetos_mutaveis(self):
        entrada = painel_sintetico()
        entrada.attrs["manifesto_local"] = {"arquivos": ["fixture sintetica"]}
        saida = preparar_painel(entrada)
        self.assertEqual(saida.attrs["manifesto_local"], entrada.attrs["manifesto_local"])
        saida.attrs["manifesto_local"]["arquivos"].append("novo")
        self.assertEqual(entrada.attrs["manifesto_local"]["arquivos"], ["fixture sintetica"])

    def test_relatorio_quantifica_ausencias_sem_identifica_las_como_zeros(self):
        entrada = painel_sintetico().drop(index=1)
        relatorio = self.assertBloqueia(
            entrada, codigos_esperados=CODIGOS, competencias_esperadas=COMPETENCIAS,
        )
        self.assertFalse(relatorio["valido"])
        self.assertEqual(relatorio["pares_ausentes"][CODIGOS[0]], ("2026-02",))
        self.assertEqual(relatorio["contadores"]["pares_ausentes"], 1)
        self.assertEqual(relatorio["contadores"]["zeros_armazenados"], 2)

    def test_relatorio_identifica_codigo_ausente_e_codigo_fora_do_recorte(self):
        entrada = painel_sintetico(codigos=(CODIGOS[0], 4102752))
        relatorio = self.assertBloqueia(entrada, codigos_esperados=CODIGOS)
        self.assertEqual(relatorio["municipios_ausentes"], (CODIGOS[1],))
        self.assertEqual(relatorio["municipios_fora_escopo"], (4102752,))

    def test_relatorio_identifica_chave_duplicada_e_numero_de_registros(self):
        entrada = pd.concat([painel_sintetico(), painel_sintetico().iloc[[0]]], ignore_index=True)
        relatorio = self.assertBloqueia(entrada)
        self.assertEqual(relatorio["duplicidades"], ({
            "codigo_ibge": CODIGOS[0], "ano_mes": "2026-01", "registros": 2,
        },))

    def test_ocorrencias_usam_posicoes_sem_expor_valores_ou_rotulos(self):
        entrada = painel_sintetico()
        entrada.index = ["rotulo privado"] * len(entrada)
        entrada["atendimentos"] = entrada["atendimentos"].astype(object)
        entrada.iloc[2, entrada.columns.get_loc("atendimentos")] = "valor privado invalido"
        relatorio = self.assertBloqueia(entrada)
        self.assertEqual(relatorio["contadores"]["quantidades_invalidas"], 1)
        ocorrencias = relatorio["ocorrencias"]
        self.assertTrue(any(2 in posicoes for posicoes in ocorrencias.values()))
        for posicoes in ocorrencias.values():
            self.assertIsInstance(posicoes, tuple)
            self.assertTrue(all(type(posicao) is int for posicao in posicoes))
        self.assertNotIn("rotulo privado", repr(relatorio))
        self.assertNotIn("valor privado invalido", repr(relatorio))

    def test_relatorio_distingue_cadastro_ausente_e_features_nulas(self):
        entrada = painel_sintetico()
        entrada["populacao"] = entrada["populacao"].astype(object)
        entrada.loc[0, "municipio"] = None
        entrada.loc[1, "populacao"] = None
        relatorio = self.assertBloqueia(entrada)
        self.assertIn(0, relatorio["ocorrencias"]["cadastro_ausente_ou_incompleto"])
        self.assertIn(1, relatorio["ocorrencias"]["cadastro_incompleto"])

    def test_parametros_nao_podem_ser_usados_para_silenciar_erros(self):
        entrada = painel_sintetico()
        for parametro in (
            {"codigos_esperados": []},
            {"codigos_esperados": 42},
            {"codigos_esperados": [CODIGOS[0], CODIGOS[0]]},
            {"codigos_esperados": [True]},
            {"codigos_esperados": [410100]},
            {"competencias_esperadas": []},
            {"competencias_esperadas": 42},
            {"competencias_esperadas": ["2026-01", "2026-01"]},
            {"competencias_esperadas": ["2026-1"]},
            {"competencias_esperadas": ["2026-01", "2026-03"]},
            {"minimo_municipios": -1},
            {"minimo_municipios": 0},
            {"minimo_municipios": True},
            {"minimo_municipios": 1.5},
            {"minimo_municipios": "2"},
            {"codigos_esperados": CODIGOS, "minimo_municipios": 3},
        ):
            with self.subTest(parametro=parametro):
                with self.assertRaises(ValueError):
                    auditar_painel(entrada, **parametro)
                with self.assertRaises(ValueError):
                    preparar_painel(entrada, **parametro)

    def test_entrada_precisa_ser_dataframe(self):
        for entrada in (None, [], {}, "painel"):
            with self.subTest(entrada=repr(entrada)):
                with self.assertRaises((TypeError, ValueError)):
                    auditar_painel(entrada)
                with self.assertRaises((TypeError, ValueError)):
                    preparar_painel(entrada)


if __name__ == "__main__":
    unittest.main()
