"""Contratos locais dos consumidores, sem importar ou executar etapas reais.

As entradas são sintéticas e verificam somente o software. Não validam dados
oficiais, continuidade de séries para treino ou desempenho de modelos.
"""
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

import pandas as pd

from src.db.sia_revisao import RevisaoSIAPendenteError


RAIZ = Path(__file__).resolve().parents[1]


def carregar_alias(arquivo, alias):
    spec = importlib.util.spec_from_file_location(alias, RAIZ / arquivo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def modulo_falso(nome, **atributos):
    modulo = ModuleType(nome)
    for atributo, valor in atributos.items():
        setattr(modulo, atributo, valor)
    return modulo


class TestContratosConsumidoresSIA(unittest.TestCase):
    def test_pipeline_interrompe_antes_das_etapas_analiticas_quando_sia_bloqueia(self):
        erro = RevisaoSIAPendenteError(pd.DataFrame([{"acao": "revisado"}]))
        ingestao = Mock(side_effect=erro)
        tratamento, treinamento, indice = Mock(), Mock(), Mock()
        etapas = {
            "src.ingestao.baixar": modulo_falso("src.ingestao.baixar", executar=ingestao),
            "src.tratamento.limpar": modulo_falso("src.tratamento.limpar", executar=tratamento),
            "src.modelo.treino": modulo_falso("src.modelo.treino", executar=treinamento),
            "src.indice": modulo_falso("src.indice", executar=indice),
        }
        # Os pacotes também são substituídos: nenhum from-import pode carregar
        # tratamento, treino, índice, configuração ou conexão de produção.
        pacotes = {
            "src": modulo_falso("src", __path__=[], indice=etapas["src.indice"]),
            "src.ingestao": modulo_falso(
                "src.ingestao", __path__=[], baixar=etapas["src.ingestao.baixar"],
            ),
            "src.tratamento": modulo_falso(
                "src.tratamento", __path__=[], limpar=etapas["src.tratamento.limpar"],
            ),
            "src.modelo": modulo_falso(
                "src.modelo", __path__=[], treino=etapas["src.modelo.treino"],
            ),
        }
        with patch.dict(sys.modules, {**pacotes, **etapas}), patch.object(
            sys, "argv", ["pipeline_sintetico", "legado"],
        ):
            pipeline = carregar_alias("src/pipeline.py", "_pipeline_sia_consumidores")
            with self.assertRaises(RevisaoSIAPendenteError) as contexto:
                pipeline.executar()

        self.assertIs(contexto.exception, erro)
        ingestao.assert_called_once_with()
        tratamento.assert_not_called()
        treinamento.assert_not_called()
        indice.assert_not_called()

    def test_ler_painel_preserva_contrato_zero_e_lacuna_sem_imputar_linhas(self):
        colunas = [
            "codigo_ibge", "municipio", "ano_mes", "atendimentos",
            "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas",
            "fisios_por_10k", "simulado", "status_dado",
        ]
        linhas = [
            (4106902, "Municipio sintetico", "2026-01", 0, -25.4, -49.2, 1000, 10.0, 1, 10.0, 0, "observado"),
            (4106902, "Municipio sintetico", "2026-03", 12, -25.4, -49.2, 1000, 10.0, 1, 10.0, 0, "observado"),
        ]
        consultas = []

        class CursorSomenteSelect:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql):
                if not sql.lstrip().upper().startswith("SELECT "):
                    raise AssertionError("Operacao diferente de SELECT proibida")
                consultas.append(sql)

            def fetchall(self):
                return list(linhas)

        class ConexaoFalsa:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def cursor(self):
                return CursorSomenteSelect()

        conectar = Mock(return_value=ConexaoFalsa())
        proibido = Mock(side_effect=AssertionError("Configuracao/DDL reais proibidos"))
        with ExitStack() as stack:
            stack.enter_context(patch.dict(sys.modules, {
                "src.db.conexao": modulo_falso("src.db.conexao", conectar=conectar),
                "src.db.criar_schema": modulo_falso("src.db.criar_schema", garantir_schema=proibido),
                "dotenv": modulo_falso("dotenv", load_dotenv=proibido),
            }))
            persistencia = carregar_alias("src/db/persistencia.py", "_persistencia_sia_consumidores")
            painel = persistencia.ler_painel()

        self.assertEqual(list(painel.columns), colunas)
        self.assertEqual(painel["codigo_ibge"].tolist(), [4106902, 4106902])
        self.assertEqual(painel["ano_mes"].tolist(), ["2026-01", "2026-03"])
        self.assertEqual(painel["atendimentos"].tolist(), [0, 12])
        self.assertFalse(painel["atendimentos"].isna().any())
        self.assertEqual(painel["simulado"].tolist(), [False, False])
        self.assertEqual(len(consultas), 1)
        conectar.assert_called_once_with()
        proibido.assert_not_called()
        # Esta lacuna permanece visível no contrato de leitura. O teste não
        # declara que uma série lacunada está apta ao treinamento ou ao índice.
        self.assertNotIn("2026-02", painel["ano_mes"].tolist())
        self.assertEqual(len(painel), 2)


if __name__ == "__main__":
    unittest.main()
