"""VAL-01 opt-in: somente SELECTs aprovados; arquivos locais, sem log no banco.

Não importa pipeline, persistência ou criação de schema. Nunca imprime credenciais.
Cada consulta tem seu próprio snapshot; não certifica ausência de escritores.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]


def consultas_val01(texto: str) -> dict[str, str]:
    consultas = {}
    partes = re.split(r"(?m)^-- (Q\d{2}):[^\n]*\n", texto)
    for i in range(1, len(partes), 2):
        sql = re.sub(r"--[^\n]*", "", partes[i + 1]).strip().rstrip(";").strip()
        validar_select(sql)
        consultas[partes[i]] = sql
    if list(consultas) != [f"Q{i:02}" for i in range(17)]:
        raise ValueError("Protocolo deve conter Q00–Q16 em ordem.")
    return consultas


def validar_select(sql: str) -> None:
    # O executor aceita somente este protocolo local revisado e SELECTs fixos.
    limpo = re.sub(r"'(?:''|[^'])*'", "''", sql)
    if not re.match(r"\s*(SELECT|WITH)\b", limpo, re.I) or ";" in limpo:
        raise ValueError("Apenas uma consulta SELECT/CTE por execução.")
    if re.search(r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE|BEGIN|DECLARE|CALL|EXECUTE|COMMIT|ROLLBACK|NEXTVAL)\b|FOR\s+UPDATE|INTO\s+", limpo, re.I):
        raise ValueError("Operação não permitida no protocolo de leitura.")
    if re.search(r"\b\w+\.\w+\s*\(|\b(?:DBMS_|UTL_|JAVA)\w*\b|@|/\*|\*/", limpo,re.I):
        raise ValueError("Função qualificada ou construção não revisada.")
    permitidas = {"REGEXP_LIKE","SUBSTR","COUNT","SUM","MIN","MAX","TRUNC","TO_CHAR","TO_NUMBER",
                  "LPAD","MOD","AVG","MEDIAN","PERCENTILE_CONT","LAG","TRIM","INSTR","ROUND","CAST",
                  "AS","IN","OVER","GROUP","EXISTS","WHERE","AND","OR","VARCHAR2","THEN"}
    chamadas = set(re.findall(r"\b([A-Z_][A-Z_0-9]*)\s*\(",limpo.upper()))
    if chamadas - permitidas:
        raise ValueError("Função fora do protocolo de leitura revisado.")


def executar(destino: Path) -> dict:
    import oracledb
    from dotenv import dotenv_values

    destino.mkdir(parents=True, exist_ok=False)
    sql_path = RAIZ / "scripts/auditoria/val01_select.sql"
    consultas = consultas_val01(sql_path.read_text(encoding="utf-8"))
    parametros = {"inicio": "2023-09", "fim": "2026-08", "uf_ibge": "41"}
    agora = lambda: datetime.now(ZoneInfo("America/Bahia")).isoformat()
    manifesto = {"inicio": agora(), "parametros": parametros,
                 "sql_sha256": hashlib.sha256(sql_path.read_bytes()).hexdigest(),
                 "driver": oracledb.__version__, "consultas": [],
                 "consistencia": "Snapshot por SELECT; escritores concorrentes não controlados.",
                 "ambiente_logico": "Oracle FIAP configurado localmente", "escritas_oracle": 0}
    config = {}
    for caminho in [RAIZ / ".env", RAIZ / "src/api/.env"]:
        config.update({k: v for k, v in dotenv_values(caminho).items() if v is not None})
    import os
    config.update({k: v for k, v in os.environ.items() if k.startswith("ORACLE_")})
    try:
        if not config.get("ORACLE_USER") or not config.get("ORACLE_PASSWORD"):
            raise ValueError("Credencial local ausente")
        conn = oracledb.connect(
            user=config["ORACLE_USER"], password=config["ORACLE_PASSWORD"],
            host=config.get("ORACLE_HOST", "oracle.fiap.com.br"),
            port=int(config.get("ORACLE_PORT", "1521")),
            service_name=config.get("ORACLE_SERVICE", "ORCL"),
            tcp_connect_timeout=15, retry_count=0,
        )
        try:
            conn.autocommit = False
            conn.call_timeout = 45000
            for nome, sql in consultas.items():
                registro = {"id": nome, "inicio": agora(), "sql_sha256": hashlib.sha256(sql.encode()).hexdigest()}
                manifesto["consultas"].append(registro)
                with conn.cursor() as cur:
                    binds = {k: v for k, v in parametros.items() if re.search(rf":{k}\b", sql)}
                    cur.execute(sql, binds)
                    colunas = [c[0].lower() for c in cur.description]
                    dados = pd.DataFrame(cur.fetchall(), columns=colunas)
                    registro["estrutura"] = [{"nome": c[0], "tipo": str(c[1])} for c in cur.description]
                arquivo = destino / f"{nome.lower()}.csv"
                dados.to_csv(arquivo, index=False, encoding="utf-8")
                registro.update(fim=agora(), linhas=len(dados), arquivo=arquivo.name,
                                sha256=hashlib.sha256(arquivo.read_bytes()).hexdigest())
                if nome == "Q00" and (len(dados) != 1 or dados.iloc[0]["parametros_validos"] != 1):
                    raise ValueError("Q00 recusou parâmetros")
                if nome == "Q01":
                    required = {
                        "REABMAP_MUNICIPIO": {"CODIGO_IBGE", "MUNICIPIO", "FISIOTERAPEUTAS", "FONTE", "SIMULADO", "ATUALIZADO_EM"},
                        "REABMAP_SIA_MENSAL": {"CODIGO_IBGE", "ANO_MES", "ATENDIMENTOS", "FONTE", "SIMULADO", "ATUALIZADO_EM"},
                        "REABMAP_PREDICAO": {"CODIGO_IBGE", "ANO_MES", "PREVISTO", "PREVISTO_BASELINE", "SIMULADO", "ATUALIZADO_EM"},
                        "REABMAP_INDICE": {"CODIGO_IBGE", "DEMANDA_3M", "INDICE_VAZIO", "PRIORIDADE", "SIMULADO", "ATUALIZADO_EM"},
                    }
                    for tabela, campos in required.items():
                        if not campos <= set(dados.loc[dados.table_name.eq(tabela), "column_name"]):
                            raise ValueError("Contrato Oracle incompleto; interrompido antes das demais consultas")
            extras = {
                "C01_sia": "SELECT codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em FROM reabmap_sia_mensal WHERE ano_mes BETWEEN :inicio AND :fim AND SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'),1,2)=:uf_ibge ORDER BY codigo_ibge, ano_mes",
                "C02_predicao": "SELECT codigo_ibge, municipio, ano_mes, previsto, previsto_baseline, simulado, atualizado_em FROM reabmap_predicao ORDER BY codigo_ibge, ano_mes",
                "C03_indice": "SELECT codigo_ibge, municipio, demanda_3m, demanda_por_10k, fisios_por_10k, pct_idosos, indice_vazio, prioridade, simulado, atualizado_em FROM reabmap_indice ORDER BY codigo_ibge",
            }
            for nome, sql in extras.items():
                validar_select(sql)
                registro = {"id": nome, "inicio": agora(), "sql": sql}
                manifesto["consultas"].append(registro)
                with conn.cursor() as cur:
                    cur.execute(sql, {k:v for k,v in parametros.items() if re.search(rf":{k}\b", sql)})
                    dados = pd.DataFrame(cur.fetchall(), columns=[c[0].lower() for c in cur.description])
                arquivo = destino / f"{nome.lower()}.csv"
                dados.to_csv(arquivo, index=False, encoding="utf-8")
                registro.update(fim=agora(), linhas=len(dados), arquivo=arquivo.name, sha256=hashlib.sha256(arquivo.read_bytes()).hexdigest())
            manifesto["status"] = "consultado"
        finally:
            conn.close()  # Sem commit ou alteração de sessão/transação por SQL.
    except Exception as exc:
        # Evitar mensagem completa do driver: pode conter identidade/DSN.
        erro = exc.args[0] if exc.args else None
        manifesto.update(status="impedido", erro_tipo=type(exc).__name__,
                         erro_codigo=getattr(erro, "full_code", None))
    manifesto["fim"] = agora()
    (destino / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifesto


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    resultado = executar(args.destino)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
