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

from datetime import datetime
from pathlib import Path

import pandas as pd
import numpy as np

from src.caminhos import SIA_MESES, garantir_pastas
from src.db.criar_schema import garantir_schema
from src.db.persistencia import (
    contar_municipios,
    contar_sia,
    gravar_municipios,
    gravar_sia,
    registrar_log,
)
from src.ingestao.datasus_pr import (
    SIA_DIR,
    _listar,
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
from src.ingestao.sia_planejamento import (
    completar_grade_sia as _completar_grade,
    planejar_arquivos_sia,
)
from src.ingestao.sia_qualidade import auditar_competencias, validar_competencia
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


def _competencias_completas(codigos7: list[int]) -> set[str]:
    """Compatibilidade: o schema atual não comprova completude oficial.

    Mesmo 399 pares presentes podem ser zeros imputados ou uma versão antiga.
    Sem manifesto oficial versionado, nenhuma competência é certificada aqui.
    A ingestão revalida os arquivos; a persistência impede revisões automáticas.
    """
    return set()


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
    *,
    arquivos_escolhidos: dict[str, str] | None = None,
    justificativa_arquivos: str | None = None,
    competencias_processar: list[str] | None = None,
    justificativa_escopo: str | None = None,
    limite_arquivos: int | None = None,
) -> dict:
    mapa = mapa_ibge6_para_7(codigos7)
    # O FTP só entrega PAPR estadual; o mapa/filtro restringe ao lote atual.
    plano = planejar_arquivos_sia(
        _listar(SIA_DIR, "PAPR"), n_meses,
        arquivos_escolhidos=arquivos_escolhidos, justificativa=justificativa_arquivos,
        competencias_processar=competencias_processar, justificativa_escopo=justificativa_escopo,
        limite_arquivos=limite_arquivos,
    )
    competencias = []
    inseridas = 0
    puladas = 0
    qualidade = {}
    grades = []
    observadas_por_municipio = {int(codigo): [] for codigo in codigos7}
    temp = melhor_temp_dir()
    tag = rotulo or recorte_atual()

    for ano_mes, nome in plano.arquivos.items():
        aguardar_espaco(caminho=temp, log_fn=lambda m: _log(m, log_path))
        agreg = processar_sia_arquivo(nome, mapa)
        limpar_lixo_reabmap(temp)
        grade = _completar_grade(agreg, codigos7, ano_mes)
        resumo_grade = grade.attrs["qualidade_grade"]
        for codigo in grade.loc[grade["qualidade"].eq("observado"), "codigo_ibge"]:
            observadas_por_municipio[int(codigo)].append(ano_mes)
        qualidade[ano_mes] = {
            **resumo_grade, "arquivo": nome,
            "alternativas": plano.alternativas[ano_mes],
            "registros": agreg.attrs.get("auditoria_sia", {}),
        }
        grades.append(grade)
        competencias.append(ano_mes)

    # Somente agregados municipais ficam em memória. Todos os arquivos são
    # validados antes da única transação SIA; uma revisão posterior não pode
    # deixar competências anteriores já confirmadas.
    inseridas = gravar_sia(pd.concat(grades, ignore_index=True))
    for ano_mes, nome in plano.arquivos.items():
        resumo_grade = qualidade[ano_mes]
        registrar_log(
            "sia",
            "parcial" if resumo_grade["ausentes"] else "observado",
            resumo_grade["observados"],
            f"{nome} → {ano_mes}; observados={resumo_grade['observados']}; "
            f"ausentes={resumo_grade['ausentes']}; lote SIA atomico, novas={inseridas}; "
            f"completude oficial não verificada ({tag})",
        )
        _log(
            f"SIA {ano_mes}: {resumo_grade['observados']} municípios observados, "
            f"{resumo_grade['ausentes']} sem registro; completude oficial não verificada "
            f"[{tag}] | lote inteiro confirmado, novas={inseridas}; disco={livre_gb(temp):.1f}GB",
            log_path,
        )

    return {
        "competencias": competencias,
        "linhas": contar_sia(),
        "inseridas": inseridas,
        "puladas": puladas,
        "qualidade": qualidade,
        "auditoria_temporal": plano.auditoria_temporal,
        "auditoria_municipal": {
            codigo: auditar_competencias(meses, esperadas=plano.arquivos)
            for codigo, meses in observadas_por_municipio.items()
        },
        "completude_oficial": "nao_verificada",
    }


def _enriquecer_cnes(cadastro: pd.DataFrame, log_path: Path | None = None) -> pd.DataFrame:
    aguardar_espaco(log_fn=lambda m: _log(m, log_path))
    estoque = (
        baixar_cnes_fisioterapeutas(cadastro["codigo_ibge"].tolist())
        .rename_axis("codigo_ibge")
        .reset_index()
    )
    limpar_lixo_reabmap(melhor_temp_dir())
    if estoque["codigo_ibge"].isna().any():
        raise ValueError("Estoque CNES contém código municipal ausente.")
    contagens = pd.to_numeric(estoque["fisioterapeutas"], errors="raise")
    if ((~np.isfinite(contagens) | contagens.lt(0) | contagens.mod(1).ne(0)) & contagens.notna()).any():
        raise ValueError("Contagem CNES deve ser inteira, finita e não negativa.")
    estoque["fisioterapeutas"] = contagens.astype("Int64")
    out = cadastro.drop(columns=["fisioterapeutas", "fisios_por_10k"], errors="ignore")
    out = out.merge(estoque, on="codigo_ibge", how="left", validate="one_to_one")
    out["fisioterapeutas"] = out["fisioterapeutas"].astype("Int64")
    populacao = pd.to_numeric(out["populacao"], errors="raise").astype("Float64")
    populacao = populacao.where(populacao.gt(0) & np.isfinite(populacao))
    out["fisios_por_10k"] = (
        out["fisioterapeutas"] / populacao * 10000
    ).round(2)
    out["fonte"] = (
        out["fonte"].astype(str)
        + "; CNES PF, CBO família 2236 (IDs distintos por município; oferta SUS não verificada)"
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
    """Gera cobertura de pares presentes; não certifica completude oficial."""
    from src.db.conexao import conectar

    if not competencias:
        return
    safe = []
    for c in competencias:
        safe.append(validar_competencia(c))
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT codigo_ibge, COUNT(DISTINCT ano_mes) FROM reabmap_sia_mensal "
                f"WHERE ano_mes IN ({','.join(f':{i + 1}' for i in range(len(safe)))}) "
                "GROUP BY codigo_ibge",
                safe,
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

    # 2) SIA estadual: revalidar origens; a PK não certifica completude nem revisão.
    todos = cadastro_full["codigo_ibge"].tolist()
    _log(
        f"SIA estadual: processando {SIA_MESES} competências para {len(todos)} mun. "
        f"(pares idênticos serão preservados; revisões exigem análise)",
        log_path,
    )
    sia_info = _ingerir_sia(todos, SIA_MESES, log_path=log_path, rotulo="PR todas as mesorregiões")
    comps = sia_info.get("competencias") or []
    for nome, ok, total in _status_regioes_sia(regioes, comps):
        _log(f"Cobertura SIA região {nome}: {ok}/{total} mun. com pares presentes; "
             "completude oficial não verificada", log_path)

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

    # Ausências permanecem no relatório de qualidade. Repetir automaticamente
    # o mesmo arquivo não fornece evidência adicional de produção ou completude.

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
