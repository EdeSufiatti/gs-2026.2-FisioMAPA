"""Limites e consistencia cadastral com dados exclusivamente sinteticos.

Nao acessam Oracle, arquivos oficiais, rede, ingestao ou treinamento.
"""
from decimal import Decimal
from math import nextafter
import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from src.tratamento.painel import (
    ATRIBUTOS_MUNICIPAIS,
    PainelInvalidoError,
    auditar_painel,
    preparar_painel,
)


def painel_sintetico(**atributos):
    registro = {
        "codigo_ibge": 4101002,
        "municipio": "Municipio sintetico",
        "ano_mes": "2026-01",
        "atendimentos": 0,
        "lat": -25.0,
        "lon": -52.0,
        "populacao": 10000,
        "pct_idosos": 0.15,
        "fisioterapeutas": 1,
        "fisios_por_10k": 1.0,
        "simulado": False,
    }
    registro.update(atributos)
    # Object preserva tipos originais; nao antecipa conversoes do validador.
    return pd.DataFrame([registro], dtype=object)


class TestLimitesMunicipaisPainel(unittest.TestCase):
    def assertAceitaSemAlterar(self, entrada):
        original = entrada.copy(deep=True)
        relatorio = auditar_painel(entrada)
        self.assertTrue(relatorio["valido"], relatorio)
        saida = preparar_painel(entrada)
        self.assertEqual(saida.attrs["validacao_painel"], relatorio)
        self.assertEqual(relatorio["inconsistencias_atributos_municipais"], ())
        assert_frame_equal(entrada, original)
        for campo in ATRIBUTOS_MUNICIPAIS:
            self.assertEqual(saida.loc[0, campo], entrada.loc[0, campo])
            self.assertIs(type(saida.loc[0, campo]), type(entrada.loc[0, campo]))
        return saida

    def assertBloqueiaSemAlterar(self, entrada, campo):
        original = entrada.copy(deep=True)
        relatorio = auditar_painel(entrada)
        self.assertFalse(relatorio["valido"])
        self.assertIn(0, relatorio["ocorrencias"]["cadastro_invalido"])
        inconsistencias = relatorio["inconsistencias_atributos_municipais"]
        correspondentes = [item for item in inconsistencias if item["campo"] == campo]
        self.assertTrue(correspondentes, inconsistencias)
        self.assertTrue(all(item["registro"] == 0 for item in correspondentes))
        self.assertTrue(all(item["codigo_ibge"] == 4101002 for item in correspondentes))
        self.assertTrue(all(isinstance(item["regra"], str) and item["regra"]
                            for item in correspondentes))
        with self.assertRaises(PainelInvalidoError) as contexto:
            preparar_painel(entrada)
        self.assertEqual(contexto.exception.relatorio, relatorio)
        assert_frame_equal(entrada, original)
        return relatorio

    def test_populacao_um_e_inteiro_positivo_valido(self):
        self.assertAceitaSemAlterar(painel_sintetico(populacao=1, fisios_por_10k=10000))

    def test_populacao_aceita_representacoes_numericamente_integrais(self):
        for valor in (10000, 10000.0, Decimal("10000.000")):
            with self.subTest(valor=valor):
                self.assertAceitaSemAlterar(painel_sintetico(populacao=valor))

    def test_populacao_zero_negativa_ou_fracionaria_bloqueia(self):
        for valor in (0, -1, -10000, 0.5, 10000.5, Decimal("9999.999")):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(painel_sintetico(populacao=valor), "populacao")

    def test_fisioterapeutas_zero_e_taxa_zero_sao_preservados(self):
        saida = self.assertAceitaSemAlterar(painel_sintetico(
            fisioterapeutas=0, fisios_por_10k=0,
        ))
        self.assertEqual(saida.loc[0, "fisioterapeutas"], 0)
        self.assertEqual(saida.loc[0, "fisios_por_10k"], 0)
        self.assertEqual(saida.loc[0, "atendimentos"], 0)

    def test_fisioterapeutas_aceita_representacoes_numericamente_integrais(self):
        for valor in (1, 1.0, Decimal("1.000")):
            with self.subTest(valor=valor):
                self.assertAceitaSemAlterar(painel_sintetico(fisioterapeutas=valor))

    def test_fisioterapeutas_negativos_ou_fracionarios_bloqueiam(self):
        for valor in (-1, -0.5, 0.5, Decimal("1.00000001")):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(
                    painel_sintetico(fisioterapeutas=valor), "fisioterapeutas",
                )

    def test_proporcao_idosos_limites_inclusivos_e_valores_intermediarios(self):
        for valor in (0, 1, 0.0, 1.0, 0.15, 0.999999,
                      Decimal("0"), Decimal("1.000"), Decimal("0.155")):
            with self.subTest(valor=valor):
                self.assertAceitaSemAlterar(painel_sintetico(pct_idosos=valor))

    def test_proporcao_idosos_fora_do_intervalo_bloqueia(self):
        for valor in (-0.000001, -1, 1.000001, 1.1, 15, 100, 101):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(painel_sintetico(pct_idosos=valor), "pct_idosos")

    def test_proporcao_idosos_nao_usa_tolerancia_de_arredondamento_da_taxa(self):
        for valor in (nextafter(0.0, -1.0), nextafter(1.0, 2.0),
                      Decimal("-0.000000000000000000000000000001"),
                      Decimal("1.000000000000000000000000000001")):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(painel_sintetico(pct_idosos=valor), "pct_idosos")

    def test_proporcao_idosos_registra_limite_correto_sem_conversao(self):
        for valor in (-0.1, 15, 100):
            with self.subTest(valor=valor):
                relatorio = self.assertBloqueiaSemAlterar(
                    painel_sintetico(pct_idosos=valor), "pct_idosos",
                )
                self.assertEqual(relatorio["inconsistencias_atributos_municipais"], ({
                    "registro": 0, "codigo_ibge": 4101002,
                    "campo": "pct_idosos", "regra": "intervalo_0_1",
                },))

    def test_proporcao_idosos_permanece_fracao_no_painel_preparado(self):
        for valor in (0.15, Decimal("0.150000")):
            with self.subTest(valor=valor):
                saida = self.assertAceitaSemAlterar(painel_sintetico(pct_idosos=valor))
                self.assertEqual(saida.loc[0, "pct_idosos"], valor)
                self.assertNotEqual(saida.loc[0, "pct_idosos"], 15)

    def test_proporcoes_validas_divergentes_nao_sao_unificadas(self):
        entrada = pd.concat([
            painel_sintetico(pct_idosos=0.15),
            painel_sintetico(ano_mes="2026-02", pct_idosos=0.20),
        ], ignore_index=True)
        original = entrada.copy(deep=True)
        relatorio = auditar_painel(entrada)
        self.assertFalse(relatorio["valido"])
        self.assertEqual(relatorio["inconsistencias_atributos_municipais"], ())
        self.assertEqual(relatorio["divergencias_cadastrais"], ({
            "codigo_ibge": 4101002, "campos": ("pct_idosos",), "posicoes": (0, 1),
        },))
        with self.assertRaises(PainelInvalidoError):
            preparar_painel(entrada)
        assert_frame_equal(entrada, original)

    def test_latitude_aceita_limites_inclusivos(self):
        for valor in (-90, 90, 0, Decimal("-89.999999")):
            with self.subTest(valor=valor):
                self.assertAceitaSemAlterar(painel_sintetico(lat=valor))

    def test_latitude_fora_dos_limites_bloqueia(self):
        for valor in (-90.000001, 90.000001, -100, 100):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(painel_sintetico(lat=valor), "lat")

    def test_longitude_aceita_limites_inclusivos(self):
        for valor in (-180, 180, 0, Decimal("179.999999")):
            with self.subTest(valor=valor):
                self.assertAceitaSemAlterar(painel_sintetico(lon=valor))

    def test_longitude_fora_dos_limites_bloqueia(self):
        for valor in (-180.000001, 180.000001, -200, 200):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(painel_sintetico(lon=valor), "lon")

    def test_taxa_negativa_bloqueia_sem_clip(self):
        for valor in (-1, -0.000001, Decimal("-0.0000000000001")):
            with self.subTest(valor=valor):
                self.assertBloqueiaSemAlterar(
                    painel_sintetico(fisios_por_10k=valor), "fisios_por_10k",
                )

    def test_taxa_exata_fracionaria_valida_preserva_valor(self):
        self.assertAceitaSemAlterar(painel_sintetico(
            populacao=8000, fisioterapeutas=1, fisios_por_10k=Decimal("1.25"),
        ))

    def test_taxa_arredondada_para_duas_casas_decimais_e_valida(self):
        for populacao, quantidade, taxa in ((3, 1, 3333.33), (6, 1, 1666.67),
                                          (30000, 2, 0.67)):
            with self.subTest(populacao=populacao, quantidade=quantidade, taxa=taxa):
                self.assertAceitaSemAlterar(painel_sintetico(
                    populacao=populacao, fisioterapeutas=quantidade, fisios_por_10k=taxa,
                ))

    def test_taxa_limites_de_meio_centavo_sao_inclusivos(self):
        for taxa in (Decimal("0.995"), Decimal("1.005")):
            with self.subTest(taxa=taxa):
                self.assertAceitaSemAlterar(painel_sintetico(fisios_por_10k=taxa))

    def test_taxa_margem_de_representacao_float_nao_reescreve_valor(self):
        for taxa in (0.9949999999999999, 1.0050000000000001):
            with self.subTest(taxa=taxa):
                self.assertAceitaSemAlterar(painel_sintetico(fisios_por_10k=taxa))

    def test_taxa_muito_alem_da_tolerancia_bloqueia(self):
        for taxa in (0, 0.99, 1.01, 100, 10000):
            with self.subTest(taxa=taxa):
                self.assertBloqueiaSemAlterar(
                    painel_sintetico(fisios_por_10k=taxa), "fisios_por_10k",
                )

    def test_taxa_imediatamente_fora_da_tolerancia_bloqueia(self):
        for taxa in (Decimal("0.994999999998"), Decimal("1.005000000002")):
            with self.subTest(taxa=taxa):
                self.assertBloqueiaSemAlterar(
                    painel_sintetico(fisios_por_10k=taxa), "fisios_por_10k",
                )

    def test_taxa_tolerancia_e_absoluta_e_nao_percentual(self):
        self.assertBloqueiaSemAlterar(painel_sintetico(
            populacao=1, fisioterapeutas=1000, fisios_por_10k=10000000.01,
        ), "fisios_por_10k")

    def test_taxa_zero_arredondada_nao_imputa_ausencia(self):
        self.assertAceitaSemAlterar(painel_sintetico(
            populacao=10000000, fisioterapeutas=1, fisios_por_10k=0,
        ))

    def test_fisioterapeutas_zero_com_taxa_positiva_inconsistente_bloqueia(self):
        self.assertBloqueiaSemAlterar(painel_sintetico(
            fisioterapeutas=0, fisios_por_10k=1,
        ), "fisios_por_10k")

    def test_mudanca_da_populacao_exige_taxa_coerente(self):
        self.assertBloqueiaSemAlterar(painel_sintetico(populacao=20000), "fisios_por_10k")
        self.assertAceitaSemAlterar(painel_sintetico(populacao=20000, fisios_por_10k=0.5))

    def test_mudanca_da_quantidade_exige_taxa_coerente(self):
        self.assertBloqueiaSemAlterar(painel_sintetico(fisioterapeutas=2), "fisios_por_10k")
        self.assertAceitaSemAlterar(painel_sintetico(fisioterapeutas=2, fisios_por_10k=2))

    def test_booleanos_e_textos_nao_substituem_numeros(self):
        for campo in ATRIBUTOS_MUNICIPAIS:
            for valor in (True, False, "1"):
                with self.subTest(campo=campo, valor=valor):
                    self.assertBloqueiaSemAlterar(painel_sintetico(**{campo: valor}), campo)

    def test_infinitos_nao_sao_aceitos_como_atributos_municipais(self):
        for campo in ATRIBUTOS_MUNICIPAIS:
            for valor in (float("inf"), float("-inf"), Decimal("Infinity")):
                with self.subTest(campo=campo, valor=valor):
                    self.assertBloqueiaSemAlterar(painel_sintetico(**{campo: valor}), campo)

    def test_multiplas_inconsistencias_da_mesma_linha_sao_preservadas(self):
        relatorio = self.assertBloqueiaSemAlterar(painel_sintetico(
            populacao=0, fisioterapeutas=-1, pct_idosos=101, lat=91, lon=181,
            fisios_por_10k=-1,
        ), "populacao")
        campos = {item["campo"] for item in relatorio["inconsistencias_atributos_municipais"]}
        self.assertEqual(campos, set(ATRIBUTOS_MUNICIPAIS))
        self.assertEqual(relatorio["ocorrencias"]["cadastro_invalido"], (0,))

    def test_dependencia_invalida_nao_gera_inconsistencia_derivada_da_taxa(self):
        for campo, valor in (("populacao", 0), ("populacao", -1),
                             ("populacao", 1.5), ("fisioterapeutas", -1),
                             ("fisioterapeutas", 0.5)):
            with self.subTest(campo=campo, valor=valor):
                relatorio = self.assertBloqueiaSemAlterar(
                    painel_sintetico(**{campo: valor}), campo,
                )
                self.assertFalse(any(item["campo"] == "fisios_por_10k"
                                     for item in relatorio["inconsistencias_atributos_municipais"]))

    def test_dependencia_ausente_bloqueia_sem_inventar_taxa(self):
        for campo in ("populacao", "fisioterapeutas"):
            with self.subTest(campo=campo):
                entrada = painel_sintetico(**{campo: None})
                original = entrada.copy(deep=True)
                relatorio = auditar_painel(entrada)
                self.assertFalse(relatorio["valido"])
                self.assertEqual(relatorio["ocorrencias"]["cadastro_incompleto"], (0,))
                self.assertFalse(any(item["campo"] == "fisios_por_10k"
                                     for item in relatorio["inconsistencias_atributos_municipais"]))
                with self.assertRaises(PainelInvalidoError):
                    preparar_painel(entrada)
                assert_frame_equal(entrada, original)

    def test_diagnostico_usa_posicao_e_nao_expoe_valor_ou_indice(self):
        entrada = pd.concat([
            painel_sintetico(),
            painel_sintetico(codigo_ibge=4102604, lat=Decimal("91.123456789012345")),
        ], ignore_index=True)
        entrada.index = ["rotulo privado", "rotulo privado"]
        original = entrada.copy(deep=True)
        relatorio = auditar_painel(entrada)
        self.assertFalse(relatorio["valido"])
        self.assertEqual(relatorio["ocorrencias"]["cadastro_invalido"], (1,))
        diagnostico = relatorio["inconsistencias_atributos_municipais"]
        self.assertTrue(any(item["campo"] == "lat" and item["registro"] == 1
                            and item["codigo_ibge"] == 4102604 for item in diagnostico))
        self.assertNotIn("91.123456789012345", repr(relatorio))
        self.assertNotIn("rotulo privado", repr(relatorio))
        with self.assertRaises(PainelInvalidoError):
            preparar_painel(entrada)
        assert_frame_equal(entrada, original)

    def test_municipios_distintos_tem_taxas_coerentes_independentes(self):
        entrada = pd.concat([
            painel_sintetico(),
            painel_sintetico(codigo_ibge=4102604, populacao=20000,
                            fisioterapeutas=3, fisios_por_10k=1.5),
        ], ignore_index=True)
        relatorio = auditar_painel(entrada)
        self.assertTrue(relatorio["valido"], relatorio)
        self.assertEqual(relatorio["inconsistencias_atributos_municipais"], ())
        self.assertEqual(len(preparar_painel(entrada)), 2)


if __name__ == "__main__":
    unittest.main()
