"""Regressões sintéticas do controlador e das rotas sem FastAPI/Oracle/rede.

O substituto do framework permite testar a fronteira de erros; não constitui
validação ASGI, build React ou comprovação de dados oficiais (VAL-01).
"""
from contextlib import ExitStack
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
from pandas.testing import assert_frame_equal

from src.api import dados
from src.tratamento.painel import PainelInvalidoError


CODIGOS = (4101002, 4102604)
MESES = ("2026-01", "2026-02", "2026-03")
RAIZ = Path(__file__).resolve().parents[1]


def fontes_sinteticas():
    linhas, indices = [], []
    for codigo in CODIGOS:
        atributos = dict(codigo_ibge=codigo, municipio=f"Sintético {codigo}",
                         lat=-25.0, lon=-52.0, populacao=1000,
                         pct_idosos=0.15, fisioterapeutas=1,
                         fisios_por_10k=10.0, simulado=False)
        for mes in MESES:
            linhas.append(dict(atributos, ano_mes=mes,
                               atendimentos=0 if mes == MESES[-1] else 100))
        indices.append(dict(atributos, demanda_3m=36.0, demanda_por_10k=360.0,
                            indice_vazio=50.0, prioridade="media",
                            mesorregiao="Sudoeste Paranaense"))
    previsoes = pd.DataFrame([
        dict(codigo_ibge=c, municipio=f"Sintético {c}", ano_mes="2026-04",
             previsto=12.5, previsto_baseline=10.0, simulado=False)
        for c in CODIGOS
    ])
    return pd.DataFrame(indices), previsoes, pd.DataFrame(linhas), "sintetico_teste"


class TestBoardSintetico(unittest.TestCase):
    def setUp(self):
        self.fontes = fontes_sinteticas()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.carregar = self.stack.enter_context(patch.object(
            dados, "carregar_fontes", return_value=self.fontes))
        self.metricas = self.stack.enter_context(patch.object(
            dados, "carregar_metricas", return_value={}))
        self.meta = self.stack.enter_context(patch.object(
            dados, "_meta_fontes_dados", return_value={}))

    def board(self, **criterios):
        parametros = dict(codigos_esperados=CODIGOS, minimo_municipios=2,
                          competencias_esperadas=MESES)
        parametros.update(criterios)
        return dados.montar_board(**parametros)

    def test_publica_zeros_observados_e_proporcao_sem_mutar_fontes(self):
        originais = [f.copy(deep=True) for f in self.fontes[:3]]
        board = self.board()
        self.assertEqual([s["atendimentos"] for s in board["sia"]], [100, 100, 0] * 2)
        self.assertEqual(board["municipios"][0]["pct_idosos"], 0.15)
        self.assertEqual(board["municipios"][0]["demanda_obs_3m"], 200)
        self.assertEqual(board["municipios"][0]["fisios_por_10k"], 10.0)
        for atual, original in zip(self.fontes[:3], originais):
            assert_frame_equal(atual, original)
        json.dumps(board, allow_nan=False)

    def test_nao_rotula_baixa_producao_como_preliminar_nem_remove_mes_zero(self):
        board = self.board()
        self.assertEqual(board["meta"]["preliminares"], [])
        self.assertEqual(board["meta"]["meses_obs_3"], list(MESES))
        self.assertEqual(board["meta"]["totais_mes"]["2026-03"], 0)

    def test_meses_validos_nao_comprovam_oficialidade(self):
        meta = self.board()["meta"]
        for campo in ("completude_oficial", "procedencia_oficial", "validacao_empirica"):
            self.assertEqual(meta[campo], "nao_verificada")
        self.assertTrue(meta["validacao_painel"]["valido"])

    def test_ausencia_nao_vira_zero_e_bloqueia_antes_de_ler_metricas_ou_logs(self):
        fontes = list(self.fontes)
        fontes[2] = fontes[2].drop(index=0)
        self.fontes = tuple(fontes)
        self.carregar.return_value = self.fontes
        with self.assertRaises(PainelInvalidoError) as contexto:
            self.board()
        self.assertTrue(contexto.exception.relatorio["pares_ausentes"])
        self.metricas.assert_not_called()
        self.meta.assert_not_called()

    def test_quantidades_invalidas_bloqueiam(self):
        for valor in (-1, 1.5, "invalido", None, float("inf")):
            with self.subTest(valor=valor):
                self.fontes[2]["atendimentos"] = self.fontes[2]["atendimentos"].astype(object)
                self.fontes[2].loc[0, "atendimentos"] = valor
                with self.assertRaises(PainelInvalidoError):
                    self.board()

    def test_duplicidade_sia_bloqueia_sem_somar(self):
        fontes = list(self.fontes)
        fontes[2] = pd.concat([fontes[2], fontes[2].iloc[[0]]], ignore_index=True)
        self.carregar.return_value = tuple(fontes)
        with self.assertRaises(PainelInvalidoError):
            self.board()

    def test_cadastro_nulo_bloqueia(self):
        self.fontes[2]["populacao"] = None
        with self.assertRaises(PainelInvalidoError):
            self.board()

    def test_idosos_superiores_a_um_bloqueiam(self):
        self.fontes[2]["pct_idosos"] = 15.0
        with self.assertRaises(PainelInvalidoError):
            self.board()

    def test_padrao_exige_as_36_competencias_do_contrato_eda(self):
        # Sem critérios explícitos, o board usa 2023-09..2026-08 (CSV da EDA).
        with self.assertRaises(PainelInvalidoError) as contexto:
            dados.montar_board()
        self.assertTrue(contexto.exception.relatorio["pares_ausentes"])

    def test_ausencia_declarada_permanece_nula_e_nao_entra_na_soma(self):
        painel = self.fontes[2]
        painel["atendimentos"] = painel["atendimentos"].astype(object)
        painel["status_dado"] = "observado"
        painel.loc[0, "atendimentos"] = None
        painel.loc[0, "status_dado"] = "sem_valor_exibido_tabnet"
        board = self.board()
        self.assertIsNone(board["sia"][0]["atendimentos"])
        self.assertEqual(board["sia"][0]["status_dado"], "sem_valor_exibido_tabnet")
        self.assertEqual(board["meta"]["totais_mes"]["2026-01"], 100)
        self.assertEqual(board["meta"]["disponibilidade_mes"]["2026-01"],
                         {"com_valor": 1, "sem_valor": 1, "municipios": 2})
        self.assertEqual(board["meta"]["ausencias_declaradas"], 1)
        primeiro = next(m for m in board["municipios"] if m["codigo_ibge"] == CODIGOS[0])
        self.assertIsNone(primeiro["demanda_obs_3m"])  # 3 meses incompletos: sem soma
        self.assertEqual(primeiro["competencias_sem_valor"], 1)
        json.dumps(board, allow_nan=False)

    def test_ausencia_sem_status_declarado_continua_bloqueando(self):
        painel = self.fontes[2]
        painel["atendimentos"] = painel["atendimentos"].astype(object)
        painel["status_dado"] = "observado"
        painel.loc[0, "atendimentos"] = None
        with self.assertRaises(PainelInvalidoError):
            self.board()

    def test_competencia_incompleta_fica_fora_dos_3_meses(self):
        meses = ("2026-06", "2026-07", "2026-08")
        for fonte in (self.fontes[2],):
            fonte["ano_mes"] = fonte["ano_mes"].map(dict(zip(MESES, meses)))
        self.fontes[1]["ano_mes"] = "2026-09"
        board = self.board(competencias_esperadas=meses)
        self.assertEqual(board["meta"]["competencia_incompleta"], "2026-08")
        self.assertEqual(board["meta"]["meses_obs_3"], ["2026-06", "2026-07"])

    def test_indicadores_publicam_unidade_periodo_e_fonte(self):
        meta = self.board()["meta"]
        for chave, ind in meta["indicadores"].items():
            with self.subTest(indicador=chave):
                self.assertTrue(ind["unidade"] and ind["periodo"] and ind["fonte"])
        self.assertIn("procedimentos aprovados", meta["indicadores"]["procedimentos"]["unidade"])
        self.assertTrue(meta["indice_experimental"])
        self.assertIn("não é classificação clínica", meta["aviso_indice"].lower())

    def test_nao_exige36_meses_nem_cria_meses_faltantes(self):
        fontes = list(self.fontes)
        fonte = fontes[2]
        fontes[2] = fonte.drop(index=fonte.index[fonte["ano_mes"] != MESES[0]])
        self.fontes = tuple(fontes)
        self.carregar.return_value = self.fontes
        board = self.board(competencias_esperadas=(MESES[0],))
        self.assertEqual(board["meta"]["meses"], [MESES[0]])
        self.assertEqual(board["meta"]["meses_demanda_observada"], 1)

    def test_mes_limite_explicitamente_ausente_bloqueia(self):
        with self.assertRaises(PainelInvalidoError):
            self.board(competencias_esperadas=(*MESES, "2026-04"))

    def test_indice_ausente_nao_recebe_demanda_zero(self):
        # Contrato EDA: município sem previsão válida fica sem índice (nulo).
        fontes = list(self.fontes)
        fontes[0] = fontes[0].drop(index=0)
        self.fontes = tuple(fontes)
        self.carregar.return_value = self.fontes
        board = self.board()
        sem = next(m for m in board["municipios"] if m["codigo_ibge"] == CODIGOS[0])
        self.assertIsNone(sem["indice_vazio"])
        self.assertIsNone(sem["demanda_3m"])
        self.assertEqual(sem["prioridade"], "sem_indice")
        self.assertEqual(board["meta"]["escopo"]["municipios_com_indice"], 1)

    def test_indice_fora_do_painel_bloqueia(self):
        fontes = list(self.fontes)
        fontes[0] = pd.concat([fontes[0], fontes[0].iloc[[0]].assign(codigo_ibge=4102752)],
                              ignore_index=True)
        self.carregar.return_value = tuple(fontes)
        with self.assertRaises(dados.DadosBoardInvalidosError):
            self.board()

    def test_indice_duplicado_bloqueia(self):
        fontes = list(self.fontes)
        fontes[0] = pd.concat([fontes[0], fontes[0].iloc[[0]]], ignore_index=True)
        self.carregar.return_value = tuple(fontes)
        with self.assertRaises(dados.DadosBoardInvalidosError):
            self.board()

    def test_taxa_obsoleta_no_indice_bloqueia_sem_recalcular(self):
        self.fontes[0].loc[0, "fisios_por_10k"] = 20.0
        with self.assertRaises(dados.DadosBoardInvalidosError) as contexto:
            self.board()
        self.assertIn("indice_fisios_por_10k_divergente", contexto.exception.relatorio)
        self.assertEqual(self.fontes[0].loc[0, "fisios_por_10k"], 20.0)

    def test_indice_idosos_divergente_bloqueia(self):
        self.fontes[0].loc[0, "pct_idosos"] = 15.0
        with self.assertRaises(dados.DadosBoardInvalidosError):
            self.board()

    def test_indicadores_invalidos_bloqueiam(self):
        for campo, valor in (("demanda_3m", -1), ("demanda_por_10k", float("nan")),
                             ("indice_vazio", 101), ("prioridade", "sem_classificacao")):
            with self.subTest(campo=campo):
                fontes = fontes_sinteticas()
                fontes[0][campo] = fontes[0][campo].astype(object)
                fontes[0].loc[0, campo] = valor
                self.carregar.return_value = fontes
                with self.assertRaises(dados.DadosBoardInvalidosError):
                    self.board()

    def test_flags_invalidas_ou_simuladas_bloqueiam_consumidores(self):
        for posicao in (0, 1):
            for valor in (True, 2, 0.5, None, "0"):
                with self.subTest(fonte=posicao, flag=valor):
                    fontes = fontes_sinteticas()
                    fontes[posicao]["simulado"] = fontes[posicao]["simulado"].astype(object)
                    fontes[posicao].loc[0, "simulado"] = valor
                    self.carregar.return_value = fontes
                    with self.assertRaises(dados.DadosBoardInvalidosError):
                        self.board()

    def test_previsoes_negativas_ausentes_ou_nao_finitas_bloqueiam(self):
        for valor in (-1, None, float("nan"), float("inf"), "12"):
            with self.subTest(valor=valor):
                fontes = fontes_sinteticas()
                fontes[1]["previsto"] = fontes[1]["previsto"].astype(object)
                fontes[1].loc[0, "previsto"] = valor
                self.carregar.return_value = fontes
                with self.assertRaises(dados.DadosBoardInvalidosError):
                    self.board()

    def test_previsao_duplicada_bloqueia(self):
        fontes = list(self.fontes)
        fontes[1] = pd.concat([fontes[1], fontes[1].iloc[[0]]], ignore_index=True)
        self.carregar.return_value = tuple(fontes)
        with self.assertRaises(dados.DadosBoardInvalidosError):
            self.board()

    def test_previsao_com_competencia_invalida_bloqueia(self):
        self.fontes[1].loc[0, "ano_mes"] = "2026-13"
        with self.assertRaises(dados.DadosBoardInvalidosError):
            self.board()

    def test_predicoes_vazias_sao_declaradas_sem_inventar_previsto(self):
        fontes = list(self.fontes)
        fontes[1] = fontes[1].iloc[0:0]
        self.carregar.return_value = tuple(fontes)
        board = self.board()
        self.assertFalse(board["meta"]["predicoes_disponiveis"])
        self.assertEqual(board["predicoes"], [])

    def test_baseline_opcional_nulo_permanece_nulo_sem_bloquear_previsao(self):
        self.fontes[1].loc[0, "previsto_baseline"] = float("nan")
        board = self.board()
        self.assertIsNone(board["predicoes"][0]["previsto_baseline"])
        self.assertEqual(board["predicoes"][0]["previsto"], 12.5)

    def test_json_substitui_nulo_por_null_sem_transformar_em_zero(self):
        registros = dados._df_records(pd.DataFrame({"valor": [float("nan"), 0.0]}))
        self.assertEqual(registros, [{"valor": None}, {"valor": 0.0}])
        json.dumps(registros, allow_nan=False)


class TestFronteiraOracleFalsa(unittest.TestCase):
    def test_leituras_pedem_flags_brutas_e_catalogo_pr_sem_exigir_municipios_br(self):
        indice, pred, painel, _ = fontes_sinteticas()
        fora_pr = painel.iloc[[0]].assign(codigo_ibge=3550308)
        cadastro = pd.DataFrame({"codigo_ibge": [*CODIGOS, 3550308],
                                  "simulado": [0, 0, 0]})
        modulo = types.ModuleType("src.db.persistencia")
        modulo.ler_indice = Mock(return_value=indice)
        modulo.ler_predicoes = Mock(return_value=pred)
        modulo.ler_painel = Mock(return_value=pd.concat([painel, fora_pr]))
        modulo.ler_municipios = Mock(return_value=cadastro)
        with patch.dict(sys.modules, {"src.db.persistencia": modulo}):
            _, _, saida, origem = dados._ler_oracle()
        self.assertEqual(origem, "oracle")
        self.assertEqual(set(saida.codigo_ibge), set(CODIGOS))
        self.assertEqual(set(saida.attrs["codigos_cadastro"]), set(CODIGOS))
        for leitor in (modulo.ler_indice, modulo.ler_predicoes, modulo.ler_municipios):
            leitor.assert_called_once_with(preservar_flags=True)
        modulo.ler_painel.assert_called_once_with()

    def test_codigo_invalido_na_fonte_nao_e_filtrado_silenciosamente(self):
        with self.assertRaises(dados.DadosBoardInvalidosError):
            dados._recorte_pr(pd.DataFrame({"codigo_ibge": ["invalido"]}))

    def test_cadastro_simulado_ou_flag_invalida_bloqueia(self):
        indice, pred, painel, _ = fontes_sinteticas()
        for flag in (True, None, 0.5, 2, "0"):
            with self.subTest(flag=flag):
                cadastro = pd.DataFrame({"codigo_ibge": CODIGOS,
                                          "simulado": pd.Series([flag, 0], dtype=object)})
                modulo = types.ModuleType("src.db.persistencia")
                modulo.ler_indice = Mock(return_value=indice)
                modulo.ler_predicoes = Mock(return_value=pred)
                modulo.ler_painel = Mock(return_value=painel)
                modulo.ler_municipios = Mock(return_value=cadastro)
                with patch.dict(sys.modules, {"src.db.persistencia": modulo}):
                    with self.assertRaises(dados.DadosBoardInvalidosError):
                        dados._ler_oracle()

    def test_catalogo_cadastral_identifica_municipio_ausente_do_sia(self):
        indice, pred, painel, origem = fontes_sinteticas()
        painel.attrs["codigos_cadastro"] = (*CODIGOS, 4102752)
        with patch.object(dados, "carregar_fontes", return_value=(indice, pred, painel, origem)):
            with self.assertRaises(PainelInvalidoError) as contexto:
                dados.montar_board(codigos_esperados=painel.attrs["codigos_cadastro"],
                                   competencias_esperadas=MESES, minimo_municipios=2)
        self.assertEqual(contexto.exception.relatorio["municipios_ausentes"], (4102752,))

    def test_escopo_padrao_publica_municipio_do_cadastro_fora_da_serie(self):
        indice, pred, painel, origem = fontes_sinteticas()
        painel.attrs["codigos_cadastro"] = (*CODIGOS, 4108106)
        painel.attrs["cadastro_pr"] = pd.DataFrame({"codigo_ibge": [*CODIGOS, 4108106],
                                                    "municipio": ["A", "B", "Flórida"]})
        with patch.object(dados, "carregar_fontes", return_value=(indice, pred, painel, origem)), \
                patch.object(dados, "carregar_metricas", return_value={}), \
                patch.object(dados, "_meta_fontes_dados", return_value={}):
            board = dados.montar_board(competencias_esperadas=MESES)
        self.assertEqual(board["meta"]["escopo"]["municipios_serie"], 2)
        self.assertEqual(board["meta"]["escopo"]["municipios_cadastro_pr"], 3)
        self.assertEqual([f["codigo_ibge"] for f in board["meta"]["escopo"]["fora_da_serie"]], [4108106])

    def test_metadados_usam_select_sem_publicar_texto_livre_do_log(self):
        modulo = types.ModuleType("src.db.persistencia")
        cursor, conexao = MagicMock(), MagicMock()
        modulo.conectar = MagicMock()
        modulo.conectar.return_value.__enter__.return_value = conexao
        conexao.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchone.return_value = (datetime(2026, 1, 10, 12, 30),)
        with patch.dict(sys.modules, {"src.db.persistencia": modulo}):
            meta = dados._meta_fontes_dados(list(MESES))
        sql = cursor.execute.call_args.args[0].strip().upper()
        self.assertTrue(sql.startswith("SELECT"))
        self.assertNotIn("OBSERVACAO", sql)
        self.assertEqual(meta["cnes_ingestao_em"], "10/01/2026 12:30")
        conexao.commit.assert_not_called()
        cursor.executemany.assert_not_called()

    def test_snapshot_nao_e_usado_como_fallback(self):
        with patch.object(dados, "_ler_oracle", side_effect=RuntimeError("teste")):
            with self.assertRaises(RuntimeError):
                dados.carregar_fontes(preferir_snapshot=True)


class HTTPExceptionFalsa(Exception):
    def __init__(self, *, status_code, detail):
        self.status_code, self.detail = status_code, detail


class FrameworkFalso:
    def __init__(self, **kwargs):
        self.rotas = {}

    def get(self, caminho):
        def registrar(funcao):
            self.rotas[caminho] = funcao
            return funcao
        return registrar

    def add_middleware(self, *args, **kwargs):
        pass


class TestRotasComFrameworkSubstituido(unittest.TestCase):
    def setUp(self):
        modulos = {}
        for nome in ("fastapi", "fastapi.middleware", "fastapi.middleware.cors", "fastapi.staticfiles",
                     "starlette", "starlette.exceptions"):
            modulos[nome] = types.ModuleType(nome)
        modulos["fastapi"].FastAPI = FrameworkFalso
        modulos["fastapi"].HTTPException = HTTPExceptionFalsa
        modulos["fastapi.middleware.cors"].CORSMiddleware = object
        modulos["fastapi.staticfiles"].StaticFiles = object
        modulos["starlette.exceptions"].HTTPException = HTTPExceptionFalsa
        spec = importlib.util.spec_from_file_location("api_app_sintetica", RAIZ / "src/api/app.py")
        self.modulo = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modulos), patch.dict("os.environ", {"WEB_DIST": ""}):
            spec.loader.exec_module(self.modulo)

    def test_health_nao_le_dados(self):
        with patch.object(self.modulo, "montar_board") as montar:
            self.assertTrue(self.modulo.health()["ok"])
        montar.assert_not_called()

    def test_rotas_oficiais_permanecem_registradas(self):
        self.assertEqual(set(self.modulo.app.rotas), {"/api/health", "/api/board"})

    def test_falha_inesperada_nao_publica_texto_bruto(self):
        with patch.object(self.modulo, "montar_board", side_effect=RuntimeError("segredo_sintetico")):
            with self.assertRaises(HTTPExceptionFalsa) as contexto:
                self.modulo.board()
        self.assertEqual(contexto.exception.status_code, 500)
        self.assertNotIn("segredo_sintetico", str(contexto.exception.detail))
        self.assertEqual(contexto.exception.detail["codigo"], "erro_interno")

    def test_dados_bloqueados_entregam_diagnostico_sem_publicar_board(self):
        erro = PainelInvalidoError({"valido": False, "pares_ausentes": {4101002: ("2026-01",)}})
        with patch.object(self.modulo, "montar_board", side_effect=erro):
            with self.assertRaises(HTTPExceptionFalsa) as contexto:
                self.modulo.board()
        self.assertEqual(contexto.exception.detail["codigo"], "dados_bloqueados")
        self.assertNotIn("diagnostico", contexto.exception.detail)
    def test_board_valido_e_devolvido_sem_transformacoes(self):
        payload = {"teste": True}
        with patch.object(self.modulo, "montar_board", return_value=payload):
            self.assertIs(self.modulo.board(), payload)


class TestContratoReactEImportacao(unittest.TestCase):
    def test_react_formata_proporcao_so_na_apresentacao(self):
        util = (RAIZ / "web/src/utils.ts").read_text(encoding="utf-8")
        detalhe = (RAIZ / "web/src/components/MunDetail.tsx").read_text(encoding="utf-8")
        self.assertIn("fmtNum(valor * 100, 1)", util)
        self.assertIn("valor < 0 || valor > 1", util)
        self.assertIn("fmtProporcao(m.pct_idosos)", detalhe)
        self.assertNotIn("m.pct_idosos =", detalhe)

    def test_react_exibe_taxa_armazenada_sem_substituir(self):
        texto = (RAIZ / "web/src/components/MunDetail.tsx").read_text(encoding="utf-8")
        self.assertIn("Number(m.fisios_por_10k)", texto)
        self.assertNotIn("fisiosPor10k(", texto)

    def test_api_nao_importa_configuracao_que_le_env(self):
        texto = (RAIZ / "src/api/dados.py").read_text(encoding="utf-8")
        self.assertNotIn("from src.caminhos import", texto)
        self.assertNotIn("load_dotenv", texto)


if __name__ == "__main__":
    unittest.main()
