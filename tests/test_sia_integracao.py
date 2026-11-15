"""Agregação SIA sintética, sem configuração real, Oracle ou download DATASUS."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd

from src.ingestao import datasus_pr
from src.ingestao.sia_qualidade import SIAInvalidoError


class TestAgregacaoSIAStreaming(unittest.TestCase):
    campos = ["PA_PROC_ID", "PA_QTDAPR", "PA_MUNPCN", "PA_CMP"]
    mapa = {"410690": 4106902, "411370": 4113700}

    def registro(self, **campos):
        return {
            "PA_PROC_ID": "0302050019", "PA_QTDAPR": 3,
            "PA_MUNPCN": "410690", "PA_CMP": "202601", **campos,
        }

    @contextmanager
    def dbf_sintetico(self, registros, campos=None):
        tabela = MagicMock()
        tabela.field_names = self.campos if campos is None else campos
        tabela.__iter__.return_value = iter(registros)
        leitor = Mock(return_value=tabela)
        with ExitStack() as stack:
            stack.enter_context(patch.dict(sys.modules, {
                "dbfread": SimpleNamespace(DBF=leitor),
            }))
            stack.enter_context(patch.object(
                datasus_pr, "_ftp", side_effect=AssertionError("Rede proibida"),
            ))
            stack.enter_context(patch.object(
                datasus_pr.urllib.request, "urlopen", side_effect=AssertionError("Rede proibida"),
            ))
            yield tabela, leitor

    def agregar(self):
        return datasus_pr._agregar_sia_streaming(Path("sia_sintetico.dbf"), "PAPR2601.dbc", self.mapa)

    def test_zero_observado_total_e_metadados_sao_preservados(self):
        registros = [
            self.registro(), self.registro(PA_QTDAPR=2),
            self.registro(PA_MUNPCN="411370", PA_QTDAPR=0),
            self.registro(PA_PROC_ID="0101010101", PA_QTDAPR="invalido"),
        ]
        with self.dbf_sintetico(registros) as (_, leitor):
            resultado = self.agregar().set_index("codigo_ibge")

        self.assertEqual(resultado["atendimentos"].to_dict(), {4106902: 5, 4113700: 0})
        self.assertEqual(resultado["registros_observados"].to_dict(), {4106902: 2, 4113700: 1})
        self.assertEqual(set(resultado["qualidade"]), {"observado"})
        self.assertFalse(resultado["simulado"].any())
        self.assertEqual(resultado.attrs["arquivo"], "PAPR2601.dbc")
        self.assertEqual(resultado.attrs["auditoria_sia"]["lidos"], 4)
        self.assertEqual(resultado.attrs["auditoria_sia"]["zeros_observados"], 1)
        self.assertEqual(resultado.attrs["auditoria_sia"]["fora_fisioterapia"], 1)
        for fonte in resultado["fonte"]:
            self.assertIn("PAPR2601.dbc", fonte)
            self.assertIn("PA_QTDAPR", fonte)
            self.assertIn("PA_MUNPCN", fonte)
            self.assertIn("2026-01", fonte)
            self.assertLessEqual(len(fonte.encode("utf-8")), 240)
        leitor.assert_called_once_with("sia_sintetico.dbf", encoding="iso-8859-1", load=False)

    def test_campos_essenciais_nao_tem_substituicao_semantica(self):
        for campo in self.campos:
            with self.subTest(campo=campo):
                campos = [nome for nome in self.campos if nome != campo] + ["PA_QTDPRO", "PA_UFMUN"]
                registro = self.registro(PA_QTDPRO=999, PA_UFMUN="411370")
                with self.dbf_sintetico([registro], campos) as (tabela, _):
                    with self.assertRaises(RuntimeError):
                        self.agregar()
                    tabela.__iter__.assert_not_called()

    def test_quantidade_invalida_bloqueia_todo_o_arquivo(self):
        for quantidade in (None, "invalido", -1, 0.5):
            with self.subTest(quantidade=quantidade):
                with self.dbf_sintetico([self.registro(), self.registro(PA_QTDAPR=quantidade)]):
                    with self.assertRaises(SIAInvalidoError) as contexto:
                        self.agregar()
                self.assertEqual(contexto.exception.resumo.contadores["invalidos"], 1)
                self.assertEqual(contexto.exception.resumo.contadores["observados"], 1)

    def test_competencia_invalida_ausente_ou_divergente_nao_usa_nome_como_fallback(self):
        for competencia in (None, "", "202613", "202512", "2026-01"):
            with self.subTest(competencia=competencia):
                with self.dbf_sintetico([self.registro(PA_CMP=competencia)]):
                    with self.assertRaises(SIAInvalidoError) as contexto:
                        self.agregar()
                self.assertEqual(contexto.exception.resumo.contadores["invalidos"], 1)


if __name__ == "__main__":
    unittest.main()
