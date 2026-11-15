"""Integração de leitura: apenas conexões falsas e dados sintéticos.

O driver, a configuração e a criação de schema são substituídos antes do import.
Nenhum teste desta suíte consulta dados reais ou credenciais.
"""
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

import pandas as pd


def modulo_falso(nome, **atributos):
    modulo = ModuleType(nome)
    for atributo, valor in atributos.items():
        setattr(modulo, atributo, valor)
    return modulo


class TestIntegracaoPersistenciaSomenteLeitura(unittest.TestCase):
    def setUp(self):
        self.linhas = []
        self.consultas = []
        self.coluna_meso = True
        self.total = 0
        self.erro = None
        teste = self

        class CursorSomenteSelect:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql):
                normalizado = " ".join(sql.upper().split())
                if not normalizado.startswith("SELECT "):
                    raise AssertionError("Leitura executou operação diferente de SELECT")
                teste.consultas.append(normalizado)
                self.catalogo = "FROM USER_TAB_COLUMNS" in normalizado
                if teste.erro is not None:
                    raise teste.erro

            def executemany(self, *args):
                raise AssertionError("Escrita proibida na leitura")

            def fetchall(self):
                return list(teste.linhas)

            def fetchone(self):
                return (int(teste.coluna_meso) if self.catalogo else teste.total,)

        class ConexaoSomenteSelect:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def cursor(self):
                return CursorSomenteSelect()

            def commit(self):
                raise AssertionError("Commit proibido na leitura")

            def rollback(self):
                raise AssertionError("Rollback proibido na leitura")

        self.conectar = Mock(return_value=ConexaoSomenteSelect())
        self.proibido = Mock(side_effect=AssertionError("Configuração ou I/O real proibidos"))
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
        spec = importlib.util.spec_from_file_location("_persistencia_integracao_falsa", caminho)
        self.persistencia = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.persistencia)
        self.addCleanup(self.proibido.assert_not_called)

    def linha_municipio(self, mesorregiao):
        return (
            4106902, "Município sintético", -25.4, -49.2, 1000, 0.15,
            1, 10.0, mesorregiao, "fonte sintética", 0,
        )

    def linha_indice(self, mesorregiao):
        return (
            4106902, "Município sintético", 30, 300.0, 10.0, 0.15, 0.3,
            "moderada", 0, -25.4, -49.2, 1000, 1, mesorregiao,
        )

    def test_import_nao_abre_conexao_nem_configura_schema(self):
        self.conectar.assert_not_called()
        self.proibido.assert_not_called()

    def test_todos_os_leitores_e_contadores_executam_somente_select(self):
        for nome in (
            "ler_municipios", "ler_sia", "ler_painel", "ler_predicoes",
            "ler_indice", "contar_municipios", "contar_sia",
        ):
            with self.subTest(leitor=nome):
                inicio = len(self.consultas)
                getattr(self.persistencia, nome)()
                self.assertGreater(len(self.consultas), inicio)
                for sql in self.consultas[inicio:]:
                    self.assertTrue(sql.startswith("SELECT "))

    def test_municipios_preservam_mesorregiao_armazenada_e_proporcao(self):
        self.linhas = [self.linha_municipio("Rótulo armazenado")]
        cadastro = self.persistencia.ler_municipios()
        self.assertEqual(cadastro.loc[0, "mesorregiao"], "Rótulo armazenado")
        self.assertEqual(cadastro.loc[0, "pct_idosos"], 0.15)
        self.assertEqual(cadastro.loc[0, "fonte"], "fonte sintética")
        self.assertIs(cadastro.attrs["mesorregiao_disponivel"], True)
        self.assertEqual(len(self.consultas), 2)
        self.assertIn("MESORREGIAO AS MESORREGIAO", self.consultas[-1])
        self.assertNotIn("NULL AS MESORREGIAO", self.consultas[-1])

    def test_esquema_antigo_retorna_mesorregiao_nula_sem_inferir_rotulo(self):
        self.coluna_meso = False
        self.linhas = [self.linha_municipio(None)]
        cadastro = self.persistencia.ler_municipios()
        self.assertIsNone(cadastro.loc[0, "mesorregiao"])
        self.assertIs(cadastro.attrs["mesorregiao_disponivel"], False)
        self.assertIn("NULL AS MESORREGIAO", self.consultas[-1])
        self.conectar.assert_called_once_with()

    def test_indice_incorpora_atributos_aditivos_sem_alterar_indicadores(self):
        self.linhas = [self.linha_indice("Rótulo armazenado")]
        indice = self.persistencia.ler_indice()
        self.assertEqual(indice.loc[0, "pct_idosos"], 0.15)
        self.assertEqual(indice.loc[0, "indice_vazio"], 0.3)
        self.assertEqual(indice.loc[0, "populacao"], 1000)
        self.assertEqual(indice.loc[0, "fisioterapeutas"], 1)
        self.assertEqual(indice.loc[0, "mesorregiao"], "Rótulo armazenado")
        self.assertIn("M.MESORREGIAO AS MESORREGIAO", self.consultas[-1])
        self.assertIn("LEFT JOIN REABMAP_MUNICIPIO", self.consultas[-1])

    def test_indice_esquema_antigo_preserva_nulo_e_diagnostico(self):
        self.coluna_meso = False
        self.linhas = [self.linha_indice(None)]
        indice = self.persistencia.ler_indice()
        self.assertIsNone(indice.loc[0, "mesorregiao"])
        self.assertIs(indice.attrs["mesorregiao_disponivel"], False)
        self.assertIn("NULL AS MESORREGIAO", self.consultas[-1])

    def test_api_pode_validar_flags_brutas_sem_truncar_fracoes_ou_ocultar_nulos(self):
        flags = [0, 1, 0.5, -1, 2, None, "False"]
        for leitor, base, posicao in (
            ("ler_municipios", self.linha_municipio(None), 10),
            ("ler_indice", self.linha_indice(None), 8),
            ("ler_predicoes", (4106902, "Município sintético", "2026-02", 10, 10, None, None, 0), 7),
        ):
            with self.subTest(leitor=leitor):
                self.linhas = []
                for flag in flags:
                    registro = list(base)
                    registro[posicao] = flag
                    self.linhas.append(tuple(registro))
                resultado = getattr(self.persistencia, leitor)(preservar_flags=True)
                self.assertEqual(resultado["simulado"].tolist(), flags)
                self.assertIsNone(resultado.loc[5, "simulado"])

    def test_padrao_de_flags_booleanas_preserva_consumidores_anteriores(self):
        for leitor, base, posicao in (
            ("ler_municipios", self.linha_municipio(None), 10),
            ("ler_indice", self.linha_indice(None), 8),
            ("ler_predicoes", (4106902, "Município sintético", "2026-02", 10, 10, None, None, 0), 7),
        ):
            with self.subTest(leitor=leitor):
                self.linhas = []
                for flag in (0, 1):
                    registro = list(base)
                    registro[posicao] = flag
                    self.linhas.append(tuple(registro))
                resultado = getattr(self.persistencia, leitor)()
                self.assertEqual(resultado["simulado"].tolist(), [False, True])
                self.assertTrue(pd.api.types.is_bool_dtype(resultado["simulado"]))

    def test_painel_preserva_contrato_auditado_sem_descoberta_de_mesorregiao(self):
        self.linhas = [
            (4106902, None, "2026-01", -1, None, None, None, None, None, None, None, None),
        ]
        painel = self.persistencia.ler_painel()
        self.assertEqual(list(painel.columns), [
            "codigo_ibge", "municipio", "ano_mes", "atendimentos", "lat", "lon",
            "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k", "simulado",
            "status_dado",
        ])
        self.assertEqual(painel.loc[0, "atendimentos"], -1)
        self.assertIsNone(painel.loc[0, "simulado"])
        self.assertTrue(pd.isna(painel.loc[0, "municipio"]))
        self.assertEqual(len(self.consultas), 1)
        self.assertIn("FROM REABMAP_SIA_MENSAL S LEFT JOIN", self.consultas[0])
        self.assertNotIn("MESORREGIAO", self.consultas[0])

    def test_descoberta_nao_e_cacheada_entre_leituras(self):
        self.coluna_meso = False
        self.assertFalse(self.persistencia.ler_municipios().attrs["mesorregiao_disponivel"])
        self.coluna_meso = True
        self.assertTrue(self.persistencia.ler_municipios().attrs["mesorregiao_disponivel"])
        self.assertEqual(sum("USER_TAB_COLUMNS" in sql for sql in self.consultas), 2)

    def test_erro_de_leitura_propaga_sem_tentar_criar_coluna(self):
        self.erro = RuntimeError("Falha sintética de SELECT")
        with self.assertRaisesRegex(RuntimeError, "Falha sintética"):
            self.persistencia.ler_municipios()
        self.assertEqual(len(self.consultas), 1)

    def test_alias_nao_previsto_e_rejeitado_antes_de_conectar(self):
        with self.assertRaises(ValueError):
            self.persistencia._ler_sql("SELECT 1 FROM dual", ["n"], mesorregiao_alias="outro")
        self.conectar.assert_not_called()

    def test_migracao_automatica_nao_e_exposta_como_helper(self):
        self.assertFalse(hasattr(self.persistencia, "garantir_mesorregiao"))


if __name__ == "__main__":
    unittest.main()
