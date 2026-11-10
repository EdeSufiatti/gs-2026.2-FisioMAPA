"""Ingestão oficial: APIs/FTP públicos → Oracle FIAP.

Modos (RECORTE):
- sudoeste — 37 municípios (fase ágil)
- parana   — 399 de uma vez
- regioes  — Paraná inteiro, mesorregião por mesorregião (overnight)

IMPORTANTE:
- NUNCA apaga/trunca REABMAP_MUNICIPIO nem REABMAP_SIA_MENSAL.
- Só INSERT/MERGE do que ainda não está no Oracle (retomável).
- Microdados .dbc/.dbf só em temp e são apagados a cada arquivo/competência.
"""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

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
from src.ingestao.disco import (
    aguardar_espaco,
    garantir_log,
    limpar_lixo_reabmap,
    livre_gb,
    melhor_temp_dir,
)
from src.ingestao.http_ibge import cadastro_oficial
from src.ingestao.recorte import (
    TOTAL_MUNICIPIOS_PR,
    aplicar_recorte,
    descricao_recorte,
    mesorregioes_pr,
    recorte_atual,
)


def _log(msg: str, log_path: Path | None = None) -> None:
    linha = f"{datetime.now().isoformat(timespec='seconds')} | {msg}"
    print(linha, flush=True)
    caminho = log_path or garantir_log()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arq:
        arq.write(linha + "\n")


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
    """Competências em que TODOS os códigos do lote já existem (retomável)."""
    from collections import defaultdict

    from src.db.conexao import conectar

    esperado = {int(c) for c in codigos7}
    if not esperado:
        return set()
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT ano_mes, codigo_ibge FROM reabmap_sia_mensal")
            por_mes: dict[str, set[int]] = defaultdict(set)
            for ano, cod in cur.fetchall():
                por_mes[str(ano)].add(int(cod))
    return {am for am, codes in por_mes.items() if esperado.issubset(codes)}


def _contar_sia_municipios() -> int:
    from src.db.conexao import conectar

    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(DISTINCT codigo_ibge) FROM reabmap_sia_mensal")
            return int(cur.fetchone()[0])


def _ingerir_sia(
    codigos7: list[int],
    n_meses: int,
    log_path: Path | None = None,
    rotulo: str = "",
) -> dict:
    mapa = mapa_ibge6_para_7(codigos7)
    # O FTP só entrega PAPR estadual; o mapa/filtro restringe ao lote atual.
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
    inseridas = 0
    puladas = 0
    temp = melhor_temp_dir()
    tag = rotulo or recorte_atual()

    for ano_mes in sorted(por_mes.keys()):
        livre = aguardar_espaco(caminho=temp, log_fn=lambda m: _log(m, log_path))
        if ano_mes in ja:
            puladas += 1
            _log(
                f"SIA {ano_mes}: já completo para {len(codigos7)} mun. "
                f"— pulando download [{tag}] | disco={livre:.1f}GB",
                log_path,
            )
            competencias.append(ano_mes)
            continue
        partes = []
        for nome in por_mes[ano_mes]:
            aguardar_espaco(caminho=temp, log_fn=lambda m: _log(m, log_path))
            partes.append(processar_sia_arquivo(nome, mapa))
            limpar_lixo_reabmap(temp)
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
        inseridas += int(n)
        competencias.append(ano_mes)
        registrar_log(
            "sia",
            "ok",
            n,
            f"{','.join(por_mes[ano_mes])} → {ano_mes} ({tag})",
        )
        _log(
            f"SIA {ano_mes}: +{n} inseridas / {len(codigos7) - n} já existiam "
            f"[{tag}] | disco={livre_gb(temp):.1f}GB",
            log_path,
        )

    return {
        "competencias": competencias,
        "linhas": contar_sia(),
        "inseridas": inseridas,
        "puladas": puladas,
    }


def _enriquecer_cnes(cadastro: pd.DataFrame, log_path: Path | None = None) -> pd.DataFrame:
    aguardar_espaco(log_fn=lambda m: _log(m, log_path))
    estoque = (
        baixar_cnes_fisioterapeutas(cadastro["codigo_ibge"].tolist())
        .rename_axis("codigo_ibge")
        .reset_index()
    )
    limpar_lixo_reabmap(melhor_temp_dir())
    out = cadastro.drop(columns=["fisioterapeutas"], errors="ignore")
    out = out.merge(estoque, on="codigo_ibge", how="left")
    out["fisioterapeutas"] = out["fisioterapeutas"].fillna(0).astype(int)
    out["fisios_por_10k"] = (
        out["fisioterapeutas"] / out["populacao"].clip(lower=1) * 10000
    ).round(2)
    out["fonte"] = (
        out["fonte"].astype(str)
        + "; CNES PFPR, CBO família 2236 (contagem agregada, sem identificação)"
    )
    out["simulado"] = False
    return out


def _executar_lote(
    cadastro: pd.DataFrame,
    rotulo: str,
    log_path: Path | None = None,
    munics_feitos: int = 0,
) -> dict:
    """Upsert municípios + SIA + CNES do lote. Nunca apaga o que já está no Oracle."""
    cadastro = cadastro.copy()
    cadastro["simulado"] = False
    codigos = cadastro["codigo_ibge"].tolist()
    _log(
        f"LOTE início: {rotulo} | {len(codigos)} mun. | "
        f"progresso PR ~{munics_feitos}/{TOTAL_MUNICIPIOS_PR} | "
        f"disco={livre_gb(melhor_temp_dir()):.1f}GB",
        log_path,
    )
    n_mun = gravar_municipios(cadastro)
    registrar_log("ibge", "ok", n_mun, rotulo)
    _log(f"Oracle municípios upsert: {n_mun} [{rotulo}]", log_path)

    sia_info = _ingerir_sia(codigos, SIA_MESES, log_path=log_path, rotulo=rotulo)

    cadastro = _enriquecer_cnes(cadastro, log_path=log_path)
    n_mun = gravar_municipios(cadastro)
    registrar_log(
        "cnes",
        "ok",
        int((cadastro["fisioterapeutas"] > 0).sum()),
        f"CNES PFPR CBO 2236 ({rotulo})",
    )
    _log(
        f"LOTE fim: {rotulo} | SIA inseridas={sia_info['inseridas']} "
        f"comp.puladas={sia_info['puladas']} | mun_oracle={contar_municipios()} "
        f"sia_mun={_contar_sia_municipios()} sia_linhas={contar_sia()}",
        log_path,
    )
    return {
        "rotulo": rotulo,
        "municipios_lote": len(codigos),
        "sia": sia_info,
        "municipios_oracle": int(contar_municipios()),
        "sia_municipios": int(_contar_sia_municipios()),
        "sia_linhas": int(contar_sia()),
    }


def _status_regioes_sia(regioes: list[dict], competencias: list[str]):
    """Gera (nome, ok, total) de cobertura SIA por mesorregião (só log)."""
    from src.db.conexao import conectar

    if not competencias:
        return
    safe = []
    for c in competencias:
        texto = str(c)
        if not re.fullmatch(r"\d{4}-\d{2}", texto):
            raise ValueError(f"Competência inválida para log: {texto!r}")
        safe.append(f"'{texto}'")
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT codigo_ibge, COUNT(DISTINCT ano_mes) FROM reabmap_sia_mensal "
                f"WHERE ano_mes IN ({','.join(safe)}) GROUP BY codigo_ibge"
            )
            por_mun = {int(c): int(n) for c, n in cur.fetchall()}
    n_comp = len(competencias)
    for reg in regioes:
        ok = sum(1 for c in reg["codigos"] if por_mun.get(c, 0) >= n_comp)
        yield reg["nome"], ok, reg["n"]


def _executar_por_regioes(log_path: Path | None = None) -> dict:
    """Paraná inteiro região a região no cadastro; SIA baixa PAPR uma vez por competência.

    Ordem das mesorregiões: restantes primeiro, Sudoeste por último (já no Oracle).
    Nunca apaga município/SIA existentes — só INSERT/MERGE do que falta.
    """
    log_path = log_path or garantir_log()
    cadastro_full = cadastro_oficial()
    regioes = mesorregioes_pr()
    _log(
        f"Modo REGIÕES: {len(regioes)} mesorregiões → {TOTAL_MUNICIPIOS_PR} mun. | "
        f"ordem: {[r['nome'] for r in regioes]}",
        log_path,
    )

    # 1) Cadastro IBGE região a região (upsert; não apaga sudoeste).
    feitos = 0
    for i, reg in enumerate(regioes):
        subset = cadastro_full[cadastro_full["codigo_ibge"].isin(reg["codigos"])].copy()
        subset["simulado"] = False
        rotulo = f"meso {reg['id']} {reg['nome']} ({i + 1}/{len(regioes)})"
        n_mun = gravar_municipios(subset)
        feitos += len(subset)
        registrar_log("ibge", "ok", n_mun, rotulo)
        _log(
            f"Cadastro OK [{rotulo}] upsert={n_mun} | "
            f"progresso {feitos}/{TOTAL_MUNICIPIOS_PR} "
            f"({100 * feitos / TOTAL_MUNICIPIOS_PR:.0f}%) | "
            f"disco={livre_gb(melhor_temp_dir()):.1f}GB",
            log_path,
        )

    # 2) SIA estadual: 1 download/competência para os 399; PK skip do que já existe.
    todos = cadastro_full["codigo_ibge"].tolist()
    _log(
        f"SIA estadual: processando {SIA_MESES} competências para {len(todos)} mun. "
        f"(sudoeste já no banco será pulado linha a linha)",
        log_path,
    )
    sia_info = _ingerir_sia(todos, SIA_MESES, log_path=log_path, rotulo="PR todas as mesorregiões")
    comps = sia_info.get("competencias") or []
    for nome, ok, total in _status_regioes_sia(regioes, comps):
        _log(f"Cobertura SIA região {nome}: {ok}/{total} mun. com grade completa", log_path)

    # 3) CNES uma vez (arquivo PFPR estadual) + upsert fisios.
    _log("CNES: baixando estoque de fisioterapeutas (PFPR)…", log_path)
    cadastro_cnes = _enriquecer_cnes(cadastro_full.assign(simulado=False), log_path=log_path)
    n_mun = gravar_municipios(cadastro_cnes)
    registrar_log(
        "cnes",
        "ok",
        int((cadastro_cnes["fisioterapeutas"] > 0).sum()),
        "CNES PFPR CBO 2236 (PR regioes)",
    )
    _log(f"CNES upsert municípios={n_mun}", log_path)

    # 4) Sobras: municípios PR sem alguma competência.
    ja_full = _competencias_completas(todos)
    faltam = [c for c in comps if c not in ja_full]
    if faltam:
        _log(f"Complemento SIA ainda incompleto: {faltam}", log_path)
        extra = _ingerir_sia(todos, SIA_MESES, log_path=log_path, rotulo="PR complemento")
        sia_info["inseridas"] = int(sia_info.get("inseridas") or 0) + int(extra.get("inseridas") or 0)
        sia_info["competencias"] = extra.get("competencias") or comps

    return {
        "status": "ok",
        "simulado": False,
        "recorte": "regioes",
        "descricao": descricao_recorte(),
        "municipios": int(contar_municipios()),
        "linhas_sia": int(contar_sia()),
        "sia_municipios": int(_contar_sia_municipios()),
        "meses": int(len(sia_info.get("competencias") or [])),
        "competencias": sia_info.get("competencias") or [],
        "sia_inseridas": int(sia_info.get("inseridas") or 0),
        "sia_comp_puladas": int(sia_info.get("puladas") or 0),
        "banco": "oracle.fiap.com.br",
    }


def executar() -> dict:
    garantir_pastas()
    garantir_schema()
    log_path = garantir_log()
    temp = melhor_temp_dir()
    limpar_lixo_reabmap(temp)
    _log(
        f"Ingestão start | RECORTE={recorte_atual()} | {descricao_recorte()} | "
        f"SIA_MESES={SIA_MESES} | temp={temp} | disco={livre_gb(temp):.1f}GB | "
        f"oracle mun={contar_municipios()} sia={contar_sia()} "
        f"sia_mun={_contar_sia_municipios()}",
        log_path,
    )
    # NÃO apaga município/SIA existentes. Schema já garantido acima.

    if recorte_atual() == "regioes":
        resumo = _executar_por_regioes(log_path=log_path)
        _log(
            f"Ingestão fim REGIÕES | mun={resumo['municipios']} "
            f"sia_mun={resumo['sia_municipios']} sia_linhas={resumo['linhas_sia']}",
            log_path,
        )
        return resumo

    cadastro = aplicar_recorte(cadastro_oficial())
    if cadastro.empty:
        raise RuntimeError("Recorte sem municípios — confira RECORTE no .env.")
    info = _executar_lote(
        cadastro,
        descricao_recorte(),
        log_path=log_path,
        munics_feitos=0,
    )
    resumo = {
        "status": "ok",
        "simulado": False,
        "recorte": recorte_atual(),
        "descricao": descricao_recorte(),
        "municipios": info["municipios_oracle"],
        "linhas_sia": info["sia_linhas"],
        "sia_municipios": info["sia_municipios"],
        "meses": int(len(info["sia"]["competencias"])),
        "competencias": info["sia"]["competencias"],
        "banco": "oracle.fiap.com.br",
    }
    _log(f"Ingestão fim | {resumo}", log_path)
    return resumo


if __name__ == "__main__":
    import json

    print(json.dumps(executar(), ensure_ascii=False, indent=2, default=str))
