"""Leitura do painel com Oracle, driver, schema e .env substituídos antes do import.

Dados sintéticos verificam o contrato do software; não validam dados oficiais.
"""
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

import pandas as pd


COLUNAS = [
    "codigo_ibge", "municipio", "ano_mes", "atendimentos",
    "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas",
    "fisios_por_10k", "simulado", "status_dado",
]


def linha(codigo=4106902, mes="2026-01", quantidade=0, simulado=0):
    return (
        codigo, "Município sintético", mes, quantidade,
        -25.4, -49.2, 1000, 10.0, 1, 10.0, simulado, "observado",
    )


def modulo_falso(nome, **atributos):
    modulo = ModuleType(nome)
    for atributo, valor in atributos.items():
        setattr(modulo, atributo, valor)
    return modulo


class TestLeituraPainelSomenteSelect(unittest.TestCase):
    def setUp(self):
        self.linhas = []
        self.consultas = []
        teste = self

        class CursorSomenteSelect:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql):
                if not sql.lstrip().upper().startswith("SELECT "):
                    raise AssertionError("Somente SELECT permitido neste teste")
                teste.consultas.append(sql)

            def fetchall(self):
                return list(teste.linhas)

        class ConexaoSomenteSelect:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def cursor(self):
                return CursorSomenteSelect()

            def commit(self):
                raise AssertionError("Commit proibido neste teste")

            def rollback(self):
                raise AssertionError("Rollback proibido neste teste")

        self.conectar = Mock(return_value=ConexaoSomenteSelect())
        self.proibido = Mock(side_effect=AssertionError("I/O/configuração real proibidos"))
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.dict(sys.modules, {
            "src.db.conexao": modulo_falso("src.db.conexao", conectar=self.conectar),
            "src.db.criar_schema": modulo_falso(
                "src.db.criar_schema", garantir_schema=self.proibido,
            ),
            "oracledb": modulo_falso("oracledb", connect=self.proibido),
            "dotenv": modulo_falso("dotenv", load_dotenv=self.proibido),
        }))
        caminho = Path(__file__).resolve().parents[1] / "src" / "db" / "persistencia.py"
        spec = importlib.util.spec_from_file_location("_persistencia_painel_sintetica", caminho)
        self.persistencia = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.persistencia)
        self.addCleanup(self.proibido.assert_not_called)

    def test_select_ancorado_no_sia_com_left_join_sem_operacao_de_escrita(self):
        self.persistencia.ler_painel()
        self.assertEqual(len(self.consultas), 1)
        sql = " ".join(self.consultas[0].upper().split())
        self.assertIn("FROM REABMAP_SIA_MENSAL S LEFT JOIN REABMAP_MUNICIPIO M", sql)
        self.assertIn("ON M.CODIGO_IBGE = S.CODIGO_IBGE", sql)
        self.assertNotIn("INNER JOIN", sql)
        self.assertNotIn("WHERE", sql)
        self.conectar.assert_called_once_with()

    def test_preserva_linha_sem_cadastro_e_zero_observado(self):
        self.linhas = [
            linha(),
            (4113700, None, "2026-01", 0, None, None, None, None, None, None, 0, float("nan")),
        ]
        painel = self.persistencia.ler_painel()
        self.assertEqual(list(painel.columns), COLUNAS)
        self.assertEqual(painel["codigo_ibge"].tolist(), [4106902, 4113700])
        self.assertEqual(painel["atendimentos"].tolist(), [0, 0])
        self.assertTrue(pd.isna(painel.loc[1, "municipio"]))
        self.assertTrue(painel.loc[1, COLUNAS[4:10]].isna().all())
        self.assertTrue(pd.isna(painel.loc[1, "status_dado"]))

    def test_flags_brutas_nao_mascaram_valores_invalidos_ou_ausentes(self):
        flags = [0, 1, 2, None, "False", -1, 0.5]
        self.linhas = [linha(codigo=4106902 + i, simulado=flag) for i, flag in enumerate(flags)]
        painel = self.persistencia.ler_painel()
        self.assertEqual(painel["simulado"].tolist(), flags)
        self.assertIsNone(painel.loc[3, "simulado"])
        self.assertIs(type(painel.loc[0, "simulado"]), int)
        self.assertIs(type(painel.loc[1, "simulado"]), int)

    def test_leitura_nao_imputa_linhas_em_lacuna_mensal(self):
        self.linhas = [linha(), linha(mes="2026-03", quantidade=12)]
        painel = self.persistencia.ler_painel()
        self.assertEqual(painel["ano_mes"].tolist(), ["2026-01", "2026-03"])
        self.assertEqual(painel["atendimentos"].tolist(), [0, 12])
        self.assertEqual(len(painel), 2)

    def test_quantidades_invalidas_permanecem_visiveis_para_validacao(self):
        valores = [-1, 1.5, None, "inválido"]
        self.linhas = [linha(codigo=4106902 + i, quantidade=q) for i, q in enumerate(valores)]
        painel = self.persistencia.ler_painel()
        self.assertEqual(painel["atendimentos"].tolist(), valores)
        self.assertIsNone(painel.loc[2, "atendimentos"])

    def test_vazio_preserva_contrato_de_colunas(self):
        painel = self.persistencia.ler_painel()
        self.assertTrue(painel.empty)
        self.assertEqual(list(painel.columns), COLUNAS)

    def test_outro_getter_preserva_conversao_booleana_existente(self):
        self.linhas = [
            (4106902, "2026-01", 0, "observado", "fonte sintética", 0),
            (4113700, "2026-01", 12, "observado", "fonte sintética", 1),
        ]
        sia = self.persistencia.ler_sia()
        self.assertEqual(sia["simulado"].tolist(), [False, True])
        self.assertTrue(pd.api.types.is_bool_dtype(sia["simulado"]))


if __name__ == "__main__":
    unittest.main()
