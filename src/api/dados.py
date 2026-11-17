"""Agrega leituras Oracle para o board SPA.

Municípios, índice, SIA, fisios, demanda, população, % idosos, previsões e
mesorregião vêm das tabelas REABMAP_*. UF/estado/região são só o prefixo
oficial do código IBGE (2 dígitos). Snapshot não alimenta o /api/board.
"""
from __future__ import annotations

import json
import logging
import os
import re
from decimal import Decimal, InvalidOperation
from numbers import Integral, Real
from pathlib import Path
from typing import Any

import pandas as pd

from src.ingestao.recorte import TOTAL_MUNICIPIOS_PR
from src.tratamento.painel import ATRIBUTOS_MUNICIPAIS, preparar_painel

# Importar a API não lê .env, artefatos, snapshots nem abre conexão.
RAIZ = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)

UFS = {
    11: ("RO", "Rondônia", "Norte"),
    12: ("AC", "Acre", "Norte"),
    13: ("AM", "Amazonas", "Norte"),
    14: ("RR", "Roraima", "Norte"),
    15: ("PA", "Pará", "Norte"),
    16: ("AP", "Amapá", "Norte"),
    17: ("TO", "Tocantins", "Norte"),
    21: ("MA", "Maranhão", "Nordeste"),
    22: ("PI", "Piauí", "Nordeste"),
    23: ("CE", "Ceará", "Nordeste"),
    24: ("RN", "Rio Grande do Norte", "Nordeste"),
    25: ("PB", "Paraíba", "Nordeste"),
    26: ("PE", "Pernambuco", "Nordeste"),
    27: ("AL", "Alagoas", "Nordeste"),
    28: ("SE", "Sergipe", "Nordeste"),
    29: ("BA", "Bahia", "Nordeste"),
    31: ("MG", "Minas Gerais", "Sudeste"),
    32: ("ES", "Espírito Santo", "Sudeste"),
    33: ("RJ", "Rio de Janeiro", "Sudeste"),
    35: ("SP", "São Paulo", "Sudeste"),
    41: ("PR", "Paraná", "Sul"),
    42: ("SC", "Santa Catarina", "Sul"),
    43: ("RS", "Rio Grande do Sul", "Sul"),
    50: ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    51: ("MT", "Mato Grosso", "Centro-Oeste"),
    52: ("GO", "Goiás", "Centro-Oeste"),
    53: ("DF", "Distrito Federal", "Centro-Oeste"),
}
MESES_PT = {
    1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
    7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez",
}
META_PR = TOTAL_MUNICIPIOS_PR
SNAPSHOT_PATH = RAIZ / "web" / "public" / "data" / "snapshot.json"


def rotulo_mes(ano_mes: str) -> str:
    partes = str(ano_mes).split("-")
    if len(partes) != 2:
        return str(ano_mes)
    try:
        return f"{MESES_PT[int(partes[1])]}/{partes[0]}"
    except (KeyError, ValueError):
        return str(ano_mes)


def rotulos_uf(codigo) -> tuple[str, str, str]:
    """UF, estado e região a partir dos 2 primeiros dígitos do código IBGE."""
    try:
        uf_id = int(str(int(codigo))[:2])
    except (TypeError, ValueError):
        return ("—", "—", "—")
    return UFS.get(uf_id, ("—", "—", "—"))


def _rotulo_meso(valor) -> str:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    texto = str(valor).strip()
    if not texto or texto.lower() in {"none", "nan"}:
        return "—"
    return texto


def enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    """Junta só o rótulo de UF. Mesorregião permanece a coluna vinda do Oracle."""
    if df is None or df.empty or "codigo_ibge" not in df.columns:
        return df
    extra = df["codigo_ibge"].map(rotulos_uf)
    out = df.copy()
    out["uf"] = extra.map(lambda x: x[0])
    out["estado"] = extra.map(lambda x: x[1])
    out["regiao"] = extra.map(lambda x: x[2])
    if "mesorregiao" not in out.columns:
        out["mesorregiao"] = None
    out["mesorregiao"] = out["mesorregiao"].map(_rotulo_meso)
    return out


def competencias_status(painel: pd.DataFrame) -> tuple[list[str], list[str], list[str], dict[str, int]]:
    """Competências do painel e soma SOMENTE dos valores observados.

    Ausências declaradas (NULL) não entram na soma nem viram zero; a contagem
    de municípios com/sem valor vem de ``disponibilidade_mensal``. A segunda
    lista (preliminares) fica vazia: incompletude é sinalizada à parte
    (``competencia_incompleta``), com base na EDA.
    """
    if painel is None or painel.empty:
        return [], [], [], {}
    valores = pd.to_numeric(painel["atendimentos"], errors="coerce")
    totais = valores.groupby(painel["ano_mes"].astype(str)).sum(min_count=0).sort_index()
    meses = list(totais.index)
    return meses, [], meses.copy(), {m: int(v) for m, v in totais.items()}


def disponibilidade_mensal(painel: pd.DataFrame) -> dict[str, dict[str, int]]:
    if painel is None or painel.empty:
        return {}
    valores = pd.to_numeric(painel["atendimentos"], errors="coerce")
    grupos = valores.groupby(painel["ano_mes"].astype(str))
    return {
        mes: {"com_valor": int(g.notna().sum()), "sem_valor": int(g.isna().sum()),
              "municipios": int(len(g))}
        for mes, g in sorted(grupos)
    }


# Contrato visual: cada indicador publica unidade, período e fonte (orientação
# da documentação). "Procedimentos aprovados" não equivale a pacientes, demanda
# reprimida ou necessidade de atendimento.
COMPETENCIA_INCOMPLETA = "2026-08"
AVISO_INDICE = (
    "Índice territorial experimental: ordenação relativa (0–100) dentro desta rodada, "
    "combinando procedimentos previstos por 10 mil hab., fisioterapeutas CNES por 10 mil hab. "
    "e % de idosos. Não é classificação clínica nem medida validada de necessidade assistencial."
)


def _indicadores(meses: list[str], meses_obs_3: list[str], meses_prev: list[str]) -> dict[str, dict]:
    periodo_serie = f"{rotulo_mes(meses[0])}–{rotulo_mes(meses[-1])}" if meses else "—"
    periodo_obs = f"{rotulo_mes(meses_obs_3[0])}–{rotulo_mes(meses_obs_3[-1])}" if meses_obs_3 else "—"
    periodo_prev = f"{rotulo_mes(meses_prev[0])}–{rotulo_mes(meses_prev[-1])}" if meses_prev else "—"
    fonte_sia = "SIA/SUS (DATASUS) via TabNet, SIGTAP 0302, residência, mês de processamento; Oracle FIAP"
    return {
        "municipios": {"rotulo": "Municípios", "unidade": "municípios",
                       "periodo": periodo_serie, "fonte": "Cadastro IBGE + série SIA da EDA"},
        "procedimentos": {"rotulo": "Procedimentos aprovados", "unidade": "procedimentos aprovados",
                          "periodo": periodo_serie, "fonte": fonte_sia,
                          "nota": "Soma apenas valores observados; meses sem valor exibido pela fonte não entram (não viram zero). Não equivale a pacientes ou demanda."},
        "procedimentos_3m": {"rotulo": "Procedimentos aprovados (3 meses)", "unidade": "procedimentos aprovados",
                             "periodo": periodo_obs, "fonte": fonte_sia,
                             "nota": "Só quando os 3 meses têm valor observado."},
        "previsao_3m": {"rotulo": "Procedimentos previstos (3 meses)", "unidade": "procedimentos aprovados previstos",
                        "periodo": periodo_prev, "fonte": "Modelo operacional (protocolo do notebook 02) sobre a série Oracle",
                        "nota": "Só municípios com janelas completas; os demais ficam sem previsão."},
        "fisioterapeutas": {"rotulo": "Fisioterapeutas (CNES)", "unidade": "profissionais CBO 2236",
                            "periodo": "última ingestão CNES", "fonte": "CNES (DATASUS); oferta total, não só SUS"},
        "indice": {"rotulo": "Índice territorial (experimental)", "unidade": "pontos 0–100 relativos",
                   "periodo": periodo_prev, "fonte": "Cálculo FisioMAPA (REABMAP_INDICE)", "nota": AVISO_INDICE},
    }


def _meta_fontes_dados(meses: list[str]) -> dict[str, Any]:
    sia_de = rotulo_mes(meses[0]) if meses else ""
    sia_ate = rotulo_mes(meses[-1]) if meses else ""
    cnes_obs = ""
    cnes_em = ""
    try:
        from src.db.persistencia import conectar

        with conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT executado_em
                    FROM reabmap_ingestao_log
                    WHERE etapa = 'cnes' AND status = 'ok'
                    ORDER BY id DESC
                    FETCH FIRST 1 ROW ONLY
                    """
                )
                row = cur.fetchone()
                if row:
                    # Não publicar texto livre de logs nem inferir origem oficial.
                    cnes_obs = "Log de ingestão disponível; origem oficial não verificada."
                    if row[0] is not None:
                        cnes_em = row[0].strftime("%d/%m/%Y %H:%M")
    except Exception as exc:
        # Metadados opcionais não bloqueiam o board; não publicar a exceção.
        logger.warning("evento=metadados_cnes_indisponiveis tipo=%s", type(exc).__name__)
    return {
        "sia_competencia_de": sia_de,
        "sia_competencia_ate": sia_ate,
        "cnes_ingestao_em": cnes_em,
        "cnes_ingestao_obs": cnes_obs,
    }


def carregar_metricas() -> dict[str, Any]:
    pasta = Path(os.getenv("MODELS_DIR", "models"))
    metricas_p = (pasta if pasta.is_absolute() else RAIZ / pasta) / "metricas.json"
    if not metricas_p.exists():
        logger.warning("evento=metricas_indisponiveis motivo=arquivo_ausente")
        return {}
    try:
        return json.loads(metricas_p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("evento=metricas_indisponiveis tipo=%s", type(exc).__name__)
        return {}


class DadosBoardInvalidosError(ValueError):
    """Diagnóstico sem valores brutos de conexão, logs ou credenciais."""

    def __init__(self, relatorio: dict[str, Any]) -> None:
        self.relatorio = relatorio
        super().__init__("Board bloqueado por inconsistências dos consumidores.")


def _codigo(valor: object) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral)):
        raise ValueError("Código municipal inválido.")
    if not re.fullmatch(r"[1-9][0-9]{6}", str(valor)):
        raise ValueError("Código municipal inválido.")
    return int(valor)


def _numero(valor: object) -> Decimal:
    if isinstance(valor, bool) or not isinstance(valor, (Integral, Real, Decimal)):
        raise ValueError("Número inválido.")
    try:
        numero = Decimal(str(valor))
    except InvalidOperation as exc:
        raise ValueError("Número inválido.") from exc
    if not numero.is_finite():
        raise ValueError("Número inválido.")
    return numero


def _validar_consumidores(indice: pd.DataFrame, pred: pd.DataFrame, painel: pd.DataFrame) -> None:
    """Bloqueia índice obsoleto/inválido e previsões inválidas sem recalculá-los."""
    problemas: dict[str, list] = {}

    def registrar(regra, posicao):
        problemas.setdefault(regra, []).append(posicao)

    colunas = {"codigo_ibge", "municipio", "demanda_3m", "demanda_por_10k",
               "indice_vazio", "prioridade", "simulado", *ATRIBUTOS_MUNICIPAIS}
    if not isinstance(indice, pd.DataFrame) or not colunas.issubset(indice.columns):
        raise DadosBoardInvalidosError({"indice_colunas_ausentes": True})
    if indice.columns.duplicated().any():
        raise DadosBoardInvalidosError({"indice_colunas_duplicadas": True})
    cadastro = painel.drop_duplicates("codigo_ibge").set_index("codigo_ibge")
    vistos: set[int] = set()
    for posicao, linha in enumerate(indice.to_dict("records")):
        try:
            codigo = _codigo(linha["codigo_ibge"])
        except ValueError:
            registrar("indice_codigo_invalido", posicao)
            continue
        if codigo in vistos:
            registrar("indice_duplicado", posicao)
        vistos.add(codigo)
        if codigo not in cadastro.index:
            registrar("indice_municipio_sem_sia", posicao)
            continue
        referencia = cadastro.loc[codigo]
        if linha["municipio"] != referencia["municipio"]:
            registrar("indice_cadastro_divergente", posicao)
        for campo in ATRIBUTOS_MUNICIPAIS:
            try:
                if _numero(linha[campo]) != _numero(referencia[campo]):
                    registrar("indice_" + campo + "_divergente", posicao)
            except ValueError:
                registrar("indice_" + campo + "_invalido", posicao)
        for campo in ("demanda_3m", "demanda_por_10k", "indice_vazio"):
            try:
                numero = _numero(linha[campo])
                if numero < 0 or (campo == "indice_vazio" and numero > 100):
                    raise ValueError("Fora do domínio.")
            except ValueError:
                registrar("indice_" + campo + "_invalido", posicao)
        if linha["prioridade"] not in {"alta", "media", "baixa"}:
            registrar("indice_prioridade_invalida", posicao)
        flag = linha["simulado"]
        if not isinstance(flag, (bool, Integral)) or flag != 0:
            registrar("indice_simulado_ou_flag_invalida", posicao)
    # Contrato EDA: índice só existe para municípios com previsão válida; um
    # município sem índice permanece sem índice (não recebe zero).
    if not vistos <= set(cadastro.index):
        problemas["indice_cobertura_divergente"] = sorted(vistos - set(cadastro.index))

    if not isinstance(pred, pd.DataFrame) or pred.columns.duplicated().any():
        raise DadosBoardInvalidosError({"predicoes_estrutura_invalida": True})
    if not pred.empty:
        from src.ingestao.sia_qualidade import validar_competencia

        if not {"codigo_ibge", "municipio", "ano_mes", "previsto", "simulado"}.issubset(pred.columns):
            raise DadosBoardInvalidosError({"predicoes_colunas_ausentes": True})
        chaves = set()
        for posicao, linha in enumerate(pred.to_dict("records")):
            try:
                codigo = _codigo(linha["codigo_ibge"])
                competencia = validar_competencia(linha["ano_mes"])
                if codigo not in cadastro.index or (codigo, competencia) in chaves:
                    raise ValueError("Chave inválida ou duplicada.")
                chaves.add((codigo, competencia))
                if linha["municipio"] != cadastro.loc[codigo, "municipio"]:
                    raise ValueError("Cadastro divergente.")
                for campo in ("previsto", "previsto_baseline", "previsto_lstm"):
                    if campo not in linha:
                        continue
                    valor = linha[campo]
                    if campo != "previsto" and pd.api.types.is_scalar(valor) and pd.isna(valor):
                        # Baseline opcional: NULL continua ausente, sem virar zero.
                        continue
                    if _numero(valor) < 0:
                        raise ValueError("Previsão negativa.")
                flag = linha["simulado"]
                if not isinstance(flag, (bool, Integral)) or flag != 0:
                    raise ValueError("Simulação ou flag inválida.")
            except (ValueError, KeyError):
                registrar("predicao_invalida", posicao)
    if problemas:
        raise DadosBoardInvalidosError(problemas)


def _df_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    if df is None or df.empty:
        return []
    limpo = df.astype(object).where(pd.notnull(df), None)
    return limpo.to_dict(orient="records")


def _recorte_pr(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica o escopo estadual da API, sem confundir catálogo BR com PR."""
    if df.empty:
        return df.copy()
    if "codigo_ibge" not in df or df.columns.duplicated().any():
        raise DadosBoardInvalidosError({"estrutura_fonte_invalida": True})
    try:
        codigos = df["codigo_ibge"].map(_codigo)
    except ValueError:
        raise DadosBoardInvalidosError({"codigo_fonte_invalido": True}) from None
    return df.loc[codigos.between(4100000, 4199999)].copy()


def _ler_oracle() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    from src.db.persistencia import ler_indice, ler_municipios, ler_painel, ler_predicoes

    indice = enriquecer(_recorte_pr(ler_indice(preservar_flags=True)))
    pred = enriquecer(_recorte_pr(ler_predicoes(preservar_flags=True)))
    painel = enriquecer(_recorte_pr(ler_painel()))
    cadastro = _recorte_pr(ler_municipios(preservar_flags=True))
    if "codigo_ibge" not in cadastro or cadastro["codigo_ibge"].duplicated().any():
        raise DadosBoardInvalidosError({"cadastro_referencia_invalido": True})
    if "simulado" not in cadastro or any(
        not isinstance(flag, (bool, Integral)) or flag != 0
        for flag in cadastro["simulado"]
    ):
        raise DadosBoardInvalidosError({"cadastro_simulado_ou_flag_invalida": True})
    painel.attrs["codigos_cadastro"] = tuple(_codigo(c) for c in cadastro["codigo_ibge"])
    if "municipio" in cadastro:
        painel.attrs["cadastro_pr"] = cadastro[["codigo_ibge", "municipio"]].copy()
    if "mesorregiao" in cadastro:
        painel.attrs["mesorregiao_por_codigo"] = {
            int(c): m for c, m in zip(cadastro["codigo_ibge"], cadastro["mesorregiao"])
        }
    return indice, pred, painel, "oracle"


def carregar_fontes(preferir_snapshot: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    """O board lê só o Oracle. O argumento antigo de snapshot é ignorado."""
    del preferir_snapshot
    return _ler_oracle()


def _municipios_fora_da_serie(painel: pd.DataFrame) -> list[dict[str, Any]]:
    cadastro = painel.attrs.get("cadastro_pr")
    if cadastro is None or cadastro.empty:
        return []
    serie = {int(c) for c in painel["codigo_ibge"]}
    fora = cadastro.loc[~cadastro["codigo_ibge"].astype(int).isin(serie)]
    return [{"codigo_ibge": int(r.codigo_ibge), "municipio": str(r.municipio),
             "motivo": "ausente da extração TabNet usada pela EDA; sem linhas artificiais"}
            for r in fora.itertuples()]


def montar_board(
    preferir_snapshot: bool = False, *, codigos_esperados=None,
    competencias_esperadas=None, minimo_municipios: int | None = None,
    aceitar_ausencias_declaradas: bool = True,
) -> dict[str, Any]:
    """Board da interface oficial (React + FastAPI) sobre o Oracle.

    Escopo padrão = municípios presentes na série SIA (397, contrato EDA) e as
    36 competências 2023-09..2026-08. Ausências declaradas pela fonte seguem
    nulas até o JSON; somas usam somente valores observados.
    """
    indice, pred, painel, origem = carregar_fontes(preferir_snapshot=preferir_snapshot)
    fora_serie = _municipios_fora_da_serie(painel)
    if codigos_esperados is None:
        codigos_esperados = sorted({_codigo(c) for c in painel["codigo_ibge"]}) if not painel.empty else None
    if competencias_esperadas is None and not painel.empty:
        from src.ingestao.carga_eda import COMPETENCIAS
        competencias_esperadas = COMPETENCIAS
    if minimo_municipios is None:
        minimo_municipios = len(codigos_esperados) if codigos_esperados else META_PR

    painel = preparar_painel(
        painel, codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios,
        aceitar_ausencias_declaradas=aceitar_ausencias_declaradas,
    )
    _validar_consumidores(indice, pred, painel)

    n_mun_sia = int(painel["codigo_ibge"].nunique()) if not painel.empty else 0
    cobertura = n_mun_sia

    meses, preliminares, observadas, totais_mes = competencias_status(painel)
    completas = [m for m in observadas if m != COMPETENCIA_INCOMPLETA]
    meses_obs_3 = completas[-3:]
    valores = pd.to_numeric(painel["atendimentos"], errors="coerce")
    recorte3 = painel["ano_mes"].astype(str).isin(meses_obs_3)
    grupo3 = valores[recorte3].groupby(painel.loc[recorte3, "codigo_ibge"])
    obs_3 = grupo3.sum(min_count=1).where(grupo3.count() == len(meses_obs_3))
    n_com = valores.notna().groupby(painel["codigo_ibge"]).sum()
    n_sem = valores.isna().groupby(painel["codigo_ibge"]).sum()

    base = enriquecer(painel.drop_duplicates("codigo_ibge")
                      [["codigo_ibge", "municipio", "lat", "lon", "populacao", "pct_idosos",
                        "fisioterapeutas", "fisios_por_10k"]].copy())
    base = base.drop(columns=["mesorregiao"])
    meso = painel.attrs.get("mesorregiao_por_codigo") or {}
    if not indice.empty:
        cols_ind = ["codigo_ibge", "demanda_3m", "demanda_por_10k", "indice_vazio", "prioridade"]
        base = base.merge(indice[cols_ind], on="codigo_ibge", how="left")
        if "mesorregiao" in indice:
            meso.update({int(c): m for c, m in zip(indice["codigo_ibge"], indice["mesorregiao"])})
    else:
        for c in ("demanda_3m", "demanda_por_10k", "indice_vazio", "prioridade"):
            base[c] = None
    base["mesorregiao"] = base["codigo_ibge"].map(lambda c: _rotulo_meso(meso.get(int(c))))
    if base["mesorregiao"].eq("—").any():
        from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO
        base["mesorregiao"] = [m if m != "—" else _rotulo_meso(MESORREGIAO_POR_CODIGO.get(int(c)))
                               for c, m in zip(base["codigo_ibge"], base["mesorregiao"])]
    base["prioridade"] = base["prioridade"].where(base["prioridade"].notna(), "sem_indice")
    base["tem_previsao"] = base["codigo_ibge"].isin(set(pred["codigo_ibge"]) if not pred.empty else set())
    base["demanda_obs_3m"] = base["codigo_ibge"].map(obs_3)
    base["competencias_com_valor"] = base["codigo_ibge"].map(n_com).astype(int)
    base["competencias_sem_valor"] = base["codigo_ibge"].map(n_sem).astype(int)
    base = base.sort_values(["indice_vazio", "municipio"], ascending=[False, True], na_position="last")
    municipios = _df_records(base)

    predicoes = _df_records(pred) if not pred.empty else []
    sia_cols = ["codigo_ibge", "municipio", "ano_mes", "atendimentos", "simulado"]
    if "status_dado" in painel.columns:
        sia_cols.append("status_dado")
    sia = _df_records(painel[sia_cols] if not painel.empty else painel)

    metricas = carregar_metricas()
    modelo_raw = str(metricas.get("modelo_principal", "—"))
    rotulos_modelo = {"lstm": "LSTM", "media_movel": "Média móvel 3 meses", "ridge": "Ridge"}
    modelo_label = rotulos_modelo.get(modelo_raw.strip().lower(), modelo_raw or "—")
    meses_prev = sorted({str(p["ano_mes"]) for p in predicoes})

    mesorregioes = sorted({str(m.get("mesorregiao")) for m in municipios
                           if m.get("mesorregiao") and m.get("mesorregiao") != "—"})
    fontes = _meta_fontes_dados(meses)
    n_cadastro = len(painel.attrs.get("codigos_cadastro") or ()) or None

    return {
        "meta": {
            "produto": "FisioMAPA",
            "uf": "PR",
            "meta_municipios": minimo_municipios,
            "cobertura": cobertura,
            "origem": origem,
            "parcial": cobertura < minimo_municipios,
            "validacao_painel": painel.attrs["validacao_painel"],
            "contrato_dados": "eda-2026-11-15",
            "escopo": {
                "municipios_cadastro_pr": n_cadastro,
                "municipios_serie": n_mun_sia,
                "fora_da_serie": fora_serie,
                "municipios_com_previsao": int(base["tem_previsao"].sum()),
                "municipios_com_indice": int(base["indice_vazio"].notna().sum()),
            },
            "unidade_serie": "procedimentos aprovados",
            "competencia_incompleta": COMPETENCIA_INCOMPLETA if COMPETENCIA_INCOMPLETA in meses else None,
            "aviso_competencia_incompleta": (
                "ago/2026 está incompleto na fonte (mês de processamento parcial); exibido à parte e fora dos indicadores de 3 meses."
            ),
            "disponibilidade_mes": disponibilidade_mensal(painel),
            "ausencias_declaradas": int(painel.attrs["validacao_painel"]["contadores"].get("ausencias_declaradas", 0)),
            "indicadores": _indicadores(meses, meses_obs_3, meses_prev),
            "indice_experimental": True,
            "aviso_indice": AVISO_INDICE,
            "completude_oficial": "nao_verificada",
            "procedencia_oficial": "nao_verificada",
            "validacao_empirica": "nao_verificada",
            "classificacao_competencias": "observadas_com_ausencias_declaradas",
            "meses_demanda_observada": len(meses_obs_3),
            "predicoes_disponiveis": not pred.empty,
            "escopo_territorial": "UF_41_Parana",
            "referencia_temporal": "explicita",
            "indice_origem": "valores_armazenados_sem_recalculo",
            "metricas_origem": "models/metricas.json (protocolo do notebook 02)",
            "meses": meses,
            "meses_rotulo": [rotulo_mes(m) for m in meses],
            "preliminares": preliminares,
            "meses_obs_3": meses_obs_3,
            "meses_obs_3_rotulo": [rotulo_mes(m) for m in meses_obs_3],
            "meses_previstos": meses_prev,
            "totais_mes": totais_mes,
            "mesorregioes": mesorregioes,
            "modelo_label": modelo_label,
            "modelo_raw": modelo_raw,
            **fontes,
        },
        "metricas": metricas,
        "municipios": municipios,
        "predicoes": predicoes,
        "sia": sia,
    }


def exportar_snapshot(destino: Path | None = None) -> Path:
    destino = destino or SNAPSHOT_PATH
    destino.parent.mkdir(parents=True, exist_ok=True)
    board = montar_board(preferir_snapshot=False)
    destino.write_text(json.dumps(board, ensure_ascii=False, default=str), encoding="utf-8")
    return destino
