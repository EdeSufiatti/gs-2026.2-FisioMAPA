"""Adaptador de leitura/preparação do painel, sem operações de escrita.

Para testes ou auditoria local, forneça um DataFrame ou um leitor injetado.
A leitura real do Oracle só ocorre quando explicitamente chamada sem entrada.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable

import pandas as pd

from src.tratamento.painel import preparar_painel


def executar(
    painel: pd.DataFrame | None = None,
    *,
    leitor: Callable[[], pd.DataFrame] | None = None,
    codigos_esperados: Iterable[int] | None = None,
    competencias_esperadas: Iterable[str] | None = None,
    minimo_municipios: int | None = None,
) -> pd.DataFrame:
    """Entrega apenas painel válido; não registra logs no Oracle.

    Sem referência municipal explícita, usa a guarda do recorte legado. O
    Sudoeste tem lista local de códigos; PR/BR dispõem apenas de mínimo numérico,
    que não comprova identidade dos municípios, período ou completude oficial.
    """
    if painel is not None and leitor is not None:
        raise ValueError("Informe painel ou leitor, sem duas fontes concorrentes.")
    if painel is None:
        if leitor is None:
            # Importação tardia: importar tratamento não carrega .env/conexão.
            from src.db.persistencia import ler_painel

            leitor = ler_painel
        painel = leitor()
    # O caminho legado carrega a configuração da conexão somente ao ler.
    # Resolver o recorte depois disso preserva RECORTE definido apenas em .env.
    if codigos_esperados is None and minimo_municipios is None:
        from src.ingestao.recorte import (
            CODIGOS_SUDOESTE, n_municipios_esperado, recorte_atual,
        )

        minimo_municipios = n_municipios_esperado()
        if recorte_atual() == "sudoeste":
            codigos_esperados = CODIGOS_SUDOESTE
    return preparar_painel(
        painel, codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios,
    )


if __name__ == "__main__":
    df = executar()
    print(df.shape, df["codigo_ibge"].nunique(), df["ano_mes"].nunique())
