"""Protocolo de modelagem idêntico ao notebook 02 (EDA/LSTM da trilha acadêmica).

Reproduz, sem atalhos, as etapas de `notebooks/02_treinamento_lstm_auditoria.ipynb`:

1. Série mensal por município (SIGTAP 0302, mês de processamento) com ausências
   preservadas como NaN — nunca convertidas em zero.
2. Agosto/2026 fora da modelagem (competência incompleta/sob investigação).
3. Elegibilidade: janela completa de 6 meses (3 de entrada + 3 alvo) no período de
   teste e pelo menos 8 janelas completas de treino.
4. Janelas completas LOOKBACK=3 / HORIZONTE=3; treino com alvos até o corte.
5. Separação cronológica: ajuste (alvos até corte-3), validação (alvo final == corte),
   janelas intermediárias descartadas; `log1p` + StandardScaler ajustado só em X_ajuste.
6. LSTM(16) + Dense(3), Adam(1e-3), MSE, EarlyStopping(val_loss, patience=7,
   restore_best_weights), 50 épocas, batch 32, semente 42.
7. Média móvel de 3 meses e Ridge(alpha=1.0) com as mesmas entradas normalizadas.
8. MAE/RMSE na escala original (procedimentos aprovados).

O mesmo protocolo é aplicado em duas rodadas:
- **acadêmica** (corte de treino 2026-04, teste mai–jul/2026): reproduz as métricas da EDA;
- **operacional** (corte 2026-07, entrada mai–jul/2026): gera a previsão ago–out/2026
  publicada no Oracle. Agosto/2026 observado é parcial e não serve de entrada.

Funções puras: não leem Oracle nem gravam arquivos.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

LOOKBACK = 3
HORIZONTE = 3
MIN_JANELAS_TREINO = 8
SEMENTE = 42
EPOCAS = 50
BATCH = 32
PACIENCIA = 7
ULTIMA_COMPETENCIA_COMPLETA = "2026-07"   # agosto/2026 isolado como incompleto
COMPETENCIA_INCOMPLETA = "2026-08"
STATUS_OBSERVADO = "observado"
STATUS_AUSENTE = "sem_valor_exibido_tabnet"


def _mes(m: str, deslocamento: int) -> str:
    return str(pd.Period(m, freq="M") + deslocamento)


@dataclass
class Rodada:
    """Parâmetros de calendário de uma rodada do protocolo."""
    nome: str
    corte_treino: str            # último mês-alvo permitido no treino
    meses_entrada: list[str]     # entrada da previsão/teste
    meses_saida: list[str]       # meses previstos (teste ou futuro)
    teste_observado: bool        # True se meses_saida têm valor observado

    @property
    def corte_ajuste(self) -> str:
        return _mes(self.corte_treino, -HORIZONTE)


RODADA_ACADEMICA = Rodada(
    nome="academica_eda", corte_treino="2026-04",
    meses_entrada=["2026-02", "2026-03", "2026-04"],
    meses_saida=["2026-05", "2026-06", "2026-07"], teste_observado=True,
)
RODADA_OPERACIONAL = Rodada(
    nome="operacional", corte_treino="2026-07",
    meses_entrada=["2026-05", "2026-06", "2026-07"],
    meses_saida=["2026-08", "2026-09", "2026-10"], teste_observado=False,
)


def matriz_serie(longo: pd.DataFrame, *, chave: str = "codigo_ibge",
                 mes: str = "ano_mes", valor: str = "atendimentos",
                 ate: str = ULTIMA_COMPETENCIA_COMPLETA) -> pd.DataFrame:
    """Pivot município × mês até `ate`, preservando ausências (NaN)."""
    base = longo.loc[longo[mes].astype(str) <= ate, [chave, mes, valor]].copy()
    if base.duplicated([chave, mes]).any():
        raise ValueError("Pares município/mês duplicados na série.")
    base[valor] = pd.to_numeric(base[valor], errors="raise").astype(float)
    if (base[valor].dropna() < 0).any():
        raise ValueError("Quantidade negativa na série.")
    return base.pivot(index=chave, columns=mes, values=valor).sort_index(axis=1)


def elegiveis(matriz: pd.DataFrame, rodada: Rodada) -> pd.Index:
    """Mesma regra da seção 5.7 do notebook, deslocada pelo calendário da rodada.

    Rodada acadêmica: janela completa terminando em 2026-07 (teste) e ≥8 janelas
    completas terminando até 2026-04. Rodada operacional: janela completa de entrada
    (mai–jul/2026) e ≥8 janelas completas de treino terminando até 2026-07.
    """
    janelas = (
        matriz.notna().astype(int).T
        .rolling(window=LOOKBACK + HORIZONTE, min_periods=LOOKBACK + HORIZONTE)
        .sum().eq(LOOKBACK + HORIZONTE).T
    )
    if rodada.teste_observado:
        teste = janelas[rodada.meses_saida[-1]]
    else:
        teste = matriz[rodada.meses_entrada].notna().all(axis=1)
    n_treino = janelas.loc[:, janelas.columns <= rodada.corte_treino].sum(axis=1)
    return n_treino[(n_treino >= MIN_JANELAS_TREINO) & teste].index


def construir_janelas(matriz: pd.DataFrame, codigos, rodada: Rodada):
    meses = matriz.columns.tolist()
    X, y, ids = [], [], []
    for codigo in codigos:
        serie = matriz.loc[codigo]
        for inicio in range(len(meses) - LOOKBACK - HORIZONTE + 1):
            periodo = meses[inicio:inicio + LOOKBACK + HORIZONTE]
            if periodo[-1] > rodada.corte_treino:
                continue
            valores = serie.loc[periodo].to_numpy(dtype=np.float32)
            if np.isnan(valores).any():
                continue
            X.append(valores[:LOOKBACK].reshape(LOOKBACK, 1))
            y.append(valores[LOOKBACK:])
            ids.append((codigo, periodo[-1]))
    X_test = matriz.loc[codigos, rodada.meses_entrada].to_numpy(dtype=np.float32)[:, :, None]
    y_test = (matriz.loc[codigos, rodada.meses_saida].to_numpy(dtype=np.float32)
              if rodada.teste_observado else None)
    return np.stack(X), np.stack(y), ids, X_test, y_test


def calcular_metricas(real, previsto) -> tuple[float, float]:
    erro = np.asarray(real, dtype=float) - np.asarray(previsto, dtype=float)
    return float(np.mean(np.abs(erro))), float(np.sqrt(np.mean(erro ** 2)))


@dataclass
class ResultadoRodada:
    rodada: Rodada
    codigos: list
    previsoes: dict[str, np.ndarray]
    y_test: np.ndarray | None
    metricas: dict = field(default_factory=dict)
    diagnostico: dict = field(default_factory=dict)
    artefatos: dict = field(default_factory=dict)


def executar_rodada(matriz: pd.DataFrame, rodada: Rodada, *, usar_lstm: bool = True,
                    verbose: int = 0) -> ResultadoRodada:
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import StandardScaler

    codigos = list(elegiveis(matriz, rodada))
    if not codigos:
        raise ValueError("Nenhum município elegível para a rodada " + rodada.nome)
    X_train, y_train, ids, X_test, y_test = construir_janelas(matriz, codigos, rodada)
    for arr in (X_train, y_train, X_test):
        if not np.isfinite(arr).all() or (arr < 0).any():
            raise ValueError("Janelas com valores inválidos.")
    finais = np.array([fim for _, fim in ids])
    m_ajuste = finais <= rodada.corte_ajuste
    m_valid = finais == rodada.corte_treino
    descartadas = int((~(m_ajuste | m_valid)).sum())
    X_aj, y_aj = X_train[m_ajuste], y_train[m_ajuste]
    X_va, y_va = X_train[m_valid], y_train[m_valid]
    scaler = StandardScaler().fit(np.log1p(X_aj).reshape(-1, 1))

    def norm(d):
        return scaler.transform(np.log1p(d).reshape(-1, 1)).reshape(d.shape).astype(np.float32)

    def desnorm(p, forma):
        return np.maximum(np.expm1(scaler.inverse_transform(p.reshape(-1, 1)).reshape(forma)), 0)

    X_aj_s, y_aj_s, X_va_s, y_va_s, X_te_s = norm(X_aj), norm(y_aj), norm(X_va), norm(y_va), norm(X_test)
    forma = (len(codigos), HORIZONTE)

    previsoes = {"media_movel": np.repeat(X_test[:, :, 0].mean(axis=1)[:, None], HORIZONTE, axis=1)}
    ridge = Ridge(alpha=1.0).fit(X_aj_s.reshape(-1, LOOKBACK), y_aj_s)
    previsoes["ridge"] = desnorm(ridge.predict(X_te_s.reshape(-1, LOOKBACK)), forma)

    diag = {
        "municipios_elegiveis": len(codigos),
        "amostras_janelas": int(len(X_train)),
        "amostras_ajuste": int(m_ajuste.sum()),
        "amostras_validacao": int(m_valid.sum()),
        "janelas_intermediarias_descartadas": descartadas,
        "scaler_media_log1p": round(float(scaler.mean_[0]), 4),
        "scaler_desvio_log1p": round(float(scaler.scale_[0]), 4),
        "corte_ajuste": rodada.corte_ajuste, "corte_treino": rodada.corte_treino,
        "meses_entrada": rodada.meses_entrada, "meses_saida": rodada.meses_saida,
    }
    artefatos = {"scaler": scaler, "ridge": ridge, "lstm": None}
    if usar_lstm:
        import tensorflow as tf
        from tensorflow import keras

        tf.keras.utils.set_random_seed(SEMENTE)
        modelo = keras.Sequential([
            keras.Input(shape=(LOOKBACK, 1)), keras.layers.LSTM(16), keras.layers.Dense(HORIZONTE),
        ], name="FisioMAPA_LSTM")
        modelo.compile(optimizer=keras.optimizers.Adam(learning_rate=0.001), loss="mse")
        hist = modelo.fit(
            X_aj_s, y_aj_s, validation_data=(X_va_s, y_va_s), epochs=EPOCAS, batch_size=BATCH,
            callbacks=[keras.callbacks.EarlyStopping(monitor="val_loss", patience=PACIENCIA,
                                                     restore_best_weights=True)],
            shuffle=True, verbose=verbose,
        )
        vl = hist.history["val_loss"]
        diag.update({"lstm_epocas_executadas": len(vl), "lstm_melhor_epoca": int(np.argmin(vl)) + 1,
                     "lstm_menor_val_loss": round(float(np.min(vl)), 6),
                     "tensorflow": tf.__version__})
        previsoes["lstm"] = desnorm(modelo.predict(X_te_s, verbose=0), forma)
        artefatos["lstm"] = modelo

    metricas = {}
    if y_test is not None:
        for nome, prev in previsoes.items():
            mae, rmse = calcular_metricas(y_test, prev)
            por_mes = {}
            for i, mes in enumerate(rodada.meses_saida):
                a, b = calcular_metricas(y_test[:, i], prev[:, i])
                por_mes[mes] = {"mae": round(a, 2), "rmse": round(b, 2)}
            metricas[nome] = {"mae": round(mae, 2), "rmse": round(rmse, 2), "por_mes": por_mes}
        diag["observacoes_teste"] = int(y_test.size)
    return ResultadoRodada(rodada=rodada, codigos=codigos, previsoes=previsoes, y_test=y_test,
                           metricas=metricas, diagnostico=diag, artefatos=artefatos)


def modelo_por_menor_mae(metricas: dict) -> str:
    """Seleção do modelo publicado: menor MAE no teste acadêmico (critério da EDA)."""
    return min(metricas, key=lambda nome: (metricas[nome]["mae"], nome))
