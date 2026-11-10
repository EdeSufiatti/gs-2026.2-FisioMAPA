"""Ponto de entrada da ingestão.

Hoje, por padrão, copia a amostra local (USAR_AMOSTRA=true) para data/raw.
A função baixar_fontes_oficiais() fica pronta para, depois, trocar a amostra
pelos arquivos do DATASUS, CNES e IBGE — e é a mesma função que você cola na Lambda.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from src.caminhos import DATA_RAW, DATA_SAMPLE, USAR_AMOSTRA, garantir_pastas
from src.ingestao.amostra import salvar as gerar_amostra


def baixar_fontes_oficiais(destino: Path = DATA_RAW) -> Path:
    """Reservado para a ingestão real.

    Fontes (agregadas, sem dado de paciente):
    - DATASUS SIA/SUS (UF=PR): produção ambulatorial (arquivos PA) dos procedimentos do subgrupo SIGTAP 03.02 (Fisioterapia), por município e competência
    - CNES: contagem de fisioterapeutas (CBO família 2236) por município do Paraná, sem nome de profissional
    - IBGE: estimativa de população dos municípios (UF 41) e Censo 2022 para o percentual de idosos

    Não implementamos o FTP do DATASUS neste recorte de 9 dias para não
    prender a PoC numa integração instável. O contrato de colunas é o da amostra.
    """
    raise NotImplementedError(
        "Ingestão oficial fica para a evolução. Rode com USAR_AMOSTRA=true "
        "ou coloque os CSVs já baixados em data/raw/ com as colunas da amostra."
    )


def executar() -> dict:
    garantir_pastas()
    if USAR_AMOSTRA:
        gerar_amostra()
        for nome in ("sia_fisioterapia_mensal.csv", "cnes_ibge_municipios.csv"):
            origem = DATA_SAMPLE / nome
            alvo = DATA_RAW / nome
            shutil.copy2(origem, alvo)
        return {"status": "ok", "simulado": True, "pasta": str(DATA_RAW)}
    # Se o usuário já depositou arquivos oficiais em data/raw, só confirma.
    esperados = [DATA_RAW / "sia_fisioterapia_mensal.csv", DATA_RAW / "cnes_ibge_municipios.csv"]
    if all(p.exists() for p in esperados):
        return {"status": "ok", "simulado": False, "pasta": str(DATA_RAW)}
    return baixar_fontes_oficiais()


if __name__ == "__main__":
    print(executar())
