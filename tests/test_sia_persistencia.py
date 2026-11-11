"""Planejamento e persistência SIA com snapshots sintéticos e Oracle substituído.

Não importa conexão/schema reais, não lê .env e não executa DDL ou ingestão.
"""
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd

from src.db.sia_revisao import (
    COLUNAS_SIA,
    RevisaoSIAPendenteError,
    planejar_revisao_sia,
    preparar_sia_competencia,
)


MES = "2026-01"
FONTE = "SIA/PAPR2601.dbc; SIGTAP0302; PA_MUNPCN; PA_QTDAPR; observado"


def linha(codigo=4106902, quantidade=12, **campos):
    return {
        "codigo_ibge": codigo, "ano_mes": MES, "atendimentos": quantidade,
        "fonte": FONTE, "simulado": False, **campos,
    }


class TestPreparacaoSIA(unittest.TestCase):
    def test_preserva_zero_observado_origem_flag_e_nao_muta(self):
        entrada = pd.DataFrame([linha(quantidade=0, qualidade="observado", simulado=True)])
        copia = entrada.copy(deep=True)
        resultado = preparar_sia_competencia(entrada, MES)
        self.assertEqual(resultado.to_dict("records"), [linha(quantidade=0, simulado=True)])
        pd.testing.assert_frame_equal(entrada, copia)

    def test_ausencia_explicita_omitida_sem_criar_zero(self):
        entrada = pd.DataFrame([
            linha(quantidade=0, qualidade="observado"),
            linha(4113700, None, qualidade="ausente"),
        ])
        resultado = preparar_sia_competencia(entrada, MES)
        self.assertEqual(resultado["codigo_ibge"].tolist(), [4106902])
        self.assertEqual(resultado["atendimentos"].tolist(), [0])

    def test_somente_ausentes_ou_conjunto_vazio(self):
        for entrada in (
            pd.DataFrame(),
            pd.DataFrame([linha(quantidade=None, qualidade="ausente")]),
        ):
            with self.subTest(entrada=entrada.shape):
                resultado = preparar_sia_competencia(entrada, MES)
                self.assertTrue(resultado.empty)
                self.assertEqual(list(resultado.columns), COLUNAS_SIA)

    def test_ausente_com_quantidade_e_qualidade_invalida_bloqueiam(self):
        for campos in (
            {"qualidade": "ausente", "atendimentos": 0},
            {"qualidade": "invalido", "atendimentos": 0},
            {"qualidade": "desconhecido"},
            {"qualidade": None},
        ):
            with self.subTest(campos=campos), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha(**campos)]), MES)

    def test_quantidades_invalidas_nao_viram_zero(self):
        for quantidade in (None, float("nan"), "", "invalido", -1, 1.5, True, 10**12):
            with self.subTest(quantidade=quantidade), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha(quantidade=quantidade)]), MES)

    def test_duplicatas_nao_sao_somadas_nem_descartadas(self):
        for segunda in (linha(), linha(quantidade=5), linha(quantidade=None, qualidade="ausente")):
            with self.subTest(segunda=segunda), self.assertRaisesRegex(ValueError, "duplicado"):
                preparar_sia_competencia(pd.DataFrame([linha(qualidade="observado"), segunda]), MES)

    def test_codigos_ibge_invalidos_rejeitados(self):
        for codigo in (None, True, "410690", "04106902", "4106902.0", 4106902.5):
            with self.subTest(codigo=codigo), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha(codigo=codigo)]), MES)

    def test_competencias_invalidas_rejeitadas(self):
        for competencia in ("2026-00", "2026-13", "2026-1", "202601", " 2026-01", None):
            with self.subTest(competencia=competencia), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha()]), competencia)
        with self.assertRaises(ValueError):
            preparar_sia_competencia(pd.DataFrame([linha(ano_mes="2026-13")]), MES)

    def test_fonte_obrigatoria_e_sem_truncamento(self):
        for fonte in (None, "", "   ", "x" * 241):
            with self.subTest(fonte=fonte), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha(fonte=fonte)]), MES)
        for coluna in ("fonte", "simulado"):
            with self.subTest(coluna=coluna), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha()]).drop(columns=coluna), MES)

    def test_flag_simulado_explicita_sem_bool_de_texto(self):
        for simulado in (None, "False", "True", "0", 2):
            with self.subTest(simulado=simulado), self.assertRaises(ValueError):
                preparar_sia_competencia(pd.DataFrame([linha(simulado=simulado)]), MES)

    def test_fonte_unicode_respeita_240_bytes_sem_truncar(self):
        with self.assertRaisesRegex(ValueError, "não será truncada"):
            preparar_sia_competencia(pd.DataFrame([linha(fonte="ç" * 121)]), MES)
        fonte = "ç" * 120
        resultado = preparar_sia_competencia(pd.DataFrame([linha(fonte=fonte)]), MES)
        self.assertEqual(resultado["fonte"].tolist(), [fonte])


class TestPlanoRevisaoSIA(unittest.TestCase):
    def test_plano_separa_novos_inalterados_revisados_e_preserva_snapshots(self):
        candidatos = pd.DataFrame([
            linha(), linha(4113700, 20), linha(4100103, 0),
        ])
        existentes = pd.DataFrame([linha(), linha(4113700, 15), linha(4100202, 8)])
        copia_candidatos, copia_existentes = candidatos.copy(deep=True), existentes.copy(deep=True)
        plano = planejar_revisao_sia(candidatos, existentes, MES).set_index("codigo_ibge")
        self.assertEqual(plano["acao"].to_dict(), {
            4106902: "inalterado", 4113700: "revisado", 4100103: "novo",
        })
        self.assertEqual(plano.loc[4113700, "atendimentos_anterior"], 15)
        self.assertEqual(plano.loc[4113700, "atendimentos_proposto"], 20)
        self.assertIsNone(plano.loc[4100103, "atendimentos_anterior"])
        self.assertNotIn(4100202, plano.index)  # Histórico sem candidato não vira exclusão.
        pd.testing.assert_frame_equal(candidatos, copia_candidatos)
        pd.testing.assert_frame_equal(existentes, copia_existentes)

    def test_origem_e_flag_divergentes_tem_categorias_proprias(self):
        for campos, acao in (
            ({"fonte": "SIA/PAPR2601-revisado.dbc"}, "metadados_alterados"),
            ({"simulado": True}, "classificacao_alterada"),
            ({"fonte": None}, "metadados_alterados"),
        ):
            with self.subTest(campos=campos):
                plano = planejar_revisao_sia(
                    pd.DataFrame([linha()]), pd.DataFrame([linha(**campos)]), MES,
                )
                self.assertEqual(plano["acao"].tolist(), [acao])
                self.assertFalse(plano.loc[0, "producao_alterada"])
                self.assertEqual(plano.loc[0, "origem_alterada"], "fonte" in campos)
                self.assertEqual(plano.loc[0, "simulado_alterado"], "simulado" in campos)

    def test_reprocessamento_identico_nao_propaga_somas(self):
        snapshot = pd.DataFrame([linha()])
        for _ in range(2):
            plano = planejar_revisao_sia(snapshot, snapshot, MES)
            self.assertEqual(plano["acao"].tolist(), ["inalterado"])
            self.assertEqual(plano["atendimentos_proposto"].tolist(), [12])

    def test_historico_duplicado_e_bloqueado(self):
        with self.assertRaisesRegex(ValueError, "duplicados"):
            planejar_revisao_sia(pd.DataFrame([linha()]), pd.DataFrame([linha(), linha()]), MES)

    def test_fonte_historica_preservada_inclusive_nula_longa_e_espacos(self):
        for fonte_anterior in (None, "ç" * 241, "  metadado histórico  ", ""):
            with self.subTest(fonte_anterior=fonte_anterior):
                plano = planejar_revisao_sia(
                    pd.DataFrame([linha()]), pd.DataFrame([linha(fonte=fonte_anterior)]), MES,
                )
                self.assertEqual(plano["acao"].tolist(), ["metadados_alterados"])
                self.assertEqual(plano.loc[0, "fonte_anterior"], fonte_anterior)
                self.assertEqual(plano.loc[0, "fonte_proposta"], FONTE)

    def test_revisao_producao_preserva_flags_de_todas_as_mudancas(self):
        plano = planejar_revisao_sia(
            pd.DataFrame([linha(quantidade=20, fonte=" nova fonte ", simulado=True)]),
            pd.DataFrame([linha(quantidade=12)]), MES,
        )
        self.assertEqual(plano["acao"].tolist(), ["revisado"])
        for coluna in ("producao_alterada", "origem_alterada", "simulado_alterado"):
            self.assertIs(plano.loc[0, coluna], True)
        self.assertEqual(plano.loc[0, "fonte_proposta"], " nova fonte ")

    def test_ausencia_explicita_com_historico_preserva_anterior_sem_propor_zero(self):
        plano = planejar_revisao_sia(
            pd.DataFrame([linha(quantidade=None, qualidade="ausente")]),
            pd.DataFrame([linha(quantidade=12)]), MES,
        )
        self.assertEqual(plano["acao"].tolist(), ["historico_sem_coleta"])
        self.assertEqual(plano.loc[0, "atendimentos_anterior"], 12)
        self.assertEqual(plano.loc[0, "fonte_anterior"], FONTE)
        self.assertIsNone(plano.loc[0, "atendimentos_proposto"])
        self.assertEqual(plano.loc[0, "fonte_proposta"], FONTE)
        self.assertIs(plano.loc[0, "simulado_proposto"], False)
        self.assertFalse(plano.loc[0, "producao_alterada"])

    def test_ausencia_preserva_origem_literal_da_nova_coleta_com_ou_sem_historico(self):
        fonte = " SIA|arquivo=PAPR2601.dbc|qualidade=ausente "
        candidatos = pd.DataFrame([
            linha(quantidade=None, qualidade="ausente", fonte=fonte, simulado=True),
        ])
        for existentes, acao in (
            (pd.DataFrame([linha()]), "historico_sem_coleta"),
            (pd.DataFrame(columns=COLUNAS_SIA), "ausente"),
        ):
            with self.subTest(acao=acao):
                plano = planejar_revisao_sia(candidatos, existentes, MES)
                self.assertEqual(plano.loc[0, "acao"], acao)
                self.assertEqual(plano.loc[0, "fonte_proposta"], fonte)
                self.assertIs(plano.loc[0, "simulado_proposto"], True)
                self.assertIsNone(plano.loc[0, "atendimentos_proposto"])
                self.assertIs(plano.loc[0, "producao_alterada"], False)

    def test_ausencia_sem_historico_fica_visivel_no_plano(self):
        plano = planejar_revisao_sia(
            pd.DataFrame([linha(quantidade=None, qualidade="ausente")]),
            pd.DataFrame(columns=COLUNAS_SIA), MES,
        )
        self.assertEqual(plano["acao"].tolist(), ["ausente"])
        self.assertIsNone(plano.loc[0, "atendimentos_proposto"])

    def test_escopo_explicito_detecta_historico_sem_linha_na_coleta(self):
        plano = planejar_revisao_sia(
            pd.DataFrame([linha()]), pd.DataFrame([linha(), linha(4113700, 5)]), MES,
            codigos_escopo=[4106902, 4113700],
        ).set_index("codigo_ibge")
        self.assertEqual(plano.loc[4113700, "acao"], "historico_sem_coleta")
        self.assertEqual(plano.loc[4113700, "atendimentos_anterior"], 5)
        self.assertIsNone(plano.loc[4113700, "atendimentos_proposto"])

    def test_vazio_sem_escopo_nao_presume_snapshot_estadual_completo(self):
        existentes = pd.DataFrame([linha(), linha(4113700, 5)])
        self.assertTrue(planejar_revisao_sia(pd.DataFrame(), existentes, MES).empty)
        plano = planejar_revisao_sia(
            pd.DataFrame(), existentes, MES, codigos_escopo=[4106902],
        )
        self.assertEqual(plano["codigo_ibge"].tolist(), [4106902])
        self.assertEqual(plano["acao"].tolist(), ["historico_sem_coleta"])

    def test_escopo_exclui_historico_alheio_sem_falso_desaparecimento(self):
        plano = planejar_revisao_sia(
            pd.DataFrame([linha()]), pd.DataFrame([linha(), linha(4113700, 5)]), MES,
            codigos_escopo=[4106902],
        )
        self.assertEqual(plano["codigo_ibge"].tolist(), [4106902])
        self.assertEqual(plano["acao"].tolist(), ["inalterado"])

    def test_candidato_fora_escopo_e_escopo_invalido_bloqueiam(self):
        for escopo in ([4113700], [True], ["410690"]):
            with self.subTest(escopo=escopo), self.assertRaises(ValueError):
                planejar_revisao_sia(
                    pd.DataFrame([linha()]), pd.DataFrame(), MES, codigos_escopo=escopo,
                )


class TestPersistenciaSIASimulada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Carrega apenas o arquivo de persistência sob outro nome; os imports com
        # efeitos externos já estão substituídos antes de executar o módulo.
        caminho = Path(__file__).resolve().parents[1] / "src" / "db" / "persistencia.py"
        spec = importlib.util.spec_from_file_location("_persistencia_sia_sintetica", caminho)
        cls.persistencia = importlib.util.module_from_spec(spec)
        proibido = Mock(side_effect=AssertionError("I/O real proibido neste teste"))
        with patch.dict(sys.modules, {
            "src.db.conexao": SimpleNamespace(conectar=proibido),
            "src.db.criar_schema": SimpleNamespace(garantir_schema=proibido),
            "dotenv": SimpleNamespace(load_dotenv=proibido),
        }):
            spec.loader.exec_module(cls.persistencia)

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.conectar = self.stack.enter_context(patch.object(self.persistencia, "conectar"))
        self.schema = self.stack.enter_context(patch.object(
            self.persistencia, "garantir_schema", side_effect=AssertionError("DDL proibido"),
        ))
        self.conn = MagicMock()
        self.cur = MagicMock()
        self.conectar.return_value.__enter__.return_value = self.conn
        self.conn.cursor.return_value.__enter__.return_value = self.cur
        self.cur.fetchall.return_value = []

    def test_insert_preserva_zero_origem_flag_sem_ddl(self):
        n = self.persistencia.gravar_sia_competencia(
            pd.DataFrame([linha(quantidade=0, simulado=True)]), MES,
        )
        self.assertEqual(n, 1)
        sql, binds = self.cur.executemany.call_args.args
        self.assertIn("INSERT INTO reabmap_sia_mensal", sql)
        self.assertEqual(binds[0][:5], [4106902, MES, 0, FONTE, 1])
        self.conn.commit.assert_called_once()
        self.schema.assert_not_called()

    def test_reprocessamento_insert_only_idempotente(self):
        entrada = pd.DataFrame([linha()])
        self.assertEqual(self.persistencia.gravar_sia_competencia(entrada, MES), 1)
        self.cur.fetchall.return_value = [(4106902, MES, 12, FONTE, 0)]
        self.assertEqual(self.persistencia.gravar_sia_competencia(entrada, MES), 0)
        self.cur.executemany.assert_called_once()
        self.conn.commit.assert_called_once()

    def test_revisao_bloqueia_todo_lote_inclusive_novos_sem_update(self):
        self.cur.fetchall.return_value = [(4106902, MES, 10, FONTE, 0)]
        with self.assertRaises(RevisaoSIAPendenteError) as contexto:
            self.persistencia.gravar_sia_competencia(pd.DataFrame([linha(), linha(4113700)]), MES)
        self.assertEqual(contexto.exception.plano["acao"].tolist(), ["revisado", "novo"])
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called_once()
        sql = self.cur.execute.call_args.args[0]
        self.assertTrue(sql.startswith("SELECT "))
        self.assertNotIn("UPDATE", sql)

    def test_dados_invalidos_rejeitados_antes_conexao(self):
        entradas = [
            pd.DataFrame([linha(quantidade=None)]),
            pd.DataFrame([linha(), linha()]),
            pd.DataFrame([linha(fonte="")]),
            pd.DataFrame([linha(qualidade="invalido")]),
            pd.DataFrame([linha(qualidade="ausente", quantidade=0)]),
        ]
        for entrada in entradas:
            with self.subTest(entrada=entrada.to_dict("records")), self.assertRaises(ValueError):
                self.persistencia.gravar_sia_competencia(entrada, MES)
        self.conectar.assert_not_called()
        self.schema.assert_not_called()

    def test_vazio_nao_abre_conexao(self):
        self.assertEqual(self.persistencia.gravar_sia_competencia(pd.DataFrame(), MES), 0)
        self.assertEqual(self.persistencia.gravar_sia(pd.DataFrame()), 0)
        self.conectar.assert_not_called()

    def test_somente_ausentes_consulta_historico_sem_persistir_zero(self):
        self.assertEqual(self.persistencia.gravar_sia_competencia(
            pd.DataFrame([linha(quantidade=None, qualidade="ausente")]), MES,
        ), 0)
        self.cur.execute.assert_called_once()
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()

    def test_ausente_com_historico_bloqueia_sem_apagar_nem_persistir_zero(self):
        self.cur.fetchall.return_value = [(4106902, MES, 12, FONTE, 0)]
        with self.assertRaises(RevisaoSIAPendenteError) as contexto:
            self.persistencia.gravar_sia_competencia(
                pd.DataFrame([linha(quantidade=None, qualidade="ausente")]), MES,
            )
        self.assertEqual(contexto.exception.plano["acao"].tolist(), ["historico_sem_coleta"])
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called_once()

    def test_metadado_bloqueia_com_categoria_distinta_da_producao(self):
        self.cur.fetchall.return_value = [(4106902, MES, 12, "origem antiga", 0)]
        with self.assertRaisesRegex(RevisaoSIAPendenteError, "metadados_alterados") as contexto:
            self.persistencia.gravar_sia_competencia(pd.DataFrame([linha()]), MES)
        self.assertFalse(contexto.exception.plano.loc[0, "producao_alterada"])
        self.assertTrue(contexto.exception.plano.loc[0, "origem_alterada"])
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()

    def test_multiplas_competencias_validadas_antes_qualquer_conexao(self):
        entrada = pd.DataFrame([linha(), linha(ano_mes="2026-02", quantidade=-1)])
        with self.assertRaises(ValueError):
            self.persistencia.gravar_sia(entrada)
        self.conectar.assert_not_called()

    def test_revisao_posterior_bloqueia_competencias_anteriores_sem_escrita_parcial(self):
        entrada = pd.DataFrame([linha(), linha(ano_mes="2026-02", quantidade=20)])
        self.cur.fetchall.side_effect = [[], [(4106902, "2026-02", 15, FONTE, 0)]]
        with self.assertRaises(RevisaoSIAPendenteError) as contexto:
            self.persistencia.gravar_sia(entrada)
        self.assertEqual(contexto.exception.plano["ano_mes"].tolist(), [MES, "2026-02"])
        self.assertEqual(contexto.exception.plano["acao"].tolist(), ["novo", "revisado"])
        self.assertEqual(self.cur.execute.call_count, 2)
        self.conectar.assert_called_once()
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called_once()

    def test_multiplas_competencias_tem_todos_selects_antes_insert_e_commit_unico(self):
        entrada = pd.DataFrame([linha(), linha(ano_mes="2026-02", quantidade=20)])
        self.assertEqual(self.persistencia.gravar_sia(entrada), 2)
        chamadas = [chamada[0] for chamada in self.cur.mock_calls]
        self.assertEqual(chamadas, ["execute", "fetchall", "execute", "fetchall", "executemany"])
        binds = self.cur.executemany.call_args.args[1]
        self.assertEqual([bind[1] for bind in binds], [MES, "2026-02"])
        self.conectar.assert_called_once()
        self.conn.commit.assert_called_once()
        self.conn.rollback.assert_not_called()
        self.assertFalse(self.conn.autocommit)

    def test_erro_insert_rollback_lote_inteiro(self):
        self.cur.executemany.side_effect = RuntimeError("falha simulada em lote")
        with self.assertRaisesRegex(RuntimeError, "falha simulada"):
            self.persistencia.gravar_sia(pd.DataFrame([linha(), linha(ano_mes="2026-02")]))
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called_once()

    def test_erro_commit_tambem_solicita_rollback(self):
        self.conn.commit.side_effect = RuntimeError("falha simulada no commit")
        with self.assertRaisesRegex(RuntimeError, "falha simulada no commit"):
            self.persistencia.gravar_sia(pd.DataFrame([linha()]))
        self.conn.rollback.assert_called_once()

    def test_erro_no_segundo_select_nao_gera_escrita_parcial(self):
        self.cur.execute.side_effect = [None, RuntimeError("falha simulada na leitura")]
        with self.assertRaisesRegex(RuntimeError, "falha simulada na leitura"):
            self.persistencia.gravar_sia(pd.DataFrame([linha(), linha(ano_mes="2026-02")]))
        self.cur.executemany.assert_not_called()
        self.conn.commit.assert_not_called()
        self.conn.rollback.assert_called_once()


if __name__ == "__main__":
    unittest.main()
