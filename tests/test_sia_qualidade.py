"""Testes sintéticos da validação pura SIA, sem configuração, I/O ou Oracle."""
from decimal import Decimal
import unittest

from src.ingestao.sia_qualidade import (
    MAX_ATENDIMENTOS,
    SIAInvalidoError,
    auditar_competencias,
    competencia_do_nome_sia,
    resumir_registros_sia,
    validar_competencia,
    validar_quantidade,
)


class TestCompetencias(unittest.TestCase):
    def test_competencias_canonicas(self):
        for competencia in ("0001-01", "2026-01", "2024-02", "9999-12"):
            with self.subTest(competencia=competencia):
                self.assertEqual(validar_competencia(competencia), competencia)

    def test_rejeita_formato_e_calendario_invalidos(self):
        for competencia in (None, 202601, "", "2026-1", "202601", "2026-00", "2026-13",
                            "0000-01", " 2026-01", "2026-01x", "2026/01", "２０２６-０１"):
            with self.subTest(competencia=competencia):
                with self.assertRaises(ValueError):
                    validar_competencia(competencia)

    def test_nomes_sia_com_e_sem_sufixo(self):
        for nome in ("PAPR2601.dbc", "PAPR2601a.dbc", "papr2601B.DBC"):
            with self.subTest(nome=nome):
                self.assertEqual(competencia_do_nome_sia(nome), "2026-01")
        self.assertEqual(competencia_do_nome_sia("PAPR9901.dbc"), "2099-01")

    def test_rejeita_nome_parcial_e_mes_invalido(self):
        for nome in (None, "PAPR2600.dbc", "PAPR2613.dbc", "xxPAPR2601.dbc", "PAPR2601.dbc.zip",
                     "PAPR2601ab.dbc", "PAPR2601.dbf", "dir/PAPR2601.dbc", "PFPR2601.dbc"):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    competencia_do_nome_sia(nome)

    def test_auditoria_ordena_reporta_duplicatas_e_lacuna_entre_anos(self):
        resultado = auditar_competencias(iter(["2026-02", "2025-12", "2025-12"]))
        self.assertEqual(resultado, {
            "observadas": ("2025-12", "2026-02"),
            "duplicadas": ("2025-12",),
            "lacunas": ("2026-01",),
            "extras": (),
        })

    def test_auditoria_usa_intervalo_esperado_explicito(self):
        resultado = auditar_competencias(["2026-02", "2026-04"], ["2026-01", "2026-02", "2026-03"])
        self.assertEqual(resultado["lacunas"], ("2026-01", "2026-03"))
        self.assertEqual(resultado["extras"], ("2026-04",))

    def test_auditoria_vazia_nao_presume_periodo(self):
        self.assertEqual(auditar_competencias([]), {
            "observadas": (), "duplicadas": (), "lacunas": (), "extras": (),
        })
        self.assertEqual(auditar_competencias([], ["2026-01"])["lacunas"], ("2026-01",))

    def test_auditoria_rejeita_competencia_invalida(self):
        for observadas, esperadas in ((["2026-13"], None), (["2026-01"], ["2026-00"])):
            with self.subTest(observadas=observadas, esperadas=esperadas):
                with self.assertRaises(ValueError):
                    auditar_competencias(observadas, esperadas)


class TestQuantidades(unittest.TestCase):
    def test_aceita_inteiros_observados_inclusive_zero_e_limite(self):
        for valor, esperado in ((0, 0), ("0", 0), (" 12 ", 12), (2.0, 2),
                                (Decimal("3.000"), 3), ("4.0", 4), (MAX_ATENDIMENTOS, MAX_ATENDIMENTOS)):
            with self.subTest(valor=valor):
                self.assertEqual(validar_quantidade(valor), esperado)
                self.assertIsInstance(validar_quantidade(valor), int)

    def test_rejeita_nulos_booleanos_e_nao_numericos(self):
        for valor in (None, "", " \t ", True, False, "invalido", "1,5", object()):
            with self.subTest(tipo=type(valor).__name__):
                with self.assertRaises(ValueError):
                    validar_quantidade(valor)

    def test_rejeita_fracoes_negativos_e_nao_finitos(self):
        for valor in (-1, "-2", 1.1, Decimal("0.01"), float("nan"), float("inf"),
                      float("-inf"), Decimal("NaN"), "Infinity"):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    validar_quantidade(valor)

    def test_rejeita_overflow_number12_sem_arredondamento(self):
        for valor in (MAX_ATENDIMENTOS + 1, "1000000000000", "1e1000"):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    validar_quantidade(valor)


class TestResumoSIA(unittest.TestCase):
    mapa = {"410690": 4106902, "411370": 4113700}

    def registro(self, **alteracoes):
        registro = {"PA_PROC_ID": "0302010017", "PA_QTDAPR": 5,
                    "PA_MUNPCN": "410690", "PA_CMP": "202601"}
        registro.update(alteracoes)
        return registro

    def resumir(self, registros, **alteracoes):
        parametros = {
            "competencia_arquivo": "2026-01", "nome_arquivo": "PAPR2601.dbc",
            "campo_procedimento": "PA_PROC_ID", "campo_quantidade": "PA_QTDAPR",
            "campo_municipio": "PA_MUNPCN", "campo_competencia": "PA_CMP",
        }
        parametros.update(alteracoes)
        return resumir_registros_sia(registros, self.mapa, **parametros)

    def test_soma_municipal_preserva_zero_e_nao_deduplica_por_conteudo(self):
        resumo = self.resumir([
            self.registro(), self.registro(), self.registro(PA_QTDAPR=0, PA_MUNPCN="411370"),
        ])
        self.assertEqual([(r["codigo_ibge"], r["atendimentos"], r["registros_observados"])
                          for r in resumo.linhas], [(4106902, 10, 2), (4113700, 0, 1)])
        self.assertEqual(resumo.contadores["observados"], 3)
        self.assertEqual(resumo.contadores["zeros_observados"], 1)

    def test_municipio_ausente_nao_ganha_linha_zero(self):
        resumo = self.resumir([self.registro()])
        self.assertEqual([r["codigo_ibge"] for r in resumo.linhas], [4106902])

    def test_vazio_e_filtros_nao_geram_zeros(self):
        for registros in ([], [self.registro(PA_PROC_ID="9999999999")],
                          [self.registro(PA_MUNPCN="999999")]):
            with self.subTest(registros=registros):
                self.assertEqual(self.resumir(registros).linhas, [])
        resumo = self.resumir([
            self.registro(PA_PROC_ID="9999999999", PA_QTDAPR=None),
            self.registro(PA_MUNPCN="999999", PA_CMP=None),
        ])
        self.assertEqual(resumo.contadores["fora_fisioterapia"], 1)
        self.assertEqual(resumo.contadores["fora_recorte"], 1)
        self.assertEqual(resumo.contadores["invalidos"], 0)

    def test_quantidade_ausente_nao_usa_zero_e_bloqueia_arquivo_misto(self):
        for valor in (None, "", " \t "):
            with self.subTest(valor=valor):
                with self.assertRaises(SIAInvalidoError) as contexto:
                    self.resumir([self.registro(), self.registro(PA_QTDAPR=valor)])
                resumo = contexto.exception.resumo
                self.assertEqual(resumo.contadores["quantidade_ausente"], 1)
                self.assertEqual(resumo.contadores["invalidos"], 1)
                self.assertEqual(resumo.linhas[0]["atendimentos"], 5)

    def test_quantidades_invalidas_sao_reportadas_sem_publicar(self):
        registros = [self.registro(PA_QTDAPR=valor) for valor in (-1, 1.5, "texto", float("nan"))]
        with self.assertRaises(SIAInvalidoError) as contexto:
            self.resumir(registros)
        self.assertEqual(contexto.exception.resumo.contadores["quantidade_invalida"], 4)
        self.assertEqual(contexto.exception.resumo.linhas, [])

    def test_competencia_ausente_nao_e_substituida_por_nome(self):
        for valor in (None, "", "   "):
            with self.subTest(valor=valor):
                with self.assertRaises(SIAInvalidoError) as contexto:
                    self.resumir([self.registro(PA_CMP=valor)])
                self.assertEqual(contexto.exception.resumo.contadores["competencia_ausente"], 1)
                self.assertEqual(contexto.exception.resumo.linhas, [])

    def test_competencias_invalidas_e_divergentes_nao_migram_de_mes(self):
        invalidas = ("202600", "202613", "000001", "2026-01", "202601x", 202601.0, True)
        for valor in invalidas:
            with self.subTest(valor=valor):
                with self.assertRaises(SIAInvalidoError) as contexto:
                    self.resumir([self.registro(PA_CMP=valor)])
                self.assertEqual(contexto.exception.resumo.contadores["competencia_invalida"], 1)
        with self.assertRaises(SIAInvalidoError) as contexto:
            self.resumir([self.registro(PA_CMP="202512")])
        self.assertEqual(contexto.exception.resumo.contadores["competencia_divergente"], 1)
        self.assertEqual(contexto.exception.resumo.linhas, [])

    def test_municipios_invalidos_nao_sao_corrigidos_por_remocao_de_caracteres(self):
        for valor in (None, "", "410690x", "x410690", "4106902", 410690.0, True):
            with self.subTest(valor=valor):
                with self.assertRaises(SIAInvalidoError) as contexto:
                    self.resumir([self.registro(PA_MUNPCN=valor)])
                self.assertEqual(contexto.exception.resumo.contadores["municipio_invalido"], 1)
                self.assertEqual(contexto.exception.resumo.linhas, [])

    def test_campos_explicitos_e_numeros_dbf_sao_preservados_na_origem(self):
        resumo = self.resumir(
            [{"proc": "0302010017", "qtd": 0, "mun": 410690, "cmp": 202601}],
            campo_procedimento="proc", campo_quantidade="qtd", campo_municipio="mun", campo_competencia="cmp",
        )
        linha = resumo.linhas[0]
        self.assertEqual(linha["atendimentos"], 0)
        self.assertEqual(linha["qualidade"], "observado")
        for trecho in ("arquivo=PAPR2601.dbc", "cmp=2026-01", "qtd=qtd", "mun=mun", "campo_cmp=cmp", "sia-v1"):
            self.assertIn(trecho, linha["fonte"])
        self.assertLessEqual(len(linha["fonte"].encode("ascii")), 240)

    def test_soma_tambem_respeita_number12(self):
        with self.assertRaises(SIAInvalidoError) as contexto:
            self.resumir([self.registro(PA_QTDAPR=MAX_ATENDIMENTOS), self.registro(PA_QTDAPR=1)])
        self.assertEqual(contexto.exception.resumo.contadores["total_excede_limite"], 1)
        self.assertEqual(contexto.exception.resumo.contadores["invalidos"], 1)

    def test_relatorio_nao_carrega_registros_brutos_ou_valores_invalidos(self):
        segredo_sintetico = "VALOR_SINTETICO_NAO_PUBLICAR"
        with self.assertRaises(SIAInvalidoError) as contexto:
            self.resumir([self.registro(PA_QTDAPR=segredo_sintetico)])
        self.assertNotIn(segredo_sintetico, str(contexto.exception))
        self.assertNotIn(segredo_sintetico, repr(contexto.exception.resumo))
        self.assertFalse(hasattr(contexto.exception.resumo, "registros"))

    def test_multiplos_problemas_contam_um_registro_invalido(self):
        with self.assertRaises(SIAInvalidoError) as contexto:
            self.resumir([self.registro(PA_QTDAPR=None, PA_CMP=None)])
        contadores = contexto.exception.resumo.contadores
        self.assertEqual(contadores["quantidade_ausente"], 1)
        self.assertEqual(contadores["competencia_ausente"], 1)
        self.assertEqual(contadores["invalidos"], 1)

    def test_consume_iterador_uma_unica_vez(self):
        class UmaPassagem:
            iniciado = False

            def __iter__(iteravel):
                if iteravel.iniciado:
                    raise AssertionError("Segunda passagem proibida")
                iteravel.iniciado = True
                yield self.registro(PA_QTDAPR=2)
                yield self.registro(PA_QTDAPR=3)

        self.assertEqual(self.resumir(UmaPassagem()).linhas[0]["atendimentos"], 5)

    def test_rejeita_inconsistencia_nome_competencia_e_metadados_truncados(self):
        for alteracoes in ({"competencia_arquivo": "2026-02"}, {"campo_competencia": ""},
                           {"campo_quantidade": "Q" * 250}, {"campo_municipio": "município"}):
            with self.subTest(alteracoes=alteracoes):
                with self.assertRaises(ValueError):
                    self.resumir([], **alteracoes)


if __name__ == "__main__":
    unittest.main()
