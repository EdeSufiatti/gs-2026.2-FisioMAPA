"""Regressoes sinteticas de cadastro e cobertura, sem banco ou rede.

Os testes verificam o software. Nao autenticam fontes oficiais nem comprovam
disponibilidade de dados reais para analise, treinamento ou avaliacao.
"""
from decimal import Decimal
import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from src.tratamento.painel import (
    ATRIBUTOS_MUNICIPAIS,
    PainelInvalidoError,
    auditar_painel,
    preparar_painel,
)


CODIGOS = (4101002, 4102604)
MESES = ("2026-01", "2026-02", "2026-03")


def painel_sintetico():
    return pd.DataFrame([
        {
            "codigo_ibge": codigo, "municipio": f"Municipio sintetico {codigo}",
            "ano_mes": mes, "atendimentos": 0 if mes == MESES[0] else 12,
            "lat": -25.0, "lon": -52.0, "populacao": 1000,
            "pct_idosos": 0.10, "fisioterapeutas": 1,
            "fisios_por_10k": 10.0, "simulado": 0,
        }
        for codigo in CODIGOS for mes in MESES
    ])


class TestCadastroPainel(unittest.TestCase):
    def assertBloqueiaSemAlterar(self, entrada):
        original = entrada.copy(deep=True)
        relatorio = auditar_painel(entrada)
        self.assertFalse(relatorio["valido"])
        with self.assertRaises(PainelInvalidoError) as contexto:
            preparar_painel(entrada)
        self.assertEqual(contexto.exception.relatorio, relatorio)
        assert_frame_equal(entrada, original)
        return relatorio

    def test_representacoes_numericas_equivalentes_nao_sao_divergencias(self):
        entrada = painel_sintetico()
        entrada["populacao"] = pd.Series(
            [1000, 1000.0, Decimal("1000.00")] * 2, dtype=object,
        )
        original = entrada.copy(deep=True)
        saida = preparar_painel(entrada)
        self.assertEqual(saida.attrs["validacao_painel"]["divergencias_cadastrais"], ())
        self.assertEqual([type(valor) for valor in saida["populacao"]],
                         [type(valor) for valor in entrada["populacao"]])
        self.assertEqual(saida["populacao"].tolist(), entrada["populacao"].tolist())
        assert_frame_equal(entrada, original)

    def test_municipios_distintos_podem_ter_atributos_distintos(self):
        entrada = painel_sintetico()
        entrada.loc[entrada["codigo_ibge"] == CODIGOS[1], "populacao"] = 2000
        entrada.loc[entrada["codigo_ibge"] == CODIGOS[1], "fisioterapeutas"] = 0
        entrada.loc[entrada["codigo_ibge"] == CODIGOS[1], "fisios_por_10k"] = 0
        relatorio = auditar_painel(entrada)
        self.assertTrue(relatorio["valido"])
        self.assertEqual(relatorio["divergencias_cadastrais"], ())

    def test_diferenca_em_cada_atributo_do_mesmo_codigo_bloqueia(self):
        for campo in ("municipio", *ATRIBUTOS_MUNICIPAIS):
            with self.subTest(campo=campo):
                entrada = painel_sintetico()
                entrada.loc[1, campo] = (
                    "Nome divergente" if campo == "municipio" else entrada.loc[1, campo] + 1
                )
                relatorio = self.assertBloqueiaSemAlterar(entrada)
                divergencias = relatorio["divergencias_cadastrais"]
                self.assertEqual(len(divergencias), 1)
                self.assertEqual(divergencias[0]["codigo_ibge"], CODIGOS[0])
                self.assertEqual(divergencias[0]["campos"], (campo,))
                self.assertEqual(divergencias[0]["posicoes"], (0, 1, 2))

    def test_nome_divergente_nao_e_normalizado_silenciosamente(self):
        for transformacao in (str.upper, lambda nome: " " + nome, lambda nome: nome + " "):
            with self.subTest(transformacao=transformacao):
                entrada = painel_sintetico()
                entrada.loc[1, "municipio"] = transformacao(entrada.loc[1, "municipio"])
                relatorio = self.assertBloqueiaSemAlterar(entrada)
                self.assertEqual(relatorio["divergencias_cadastrais"][0]["campos"],
                                 ("municipio",))

    def test_diagnostico_de_conflitos_identifica_posicoes_sem_expor_valores(self):
        entrada = painel_sintetico()
        entrada.index = ["rotulo privado"] * len(entrada)
        entrada.iloc[1, entrada.columns.get_loc("municipio")] = "nome privado divergente"
        entrada.iloc[2, entrada.columns.get_loc("populacao")] = 2000
        relatorio = self.assertBloqueiaSemAlterar(entrada)
        divergencia = relatorio["divergencias_cadastrais"][0]
        self.assertEqual(set(divergencia["campos"]), {"municipio", "populacao"})
        self.assertEqual(divergencia["posicoes"], (0, 1, 2))
        self.assertNotIn("nome privado divergente", repr(relatorio))
        self.assertNotIn("rotulo privado", repr(relatorio))

    def test_cadastro_numerico_invalido_nao_e_corrigido(self):
        for campo in ATRIBUTOS_MUNICIPAIS:
            for valor in ("1000", True, False, float("inf"), float("-inf"),
                          Decimal("Infinity"), [1], {"valor": 1}, (1,), 1 + 1j):
                with self.subTest(campo=campo, valor=repr(valor)):
                    entrada = painel_sintetico()
                    entrada[campo] = entrada[campo].astype(object)
                    entrada.at[0, campo] = valor
                    relatorio = self.assertBloqueiaSemAlterar(entrada)
                    self.assertIn(0, relatorio["ocorrencias"]["cadastro_invalido"])

    def test_atributos_nulos_permanecem_diagnosticados_como_incompletos(self):
        for valor in (None, pd.NA, float("nan")):
            with self.subTest(valor=repr(valor)):
                entrada = painel_sintetico()
                entrada["populacao"] = entrada["populacao"].astype(object)
                entrada.at[0, "populacao"] = valor
                relatorio = self.assertBloqueiaSemAlterar(entrada)
                self.assertIn(0, relatorio["ocorrencias"]["cadastro_incompleto"])
                self.assertNotIn(0, relatorio["ocorrencias"].get("cadastro_invalido", ()))

    def test_zeros_legitimos_de_atributos_e_producao_sao_preservados(self):
        entrada = painel_sintetico()
        for campo in ("pct_idosos", "fisioterapeutas", "fisios_por_10k"):
            entrada[campo] = 0
        saida = preparar_painel(entrada)
        self.assertEqual(saida["atendimentos"].tolist(), [0, 12, 12] * 2)
        for campo in ("pct_idosos", "fisioterapeutas", "fisios_por_10k"):
            self.assertEqual(saida[campo].tolist(), [0] * len(entrada))
        self.assertEqual(saida.attrs["validacao_painel"]["divergencias_cadastrais"], ())

    def test_cobertura_separa_presenca_quantidade_ausente_invalida_e_zero(self):
        entrada = painel_sintetico()
        entrada["atendimentos"] = entrada["atendimentos"].astype(object)
        entrada.at[1, "atendimentos"] = None
        entrada.at[2, "atendimentos"] = -1
        relatorio = self.assertBloqueiaSemAlterar(entrada)
        cobertura = relatorio["cobertura_por_municipio"][CODIGOS[0]]
        self.assertEqual(cobertura["competencias_com_quantidade_valida"], 1)
        self.assertEqual(cobertura["competencias_com_quantidade_ausente"], (MESES[1],))
        self.assertEqual(cobertura["competencias_com_quantidade_invalida"], (MESES[2],))
        self.assertEqual(relatorio["contadores"]["zeros_armazenados"], 2)
        for mes, quantidade_valida in zip(MESES, (2, 1, 1)):
            cobertura_mes = relatorio["cobertura_por_competencia"][mes]
            self.assertEqual(cobertura_mes["municipios_com_registro"], 2)
            self.assertEqual(cobertura_mes["municipios_com_quantidade_valida"], quantidade_valida)

    def test_duplicatas_nao_inflam_competencias_com_quantidade_valida(self):
        original = painel_sintetico()
        entrada = pd.concat([original, original.iloc[[0]]], ignore_index=True)
        relatorio = self.assertBloqueiaSemAlterar(entrada)
        cobertura = relatorio["cobertura_por_municipio"][CODIGOS[0]]
        self.assertEqual(cobertura["competencias_com_quantidade_valida"], 3)
        self.assertEqual(cobertura["duplicidades"], 1)
        self.assertEqual(
            relatorio["cobertura_por_competencia"][MESES[0]]["municipios_com_quantidade_valida"], 2,
        )

    def test_par_inexistente_nao_e_classificado_como_quantidade_nula(self):
        entrada = painel_sintetico().drop(index=1)
        relatorio = self.assertBloqueiaSemAlterar(entrada)
        cobertura = relatorio["cobertura_por_municipio"][CODIGOS[0]]
        self.assertEqual(cobertura["competencias_com_quantidade_valida"], 2)
        self.assertEqual(cobertura["competencias_com_quantidade_ausente"], ())
        self.assertEqual(cobertura["competencias_com_quantidade_invalida"], ())
        self.assertEqual(relatorio["pares_ausentes"][CODIGOS[0]], (MESES[1],))
        self.assertEqual(
            relatorio["cobertura_por_competencia"][MESES[1]]["municipios_com_quantidade_valida"], 1,
        )


if __name__ == "__main__":
    unittest.main()
