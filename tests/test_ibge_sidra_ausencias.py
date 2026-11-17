"""Regressões SIDRA: zero absoluto publicado não é indisponibilidade.

Resposta sintética reproduz a distribuição observada em consulta PR: 135
traços em 125 municípios (14 na faixa 95–99 e 121 na faixa 100+). Não usa rede.
"""
from copy import deepcopy
from unittest.mock import patch

import pandas as pd
import pytest

from src.ingestao import http_ibge
from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO


def resposta_censo(codigos=(4100103,)):
    return [{"id": "93", "unidade": "Pessoas", "resultados": [
        {"classificacoes": [{"id": "287", "categoria": {idade: "Faixa sintética"}},
                            {"id": "2", "categoria": {"6794": "Total"}},
                            {"id": "286", "categoria": {"113635": "Total"}}],
         "series": [{"localidade": {"id": str(c)}, "serie": {"2022": "1000" if idade == "100362" else "10"}}
                    for c in codigos]}
        for idade in [*http_ibge.IDADES_60MAIS.split(","), "100362"]
    ]}]


def calcular(resposta):
    with patch.object(http_ibge, "_get_json", return_value=resposta), \
         patch.object(http_ibge.urllib.request, "urlopen", side_effect=AssertionError("Rede proibida")):
        return http_ibge.percentual_idosos_censo(somente_pr=True)


def test_reproduz_125_ausencias_corrigindo_apenas_zero_publicado():
    codigos = sorted(MESORREGIAO_POR_CODIGO)
    resposta = resposta_censo(codigos)
    for i in range(121): resposta[0]["resultados"][8]["series"][i]["serie"]["2022"] = "-"
    for i in range(111, 125): resposta[0]["resultados"][7]["series"][i]["serie"]["2022"] = "-"
    original = deepcopy(resposta)
    resultado = calcular(resposta)
    assert len(resultado) == 399 and resultado.pct_idosos.notna().all()
    assert resultado.pct_idosos.iloc[0] == 0.08
    assert resultado.pct_idosos.iloc[111] == 0.07
    diagnostico = resultado.attrs["diagnostico_ibge"]
    assert diagnostico["zeros_absolutos_sidra"] == 135
    assert diagnostico["municipios_com_zero_absoluto"] == 125
    assert diagnostico["zeros_absolutos_por_faixa"] == {"60041": 14, "6653": 121}
    assert diagnostico["municipios_sem_percentual"] == []
    assert resposta == original


@pytest.mark.parametrize("faixa", range(9))
def test_traco_em_qualquer_faixa_e_zero_absoluto(faixa):
    resposta = resposta_censo()
    resposta[0]["resultados"][faixa]["series"][0]["serie"]["2022"] = "-"
    assert calcular(resposta).pct_idosos.item() == 0.08


@pytest.mark.parametrize("ausente", [None, "", "...", "..", "X", "x", "…"])
def test_indisponibilidade_nao_vira_zero(ausente):
    resposta = resposta_censo()
    resposta[0]["resultados"][8]["series"][0]["serie"]["2022"] = ausente
    resultado = calcular(resposta)
    assert pd.isna(resultado.pct_idosos.item())
    causa = resultado.attrs["diagnostico_ibge"]["municipios_sem_percentual"][0]
    assert causa["motivo"] == "faixas_etarias_sem_valor"
    assert causa["faixas_sem_valor"] == ["6653"]
    assert causa["simbolos_sem_valor"]["6653"] == ausente


def test_faixa_sem_linha_nao_e_completada_com_zero():
    resposta = resposta_censo()
    del resposta[0]["resultados"][8]
    resultado = calcular(resposta)
    assert pd.isna(resultado.pct_idosos.item())
    assert resultado.attrs["diagnostico_ibge"]["municipios_sem_percentual"][0]["faixas_sem_valor"] == ["6653"]


def test_nove_zeros_absolutos_publicados_resultam_em_proporcao_zero():
    resposta = resposta_censo()
    for bloco in resposta[0]["resultados"][:9]: bloco["series"][0]["serie"]["2022"] = "-"
    assert calcular(resposta).pct_idosos.item() == 0.0


@pytest.mark.parametrize("total,motivo", [("-", "total_censitario_zero"), ("...", "total_censitario_sem_valor")])
def test_total_sem_denominador_valido_nao_gera_proporcao(total, motivo):
    resposta = resposta_censo()
    resposta[0]["resultados"][-1]["series"][0]["serie"]["2022"] = total
    resultado = calcular(resposta)
    assert resultado.empty
    assert resultado.attrs["diagnostico_ibge"]["municipios_sem_percentual"][0]["motivo"] == motivo


def test_cadastro_ibge_propaga_diagnostico_sem_perder_municipios():
    codigos = sorted(MESORREGIAO_POR_CODIGO)
    idosos = calcular(resposta_censo(codigos))
    base = pd.DataFrame({"codigo_ibge": codigos, "municipio": ["Sintético"] * 399})
    with patch.object(http_ibge, "municipios_pr", return_value=base), \
         patch.object(http_ibge, "populacao_estimada", return_value=(pd.DataFrame({"codigo_ibge": codigos, "populacao": [1000] * 399}), "2026")), \
         patch.object(http_ibge, "percentual_idosos_censo", return_value=idosos), \
         patch.object(http_ibge, "coordenadas_municipios", return_value=pd.DataFrame({"codigo_ibge": codigos, "lat": [-25] * 399, "lon": [-52] * 399})), \
         patch.object(http_ibge.urllib.request, "urlopen", side_effect=AssertionError("Rede proibida")):
        resultado = http_ibge.cadastro_oficial(somente_pr=True)
    assert len(resultado) == 399
    assert resultado.attrs["diagnostico_ibge"] == idosos.attrs["diagnostico_ibge"]
