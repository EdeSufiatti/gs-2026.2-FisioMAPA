"""Ingestão oficial: APIs/FTP públicos → Oracle FIAP.

Fase ágil: RECORTE=sudoeste (37 municípios).
Fase completa: RECORTE=parana (399 municípios).

Os .dbc do DATASUS são processados em pasta temporária e apagados;
só o agregado do recorte fica no Oracle.
"""
from __future__ import annotations

import re

import pandas as pd

from src.caminhos import SIA_MESES, garantir_pastas
from src.db.criar_schema import garantir_schema
from src.db.persistencia import (
    contar_municipios,
    contar_sia,
    gravar_municipios,
    gravar_sia_competencia,
    registrar_log,
)
from src.ingestao.datasus_pr import (
    SIA_DIR,
    _listar,
    _meses_recentes,
    baixar_cnes_fisioterapeutas,
    mapa_ibge6_para_7,
    processar_sia_arquivo,
)
from src.ingestao.http_ibge import cadastro_oficial
from src.ingestao.recorte import aplicar_recorte, descricao_recorte, recorte_atual


def _completar_grade(agreg: pd.DataFrame, codigos7: list[int], ano_mes: str) -> pd.DataFrame:
    base = pd.DataFrame({"codigo_ibge": codigos7})
    base["ano_mes"] = ano_mes
    if agreg.empty:
        mesclado = base.copy()
        mesclado["atendimentos"] = 0
    else:
        filtrado = agreg[agreg["codigo_ibge"].isin(codigos7)]
        mesclado = base.merge(
            filtrado[["codigo_ibge", "atendimentos"]],
            on="codigo_ibge",
            how="left",
        )
        mesclado["atendimentos"] = mesclado["atendimentos"].fillna(0).astype(int)
    mesclado["simulado"] = False
    mesclado["fonte"] = (
        "DATASUS SIA/SUS arquivos PAPR, subgrupo SIGTAP 03.02, "
        "PA_QTDAPR agregada por município de residência (PA_MUNPCN)"
    )
    return mesclado


def _competencias_completas(codigos7: list[int]) -> set[str]:
    """Competências SIA já gravadas com grade completa do recorte (retomável após queda)."""
    from src.db.conexao import conectar

    esperado = len(codigos7)
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT ano_mes, COUNT(*) FROM reabmap_sia_mensal GROUP BY ano_mes"
            )
            return {str(ano) for ano, n in cur.fetchall() if int(n) >= esperado}


def _ingerir_sia(codigos7: list[int], n_meses: int) -> dict:
    mapa = mapa_ibge6_para_7(codigos7)
    # O FTP só entrega PAPR estadual; o mapa/filtro restringe ao recorte.
    # Pode haver várias partes no mesmo mês (ex.: PAPR2603a.dbc + PAPR2603b.dbc).
    nomes = _meses_recentes(_listar(SIA_DIR, "PAPR"), "PAPR", n_meses)
    if not nomes:
        raise RuntimeError("O FTP do DATASUS não listou arquivos PAPR (Paraná).")

    por_mes: dict[str, list[str]] = {}
    for nome in nomes:
        m = re.search(r"PAPR(\d{2})(\d{2})", nome, re.I)
        if not m:
            continue
        ano_mes = f"{2000 + int(m.group(1))}-{m.group(2)}"
        por_mes.setdefault(ano_mes, []).append(nome)

    ja = _competencias_completas(codigos7)
    competencias = []
    for ano_mes in sorted(por_mes.keys()):
        if ano_mes in ja:
            print(
                f"Oracle SIA {ano_mes}: já completo — pulando download [{recorte_atual()}]",
                flush=True,
            )
            competencias.append(ano_mes)
            continue
        partes = []
        for nome in por_mes[ano_mes]:
            partes.append(processar_sia_arquivo(nome, mapa))
        if partes:
            agreg = pd.concat(partes, ignore_index=True)
            if not agreg.empty:
                agreg = agreg.groupby(["codigo_ibge", "ano_mes"], as_index=False)["atendimentos"].sum()
            else:
                agreg = pd.DataFrame(columns=["codigo_ibge", "ano_mes", "atendimentos"])
        else:
            agreg = pd.DataFrame(columns=["codigo_ibge", "ano_mes", "atendimentos"])
        grade = _completar_grade(agreg, codigos7, ano_mes)
        n = gravar_sia_competencia(grade, ano_mes)
        competencias.append(ano_mes)
        registrar_log(
            "sia",
            "ok",
            n,
            f"{','.join(por_mes[ano_mes])} → {ano_mes} ({descricao_recorte()})",
        )
        print(f"Oracle SIA {ano_mes}: {n} linhas [{recorte_atual()}]", flush=True)

    return {"competencias": competencias, "linhas": contar_sia()}


def _preparar_oracle_recorte(codigos: list[int]) -> None:
    """Limpa previsões/índice e remove municípios/SIA fora do recorte (mantém SIA completa)."""
    from src.db.conexao import conectar

    lista = ",".join(str(int(c)) for c in codigos)
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM reabmap_predicao")
            cur.execute("DELETE FROM reabmap_indice")
            # Não zera reabmap_sia_mensal inteira: permite retomar FTP após queda.
            if lista:
                cur.execute(
                    f"DELETE FROM reabmap_sia_mensal WHERE codigo_ibge NOT IN ({lista})"
                )
                cur.execute(
                    f"DELETE FROM reabmap_municipio WHERE codigo_ibge NOT IN ({lista})"
                )
        conn.commit()


def executar() -> dict:
    garantir_pastas()
    garantir_schema()
    print(f"Recorte ativo: {descricao_recorte()}", flush=True)

    cadastro = aplicar_recorte(cadastro_oficial())
    cadastro["simulado"] = False
    if cadastro.empty:
        raise RuntimeError("Recorte sem municípios — confira RECORTE no .env.")
    # Retoma SIA já gravada; não zera competências a cada restart.
    _preparar_oracle_recorte(cadastro["codigo_ibge"].tolist())
    n_mun = gravar_municipios(cadastro)
    registrar_log("ibge", "ok", n_mun, descricao_recorte())
    print(f"Oracle municípios: {n_mun}", flush=True)

    sia_info = _ingerir_sia(cadastro["codigo_ibge"].tolist(), SIA_MESES)
    registrar_log(
        "sia_total",
        "ok",
        sia_info["linhas"],
        f"{len(sia_info['competencias'])} competências — {descricao_recorte()}",
    )

    estoque = (
        baixar_cnes_fisioterapeutas(cadastro["codigo_ibge"].tolist())
        .rename_axis("codigo_ibge")
        .reset_index()
    )
    cadastro = cadastro.drop(columns=["fisioterapeutas"], errors="ignore")
    cadastro = cadastro.merge(estoque, on="codigo_ibge", how="left")
    cadastro["fisioterapeutas"] = cadastro["fisioterapeutas"].fillna(0).astype(int)
    cadastro["fisios_por_10k"] = (
        cadastro["fisioterapeutas"] / cadastro["populacao"].clip(lower=1) * 10000
    ).round(2)
    cadastro["fonte"] = (
        cadastro["fonte"].astype(str)
        + "; CNES PFPR, CBO família 2236 (contagem agregada, sem identificação)"
    )
    cadastro["simulado"] = False
    n_mun = gravar_municipios(cadastro)
    registrar_log("cnes", "ok", int((cadastro["fisioterapeutas"] > 0).sum()), "CNES PFPR CBO 2236")

    return {
        "status": "ok",
        "simulado": False,
        "recorte": recorte_atual(),
        "descricao": descricao_recorte(),
        "municipios": int(contar_municipios()),
        "linhas_sia": int(contar_sia()),
        "meses": int(len(sia_info["competencias"])),
        "competencias": sia_info["competencias"],
        "banco": "oracle.fiap.com.br",
    }


if __name__ == "__main__":
    import json

    print(json.dumps(executar(), ensure_ascii=False, indent=2))
