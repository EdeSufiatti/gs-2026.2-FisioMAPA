"""Treino operacional alinhado à EDA: Oracle → protocolo do notebook 02 → Oracle.

Uso:  python -m src.modelo.treino_eda            (somente calcula, sem gravar)
      python -m src.modelo.treino_eda --gravar   (grava metricas.json, previsões,
                                                  índice experimental e logs)

Etapas:
1. Lê REABMAP_SIA_MENSAL (ausências NULL preservadas) e valida o painel com o
   contrato da EDA (397 municípios × 36 competências, ausências declaradas).
2. Confere par a par que a série lida do Oracle é idêntica ao CSV da EDA.
3. Rodada acadêmica (teste mai–jul/2026, 197 municípios): reproduz MAE/RMSE.
4. Rodada operacional (entrada mai–jul/2026): previsão ago–out/2026 para os
   municípios elegíveis. O valor publicado (PREVISTO) vem do modelo com menor
   MAE no teste acadêmico; Ridge e LSTM ficam nas colunas auxiliares.
5. Índice territorial experimental só para municípios com previsão válida.
"""
from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from src.modelo import protocolo_eda as p

RAIZ = Path(__file__).resolve().parents[2]
REFERENCIA_EDA = {  # notebook 02, seções 11.8 e 13.8 (saídas preservadas)
    "municipios": 197, "observacoes": 591,
    "media_movel": {"mae": 212.60, "rmse": 603.81},
    "lstm": {"mae": 249.14, "rmse": 1315.10},
    "ridge": {"mae": 328.64, "rmse": 1649.72},
}
NOMES = {"media_movel": "Média móvel 3 meses", "ridge": "Ridge (alpha=1)", "lstm": "LSTM(16)+Dense(3)"}


def _commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, text=True,
                              capture_output=True, timeout=10, check=True).stdout.strip()
    except Exception:
        return None


def validar_painel_oracle(painel: pd.DataFrame) -> pd.DataFrame:
    from src.ingestao.carga_eda import COMPETENCIAS
    from src.tratamento.painel import preparar_painel

    codigos = sorted({int(c) for c in painel["codigo_ibge"]})
    return preparar_painel(painel, codigos_esperados=codigos, competencias_esperadas=COMPETENCIAS,
                           minimo_municipios=len(codigos), aceitar_ausencias_declaradas=True)


def conferir_com_csv(matriz_oracle: pd.DataFrame) -> dict:
    from src.ingestao.carga_eda import ler_csv_eda, preparar_carga

    carga = preparar_carga(ler_csv_eda())
    m_csv = p.matriz_serie(carga, ate=p.COMPETENCIA_INCOMPLETA)
    m_ora = matriz_oracle
    iguais = (m_csv.shape == m_ora.shape and list(m_csv.index) == list(m_ora.index)
              and list(m_csv.columns) == list(m_ora.columns)
              and bool(((m_csv == m_ora) | (m_csv.isna() & m_ora.isna())).all().all()))
    return {"identica_ao_csv_eda": iguais, "forma": list(m_ora.shape)}


def calcular(painel: pd.DataFrame, *, usar_lstm: bool = True) -> dict:
    validado = validar_painel_oracle(painel)
    serie = validado[["codigo_ibge", "ano_mes", "atendimentos"]].copy()
    serie["atendimentos"] = pd.to_numeric(serie["atendimentos"], errors="coerce")
    matriz_completa = p.matriz_serie(serie, ate=p.COMPETENCIA_INCOMPLETA)
    conferencia = conferir_com_csv(matriz_completa)
    if not conferencia["identica_ao_csv_eda"]:
        raise ValueError("Série do Oracle difere do CSV da EDA; treino bloqueado.")
    matriz = p.matriz_serie(serie)  # até 2026-07 (agosto/2026 isolado)
    acad = p.executar_rodada(matriz, p.RODADA_ACADEMICA, usar_lstm=usar_lstm)
    oper = p.executar_rodada(matriz, p.RODADA_OPERACIONAL, usar_lstm=usar_lstm)
    principal = p.modelo_por_menor_mae(acad.metricas)
    nomes = validado.drop_duplicates("codigo_ibge").set_index("codigo_ibge")["municipio"]
    linhas = []
    for i, codigo in enumerate(oper.codigos):
        for j, mes in enumerate(p.RODADA_OPERACIONAL.meses_saida):
            linhas.append({
                "codigo_ibge": int(codigo), "municipio": nomes.loc[codigo], "ano_mes": mes,
                "previsto": float(oper.previsoes[principal][i, j]),
                "previsto_baseline": float(oper.previsoes["ridge"][i, j]),
                "previsto_lstm": (float(oper.previsoes["lstm"][i, j]) if "lstm" in oper.previsoes else None),
                "modelo_principal": principal, "simulado": False,
            })
    predicoes = pd.DataFrame(linhas)
    comparacao = {}
    for nome, ref in REFERENCIA_EDA.items():
        if isinstance(ref, dict) and nome in acad.metricas:
            obtido = acad.metricas[nome]
            comparacao[nome] = {"eda": ref, "reproduzido": {"mae": obtido["mae"], "rmse": obtido["rmse"]},
                                "dif_mae": round(obtido["mae"] - ref["mae"], 2),
                                "dif_rmse": round(obtido["rmse"] - ref["rmse"], 2)}
    contadores = validado.attrs["validacao_painel"]["contadores"]
    metricas = {
        "versao_metodologia": "protocolo-notebook02-v1",
        "gerado_em": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "commit_codigo": _commit(),
        "fonte_dados": "Oracle FIAP REABMAP_SIA_MENSAL (carga do CSV canônico da EDA, SHA-256 376126023ed39b8f…)",
        "unidade": "procedimentos aprovados (SIA/SUS, SIGTAP 0302) por município de residência e mês de processamento",
        "nao_equivale_a": ["pacientes", "demanda reprimida", "necessidade assistencial"],
        "serie": {"municipios": int(matriz_completa.shape[0]), "competencias": int(matriz_completa.shape[1]),
                  "ausencias_declaradas": int(contadores["ausencias_declaradas"]),
                  "zeros_armazenados": int(contadores["zeros_armazenados"]),
                  "competencia_incompleta_excluida": p.COMPETENCIA_INCOMPLETA,
                  "tratamento_ausencias": "preservadas como nulas; somente janelas completas",
                  **conferencia},
        "protocolo": {"lookback": p.LOOKBACK, "horizonte": p.HORIZONTE,
                      "min_janelas_treino": p.MIN_JANELAS_TREINO, "transformacao": "log1p + StandardScaler (ajuste)",
                      "lstm": "LSTM(16)+Dense(3), Adam(1e-3), MSE, EarlyStopping(val_loss, patience=7), 50 épocas, batch 32, seed 42",
                      "ridge": "Ridge(alpha=1.0)", "media_movel": "média dos 3 meses de entrada"},
        "academico": {
            "descricao": "Reprodução do teste do notebook 02 (trilha acadêmica, não é desempenho da aplicação em produção)",
            "meses_teste": p.RODADA_ACADEMICA.meses_saida, "diagnostico": acad.diagnostico,
            "metricas": acad.metricas, "comparacao_eda": comparacao,
            "modelo_menor_mae": principal,
        },
        "operacional": {
            "descricao": "Previsão publicada no Oracle e exibida na aplicação",
            "meses_entrada": p.RODADA_OPERACIONAL.meses_entrada,
            "meses_previstos": p.RODADA_OPERACIONAL.meses_saida,
            "municipios_com_previsao": len(oper.codigos),
            "municipios_sem_previsao": int(matriz_completa.shape[0]) - len(oper.codigos),
            "criterio": "entrada mai–jul/2026 completa e ≥8 janelas completas de treino até jul/2026",
            "modelo_publicado": principal, "modelo_publicado_nome": NOMES[principal],
            "criterio_modelo": "menor MAE no teste acadêmico (mai–jul/2026)",
            "diagnostico": oper.diagnostico,
            "observacao_agosto": "ago/2026 observado é parcial (competência incompleta); não comparar com a previsão de agosto.",
        },
        "modelo_principal": principal,
        "simulado": False,
    }
    return {"metricas": metricas, "predicoes": predicoes, "artefatos": oper.artefatos,
            "painel": validado}


def executar(*, persistir: bool = False, usar_lstm: bool = True) -> dict:
    from src.db.persistencia import ler_municipios, ler_painel

    res = calcular(ler_painel(), usar_lstm=usar_lstm)
    from src.indice import calcular_indice_operacional

    indice = calcular_indice_operacional(
        res["predicoes"], ler_municipios(preservar_flags=True),
        meses_previstos=res["metricas"]["operacional"]["meses_previstos"],
    )
    res["metricas"]["indice"] = indice.attrs["auditoria_indice"]
    if persistir:
        import joblib
        from src.db.persistencia import gravar_indice, gravar_predicoes, registrar_log

        pasta = RAIZ / "models"
        pasta.mkdir(exist_ok=True)
        joblib.dump({"scaler": res["artefatos"]["scaler"], "ridge": res["artefatos"]["ridge"],
                     "versao_metodologia": res["metricas"]["versao_metodologia"],
                     "meses_entrada": res["metricas"]["operacional"]["meses_entrada"]},
                    pasta / "modelo_baseline.joblib")
        if res["artefatos"].get("lstm") is not None:
            res["artefatos"]["lstm"].save(pasta / "modelo_lstm.keras")
        (pasta / "metricas.json").write_text(json.dumps(res["metricas"], ensure_ascii=False, indent=2),
                                             encoding="utf-8")
        n = gravar_predicoes(res["predicoes"])
        ac = res["metricas"]["academico"]["metricas"]
        registrar_log("treino", "ok", n, (
            f"protocolo notebook02 lookback=3; acad 197mun MAE mm={ac['media_movel']['mae']} "
            f"lstm={ac.get('lstm', {}).get('mae')} ridge={ac['ridge']['mae']}; publicado="
            f"{res['metricas']['modelo_principal']}; previsao ago-out/2026 "
            f"{res['metricas']['operacional']['municipios_com_previsao']} mun"))
        k = gravar_indice(indice)
        registrar_log("indice", "ok", k, "indice experimental relativo; so municipios com previsao valida")
    return {"metricas": res["metricas"], "n_predicoes": len(res["predicoes"]), "n_indice": len(indice)}


if __name__ == "__main__":
    import sys

    out = executar(persistir="--gravar" in sys.argv)
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
