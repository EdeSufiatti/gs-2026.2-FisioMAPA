"""Regressões locais da apresentação, sem carregar Streamlit ou acessar Oracle."""
from __future__ import annotations

import ast
from contextlib import nullcontext
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import Mock

import pandas as pd
from pandas.testing import assert_frame_equal, assert_series_equal

from src.dashboard.apresentacao import preparar_ranking


COLUNAS_RANKING = [
    "Município", "UF", "Mesorregião", "Índice de vazio", "Prioridade",
    "Demanda observada (3 meses completos)", "Demanda prevista (3 meses)",
    "Fisios / 10 mil hab.", "% idosos",
]


def entrada() -> pd.DataFrame:
    return pd.DataFrame({
        "codigo_ibge": [4100103, 4100202, 4100301],
        "municipio": ["Município A", "Município B", "Município C"],
        "uf": ["PR", "PR", "PR"],
        "mesorregiao": ["Região A", "Região B", "Região C"],
        "indice_vazio": [12.5, 70.0, 0.0],
        "prioridade": ["baixa", "alta", "baixa"],
        "demanda_obs_3m": [0, 15, 30],
        "demanda_3m": [1.5, 20.5, 32.5],
        "fisios_por_10k": [0.0, 10.0, 4.5],
        "pct_idosos": [0.0, 0.15, 1.0],
        "populacao": [1000, 2000, 3000],
    }, index=pd.Index([13, 7, 29], name="linha_original"))


class TestRankingApresentacao(unittest.TestCase):
    def test_proporcoes_e_limites_sao_exibidos_em_porcentagem(self):
        resultado = preparar_ranking(entrada())

        self.assertEqual(resultado["% idosos"].tolist(), [0.0, 15.0, 100.0])
        self.assertEqual(resultado.columns.tolist(), COLUNAS_RANKING)

    def test_preserva_integralmente_a_entrada_e_o_indice_calculado(self):
        original = entrada()
        antes = original.copy(deep=True)

        resultado = preparar_ranking(original)

        assert_frame_equal(original, antes)
        self.assertIsNot(resultado, original)
        assert_series_equal(
            resultado["Índice de vazio"], original["indice_vazio"],
            check_names=False,
        )
        self.assertEqual(resultado.index.tolist(), [13, 7, 29])
        self.assertEqual(resultado.index.name, "linha_original")

    def test_outros_campos_mantem_valores_e_tipos(self):
        original = entrada()
        resultado = preparar_ranking(original)
        rotulos = {
            "municipio": "Município", "uf": "UF", "mesorregiao": "Mesorregião",
            "indice_vazio": "Índice de vazio", "prioridade": "Prioridade",
            "demanda_obs_3m": "Demanda observada (3 meses completos)",
            "demanda_3m": "Demanda prevista (3 meses)",
            "fisios_por_10k": "Fisios / 10 mil hab.",
        }

        for campo, rotulo in rotulos.items():
            with self.subTest(campo=campo):
                assert_series_equal(resultado[rotulo], original[campo], check_names=False)

    def test_decimal_e_float_nao_sao_alterados_na_fonte(self):
        original = entrada()
        original["pct_idosos"] = [Decimal("0"), Decimal("0.15"), 1.0]
        antes = original.copy(deep=True)

        resultado = preparar_ranking(original)

        self.assertEqual(resultado["% idosos"].tolist(), [Decimal("0"), Decimal("15"), 100.0])
        assert_frame_equal(original, antes)
        self.assertIsInstance(original.loc[7, "pct_idosos"], Decimal)
        self.assertIsInstance(original.loc[29, "pct_idosos"], float)

    def test_ausencias_permanecem_ausencias(self):
        original = entrada()
        original["pct_idosos"] = [None, float("nan"), pd.NA]
        antes = original.copy(deep=True)

        resultado = preparar_ranking(original)

        self.assertTrue(resultado["% idosos"].isna().all())
        self.assertFalse(resultado["% idosos"].eq(0).any())
        assert_frame_equal(original, antes)

    def test_repeticao_na_mesma_fonte_nao_multiplica_duas_vezes(self):
        original = entrada()

        primeira = preparar_ranking(original)
        segunda = preparar_ranking(original)

        assert_frame_equal(primeira, segunda)
        self.assertEqual(segunda.loc[7, "% idosos"], 15.0)
        self.assertEqual(original.loc[7, "pct_idosos"], 0.15)

    def test_copia_exibida_nao_compartilha_valores_editaveis_com_fonte(self):
        original = entrada()
        antes = original.copy(deep=True)
        resultado = preparar_ranking(original)

        resultado.loc[7, "% idosos"] = 999
        resultado.loc[7, "Índice de vazio"] = 999

        assert_frame_equal(original, antes)

    def test_recorte_filtrado_preserva_base_e_ordem(self):
        base = entrada()
        antes = base.copy(deep=True)
        recorte = base.loc[[29, 7]]

        resultado = preparar_ranking(recorte)

        self.assertEqual(resultado.index.tolist(), [29, 7])
        self.assertEqual(resultado["% idosos"].tolist(), [100.0, 15.0])
        assert_frame_equal(base, antes)
        assert_frame_equal(recorte, antes.loc[[29, 7]])

    def test_quadro_vazio_preserva_contrato_de_colunas(self):
        original = entrada().iloc[:0]
        antes = original.copy(deep=True)

        resultado = preparar_ranking(original)

        self.assertTrue(resultado.empty)
        self.assertEqual(resultado.columns.tolist(), COLUNAS_RANKING)
        assert_frame_equal(original, antes)


class TestIntegracaoRankingStreamlit(unittest.TestCase):
    def test_bloco_real_envia_porcentagem_ao_streamlit_sem_carregar_app(self):
        """Executa só o bloco Ranking real com contexto e Streamlit locais."""
        caminho = Path(__file__).resolve().parents[1] / "src" / "dashboard" / "app.py"
        arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
        blocos = [
            no for no in arvore.body if isinstance(no, ast.With)
            and any(
                isinstance(item.context_expr, ast.Name)
                and item.context_expr.id == "esq"
                for item in no.items
            )
        ]
        self.assertEqual(len(blocos), 1, "O bloco Ranking deve continuar identificável.")
        trecho = ast.Module(body=blocos, type_ignores=[])
        original = entrada()
        antes = original.copy(deep=True)
        streamlit = Mock()
        preparacao = Mock(wraps=preparar_ranking)

        exec(compile(trecho, str(caminho), "exec"), {
            "esq": nullcontext(), "st": streamlit, "visivel": original,
            "preparar_ranking": preparacao,
        })

        preparacao.assert_called_once()
        self.assertIs(preparacao.call_args.args[0], original)
        streamlit.dataframe.assert_called_once()
        exibido = streamlit.dataframe.call_args.args[0]
        self.assertEqual(exibido["% idosos"].tolist(), [0.0, 15.0, 100.0])
        assert_series_equal(
            exibido["Índice de vazio"], original["indice_vazio"], check_names=False,
        )
        assert_frame_equal(original, antes)


if __name__ == "__main__":
    unittest.main()
