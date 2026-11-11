"""Regressões da integração: 36 competências sintéticas, sem I/O externo.

Os imports de configuração, banco, disco e IBGE são substituídos antes de
carregar a orquestração. Nenhum download, ingestão real ou Oracle é executado.
"""
from collections import Counter
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd

from src.db.sia_revisao import RevisaoSIAPendenteError
from src.ingestao import datasus_pr
from src.ingestao.mesorregioes_pr_map import CONTAGEM_POR_MESO, MESORREGIAO_POR_CODIGO
from src.ingestao.recorte import CODIGOS_SUDOESTE
from src.ingestao.sia_planejamento import IntegridadeTemporalSIAError, SobreposicaoSIAError
from src.ingestao.sia_qualidade import (
    SIAInvalidoError,
    competencia_do_nome_sia,
    resumir_registros_sia,
)


class TestLoteSintetico36Meses(unittest.TestCase):
    codigos = [4106902, 4113700]
    meses = tuple(pd.date_range("2023-11-01", periods=36, freq="MS").strftime("%Y-%m"))
    nomes = tuple(f"PAPR{mes[2:4]}{mes[5:]}.dbc" for mes in meses)

    @classmethod
    def setUpClass(cls):
        caminho = Path(__file__).resolve().parents[1] / "src" / "ingestao" / "baixar.py"
        spec = importlib.util.spec_from_file_location("_baixar_integracao36_sintetico", caminho)
        cls.baixar = importlib.util.module_from_spec(spec)
        proibido = Mock(side_effect=AssertionError("I/O externo proibido no teste"))
        falsos = {
            "src.caminhos": SimpleNamespace(SIA_MESES=36, garantir_pastas=proibido),
            "src.db.conexao": SimpleNamespace(conectar=proibido),
            "src.db.criar_schema": SimpleNamespace(garantir_schema=proibido),
            "src.db.persistencia": SimpleNamespace(
                contar_municipios=proibido, contar_sia=proibido,
                gravar_municipios=proibido, gravar_sia=proibido, registrar_log=proibido,
            ),
            "src.ingestao.disco": SimpleNamespace(
                aguardar_espaco=proibido, garantir_log=proibido,
                limpar_lixo_reabmap=proibido, livre_gb=proibido,
                melhor_temp_dir=proibido,
            ),
            "src.ingestao.http_ibge": SimpleNamespace(cadastro_oficial=proibido),
            "src.ingestao.recorte": SimpleNamespace(
                TOTAL_MUNICIPIOS_PR=399, aplicar_recorte=proibido,
                descricao_recorte=proibido, mesorregioes_pr=proibido, recorte_atual=proibido,
            ),
            "dotenv": SimpleNamespace(load_dotenv=proibido),
        }
        with patch.dict(sys.modules, falsos):
            spec.loader.exec_module(cls.baixar)

    def agregado(self, nome, mapa, quantidade=0):
        competencia = competencia_do_nome_sia(nome)
        resumo = resumir_registros_sia(
            [{"proc": "0302050019", "qtd": quantidade, "mun": "410690",
              "cmp": competencia.replace("-", "")}],
            mapa, competencia_arquivo=competencia, nome_arquivo=nome,
            campo_procedimento="proc", campo_quantidade="qtd",
            campo_municipio="mun", campo_competencia="cmp",
        )
        resultado = pd.DataFrame(resumo.linhas)
        resultado["simulado"] = False
        resultado.attrs = {"arquivo": nome, "auditoria_sia": resumo.contadores}
        return resultado

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.listar = stack.enter_context(patch.object(self.baixar, "_listar", return_value=list(self.nomes)))
        self.processar = stack.enter_context(patch.object(self.baixar, "processar_sia_arquivo", side_effect=self.agregado))
        self.gravar = stack.enter_context(patch.object(self.baixar, "gravar_sia", return_value=36))
        self.registrar = stack.enter_context(patch.object(self.baixar, "registrar_log"))
        self.log = stack.enter_context(patch.object(self.baixar, "_log"))
        stack.enter_context(patch.object(self.baixar, "contar_sia", return_value=36))
        stack.enter_context(patch.object(self.baixar, "limpar_lixo_reabmap"))
        stack.enter_context(patch.object(self.baixar, "aguardar_espaco", return_value=20.0))
        stack.enter_context(patch.object(self.baixar, "livre_gb", return_value=20.0))
        stack.enter_context(patch.object(self.baixar, "melhor_temp_dir", return_value=Path("temp_sintetico36")))
        stack.enter_context(patch.object(self.baixar, "recorte_atual", side_effect=AssertionError("Configuração real proibida")))

    def ingerir(self, **opcoes):
        return self.baixar._ingerir_sia(self.codigos, 36, rotulo="36 meses sinteticos", **opcoes)

    def test_36_meses_preservam_zero_ausencias_e_linhagem_em_lote_unico(self):
        def gravar(lote):
            self.assertEqual(self.processar.call_count, 36)
            self.registrar.assert_not_called()
            return 36

        self.gravar.side_effect = gravar
        resultado = self.ingerir()
        self.gravar.assert_called_once()
        lote = self.gravar.call_args.args[0]
        self.assertEqual(len(lote), 72)
        self.assertFalse(lote.duplicated(["codigo_ibge", "ano_mes"]).any())
        observadas = lote[lote["codigo_ibge"].eq(self.codigos[0])]
        ausentes = lote[lote["codigo_ibge"].eq(self.codigos[1])]
        self.assertTrue(observadas["atendimentos"].eq(0).all())
        self.assertTrue(observadas["qualidade"].eq("observado").all())
        self.assertTrue(ausentes["atendimentos"].isna().all())
        self.assertTrue(ausentes["qualidade"].eq("ausente").all())
        self.assertEqual(tuple(resultado["competencias"]), self.meses)
        self.assertEqual(resultado["completude_oficial"], "nao_verificada")
        self.assertEqual(resultado["auditoria_temporal"]["arquivos_planejados"], 36)
        self.assertEqual(resultado["auditoria_municipal"][self.codigos[1]]["lacunas"], self.meses)
        for mes, nome in zip(self.meses, self.nomes):
            qualidade = resultado["qualidade"][mes]
            self.assertEqual((qualidade["observados"], qualidade["ausentes"]), (1, 1))
            self.assertEqual(qualidade["arquivo"], nome)
            self.assertEqual(qualidade["registros"]["zeros_observados"], 1)
            self.assertTrue(lote[lote["ano_mes"].eq(mes)]["fonte"].str.contains(nome, regex=False).all())

    def test_falha_no_ultimo_mes_nao_publica_35_meses_anteriores(self):
        def processar(nome, mapa):
            if nome == self.nomes[-1]:
                raise ValueError("Falha sintetica no ultimo mes")
            return self.agregado(nome, mapa)

        self.processar.side_effect = processar
        with self.assertRaisesRegex(ValueError, "ultimo mes"):
            self.ingerir()
        self.assertEqual(self.processar.call_count, 36)
        self.gravar.assert_not_called()
        self.registrar.assert_not_called()

    def test_quantidade_invalida_no_ultimo_mes_bloqueia_lote_inteiro(self):
        def processar(nome, mapa):
            return self.agregado(nome, mapa, quantidade=-1 if nome == self.nomes[-1] else 0)

        self.processar.side_effect = processar
        with self.assertRaises(SIAInvalidoError):
            self.ingerir()
        self.assertEqual(self.processar.call_count, 36)
        self.gravar.assert_not_called()
        self.registrar.assert_not_called()

    def test_revisao_em_lote36_e_propagada_sem_log_de_publicacao(self):
        self.gravar.side_effect = RevisaoSIAPendenteError(pd.DataFrame([{"acao": "revisado"}]))
        with self.assertRaises(RevisaoSIAPendenteError):
            self.ingerir()
        self.gravar.assert_called_once()
        self.assertEqual(self.processar.call_count, 36)
        self.registrar.assert_not_called()

    def test_35_meses_nao_sao_apresentados_como_historico36(self):
        self.listar.return_value = list(self.nomes[:-1])
        with self.assertRaises(IntegridadeTemporalSIAError) as contexto:
            self.ingerir()
        self.assertEqual(contexto.exception.auditoria["disponiveis"], 35)
        self.processar.assert_not_called()
        self.gravar.assert_not_called()

    def test_lacuna_interna_na_janela36_bloqueia_antes_de_processar(self):
        self.listar.return_value = ["PAPR2310.dbc", *self.nomes[:18], *self.nomes[19:]]
        with self.assertRaises(IntegridadeTemporalSIAError) as contexto:
            self.ingerir()
        self.assertEqual(contexto.exception.auditoria["lacunas"], (self.meses[18],))
        self.processar.assert_not_called()
        self.gravar.assert_not_called()

    def test_partes_ou_revisoes_de_uma_competencia_nao_sao_somadas(self):
        self.listar.return_value = [*self.nomes, self.nomes[18].replace(".dbc", "a.dbc")]
        with self.assertRaises(SobreposicaoSIAError):
            self.ingerir()
        self.processar.assert_not_called()
        self.gravar.assert_not_called()

    def test_revisao_direcionada_nao_reprocessa_outras_35_competencias(self):
        mes = self.meses[0]
        opcoes = dict(competencias_processar=[mes], justificativa_escopo="Revisão sintética direcionada", limite_arquivos=1)
        self.gravar.return_value = 0
        primeiro = self.ingerir(**opcoes)
        segundo = self.ingerir(**opcoes)
        self.assertEqual(self.processar.call_count, 2)
        self.assertEqual(self.gravar.call_count, 2)
        self.assertEqual(primeiro["competencias"], [mes])
        self.assertEqual(segundo["inseridas"], 0)
        pd.testing.assert_frame_equal(self.gravar.call_args_list[0].args[0], self.gravar.call_args_list[1].args[0])


class TestSemanticaCamposOficiais(unittest.TestCase):
    def agregar(self, registro, campos=None):
        tabela = MagicMock()
        tabela.field_names = campos or list(registro)
        tabela.__iter__.return_value = iter([registro])
        with patch.dict(sys.modules, {"dbfread": SimpleNamespace(DBF=Mock(return_value=tabela))}):
            return datasus_pr._agregar_sia_streaming(
                Path("arquivo_sintetico.dbf"), "PAPR2610.dbc", {"410690": 4106902, "411370": 4113700},
            )

    def registro(self, **alteracoes):
        return {"PA_PROC_ID": "0302050019", "PA_QTDAPR": 3, "PA_QTDPRO": 999,
                "PA_MUNPCN": "410690", "PA_UFMUN": "411370", "PA_CMP": "202610", **alteracoes}

    def test_producao_aprovada_e_residencia_prevalecem_sobre_outros_campos(self):
        resultado = self.agregar(self.registro())
        self.assertEqual(resultado[["codigo_ibge", "atendimentos"]].to_dict("records"), [
            {"codigo_ibge": 4106902, "atendimentos": 3},
        ])
        self.assertIn("qtd=PA_QTDAPR", resultado.iloc[0]["fonte"])
        self.assertIn("mun=PA_MUNPCN", resultado.iloc[0]["fonte"])

    def test_ausencia_de_quantidade_aprovada_nao_usa_apresentada(self):
        for valor in (None, "", "invalida", -1):
            with self.subTest(valor=valor), self.assertRaises(SIAInvalidoError):
                self.agregar(self.registro(PA_QTDAPR=valor))

    def test_ausencia_de_residencia_nao_usa_municipio_do_atendimento(self):
        for valor in (None, "", "invalido"):
            with self.subTest(valor=valor), self.assertRaises(SIAInvalidoError):
                self.agregar(self.registro(PA_MUNPCN=valor))

    def test_coluna_alternativa_nao_substitui_campo_essencial_ausente(self):
        registro = self.registro()
        for campo in ("PA_QTDAPR", "PA_MUNPCN"):
            with self.subTest(campo=campo), self.assertRaises(RuntimeError):
                self.agregar(registro, campos=[c for c in registro if c != campo])


class TestCatalogoMesorregioesIntegrado(unittest.TestCase):
    def test_catalogo_estatico_tem_399_codigos_e_contagens_internamente_consistentes(self):
        self.assertEqual(len(MESORREGIAO_POR_CODIGO), 399)
        self.assertEqual(Counter(MESORREGIAO_POR_CODIGO.values()), CONTAGEM_POR_MESO)
        self.assertTrue(all(str(codigo).startswith("41") and len(str(codigo)) == 7
                            for codigo in MESORREGIAO_POR_CODIGO))

    def test_sudoeste_preserva_catalogo_auditado_de_37_municipios(self):
        sudoeste = {codigo for codigo, meso in MESORREGIAO_POR_CODIGO.items()
                    if meso == "Sudoeste Paranaense"}
        self.assertEqual(sudoeste, CODIGOS_SUDOESTE)
        self.assertEqual(len(sudoeste), 37)


if __name__ == "__main__":
    unittest.main()
