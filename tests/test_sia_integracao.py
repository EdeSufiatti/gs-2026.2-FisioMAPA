"""Integracao SIA com DBF, listagem, disco e persistencia sinteticos.

Nao importa configuracao real, nao acessa Oracle e nao baixa arquivos DATASUS.
"""
from contextlib import ExitStack, contextmanager
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd

from src.db.sia_revisao import RevisaoSIAPendenteError
from src.ingestao import datasus_pr
from src.ingestao.sia_planejamento import IntegridadeTemporalSIAError, SobreposicaoSIAError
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


class TestIngestaoSIAOrquestrada(unittest.TestCase):
    codigos = [4106902, 4113700]

    @classmethod
    def setUpClass(cls):
        caminho = Path(__file__).resolve().parents[1] / "src" / "ingestao" / "baixar.py"
        spec = importlib.util.spec_from_file_location("_baixar_sia_sintetico", caminho)
        cls.baixar = importlib.util.module_from_spec(spec)
        proibido = Mock(side_effect=AssertionError("I/O real proibido neste teste"))
        # Os imports que poderiam ler .env ou acessar servicos sao substituidos
        # antes de executar o arquivo; os modulos reais nao sao modificados.
        with patch.dict(sys.modules, {
            "src.caminhos": SimpleNamespace(SIA_MESES=1, garantir_pastas=proibido),
            "src.db.conexao": SimpleNamespace(conectar=proibido),
            "src.db.criar_schema": SimpleNamespace(garantir_schema=proibido),
            "src.db.persistencia": SimpleNamespace(
                contar_municipios=proibido, contar_sia=proibido,
                gravar_municipios=proibido, gravar_sia=proibido,
                registrar_log=proibido,
            ),
            "src.ingestao.disco": SimpleNamespace(
                aguardar_espaco=proibido, garantir_log=proibido,
                limpar_lixo_reabmap=proibido, livre_gb=proibido,
                melhor_temp_dir=proibido,
            ),
            "src.ingestao.http_ibge": SimpleNamespace(cadastro_oficial=proibido),
            "src.ingestao.recorte": SimpleNamespace(
                TOTAL_MUNICIPIOS_PR=399, aplicar_recorte=proibido,
                descricao_recorte=proibido, mesorregioes_pr=proibido,
                recorte_atual=proibido,
            ),
            "dotenv": SimpleNamespace(load_dotenv=proibido),
        }):
            spec.loader.exec_module(cls.baixar)

    def agregado(self, quantidade=12, arquivo="PAPR2601.dbc"):
        resultado = pd.DataFrame([{
            "codigo_ibge": 4106902, "ano_mes": "2026-01",
            "atendimentos": quantidade,
            "fonte": f"SIA;arquivo={arquivo};PA_QTDAPR;PA_MUNPCN;observado",
            "qualidade": "observado", "simulado": False,
        }])
        resultado.attrs["auditoria_sia"] = {"lidos": 1, "observados": 1, "invalidos": 0}
        return resultado

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.listar = self.stack.enter_context(patch.object(
            self.baixar, "_listar", return_value=["PAPR2601.dbc"],
        ))
        self.processar = self.stack.enter_context(patch.object(
            self.baixar, "processar_sia_arquivo", return_value=self.agregado(),
        ))
        self.gravar = self.stack.enter_context(patch.object(
            self.baixar, "gravar_sia", return_value=1,
        ))
        self.registrar = self.stack.enter_context(patch.object(self.baixar, "registrar_log"))
        self.log = self.stack.enter_context(patch.object(self.baixar, "_log"))
        self.contar = self.stack.enter_context(patch.object(self.baixar, "contar_sia", return_value=1))
        self.limpar = self.stack.enter_context(patch.object(self.baixar, "limpar_lixo_reabmap"))
        self.espaco = self.stack.enter_context(patch.object(self.baixar, "aguardar_espaco", return_value=20.0))
        self.stack.enter_context(patch.object(self.baixar, "livre_gb", return_value=20.0))
        self.stack.enter_context(patch.object(self.baixar, "melhor_temp_dir", return_value=Path("temp_sia_sintetico")))
        self.stack.enter_context(patch.object(
            self.baixar, "recorte_atual", side_effect=AssertionError("Recorte real proibido"),
        ))

    def ingerir(self, n_meses=1, **opcoes):
        return self.baixar._ingerir_sia(self.codigos, n_meses, rotulo="lote sintetico", **opcoes)

    def test_399_municipios_nao_certificam_completude_nem_acessam_banco(self):
        conectar = Mock(side_effect=AssertionError("Oracle proibido"))
        with patch.dict(sys.modules, {"src.db.conexao": SimpleNamespace(conectar=conectar)}):
            completas = self.baixar._competencias_completas(list(range(4100000, 4100399)))

        self.assertEqual(completas, set())
        conectar.assert_not_called()
        self.listar.assert_not_called()
        self.contar.assert_not_called()

    def test_grade_ausente_chega_nula_com_relatorio_de_qualidade(self):
        self.processar.return_value = self.agregado(0)
        resultado = self.ingerir()
        grade, = self.gravar.call_args.args
        por_municipio = grade.set_index("codigo_ibge")

        self.assertEqual(set(grade["ano_mes"]), {"2026-01"})
        self.assertEqual(por_municipio.loc[4106902, "atendimentos"], 0)
        self.assertTrue(pd.isna(por_municipio.loc[4113700, "atendimentos"]))
        self.assertEqual(por_municipio.loc[4113700, "qualidade"], "ausente")
        self.assertEqual(resultado["qualidade"]["2026-01"]["observados"], 1)
        self.assertEqual(resultado["qualidade"]["2026-01"]["ausentes"], 1)
        self.assertEqual(resultado["qualidade"]["2026-01"]["registros"]["invalidos"], 0)
        self.assertEqual(resultado["completude_oficial"], "nao_verificada")
        self.assertEqual(resultado["auditoria_municipal"][4106902]["lacunas"], ())
        self.assertEqual(resultado["auditoria_municipal"][4113700]["lacunas"], ("2026-01",))
        self.assertEqual(self.registrar.call_args.args[1], "parcial")

    def test_reprocessamento_revalida_origem_sem_pular_ou_somar(self):
        self.gravar.return_value = 0  # Persistencia simulada identifica pares iguais.
        with patch.object(self.baixar, "_competencias_completas", return_value={"2026-01"}):
            primeiro = self.ingerir()
            segundo = self.ingerir()

        self.assertEqual(self.processar.call_count, 2)
        self.assertEqual(self.gravar.call_count, 2)
        self.assertEqual(primeiro["puladas"], 0)
        self.assertEqual(segundo["puladas"], 0)
        self.assertEqual(segundo["inseridas"], 0)
        pd.testing.assert_frame_equal(self.gravar.call_args_list[0].args[0], self.gravar.call_args_list[1].args[0])

    def test_sobreposicao_bloqueia_antes_de_processar_arquivos(self):
        self.listar.return_value = ["PAPR2601a.dbc", "PAPR2601b.dbc"]

        with self.assertRaises(SobreposicaoSIAError):
            self.ingerir()

        self.processar.assert_not_called()
        self.gravar.assert_not_called()
        self.espaco.assert_not_called()
        self.registrar.assert_not_called()

    def test_escolha_manual_processa_somente_origem_escolhida_e_audita(self):
        self.listar.return_value = ["PAPR2601a.dbc", "PAPR2601b.dbc"]
        self.processar.return_value = self.agregado(7, "PAPR2601b.dbc")
        justificativa = "Escolha sintetica documentada, sem acesso a arquivo real."

        resultado = self.ingerir(
            arquivos_escolhidos={"2026-01": "PAPR2601b.dbc"},
            justificativa_arquivos=justificativa,
        )

        self.processar.assert_called_once_with("PAPR2601b.dbc", {"410690": 4106902, "411370": 4113700})
        grade = self.gravar.call_args.args[0]
        self.assertEqual(grade.loc[grade["codigo_ibge"] == 4106902, "atendimentos"].iloc[0], 7)
        qualidade = resultado["qualidade"]["2026-01"]
        self.assertEqual(qualidade["arquivo"], "PAPR2601b.dbc")
        self.assertEqual(set(qualidade["alternativas"]), set(self.listar.return_value))
        self.assertEqual(resultado["auditoria_temporal"]["justificativa_selecao"], justificativa)

    def test_revisao_pendente_propaga_e_interrompe_lote_sem_log_de_sucesso(self):
        self.listar.return_value = ["PAPR2601.dbc", "PAPR2602.dbc"]
        erro = RevisaoSIAPendenteError(pd.DataFrame([{"acao": "revisado"}]))
        self.gravar.side_effect = erro
        segundo = self.agregado(8, "PAPR2602.dbc")
        segundo["ano_mes"] = "2026-02"
        self.processar.side_effect = [self.agregado(), segundo]

        with self.assertRaises(RevisaoSIAPendenteError) as contexto:
            self.ingerir(n_meses=2)

        self.assertIs(contexto.exception, erro)
        self.assertEqual(self.processar.call_count, 2)
        self.gravar.assert_called_once()
        self.registrar.assert_not_called()
        self.log.assert_not_called()
        self.contar.assert_not_called()

    def test_lote_de_varios_meses_e_enviado_uma_vez_apos_validacao(self):
        self.listar.return_value = ["PAPR2601.dbc", "PAPR2602.dbc"]
        segundo = self.agregado(8, "PAPR2602.dbc")
        segundo["ano_mes"] = "2026-02"
        self.processar.side_effect = [self.agregado(0), segundo]

        def gravar_lote(lote):
            self.assertEqual(self.processar.call_count, 2)
            self.registrar.assert_not_called()
            self.assertEqual(set(lote["ano_mes"]), {"2026-01", "2026-02"})
            self.assertEqual(len(lote), 4)
            self.assertEqual(int(lote["atendimentos"].isna().sum()), 2)
            return 2

        self.gravar.side_effect = gravar_lote
        resultado = self.ingerir(n_meses=2)
        self.gravar.assert_called_once()
        self.assertEqual(resultado["inseridas"], 2)

    def test_falha_no_segundo_arquivo_nao_envia_primeira_competencia_para_gravacao(self):
        self.listar.return_value = ["PAPR2601.dbc", "PAPR2602.dbc"]
        self.processar.side_effect = [self.agregado(), ValueError("Arquivo inválido")]
        with self.assertRaisesRegex(ValueError, "Arquivo inválido"):
            self.ingerir(n_meses=2)
        self.gravar.assert_not_called()
        self.registrar.assert_not_called()

    def test_escopo_explicito_e_limite_evitam_reprocessar_outros_meses(self):
        self.listar.return_value = ["PAPR2501.dbc", "PAPR2601.dbc", "PAPR2602.dbc"]
        resultado = self.ingerir(
            competencias_processar=["2026-01"], justificativa_escopo="Revisão direcionada",
            limite_arquivos=1,
        )
        self.processar.assert_called_once_with("PAPR2601.dbc", {"410690": 4106902, "411370": 4113700})
        self.assertEqual(resultado["competencias"], ["2026-01"])
        self.assertEqual(resultado["auditoria_temporal"]["escopo"], "explicito")
        self.assertEqual(resultado["auditoria_temporal"]["arquivos_planejados"], 1)

    def test_limite_de_arquivos_bloqueia_antes_de_processar_ou_gravar(self):
        self.listar.return_value = ["PAPR2601.dbc", "PAPR2602.dbc"]
        with self.assertRaisesRegex(ValueError, "limite_arquivos"):
            self.ingerir(n_meses=2, limite_arquivos=1)
        self.processar.assert_not_called()
        self.gravar.assert_not_called()
        self.espaco.assert_not_called()

    def test_lacuna_temporal_bloqueia_antes_de_processar(self):
        self.listar.return_value = ["PAPR2601.dbc", "PAPR2603.dbc"]

        with self.assertRaises(IntegridadeTemporalSIAError):
            self.ingerir(n_meses=2)

        self.processar.assert_not_called()
        self.gravar.assert_not_called()
        self.registrar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
