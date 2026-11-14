"""Treinamento retrospectivo + previsões futuras de 3 meses para FisioMAPA.

Use `avaliar_e_prever` para cálculo puro, sem Oracle ou escrita. A função
`executar` mantém compatibilidade com o pipeline; persistir=True efetua
escritas reais no Oracle e no disco, portanto exige autorização operacional.
"""
from __future__ import annotations

import json

import pandas as pd

from src.modelo.validacao_temporal import (
    HORIZONTE, JANELA_MEDIA_MOVEL, LOOKBACK,
    _janelas, _mape, _media_movel, avaliar_e_prever,
)


def executar(
    painel: pd.DataFrame | None = None, *,
    persistir: bool = True,
    usar_lstm: bool = True,
    codigos_esperados=None,
    competencias_esperadas=None,
    minimo_municipios: int | None = None,
) -> dict:
    """Valida, avalia e projeta; só persiste após cálculo integral bem-sucedido.

    Com `painel` informado e `persistir=False`, não acessa o Oracle nem grava
    métricas/modelos. Sem painel, a leitura real é explícita e necessária.
    O pipeline histórico chama esta função com persistir=True.
    """
    if painel is None:
        from src.db.persistencia import ler_painel
        painel = ler_painel()

    # Regra mínima do recorte para chamadas operacionais sem catálogo explícito.
    # Referência numérica não certifica a identidade dos 399 municípios do PR.
    if codigos_esperados is None and minimo_municipios is None:
        from src.ingestao.recorte import CODIGOS_SUDOESTE, n_municipios_esperado, recorte_atual
        minimo_municipios = n_municipios_esperado()
        if recorte_atual() == "sudoeste":
            codigos_esperados = CODIGOS_SUDOESTE

    resultado = avaliar_e_prever(
        painel, codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios, usar_lstm=usar_lstm,
    )
    if not persistir:
        return resultado.metricas

    # Operações com efeitos colaterais, não executadas por testes locais.
    import joblib
    from src.caminhos import MODELS_DIR
    from src.db.persistencia import gravar_predicoes, registrar_log

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    artefatos = resultado.artefatos
    joblib.dump({
        "scaler": artefatos["scaler_ridge"],
        "baseline": artefatos["ridge"],
        "scalers_municipais_por_codigo": artefatos["scalers_municipais_por_codigo"],
        "usou_lstm": resultado.metricas["modelo_principal"] == "lstm",
        "versao_metodologia": resultado.metricas["versao_metodologia"],
        "ultimo_mes_observado": resultado.metricas["meses_teste"][-1],
    }, MODELS_DIR / "modelo_baseline.joblib")
    if artefatos["modelo_lstm"] is not None:
        artefatos["modelo_lstm"].save(MODELS_DIR / "modelo_lstm.keras")
    (MODELS_DIR / "metricas.json").write_text(
        json.dumps(resultado.metricas, ensure_ascii=False, indent=2), encoding="utf-8",
    )
    n = gravar_predicoes(resultado.predicoes)
    registrar_log("treino", "ok", n, f"modelo={resultado.metricas['modelo_principal']}")
    return resultado.metricas


if __name__ == "__main__":
    # Executar o módulo sem argumentos mantém o fluxo operacional original
    # (Oracle + gravações). Nunca usar como teste local.
    print(json.dumps(executar(), ensure_ascii=False, indent=2))
