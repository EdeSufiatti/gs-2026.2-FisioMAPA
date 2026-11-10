"""Gera um recorte simulado, no formato dos dados oficiais, para o pipeline rodar hoje.

A série imita produção ambulatorial de fisioterapia (SIA/SUS, grupo 03.02),
estoque de fisioterapeutas (CNES) e população (IBGE). Nenhum valor deve ser
apresentado como dado real: a coluna simulado permanece verdadeira.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.caminhos import DATA_SAMPLE, garantir_pastas

MUNICIPIOS = [
    # codigo_ibge, nome, lat, lon, pop, pct_idosos, fisios, base_atendimentos
    (3550308, "São Paulo", -23.55, -46.63, 11450000, 0.15, 8200, 48000),
    (3518800, "Guarulhos", -23.45, -46.53, 1290000, 0.12, 610, 5200),
    (3534401, "Osasco", -23.53, -46.79, 690000, 0.14, 340, 2800),
    (3547809, "Santo André", -23.66, -46.53, 720000, 0.16, 410, 3100),
    (3548708, "São Bernardo do Campo", -23.69, -46.56, 810000, 0.15, 390, 3000),
    (3513801, "Diadema", -23.69, -46.62, 390000, 0.12, 150, 1400),
    (3529401, "Mauá", -23.67, -46.46, 420000, 0.11, 140, 1300),
    (3509502, "Campinas", -22.91, -47.06, 1130000, 0.15, 720, 6100),
    (3525904, "Jundiaí", -23.19, -46.88, 420000, 0.16, 250, 1900),
    (3538709, "Piracicaba", -22.73, -47.65, 400000, 0.16, 210, 1700),
    (3552205, "Sorocaba", -23.50, -47.46, 690000, 0.15, 330, 2600),
    (3549904, "São José dos Campos", -23.18, -45.89, 730000, 0.14, 380, 2900),
    (3548500, "Santos", -23.96, -46.33, 430000, 0.20, 280, 2400),
    (3543402, "Ribeirão Preto", -21.18, -47.81, 700000, 0.16, 430, 3200),
    (3516200, "Franca", -20.54, -47.40, 350000, 0.15, 140, 1200),
    (3506003, "Bauru", -22.31, -49.06, 370000, 0.16, 180, 1500),
    (3549805, "São José do Rio Preto", -20.81, -49.38, 460000, 0.17, 240, 1900),
    (3502804, "Araçatuba", -21.21, -50.43, 200000, 0.18, 90, 800),
    (3541406, "Presidente Prudente", -22.12, -51.39, 230000, 0.18, 110, 950),
    (3529004, "Marília", -22.21, -49.95, 240000, 0.17, 120, 1000),
]


def gerar(n_meses: int = 36, semente: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devolve (serie mensal, cadastro municipal)."""
    rng = np.random.default_rng(semente)
    inicio = pd.Timestamp("2022-01-01")
    meses = pd.date_range(inicio, periods=n_meses, freq="MS")
    cadastro_linhas = []
    serie_linhas = []
    for codigo, nome, lat, lon, pop, pct_idosos, fisios, base in MUNICIPIOS:
        cadastro_linhas.append(
            {
                "codigo_ibge": codigo,
                "municipio": nome,
                "lat": lat,
                "lon": lon,
                "populacao": pop,
                "pct_idosos": pct_idosos,
                "fisioterapeutas": fisios,
                "fisios_por_10k": round(fisios / pop * 10000, 2),
                "simulado": True,
                "fonte": "amostra ilustrativa no formato SIA/CNES/IBGE",
            }
        )
        tendencia = np.linspace(0, 0.12, n_meses)
        sazonia = 0.08 * np.sin(np.arange(n_meses) * 2 * np.pi / 12)
        ruido = rng.normal(0, 0.04, n_meses)
        # Alguns municípios "apertados" (poucos fisios, demanda crescente)
        aperto = 1.0 + (0.25 if fisios / pop * 10000 < 5 else 0)
        atend = (base * (1 + tendencia + sazonia + ruido) * aperto).clip(min=20).round().astype(int)
        for mes, valor in zip(meses, atend):
            serie_linhas.append(
                {
                    "codigo_ibge": codigo,
                    "municipio": nome,
                    "ano_mes": mes.strftime("%Y-%m"),
                    "atendimentos": int(valor),
                    "simulado": True,
                }
            )
    return pd.DataFrame(serie_linhas), pd.DataFrame(cadastro_linhas)


def salvar() -> tuple[Path, Path]:
    garantir_pastas()
    DATA_SAMPLE.mkdir(parents=True, exist_ok=True)
    serie, cadastro = gerar()
    p_serie = DATA_SAMPLE / "sia_fisioterapia_mensal.csv"
    p_cad = DATA_SAMPLE / "cnes_ibge_municipios.csv"
    serie.to_csv(p_serie, index=False)
    cadastro.to_csv(p_cad, index=False)
    return p_serie, p_cad


if __name__ == "__main__":
    a, b = salvar()
    print(f"Amostra gravada em {a} e {b}")
