"""Avaliação temporal e previsão prospectiva, sem Oracle nem arquivos.

As últimas H competências são reservadas *exclusivamente* como alvos de teste.
O scaler retrospectivo é ajustado só com dados anteriores ao teste. Após a
avaliação, modelos novos são ajustados com todo o histórico observado e usados
para prever H competências que ainda não constam do painel.

Validade estrutural local não comprova procedência nem completude oficial SIA.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.preprocessing import StandardScaler

from src.tratamento.painel import preparar_painel

LOOKBACK = 3
HORIZONTE = 3
JANELA_MEDIA_MOVEL = 3
MINIMO_MESES_TREINO_TESTE = LOOKBACK + 2 * HORIZONTE


@dataclass
class ResultadoTemporal:
    """Somente resultados calculados em memória. `artefatos` não são persistidos."""

    metricas: dict[str, Any]
    predicoes: pd.DataFrame
    artefatos: dict[str, Any]


def _janelas(valores: np.ndarray, lookback: int = LOOKBACK,
             horizonte: int = HORIZONTE) -> tuple[np.ndarray, np.ndarray]:
    """Cada linha usa `lookback` observações para prever `horizonte` alvos."""
    serie = np.asarray(valores, dtype=float)
    xs, ys = [], []
    for inicio in range(len(serie) - lookback - horizonte + 1):
        xs.append(serie[inicio:inicio + lookback])
        ys.append(serie[inicio + lookback:inicio + lookback + horizonte])
    if not xs:
        return np.empty((0, lookback)), np.empty((0, horizonte))
    return np.asarray(xs), np.asarray(ys)


def _media_movel(x: np.ndarray) -> np.ndarray:
    media = np.asarray(x, dtype=float)[:, -JANELA_MEDIA_MOVEL:].mean(axis=1, keepdims=True)
    return np.repeat(media, HORIZONTE, axis=1)


def _mape(y_true: np.ndarray, y_pred: np.ndarray) -> float | None:
    verdade = np.asarray(y_true, dtype=float)
    previsto = np.asarray(y_pred, dtype=float)
    mask = verdade != 0  # Não inventar denominador quando a produção observada foi zero.
    if not mask.any():
        return None
    return float(np.mean(np.abs(verdade[mask] - previsto[mask]) / np.abs(verdade[mask])) * 100)


def _resumo(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, Any]:
    y_prev = np.maximum(np.asarray(y_pred, dtype=float), 0.0)
    mape = _mape(y_true, y_prev)
    return {
        "mae": round(float(mean_absolute_error(y_true, y_prev)), 2),
        "mape": round(mape, 2) if mape is not None else None,
        "observacoes_mape": int(np.count_nonzero(y_true)),
        "observacoes_teste": int(np.size(y_true)),
    }


def _tentar_lstm(x_train: np.ndarray, y_train: np.ndarray,
                  x_prever: np.ndarray, usar_lstm: bool):
    """Treina LSTM independente para cada etapa; nunca reutiliza pesos do teste."""
    if not usar_lstm:
        return None, None, "desabilitada_explicitamente"
    try:
        import tensorflow as tf
        from tensorflow.keras import Sequential
        from tensorflow.keras.layers import Dense, LSTM, Input
    except ImportError:
        return None, None, "tensorflow_ausente"
    tf.keras.utils.set_random_seed(42)
    modelo = Sequential([Input(shape=(LOOKBACK, 1)), LSTM(16), Dense(HORIZONTE)])
    modelo.compile(optimizer="adam", loss="mse")
    modelo.fit(x_train[..., np.newaxis], y_train, epochs=8, batch_size=32, verbose=0)
    previsto = modelo.predict(x_prever[..., np.newaxis], verbose=0)
    return np.asarray(previsto, dtype=float), modelo, "treinada"


def _ajustar_e_prever(series: list[np.ndarray], *, usar_lstm: bool) -> dict[str, Any]:
    """Ajusta Ridge, scalers e LSTM somente ao histórico recebido.

    O corte temporal é determinado *antes* de chamar esta função. Os scalers
    municipais são ajustados somente aos valores históricos disponibilizados.
    """
    x_treino, y_treino, x_prever = [], [], []
    xl_treino, yl_treino, xl_prever = [], [], []
    escalas_municipais: list[StandardScaler] = []
    for valores in series:
        x, y = _janelas(valores)
        if len(x) == 0:
            raise ValueError("Histórico insuficiente para janelas de treino de 3+3 meses.")
        x_treino.append(x)
        y_treino.append(y)
        x_prever.append(valores[-LOOKBACK:])

        escala = StandardScaler().fit(np.asarray(valores).reshape(-1, 1))
        escalas_municipais.append(escala)
        xl_treino.append(escala.transform(x.reshape(-1, 1)).reshape(x.shape))
        yl_treino.append(escala.transform(y.reshape(-1, 1)).reshape(y.shape))
        xl_prever.append(escala.transform(valores[-LOOKBACK:].reshape(-1, 1)).ravel())

    xt, yt = np.vstack(x_treino), np.vstack(y_treino)
    xp = np.vstack(x_prever)
    escala_ridge = StandardScaler().fit(xt)
    ridge = Ridge(alpha=1.0).fit(escala_ridge.transform(xt), yt)
    pred_ridge = np.maximum(ridge.predict(escala_ridge.transform(xp)), 0.0)
    pred_mm = _media_movel(xp)

    pred_normalizada, lstm, estado_lstm = _tentar_lstm(
        np.vstack(xl_treino), np.vstack(yl_treino), np.vstack(xl_prever), usar_lstm,
    )
    pred_lstm = None
    if pred_normalizada is not None:
        pred_lstm = np.maximum(np.vstack([
            escala.inverse_transform(linha.reshape(-1, 1)).ravel()
            for escala, linha in zip(escalas_municipais, pred_normalizada)
        ]), 0.0)

    return {
        "media_movel": pred_mm,
        "ridge": pred_ridge,
        "lstm": pred_lstm,
        "estado_lstm": estado_lstm,
        "amostras_treino": int(len(xt)),
        "artefatos": {
            "scaler_ridge": escala_ridge,
            "ridge": ridge,
            "scalers_municipais": escalas_municipais,
            "modelo_lstm": lstm,
        },
    }


def avaliar_e_prever(
    painel: pd.DataFrame,
    *,
    codigos_esperados=None,
    competencias_esperadas=None,
    minimo_municipios: int | None = None,
    usar_lstm: bool = True,
) -> ResultadoTemporal:
    """Avalia últimos três meses e projeta os três seguintes, apenas em memória.

    Exige painel íntegro de 9+ meses consecutivos por município. O período de
    avaliação é idêntico para todos os municípios. Não infere procedência oficial.
    """
    validado = preparar_painel(
        painel, codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios,
    )
    meses = sorted(validado["ano_mes"].unique().tolist())
    if len(meses) < MINIMO_MESES_TREINO_TESTE:
        raise ValueError(
            f"Histórico insuficiente: requer pelo menos {MINIMO_MESES_TREINO_TESTE} "
            "competências consecutivas para treino e teste independentes."
        )
    meses_teste = meses[-HORIZONTE:]
    meses_treino = meses[:-HORIZONTE]
    meses_futuros = [str(m) for m in pd.period_range(
        pd.Period(meses[-1], freq="M") + 1, periods=HORIZONTE, freq="M",
    )]
    identidades: list[tuple[int, str]] = []
    series_completas: list[np.ndarray] = []
    for codigo, grupo in validado.groupby("codigo_ibge", sort=True):
        # A preparação já bloqueou lacunas, duplicidades, simulação e divergências.
        identidades.append((int(codigo), str(grupo["municipio"].iloc[0])))
        valores = grupo["atendimentos"].to_numpy(dtype=float)
        if len(valores) != len(meses):
            raise ValueError("Séries municipais com períodos de observação diferentes.")
        series_completas.append(valores)

    # Retrospectiva: os últimos H meses NÃO entram em nenhum ajuste, inclusive
    # nos scalers. Portanto, nenhuma janela de treino contém alvos de teste.
    series_treino = [valores[:-HORIZONTE] for valores in series_completas]
    retrospectiva = _ajustar_e_prever(series_treino, usar_lstm=usar_lstm)
    verdade = np.vstack([valores[-HORIZONTE:] for valores in series_completas])
    resultados = {
        "media_movel": _resumo(verdade, retrospectiva["media_movel"]),
        "baseline_ridge": _resumo(verdade, retrospectiva["ridge"]),
    }
    if retrospectiva["lstm"] is not None:
        resultados["lstm"] = _resumo(verdade, retrospectiva["lstm"])

    # Prospectiva: refaz os modelos com todos os meses agora OBSERVADOS.
    # Nenhum alvo histórico de teste recebe uma data futura artificial.
    prospectiva = _ajustar_e_prever(series_completas, usar_lstm=usar_lstm)
    if prospectiva["lstm"] is not None:
        principal = "lstm"
        previsto = prospectiva["lstm"]
        resultado_principal = resultados["lstm"]
    else:
        principal = "ridge"
        previsto = prospectiva["ridge"]
        resultado_principal = resultados["baseline_ridge"]

    linhas = []
    for (codigo, nome), futuro, base in zip(
        identidades, previsto, prospectiva["ridge"],
    ):
        for mes, valor, ridge_valor in zip(meses_futuros, futuro, base):
            linhas.append({
                "codigo_ibge": codigo, "municipio": nome, "ano_mes": mes,
                "previsto": float(valor), "previsto_baseline": float(ridge_valor),
                "simulado": False,
            })
    predicoes = pd.DataFrame(linhas, columns=[
        "codigo_ibge", "municipio", "ano_mes", "previsto",
        "previsto_baseline", "simulado",
    ])
    metricas = {
        "versao_metodologia": "ml-temporal-v1",
        "lookback": LOOKBACK,
        "horizonte": HORIZONTE,
        "n_municipios_teste": len(identidades),
        "n_competencias_observadas": len(meses),
        "n_amostras_treino_retrospectivo": retrospectiva["amostras_treino"],
        "n_amostras_treino_final": prospectiva["amostras_treino"],
        "treino_ate": meses_treino[-1],
        "meses_teste": meses_teste,
        "meses_previstos": meses_futuros,
        "separacao_temporal": "holdout_ultimas_3_competencias_sem_alvos_compartilhados",
        "scalers_retrospectivos": "ajustados_apenas_ate_corte_treino",
        "treino_final": "reajuste_com_todas_competencias_observadas",
        "media_movel": {**resultados["media_movel"], "janela_meses": JANELA_MEDIA_MOVEL},
        "baseline_ridge": resultados["baseline_ridge"],
        "lstm": resultados.get("lstm"),
        "estado_lstm": prospectiva["estado_lstm"],
        "modelo_principal": principal,
        "lstm_ou_equivalente": resultado_principal,  # compatibilidade com UI antiga
        "lstm_vence_media_movel_mae": (
            resultados["lstm"]["mae"] < resultados["media_movel"]["mae"]
            if "lstm" in resultados else None
        ),
        "principal_vence_media_movel_mae": (
            resultado_principal["mae"] < resultados["media_movel"]["mae"]
        ),
        "simulado": False,  # Apenas flag local, NÃO evidência de origem oficial.
        "procedencia_oficial": "nao_verificada",
        "completude_oficial": "nao_verificada",
        "validacao_empirica": "nao_verificada",
        "origem": "painel_validado_localmente_sem_comprovacao_oficial",
    }
    artefatos = prospectiva["artefatos"]
    artefatos["scalers_municipais_por_codigo"] = {
        codigo: escala for (codigo, _), escala in zip(
            identidades, artefatos["scalers_municipais"],
        )
    }
    return ResultadoTemporal(metricas=metricas, predicoes=predicoes,
                            artefatos=artefatos)
