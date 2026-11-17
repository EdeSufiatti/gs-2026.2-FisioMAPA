"""Conexão com o Oracle FIAP (oracle.fiap.com.br:1521/ORCL).

Configuração carregada somente ao conectar, com prioridade para variáveis já
definidas no processo; depois `src/api/.env`, depois `.env` da raiz.
Importar este módulo não lê arquivos de credenciais. Nunca grave senha no código.
O modo thin do oracledb não exige Oracle Instant Client.
"""
from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path

import oracledb
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]
_API_ENV = RAIZ / "src" / "api" / ".env"
_ROOT_ENV = RAIZ / ".env"
logger = logging.getLogger(__name__)

# Conferidos em oracledb 26.1.0, errors.py (ERR_RECOVERABLE_ERROR_CODES):
# 01033: inicialização/encerramento; 01034: instância indisponível;
# 01090: encerramento em andamento. São estados do serviço que podem mudar.
# A lista é deliberadamente menor que a do driver: serviço incorreto, rede
# ambígua (inclusive DPY-6005) e isrecoverable=True isolado não autorizam retry.
CODIGOS_RETRY = frozenset({"ORA-01033", "ORA-01034", "ORA-01090"})
_AUTENTICACAO = frozenset({"ORA-01017", "ORA-28000", "ORA-28001"})
# Reconhecimento de falha da fonte para HTTP; não autoriza novas tentativas.
_FALHAS_CONEXAO = frozenset({
    "DPY-6000", "DPY-6001", "DPY-6002", "DPY-6003", "DPY-6004",
    "DPY-6005", "DPY-6006", "DPY-6008", "DPY-4011",
    "ORA-12514", "ORA-12541", "ORA-03113", "ORA-03114", "ORA-03135",
})


class ConfiguracaoOracleError(RuntimeError):
    """Configuração obrigatória ausente, sem publicar seus valores."""


def codigo_oracle(exc: Exception) -> str:
    """Lê apenas códigos estruturados; nunca interpreta a mensagem do driver."""
    if not isinstance(exc, oracledb.Error) or not exc.args:
        return "desconhecido"
    erro = exc.args[0]
    codigo = getattr(erro, "full_code", None)
    if isinstance(codigo, str) and re.fullmatch(r"(?:ORA-\d{5}|DP[YI]-\d{4})", codigo):
        return codigo
    numero = getattr(erro, "code", None)
    if isinstance(numero, int) and not isinstance(numero, bool) and 0 < numero <= 99999:
        return f"ORA-{numero:05d}"
    return "desconhecido"


def categoria_falha(exc: Exception) -> str:
    if isinstance(exc, ConfiguracaoOracleError):
        return "configuracao"
    if not isinstance(exc, oracledb.Error):
        return "inesperada"
    # Uma classe de programação não deve ser reclassificada só por metadados.
    if isinstance(exc, oracledb.ProgrammingError):
        return "inesperada"
    codigo = codigo_oracle(exc)
    if codigo in CODIGOS_RETRY:
        return "transitoria"
    if codigo in _AUTENTICACAO:
        return "autenticacao"
    if codigo in _FALHAS_CONEXAO:
        return "conexao"
    return "inesperada"


def diagnostico_seguro(exc: Exception) -> str:
    """Causa e localização sem mensagem, código-fonte, caminhos ou variáveis."""
    tipo = re.sub(r"[^A-Za-z0-9_]", "_", type(exc).__name__)[:80]
    recuperavel = "desconhecido"
    if isinstance(exc, oracledb.Error) and exc.args:
        sinal = getattr(exc.args[0], "isrecoverable", None)
        if isinstance(sinal, bool):
            recuperavel = "sim" if sinal else "nao"
    tb = exc.__traceback__
    while tb is not None and tb.tb_next is not None:
        tb = tb.tb_next
    arquivo = re.sub(r"[^A-Za-z0-9_.-]", "_", Path(tb.tb_frame.f_code.co_filename).name) if tb else "-"
    linha = tb.tb_lineno if tb else 0
    return f"tipo={tipo} codigo={codigo_oracle(exc)} recuperavel={recuperavel} arquivo={arquivo} linha={linha}"


def _carregar_configuracao() -> None:
    # Não substitui variáveis injetadas no processo (por exemplo, pelo serviço).
    load_dotenv(_API_ENV, override=False)
    load_dotenv(_ROOT_ENV, override=False)


def dsn() -> str:
    host = os.getenv("ORACLE_HOST", "oracle.fiap.com.br")
    port = os.getenv("ORACLE_PORT", "1521")
    service = os.getenv("ORACLE_SERVICE", "ORCL")
    return f"{host}:{port}/{service}"


def conectar(tentativas: int = 5, espera_s: float = 8.0):
    _carregar_configuracao()
    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    if not user or not password:
        erro = ConfiguracaoOracleError(
            "Defina ORACLE_USER e ORACLE_PASSWORD em src/api/.env "
            "(copie de src/api/.env.example). A senha não deve ir para o chat nem para o Git."
        )
        logger.error("evento=oracle_falha categoria=configuracao tentativa=0 limite=%s %s",
                     max(1, tentativas), diagnostico_seguro(erro))
        erro._fisiomapa_log_registrado = True
        raise erro
    limite = max(1, tentativas)
    for i in range(limite):
        try:
            return oracledb.connect(user=user, password=password, dsn=dsn())
        except oracledb.Error as exc:
            categoria = categoria_falha(exc)
            if categoria != "transitoria" or i + 1 >= limite:
                logger.error("evento=oracle_falha categoria=%s tentativa=%s limite=%s %s",
                             categoria, i + 1, limite, diagnostico_seguro(exc))
                exc._fisiomapa_log_registrado = True
                raise
            logger.warning("evento=oracle_retry categoria=%s tentativa=%s limite=%s espera_s=%s %s",
                           categoria, i + 1, limite, espera_s, diagnostico_seguro(exc))
            time.sleep(espera_s)


if __name__ == "__main__":
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT USER, SYSDATE FROM dual")
            usuario, momento = cur.fetchone()
            print(f"Conectado como {usuario} em {momento} ({dsn()})")
