"""Treina baseline (Ridge) e LSTM opcional a partir do Oracle; grava previsões no Oracle."""
from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.preprocessing import StandardScaler

from src.caminhos import MODELS_DIR, garantir_pastas
from src.db.persistencia import gravar_predicoes, ler_painel, registrar_log

# 6 meses de histórico + 3 de horizonte (exige >= 9 competências SIA no Oracle).
LOOKBACK = 6
HORIZONTE = 3


def _mape(y_true, y_pred) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    denom = np.clip(np.abs(y_true), 1e-8, None)
    return float(np.mean(np.abs(y_true - y_pred) / denom) * 100)


def _janelas(valores: np.ndarray, lookback: int = LOOKBACK, horizonte: int = HORIZONTE):
    xs, ys = [], []
    for i in range(len(valores) - lookback - horizonte + 1):
        xs.append(valores[i : i + lookback])
        ys.append(valores[i + lookback : i + lookback + horizonte])
    if not xs:
        return np.empty((0, lookback)), np.empty((0, horizonte))
    return np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)


def _tentar_lstm(x_train, y_train, x_test):
    try:
        import tensorflow as tf
        from tensorflow.keras import Sequential
        from tensorflow.keras.layers import Dense, LSTM
    except ImportError:
        return None, "tensorflow_ausente"
    tf.keras.utils.set_random_seed(42)
    modelo = Sequential([
        LSTM(16, input_shape=(LOOKBACK, 1)),
        Dense(HORIZONTE),
    ])
    modelo.compile(optimizer="adam", loss="mse")
    modelo.fit(x_train[..., np.newaxis], y_train, epochs=8, batch_size=32, verbose=0)
    pred = modelo.predict(x_test[..., np.newaxis], verbose=0)
    return pred, modelo


def executar(painel: pd.DataFrame | None = None) -> dict:
    garantir_pastas()
    if painel is None:
        painel = ler_painel()
    if painel.empty:
        raise RuntimeError("Sem painel no Oracle para treinar.")

    xs_train, ys_train, xs_test, ys_test = [], [], [], []
    chaves_teste = []
    for codigo, grupo in painel.groupby("codigo_ibge"):
        grupo = grupo.sort_values("ano_mes")
        valores = grupo["atendimentos"].to_numpy(dtype=float)
        x, y = _janelas(valores)
        if len(x) < 4:
            continue
        xs_train.append(x[:-1])
        ys_train.append(y[:-1])
        xs_test.append(x[-1:])
        ys_test.append(y[-1:])
        chaves_teste.append((int(codigo), grupo["municipio"].iloc[-1], grupo["ano_mes"].iloc[-1]))

    if not xs_train:
        raise RuntimeError(
            "Série SIA insuficiente para janelas de 6+3 meses. "
            "Aumente SIA_MESES no .env (mínimo 9) e rode de novo a ingestão."
        )

    x_train = np.vstack(xs_train)
    y_train = np.vstack(ys_train)
    x_test = np.vstack(xs_test)
    y_test = np.vstack(ys_test)

    scaler = StandardScaler()
    x_train_s = scaler.fit_transform(x_train)
    x_test_s = scaler.transform(x_test)

    baseline = Ridge(alpha=1.0)
    baseline.fit(x_train_s, y_train)
    pred_base = baseline.predict(x_test_s)

    pred_lstm, artefato_lstm = _tentar_lstm(x_train_s, y_train, x_test_s)
    usou_lstm = pred_lstm is not None and artefato_lstm not in (None, "tensorflow_ausente")
    if not usou_lstm:
        pred_lstm = pred_base
        motivo = "baseline_ridge (instale tensorflow para ativar a LSTM)"
    else:
        motivo = "lstm"

    def _res(pred) -> dict:
        return {
            "mae": round(float(mean_absolute_error(y_test, pred)), 2),
            "mape": round(_mape(y_test, pred), 2),
        }

    metricas = {
        "lookback": LOOKBACK,
        "horizonte": HORIZONTE,
        "n_municipios_teste": int(len(chaves_teste)),
        "baseline_ridge": _res(pred_base),
        "modelo_principal": motivo,
        "lstm_ou_equivalente": _res(pred_lstm),
        "simulado": False,
        "origem": "oracle.fiap.com.br",
    }

    predicoes = []
    for (codigo, nome, ultimo), y0, p_base, p_princ in zip(
        chaves_teste, y_test, pred_base, pred_lstm
    ):
        meses_futuros = pd.period_range(ultimo, periods=HORIZONTE + 1, freq="M")[1:]
        for passo, mes in enumerate(meses_futuros):
            predicoes.append({
                "codigo_ibge": codigo,
                "municipio": nome,
                "ano_mes": str(mes),
                "previsto": float(max(0, p_princ[passo])),
                "previsto_baseline": float(max(0, p_base[passo])),
                "simulado": False,
            })

    n = gravar_predicoes(pd.DataFrame(predicoes))
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"scaler": scaler, "baseline": baseline, "usou_lstm": usou_lstm},
        MODELS_DIR / "modelo_baseline.joblib",
    )
    (MODELS_DIR / "metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    registrar_log("treino", "ok", n, f"modelo={motivo}")
    return metricas


if __name__ == "__main__":
    print(json.dumps(executar(), ensure_ascii=False, indent=2))
