"""Configuração de conexão inteiramente substituída, sem ler segredos ou Oracle."""
import importlib.util
import os
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch


ARQUIVO = Path(__file__).resolve().parents[1] / "src/db/conexao.py"


class TestConfiguracaoLocal(unittest.TestCase):
    def carregar(self):
        driver = ModuleType("oracledb")
        driver.Error = type("Error", (Exception,), {})
        driver.ProgrammingError = type("ProgrammingError", (driver.Error,), {})
        driver.connect = Mock(return_value=object())
        dotenv = ModuleType("dotenv")
        dotenv.load_dotenv = Mock()
        spec = importlib.util.spec_from_file_location("conexao_auditada_local", ARQUIVO)
        modulo = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"oracledb": driver, "dotenv": dotenv}):
            spec.loader.exec_module(modulo)
        return modulo, driver, dotenv

    def test_importar_nao_le_ambiente_nem_conecta(self):
        _, driver, dotenv = self.carregar()
        dotenv.load_dotenv.assert_not_called()
        driver.connect.assert_not_called()

    def test_dsn_sem_credenciais_nao_carrega_arquivos(self):
        modulo, driver, dotenv = self.carregar()
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(modulo.dsn(), "oracle.fiap.com.br:1521/ORCL")
        dotenv.load_dotenv.assert_not_called()
        driver.connect.assert_not_called()

    def test_conexao_explicitamente_solicitada_preserva_variaveis_do_processo(self):
        modulo, driver, dotenv = self.carregar()
        valores_ficticios = {"ORACLE_USER": "usuario_sintetico", "ORACLE_PASSWORD": "valor_ficticio"}
        with patch.dict(os.environ, valores_ficticios, clear=True):
            modulo.conectar(tentativas=1)
            self.assertEqual(os.environ["ORACLE_USER"], valores_ficticios["ORACLE_USER"])
            self.assertEqual(os.environ["ORACLE_PASSWORD"], valores_ficticios["ORACLE_PASSWORD"])
        chamadas = dotenv.load_dotenv.call_args_list
        self.assertEqual([chamada.args[0] for chamada in chamadas], [modulo._API_ENV, modulo._ROOT_ENV])
        self.assertTrue(all(chamada.kwargs == {"override": False} for chamada in chamadas))
        driver.connect.assert_called_once()

    def test_ausencia_de_configuracao_bloqueia_antes_de_driver(self):
        modulo, driver, _ = self.carregar()
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                modulo.conectar(tentativas=1)
        driver.connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
