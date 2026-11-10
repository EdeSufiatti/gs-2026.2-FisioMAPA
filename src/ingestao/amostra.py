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
    # pop e fisios desta lista são ilustrativos (simulado=True), os códigos IBGE são reais do Paraná.
    (4106902, "Curitiba", -25.43, -49.27, 1773000, 0.16, 2100, 18000),
    (4113700, "Londrina", -23.31, -51.17, 555000, 0.16, 480, 4200),
    (4115200, "Maringá", -23.42, -51.93, 430000, 0.15, 390, 3400),
    (4119905, "Ponta Grossa", -25.09, -50.16, 355000, 0.15, 250, 2300),
    (4104808, "Cascavel", -24.96, -53.46, 332000, 0.14, 230, 2100),
    (4108304, "Foz do Iguaçu", -25.55, -54.59, 285000, 0.13, 180, 1700),
    (4125506, "São José dos Pinhais", -25.53, -49.21, 329000, 0.12, 190, 1800),
    (4105805, "Colombo", -25.29, -49.22, 240000, 0.12, 110, 1100),
    (4109401, "Guarapuava", -25.39, -51.46, 182000, 0.15, 100, 900),
    (4118204, "Paranaguá", -25.52, -48.51, 150000, 0.15, 80, 750),
    (4101804, "Araucária", -25.59, -49.41, 150000, 0.11, 70, 680),
    (4127700, "Toledo", -24.71, -53.74, 150000, 0.14, 90, 800),
    (4101408, "Apucarana", -23.55, -51.46, 136000, 0.16, 80, 700),
    (4119152, "Pinhais", -25.44, -49.19, 135000, 0.13, 70, 650),
    (4104204, "Campo Largo", -25.46, -49.53, 136000, 0.13, 65, 620),
    (4118501, "Pato Branco", -26.23, -52.67, 90000, 0.16, 70, 550),
    (4108403, "Francisco Beltrão", -26.08, -53.05, 93000, 0.15, 60, 500),
    (4128104, "Umuarama", -23.77, -53.32, 112000, 0.16, 70, 580),
    (4119508, "Piraquara", -25.44, -49.06, 118000, 0.11, 45, 420),
    (4104303, "Campo Mourão", -24.05, -52.38, 94000, 0.16, 55, 480),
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
