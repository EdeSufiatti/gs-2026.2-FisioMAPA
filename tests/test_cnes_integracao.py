"""Integração CNES com tabela sintética e todas as operações de I/O substituídas.

Não requer dbfread instalado, arquivos DATASUS, credenciais ou Oracle.
"""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd

from src.ingestao import datasus_pr


class TestProcessarCNES(unittest.TestCase):
    mapa = {"410690": 4106902, "411370": 4113700}
    campos = ["CBO", "CODUFMUN", "CPF_PROF"]

    @contextmanager
    def arquivo_sintetico(self, registros, campos=None):
        tabela = MagicMock()
        tabela.field_names = self.campos if campos is None else campos
        # Um iterador permite verificar o caminho streaming sem um DBF real.
        tabela.__iter__.return_value = iter(registros)
        leitor = Mock(return_value=tabela)
        dbc = Mock(spec=Path)
        with ExitStack() as stack:
            # Não importar disco/caminhos reais: caminhos carrega .env ao importar.
            stack.enter_context(patch.dict(sys.modules, {
                "dbfread": SimpleNamespace(DBF=leitor),
                "src.ingestao.disco": SimpleNamespace(aguardar_espaco=Mock()),
            }))
            temporario = stack.enter_context(patch.object(datasus_pr.tempfile, "TemporaryDirectory"))
            temporario.return_value.__enter__.return_value = "cnes_sintetico"
            stack.enter_context(patch.object(datasus_pr, "_temp_dir_ingestao", return_value=Path(".")))
            stack.enter_context(patch.object(datasus_pr, "_baixar_para", return_value=dbc))
            stack.enter_context(patch.object(datasus_pr, "_dbc_para_dbf_temp", return_value=Path("sintetico.dbf")))
            stack.enter_context(patch.object(datasus_pr, "_ftp", side_effect=AssertionError("Rede proibida")))
            stack.enter_context(patch.object(datasus_pr.urllib.request, "urlopen", side_effect=AssertionError("Rede proibida")))
            stack.enter_context(patch("builtins.print"))
            yield

    def processar(self, registros, campos=None):
        with self.arquivo_sintetico(registros, campos):
            return datasus_pr.processar_cnes_arquivo("PFPR_SINTETICO.dbc", self.mapa)

    def test_contrato_deduplicacao_e_filtros(self):
        resultado = self.processar([
            {"CBO": "223605", "CODUFMUN": "410690", "CPF_PROF": "prof_001"},
            {"CBO": "2236-05", "CODUFMUN": "410690", "CPF_PROF": " prof_001 "},
            {"CBO": "223650", "CODUFMUN": "410690", "CPF_PROF": "prof_002"},
            {"CBO": "223605", "CODUFMUN": "411370", "CPF_PROF": "prof_001"},
            {"CBO": "225125", "CODUFMUN": "411370", "CPF_PROF": None},
            {"CBO": "223605", "CODUFMUN": "999999", "CPF_PROF": None},
        ])

        esperado = pd.Series({4106902: 2, 4113700: 1}, dtype=int, name="fisioterapeutas")
        pd.testing.assert_series_equal(resultado, esperado)

    def test_arquivo_vazio(self):
        resultado = self.processar([])

        pd.testing.assert_series_equal(
            resultado, pd.Series(dtype=int, name="fisioterapeutas"),
        )

    def test_sem_registros_elegiveis(self):
        resultado = self.processar([
            {"CBO": None, "CODUFMUN": "410690", "CPF_PROF": None},
            {"CBO": "223605", "CODUFMUN": None, "CPF_PROF": None},
        ])

        self.assertTrue(resultado.empty)

    def test_misto_preserva_resumo_e_interrompe_publicacao(self):
        with self.assertRaises(datasus_pr.ContagemCNESIncompletaError) as contexto:
            self.processar([
                {"CBO": "223605", "CODUFMUN": "410690", "CPF_PROF": "prof_001"},
                {"CBO": "223605", "CODUFMUN": "410690", "CPF_PROF": None},
                {"CBO": "223605", "CODUFMUN": "411370", "CPF_PROF": None},
                {"CBO": "223605", "CODUFMUN": "411370", "CPF_PROF": ""},
                {"CBO": "223605", "CODUFMUN": "411370", "CPF_PROF": "   "},
            ])

        self.assertEqual(contexto.exception.resumo, {
            4106902: {"identificados": 1, "sem_identificador": 1},
            4113700: {"identificados": 0, "sem_identificador": 3},
        })
        self.assertNotIn("prof_001", str(contexto.exception))
        self.assertIn("4 registros CNES sem identificador", str(contexto.exception))

    def test_somente_ausentes_nao_vira_total_de_profissionais_ou_zero(self):
        for identificador in (None, "", " \t\n "):
            with self.subTest(identificador=identificador):
                with self.assertRaises(datasus_pr.ContagemCNESIncompletaError) as contexto:
                    self.processar([
                        {"CBO": "223605", "CODUFMUN": "410690", "CPF_PROF": identificador},
                        {"CBO": "223605", "CODUFMUN": "410690", "CPF_PROF": identificador},
                    ])
                self.assertEqual(contexto.exception.resumo, {
                    4106902: {"identificados": 0, "sem_identificador": 2},
                })

    def test_coluna_identificador_ausente(self):
        with self.assertRaises(datasus_pr.ContagemCNESIncompletaError) as contexto:
            self.processar(
                [{"CBO": "223605", "CODUFMUN": "410690"}],
                campos=["CBO", "CODUFMUN"],
            )

        self.assertEqual(contexto.exception.resumo[4106902]["sem_identificador"], 1)

    def test_chave_identificador_ausente_no_registro(self):
        with self.assertRaises(datasus_pr.ContagemCNESIncompletaError) as contexto:
            self.processar([{"CBO": "223605", "CODUFMUN": "410690"}])

        self.assertEqual(contexto.exception.resumo[4106902]["sem_identificador"], 1)

    def test_aliases_de_campos(self):
        for cbo, municipio, profissional in (
            ("cbo", "codufmun", "cpf_prof"),
            ("COD_CBO", "CO_MUNICIPIO", "CPF"),
            ("PF_CBO", "PF_MUN", "CO_PROFISSIONAL"),
        ):
            with self.subTest(cbo=cbo, municipio=municipio, profissional=profissional):
                resultado = self.processar(
                    [{cbo: "223605", municipio: "410690", profissional: "prof_001"}],
                    campos=[cbo, municipio, profissional],
                )
                self.assertEqual(resultado.to_dict(), {4106902: 1})

    def test_colunas_obrigatorias_ausentes(self):
        for campos in (["CBO"], ["CODUFMUN"], []):
            with self.subTest(campos=campos):
                with self.assertRaisesRegex(RuntimeError, "sem colunas CNES-PF"):
                    self.processar([], campos=campos)


class TestConsolidacaoCNES(unittest.TestCase):
    @contextmanager
    def fontes_sinteticas(self, efeitos):
        with ExitStack() as stack:
            stack.enter_context(patch("src.ingestao.recorte.recorte_atual", return_value="brasil"))
            stack.enter_context(patch.object(datasus_pr, "UFS_SIGLA", ["PR", "SC"]))
            stack.enter_context(patch.object(
                datasus_pr, "_listar", side_effect=lambda diretorio, prefixo: [f"{prefixo}2601.dbc"],
            ))
            processar = stack.enter_context(patch.object(
                datasus_pr, "processar_cnes_arquivo", side_effect=efeitos,
            ))
            stack.enter_context(patch.object(datasus_pr, "_ftp", side_effect=AssertionError("Rede proibida")))
            stack.enter_context(patch.object(datasus_pr.urllib.request, "urlopen", side_effect=AssertionError("Rede proibida")))
            yield processar

    def test_consolida_series_completas(self):
        partes = [
            pd.Series({4106902: 2}, dtype=int, name="fisioterapeutas"),
            pd.Series({4205407: 1}, dtype=int, name="fisioterapeutas"),
        ]
        with self.fontes_sinteticas(partes):
            resultado = datasus_pr.baixar_cnes_fisioterapeutas([4106902, 4205407])

        pd.testing.assert_series_equal(
            resultado,
            pd.Series({4106902: 2, 4205407: 1}, dtype=int, name="fisioterapeutas"),
        )

    def test_erro_de_identificacao_nao_e_ignorado_entre_ufs(self):
        # Falhar tanto antes quanto depois de uma UF válida deve impedir saída parcial.
        for posicao in (0, 1):
            with self.subTest(posicao=posicao):
                erro = datasus_pr.ContagemCNESIncompletaError("PF_SINTETICO.dbc", {
                    4106902: {"identificados": 1, "sem_identificador": 2},
                })
                efeitos = [pd.Series({4205407: 1}, dtype=int)] * 2
                efeitos[posicao] = erro
                with self.fontes_sinteticas(efeitos) as processar:
                    with self.assertRaises(datasus_pr.ContagemCNESIncompletaError) as contexto:
                        datasus_pr.baixar_cnes_fisioterapeutas([4106902, 4205407])
                    self.assertIs(contexto.exception, erro)
                    self.assertEqual(processar.call_count, posicao + 1)


if __name__ == "__main__":
    unittest.main()
