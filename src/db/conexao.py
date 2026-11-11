"""Conexão com o Oracle FIAP (oracle.fiap.com.br:1521/ORCL).

Configuração carregada somente ao conectar, com prioridade para variáveis já
definidas no processo; depois `src/api/.env`, depois `.env` da raiz.
Importar este módulo não lê arquivos de credenciais. Nunca grave senha no código.
O modo thin do oracledb não exige Oracle Instant Client.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import oracledb
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]
_API_ENV = RAIZ / "src" / "api" / ".env"
_ROOT_ENV = RAIZ / ".env"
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
        raise RuntimeError(
            "Defina ORACLE_USER e ORACLE_PASSWORD em src/api/.env "
            "(copie de src/api/.env.example). A senha não deve ir para o chat nem para o Git."
        )
    ultimo: Exception | None = None
    for i in range(max(1, tentativas)):
        try:
            return oracledb.connect(user=user, password=password, dsn=dsn())
        except Exception as exc:  # rede FIAP/VPN oscila; retry evita perder a noite
            ultimo = exc
            if i + 1 >= tentativas:
                break
            print(f"Oracle indisponível ({exc}); nova tentativa em {espera_s:.0f}s…", flush=True)
            time.sleep(espera_s)
    assert ultimo is not None
    raise ultimo


if __name__ == "__main__":
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT USER, SYSDATE FROM dual")
            usuario, momento = cur.fetchone()
            print(f"Conectado como {usuario} em {momento} ({dsn()})")
