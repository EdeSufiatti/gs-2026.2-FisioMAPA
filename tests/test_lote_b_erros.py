"""Regressões do Lote B: driver substituído, ASGI em memória e fallbacks locais."""
import asyncio
import importlib
import json
import logging
from types import SimpleNamespace
from unittest.mock import Mock

import dotenv
import oracledb
import pytest
from fastapi import HTTPException
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.api import dados
from src.db import conexao

MARCADOR = "SEGREDO_SINTETICO_NAO_PUBLICAR"


def erro_oracle(codigo=None, *, classe=oracledb.DatabaseError, recuperavel=False):
    detalhe = SimpleNamespace(message=MARCADOR, isrecoverable=recuperavel)
    if codigo is not None:
        detalhe.full_code = codigo
    return classe(detalhe)


@pytest.fixture(autouse=True)
def impedir_acesso_real(monkeypatch):
    conectar = Mock(side_effect=AssertionError("Oracle real proibido neste teste"))
    monkeypatch.setattr(oracledb, "connect", conectar)
    monkeypatch.setattr(dotenv, "load_dotenv", Mock(return_value=False))
    monkeypatch.setattr(conexao, "load_dotenv", Mock(return_value=False))
    monkeypatch.setattr(conexao.time, "sleep", Mock())
    monkeypatch.setenv("ORACLE_USER", "usuario_sintetico")
    monkeypatch.setenv("ORACLE_PASSWORD", "senha_sintetica")
    monkeypatch.setenv("WEB_DIST", "")
    yield conectar


def test_politica_corresponde_aos_estados_documentados():
    assert conexao.CODIGOS_RETRY == {"ORA-01033", "ORA-01034", "ORA-01090"}


@pytest.mark.parametrize("codigo", sorted(conexao.CODIGOS_RETRY))
def test_transitorio_seguido_de_sucesso(codigo, monkeypatch):
    resultado = object()
    driver = Mock(side_effect=[erro_oracle(codigo), resultado])
    monkeypatch.setattr(oracledb, "connect", driver)
    assert conexao.conectar() is resultado
    assert driver.call_count == 2
    conexao.time.sleep.assert_called_once_with(8.0)


@pytest.mark.parametrize("codigo", [
    "ORA-01017", "ORA-28000", "ORA-28001", "ORA-12514", "ORA-12541",
    "DPY-6001", "DPY-6002", "DPY-6005", "DPY-6006", "ORA-77777", None,
])
def test_permanente_ambiguo_ou_desconhecido_sem_retry(codigo, monkeypatch):
    erro = erro_oracle(codigo, recuperavel=True)
    driver = Mock(side_effect=erro)
    monkeypatch.setattr(oracledb, "connect", driver)
    with pytest.raises(oracledb.Error) as capturada:
        conexao.conectar()
    assert capturada.value is erro
    driver.assert_called_once()
    conexao.time.sleep.assert_not_called()


@pytest.mark.parametrize("erro", [TypeError(MARCADOR), ValueError(MARCADOR), RuntimeError(MARCADOR)])
def test_programacao_nao_e_repetida(erro, monkeypatch):
    driver = Mock(side_effect=erro)
    monkeypatch.setattr(oracledb, "connect", driver)
    with pytest.raises(type(erro)) as capturada:
        conexao.conectar()
    assert capturada.value is erro
    driver.assert_called_once()
    conexao.time.sleep.assert_not_called()


def test_programming_error_nao_e_transitorio_por_codigo(monkeypatch):
    erro = erro_oracle("ORA-01033", classe=oracledb.ProgrammingError)
    driver = Mock(side_effect=erro)
    monkeypatch.setattr(oracledb, "connect", driver)
    with pytest.raises(oracledb.ProgrammingError):
        conexao.conectar()
    driver.assert_called_once()
    conexao.time.sleep.assert_not_called()


@pytest.mark.parametrize("tentativas,espera", [(1, 0), (3, 0.25), (5, 8.0), (0, 1)])
def test_esgotamento_preserva_ultima_excecao(tentativas, espera, monkeypatch):
    limite = max(1, tentativas)
    erros = [erro_oracle("ORA-01034") for _ in range(limite)]
    driver = Mock(side_effect=erros)
    monkeypatch.setattr(oracledb, "connect", driver)
    with pytest.raises(oracledb.Error) as capturada:
        conexao.conectar(tentativas, espera)
    assert capturada.value is erros[-1]
    assert driver.call_count == limite
    assert conexao.time.sleep.call_count == limite - 1
    assert all(c.args == (espera,) for c in conexao.time.sleep.call_args_list)


def test_configuracao_ausente_preserva_hierarquia(monkeypatch, impedir_acesso_real):
    monkeypatch.delenv("ORACLE_PASSWORD")
    with pytest.raises(conexao.ConfiguracaoOracleError) as capturada:
        conexao.conectar()
    assert isinstance(capturada.value, RuntimeError)
    impedir_acesso_real.assert_not_called()
    conexao.time.sleep.assert_not_called()


def test_codigo_estruturado_sem_interpretar_mensagem():
    assert conexao.codigo_oracle(oracledb.DatabaseError("ORA-01033 " + MARCADOR)) == "desconhecido"
    assert conexao.codigo_oracle(oracledb.DatabaseError(SimpleNamespace(code=1033))) == "ORA-01033"
    assert conexao.codigo_oracle(oracledb.DatabaseError(SimpleNamespace(code=True))) == "desconhecido"
    assert conexao.codigo_oracle(erro_oracle("ORA-01033 " + MARCADOR)) == "desconhecido"


def test_logging_retry_e_falha_sanitizado(monkeypatch, caplog):
    caplog.set_level(logging.WARNING, logger=conexao.__name__)
    monkeypatch.setattr(oracledb, "connect", Mock(side_effect=erro_oracle("ORA-01033")))
    with pytest.raises(oracledb.Error):
        conexao.conectar(2, 0.5)
    registros = [r for r in caplog.records if r.name == conexao.__name__]
    assert [r.levelno for r in registros] == [logging.WARNING, logging.ERROR]
    assert "evento=oracle_retry" in registros[0].getMessage()
    assert "recuperavel=nao" in registros[0].getMessage()
    assert "tentativa=1 limite=2 espera_s=0.5" in registros[0].getMessage()
    assert "tentativa=2 limite=2" in registros[1].getMessage()
    for segredo in (MARCADOR, "usuario_sintetico", "senha_sintetica"):
        assert segredo not in caplog.text
    assert all(r.exc_info is None for r in registros)


async def _get_asgi(app, path):
    mensagens = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(mensagem):
        mensagens.append(mensagem)

    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
             "method": "GET", "scheme": "http", "path": path, "raw_path": path.encode(),
             "query_string": b"", "root_path": "", "headers": [(b"host", b"testserver")],
             "client": ("127.0.0.1", 1234), "server": ("testserver", 80)}
    await app(scope, receive, send)
    inicio = next(m for m in mensagens if m["type"] == "http.response.start")
    corpo = b"".join(m.get("body", b"") for m in mensagens if m["type"] == "http.response.body")
    return inicio["status"], dict(inicio["headers"]), json.loads(corpo)


@pytest.mark.parametrize("origem,status,codigo", [
    ("painel", 503, "dados_bloqueados"), ("consumidor", 503, "dados_bloqueados"),
    ("configuracao", 503, "fonte_indisponivel"), ("autenticacao", 503, "fonte_indisponivel"),
    ("conexao", 503, "fonte_indisponivel"), ("inesperado", 500, "erro_interno"),
    ("driver_desconhecido", 500, "erro_interno"), ("programacao", 500, "erro_interno"),
])
def test_contratos_http_reais(origem, status, codigo, monkeypatch, caplog, impedir_acesso_real):
    modulo = importlib.import_module("src.api.app")
    erros = {
        "painel": modulo.PainelInvalidoError({"motivo": MARCADOR}),
        "consumidor": modulo.DadosBoardInvalidosError({"motivo": MARCADOR}),
        "configuracao": conexao.ConfiguracaoOracleError(MARCADOR),
        "autenticacao": erro_oracle("ORA-01017"), "conexao": erro_oracle("DPY-6005"),
        "inesperado": RuntimeError(MARCADOR), "driver_desconhecido": erro_oracle("ORA-77777"),
        "programacao": erro_oracle("ORA-01033", classe=oracledb.ProgrammingError),
    }
    monkeypatch.setattr(modulo, "montar_board", Mock(side_effect=erros[origem]))
    obtido, headers, corpo = asyncio.run(_get_asgi(modulo.app, "/api/board"))
    assert obtido == status
    assert headers[b"content-type"] == b"application/json"
    assert set(corpo) == {"detail"}
    assert set(corpo["detail"]) == {"codigo", "mensagem"}
    assert corpo["detail"]["codigo"] == codigo
    assert isinstance(corpo["detail"]["mensagem"], str)
    assert MARCADOR not in json.dumps(corpo) + caplog.text
    assert all(r.exc_info is None for r in caplog.records if r.name == modulo.__name__)
    impedir_acesso_real.assert_not_called()


@pytest.mark.parametrize("classe", [HTTPException, StarletteHTTPException])
def test_http_intencional_preserva_status_detail_headers(classe, monkeypatch):
    modulo = importlib.import_module("src.api.app")
    detail = {"codigo": "limite", "mensagem": "Tente depois."}
    erro = classe(429, detail=detail, headers={"Retry-After": "7"})
    monkeypatch.setattr(modulo, "montar_board", Mock(side_effect=erro))
    status, headers, corpo = asyncio.run(_get_asgi(modulo.app, "/api/board"))
    assert (status, corpo) == (429, {"detail": detail})
    assert headers[b"retry-after"] == b"7"


def test_health_e_sucesso_preservados(monkeypatch, impedir_acesso_real):
    modulo = importlib.import_module("src.api.app")
    payload = {"meta": {"origem": "sintetico"}, "metricas": {}, "municipios": [], "sia": [], "predicoes": []}
    montar = Mock(return_value=payload)
    monkeypatch.setattr(modulo, "montar_board", montar)
    status, headers, corpo = asyncio.run(_get_asgi(modulo.app, "/api/health"))
    assert status == 200 and headers[b"content-type"] == b"application/json"
    assert corpo == {"ok": True, "produto": "FisioMAPA"}
    montar.assert_not_called()
    status, headers, corpo = asyncio.run(_get_asgi(modulo.app, "/api/board"))
    assert status == 200 and headers[b"content-type"] == b"application/json"
    assert corpo == payload
    impedir_acesso_real.assert_not_called()


def test_fonte_ja_registrada_nao_duplica_evento(monkeypatch, caplog):
    modulo = importlib.import_module("src.api.app")
    erro = conexao.ConfiguracaoOracleError(MARCADOR)
    erro._fisiomapa_log_registrado = True
    monkeypatch.setattr(modulo, "montar_board", Mock(side_effect=erro))
    assert asyncio.run(_get_asgi(modulo.app, "/api/board"))[0] == 503
    assert not [r for r in caplog.records if r.name == modulo.__name__]


def test_metadados_opcionais_preservam_fallback(monkeypatch, caplog):
    persistencia = importlib.import_module("src.db.persistencia")
    monkeypatch.setattr(persistencia, "conectar", Mock(side_effect=RuntimeError(MARCADOR)))
    meta = dados._meta_fontes_dados(["2026-01"])
    assert meta["cnes_ingestao_em"] == meta["cnes_ingestao_obs"] == ""
    assert "metadados_cnes_indisponiveis" in caplog.text
    assert MARCADOR not in caplog.text


@pytest.mark.parametrize("conteudo", [None, "{" + MARCADOR])
def test_metricas_opcionais_preservam_fallback(conteudo, tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("MODELS_DIR", str(tmp_path))
    if conteudo is not None:
        (tmp_path / "metricas.json").write_text(conteudo, encoding="utf-8")
    assert dados.carregar_metricas() == {}
    assert "metricas_indisponiveis" in caplog.text
    assert MARCADOR not in caplog.text


def test_metricas_erro_de_leitura_sem_mensagem_bruta(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("MODELS_DIR", str(tmp_path))
    (tmp_path / "metricas.json").mkdir()
    assert dados.carregar_metricas() == {}
    assert "metricas_indisponiveis" in caplog.text
    assert str(tmp_path) not in caplog.text
