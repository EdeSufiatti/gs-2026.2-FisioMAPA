"""Treina a LSTM lendo direto do Oracle FIAP (sem CSV) e compara com média móvel.

Fonte: REABMAP_SIA_MENSAL + REABMAP_MUNICIPIO, via src.db.persistencia.ler_painel().
Comparação por MAE e MAPE contra a média móvel dos últimos meses (e Ridge como apoio).
Grava previsões em REABMAP_PREDICAO.
"""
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

# 3 meses de histórico + 3 de horizonte: com 9 competências no Oracle
# cada município rende 4 janelas (3 de treino, 1 de teste).
LOOKBACK = 3
HORIZONTE = 3
JANELA_MEDIA_MOVEL = 3


def _mape(y_true, y_pred) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mask = np.abs(y_true) > 0  # meses sem produção não entram no MAPE
    if not mask.any():
        return float("nan")
    return float(np.mean(np.abs(y_true[mask] - y_pred[mask]) / np.abs(y_true[mask])) * 100)


def _media_movel(x: np.ndarray, janela: int = JANELA_MEDIA_MOVEL) -> np.ndarray:
    """Prevê os próximos HORIZONTE meses repetindo a média dos últimos `janela` meses."""
    media = x[:, -janela:].mean(axis=1, keepdims=True)
    return np.repeat(media, HORIZONTE, axis=1)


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
    xs_train_l, ys_train_l, xs_test_l = [], [], []
    scalers_mun = []
    chaves_teste = []
    for codigo, grupo in painel.groupby("codigo_ibge"):
        grupo = grupo.sort_values("ano_mes")
        valores = grupo["atendimentos"].to_numpy(dtype=float)
        x, y = _janelas(valores)
        if len(x) < 4:
            continue
        mun_scaler = StandardScaler()
        mun_scaler.fit(valores.reshape(-1, 1))
        x_l = mun_scaler.transform(x.reshape(-1, 1)).reshape(x.shape)
        y_l = mun_scaler.transform(y.reshape(-1, 1)).reshape(y.shape)
        xs_train.append(x[:-1])
        ys_train.append(y[:-1])
        xs_test.append(x[-1:])
        ys_test.append(y[-1:])
        xs_train_l.append(x_l[:-1])
        ys_train_l.append(y_l[:-1])
        xs_test_l.append(x_l[-1:])
        scalers_mun.append(mun_scaler)
        chaves_teste.append((int(codigo), grupo["municipio"].iloc[-1], grupo["ano_mes"].iloc[-1]))

    if not xs_train:
        raise RuntimeError(
            "Série SIA insuficiente para janelas de 3+3 meses. "
            "Aumente SIA_MESES no .env (mínimo 9) e rode de novo a ingestão."
        )

    x_train = np.vstack(xs_train)
    y_train = np.vstack(ys_train)
    x_test = np.vstack(xs_test)
    y_test = np.vstack(ys_test)

    scaler = StandardScaler()
    x_train_s = scaler.fit_transform(x_train)
    x_test_s = scaler.transform(x_test)

    pred_mm = _media_movel(x_test)

    baseline = Ridge(alpha=1.0)
    baseline.fit(x_train_s, y_train)
    pred_base = baseline.predict(x_test_s)

    # Cada município tem a própria escala: a LSTM aprende em unidade
    # padronizada e as previsões voltam a atendimentos com inverse_transform.
    pred_lstm, artefato_lstm = _tentar_lstm(
        np.vstack(xs_train_l), np.vstack(ys_train_l), np.vstack(xs_test_l)
    )
    usou_lstm = pred_lstm is not None and artefato_lstm not in (None, "tensorflow_ausente")
    if not usou_lstm:
        pred_lstm = pred_base
        motivo = "baseline_ridge (instale tensorflow para ativar a LSTM)"
    else:
        pred_lstm = np.vstack([
            sc.inverse_transform(np.asarray(linha, dtype=float).reshape(-1, 1)).ravel()
            for sc, linha in zip(scalers_mun, pred_lstm)
        ])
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
        "media_movel": {**_res(pred_mm), "janela_meses": JANELA_MEDIA_MOVEL},
        "baseline_ridge": _res(pred_base),
        "modelo_principal": motivo,
        "lstm_ou_equivalente": _res(pred_lstm),
        "simulado": False,
        "origem": "oracle.fiap.com.br (REABMAP_SIA_MENSAL + REABMAP_MUNICIPIO, sem CSV)",
    }
    principal = metricas["lstm_ou_equivalente"]["mae"]
    metricas["lstm_vence_media_movel_mae"] = bool(principal < metricas["media_movel"]["mae"])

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
