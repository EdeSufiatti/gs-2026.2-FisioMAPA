"""Leituras HTTP oficiais do IBGE (Paraná ou Brasil, conforme RECORTE)."""
from __future__ import annotations

import gzip
import json
import math
import urllib.request
from collections import defaultdict

import pandas as pd

UF_IBGE = 41
UFS_BRASIL = [
    11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27,
    28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53,
]
UA = "ReabMap-FIAP/1.0 (projeto academico)"
IDADES_60MAIS = "93095,93096,93097,93098,49108,49109,60040,60041,6653"


def _recorte_nacional() -> bool:
    try:
        from src.ingestao.recorte import recorte_atual
        return recorte_atual() == "brasil"
    except Exception:
        return False


def _ufs() -> list[int]:
    return list(UFS_BRASIL) if _recorte_nacional() else [UF_IBGE]


def _get(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Accept-Encoding": "gzip", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        corpo = resp.read()
    if corpo[:2] == b"\x1f\x8b":
        corpo = gzip.decompress(corpo)
    return corpo


def _get_json(url: str, timeout: int = 120):
    return json.loads(_get(url, timeout=timeout))


def municipios_pr() -> pd.DataFrame:
    if _recorte_nacional():
        dados = _get_json("https://servicodados.ibge.gov.br/api/v1/localidades/municipios")
    else:
        dados = _get_json(
            f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{UF_IBGE}/municipios"
        )
    linhas = [{"codigo_ibge": int(item["id"]), "municipio": item["nome"]} for item in dados]
    if not _recorte_nacional() and len(linhas) != 399:
        raise RuntimeError(f"IBGE deveria devolver 399 municípios do PR; veio {len(linhas)}.")
    return pd.DataFrame(linhas).sort_values("codigo_ibge").reset_index(drop=True)


def _ultimo_periodo(agregado: str) -> str:
    periodos = _get_json(f"https://servicodados.ibge.gov.br/api/v3/agregados/{agregado}/periodos")
    return str(periodos[-1]["id"])


def populacao_estimada() -> tuple[pd.DataFrame, str]:
    ano = _ultimo_periodo("6579")
    linhas = []
    for uf in _ufs():
        url = (
            f"https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/{ano}"
            f"/variaveis/9324?localidades=N6[N3[{uf}]]"
        )
        bloco = _get_json(url, timeout=180)[0]["resultados"][0]["series"]
        for serie in bloco:
            valor = serie["serie"].get(ano)
            if valor in (None, "...", "-"):
                continue
            linhas.append({"codigo_ibge": int(serie["localidade"]["id"]), "populacao": int(valor)})
    return pd.DataFrame(linhas), ano


def percentual_idosos_censo() -> pd.DataFrame:
    # Todas as nove faixas de 60+ são essenciais: falta não é contagem zero.
    faixas_esperadas = set(IDADES_60MAIS.split(","))
    idosos: dict[int, dict[str, float]] = defaultdict(dict)
    totais: dict[int, float] = {}
    vistos: set[tuple[int, str]] = set()
    for uf in _ufs():
        url = (
            "https://servicodados.ibge.gov.br/api/v3/agregados/9514/periodos/2022/variaveis/93"
            f"?localidades=N6[N3[{uf}]]"
            f"&classificacao=287[{IDADES_60MAIS},100362]|2[6794]|286[113635]"
        )
        resposta = _get_json(url, timeout=180)
        if (not isinstance(resposta, list) or len(resposta) != 1
                or str(resposta[0].get("id")) != "93"
                or resposta[0].get("unidade") != "Pessoas"):
            raise ValueError("Resposta censitária exige variável 93, unidade Pessoas.")
        resultados = resposta[0]["resultados"]
        for bloco in resultados:
            classificacoes = bloco["classificacoes"]
            recorte = {}
            for classificacao in classificacoes:
                id_classe = str(classificacao["id"])
                categorias = classificacao["categoria"]
                if id_classe in recorte or len(categorias) != 1:
                    raise ValueError("Classificação censitária ambígua ou duplicada.")
                recorte[id_classe] = str(next(iter(categorias)))
            if (set(recorte) != {"287", "2", "286"}
                    or recorte["2"] != "6794" or recorte["286"] != "113635"):
                raise ValueError("Recorte censitário exige sexo e declaração da idade totais.")
            chave = recorte["287"]
            if chave not in faixas_esperadas | {"100362"}:
                raise ValueError("Faixa etária censitária desconhecida.")
            for serie in bloco["series"]:
                codigo = int(serie["localidade"]["id"])
                if (codigo, chave) in vistos:
                    raise ValueError("Faixa etária ou total censitário municipal duplicado.")
                vistos.add((codigo, chave))
                if set(serie["serie"]) - {"2022"}:
                    raise ValueError("Resposta censitária contém período diferente de 2022.")
                bruto = serie["serie"].get("2022")
                if bruto in (None, "", "...", "-"):
                    continue
                valor = float(bruto)
                if not math.isfinite(valor) or valor < 0 or valor != int(valor):
                    raise ValueError("Contagem censitária deve ser inteira, finita e não negativa.")
                if chave == "100362":
                    if codigo in totais:
                        raise ValueError("Total censitário municipal duplicado.")
                    totais[codigo] = valor
                else:
                    if chave not in faixas_esperadas or chave in idosos[codigo]:
                        raise ValueError("Faixa etária censitária desconhecida ou duplicada.")
                    idosos[codigo][chave] = valor
    linhas = []
    for codigo, total in totais.items():
        if total <= 0:
            continue
        proporcao = pd.NA
        if set(idosos[codigo]) == faixas_esperadas:
            soma = sum(idosos[codigo].values())
            if soma > total:
                raise ValueError("Soma de faixas etárias excede o total censitário.")
            proporcao = round(soma / total, 6)
        linhas.append({"codigo_ibge": codigo, "pct_idosos": proporcao})
    return pd.DataFrame(linhas, columns=["codigo_ibge", "pct_idosos"])


def _centroide(geometria: dict) -> tuple[float, float] | None:
    tipo = geometria.get("type")
    coords = geometria.get("coordinates")
    if not coords:
        return None

    def anel_centro(anel) -> tuple[float, float, float]:
        area = cx = cy = 0.0
        pts = anel
        for i in range(len(pts) - 1):
            x1, y1 = pts[i][0], pts[i][1]
            x2, y2 = pts[i + 1][0], pts[i + 1][1]
            cruz = x1 * y2 - x2 * y1
            area += cruz
            cx += (x1 + x2) * cruz
            cy += (y1 + y2) * cruz
        if abs(area) < 1e-12:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            return (sum(xs) / len(xs), sum(ys) / len(ys), 0.0)
        area *= 0.5
        return (cx / (6 * area), cy / (6 * area), abs(area))

    if tipo == "Polygon":
        x, y, _ = anel_centro(coords[0])
        return y, x  # lat, lon
    if tipo == "MultiPolygon":
        melhor = None
        for poligono in coords:
            x, y, area = anel_centro(poligono[0])
            if melhor is None or area > melhor[2]:
                melhor = (x, y, area)
        if melhor:
            return melhor[1], melhor[0]
    return None


def coordenadas_municipios() -> pd.DataFrame:
    linhas = []
    for uf in _ufs():
        url = (
            f"https://servicodados.ibge.gov.br/api/v3/malhas/estados/{uf}"
            "?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=municipio"
        )
        geo = json.loads(_get(url, timeout=180))
        for feat in geo.get("features", []):
            props = feat.get("properties") or {}
            codigo = props.get("codarea") or props.get("code") or props.get("id")
            centro = _centroide(feat.get("geometry") or {})
            if not codigo or not centro:
                continue
            lat, lon = centro
            linhas.append({"codigo_ibge": int(codigo), "lat": round(lat, 6), "lon": round(lon, 6)})
    return pd.DataFrame(linhas)


def cadastro_oficial() -> pd.DataFrame:
    base = municipios_pr()
    pop, ano_pop = populacao_estimada()
    idosos = percentual_idosos_censo()
    coords = coordenadas_municipios()
    painel = (
        base.merge(pop, on="codigo_ibge", how="left")
        .merge(idosos, on="codigo_ibge", how="left")
        .merge(coords, on="codigo_ibge", how="left")
    )
    # IBGE não fornece estoque CNES: ausência de obtenção não é zero observado.
    painel["fisioterapeutas"] = pd.Series(pd.NA, index=painel.index, dtype="Int64")
    painel["fisios_por_10k"] = pd.Series(pd.NA, index=painel.index, dtype="Float64")
    painel["simulado"] = False
    if _recorte_nacional():
        painel["fonte"] = (
            f"IBGE Localidades (Brasil); estimativa populacional agregado 6579 ({ano_pop}); "
            "Censo 2022 SIDRA 9514 (60 anos ou mais); malha IBGE (centroide)"
        )
    else:
        painel["fonte"] = (
            f"IBGE Localidades UF 41; estimativa populacional agregado 6579 ({ano_pop}); "
            "Censo 2022 SIDRA 9514 (60 anos ou mais); malha IBGE (centroide)"
        )
    if not _recorte_nacional() and len(painel) != 399:
        raise RuntimeError(f"Cadastro oficial incompleto: {len(painel)} municípios.")
    return painel
