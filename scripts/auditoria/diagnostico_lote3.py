"""Diagnósticos direcionados sobre evidências do lote 2; sem Oracle/modelos."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import pandas as pd
try:
    from .rastreabilidade_operacional import validar_manifesto_rodada
except ImportError:
    from rastreabilidade_operacional import validar_manifesto_rodada

RAIZ = Path(__file__).resolve().parents[2]
ANTERIOR = RAIZ / "data/auditoria_20261114_lote2"
SAIDA = RAIZ / "data/auditoria_20261114_lote3"


def diagnosticar(pares: pd.DataFrame, mapa: pd.DataFrame):
    if pares.duplicated(["codigo_ibge7", "mes_processamento"]).any():
        raise ValueError("Chave duplicada na conciliação.")
    base = pares.loc[pares.qtd_aprovada.notna() & pares.atendimentos.notna()].copy()
    base = base.drop(columns="mesorregiao",errors="ignore").merge(
        mapa[["codigo_ibge7", "mesorregiao"]],on="codigo_ibge7",how="left",validate="many_to_one")
    if base.mesorregiao.isna().any(): raise ValueError("Município sem vínculo regional validado.")
    base["diferenca_csv_menos_oracle"] = base.qtd_aprovada - base.atendimentos
    base["difere"] = base.diferenca_csv_menos_oracle.ne(0)
    base["oracle_zero_csv_positivo"] = base.atendimentos.eq(0) & base.qtd_aprovada.gt(0)
    base["diferenca_pct_base_csv"] = 100*base.diferenca_csv_menos_oracle/base.qtd_aprovada.where(base.qtd_aprovada.gt(0))
    base["diferenca_pct_base_oracle"] = 100*base.diferenca_csv_menos_oracle/base.atendimentos.where(base.atendimentos.gt(0))

    def agrupar(chaves):
        t = base.groupby(chaves,dropna=False).agg(
            pares_com_valores=("difere","size"),pares_divergentes=("difere","sum"),
            oracle_zero_csv_positivo=("oracle_zero_csv_positivo","sum"),
            total_csv_comparavel=("qtd_aprovada",lambda s:s.sum(min_count=1)),
            total_oracle_comparavel=("atendimentos",lambda s:s.sum(min_count=1)),
            diferenca=("diferenca_csv_menos_oracle",lambda s:s.sum(min_count=1)))
        t["participacao_diferenca_pct"] = 100*t.diferenca/base.diferenca_csv_menos_oracle.sum()
        t["diferenca_pct_base_csv"] = 100*t.diferenca/t.total_csv_comparavel.where(t.total_csv_comparavel.gt(0))
        t["diferenca_pct_base_oracle"] = 100*t.diferenca/t.total_oracle_comparavel.where(t.total_oracle_comparavel.gt(0))
        return t.reset_index()
    mensal = agrupar(["mes_processamento"])
    municipal = agrupar(["codigo_ibge7","municipio","mesorregiao"]).sort_values(["diferenca","codigo_ibge7"],ascending=[False,True])
    regional = agrupar(["mesorregiao"]).sort_values("diferenca",ascending=False)
    periodos = []
    def soma_disponivel(serie):
        valor=serie.sum(min_count=1)
        return None if pd.isna(valor) else float(valor)
    for ano in ["2025","2026"]:
        meses = [f"{ano}-{m:02}" for m in range(2,8)]
        grade = base.pivot(index="codigo_ibge7",columns="mes_processamento",values="qtd_aprovada")
        # A coorte de 12 valores é comum aos dois anos; não permitir somas de universos diferentes.
        coorte = grade.reindex(columns=[f"{a}-{m:02}" for a in ["2025","2026"] for m in range(2,8)]).notna().all(axis=1)
        sub = base[base.codigo_ibge7.isin(coorte[coorte].index) & base.mes_processamento.isin(meses)]
        periodos.append({"ano":ano,"meses":"fevereiro a julho","municipios_fixos":int(coorte.sum()),
            "pares":len(sub),"total_csv":soma_disponivel(sub.qtd_aprovada),"total_oracle":soma_disponivel(sub.atendimentos),
            "diferenca":soma_disponivel(sub.diferenca_csv_menos_oracle),"pares_divergentes":int(sub.difere.sum())})
    d = base[base.difere].copy()
    exemplos = pd.concat([d.nlargest(4,"diferenca_csv_menos_oracle"),
                           d[d.oracle_zero_csv_positivo].sort_values(["qtd_aprovada","codigo_ibge7"],ascending=[False,True]).head(3),
                           base[~base.difere].sort_values(["codigo_ibge7","mes_processamento"]).head(1)]).drop_duplicates(["codigo_ibge7","mes_processamento"])
    resumo = {"pares_observados_comuns":len(base),"pares_divergentes":len(d),
        "municipios_divergentes":int(d.codigo_ibge7.nunique()),"competencias_divergentes":int(d.mes_processamento.nunique()),
        "csv_maior":int(base.diferenca_csv_menos_oracle.gt(0).sum()),"oracle_maior":int(base.diferenca_csv_menos_oracle.lt(0).sum()),
        "total_csv_observado_comum":float(base.qtd_aprovada.sum()),"total_oracle_nessas_chaves":float(base.atendimentos.sum()),
        "diferenca_total":float(d.diferenca_csv_menos_oracle.sum()),
        "diferenca_pct_total_csv_comum":float(100*d.diferenca_csv_menos_oracle.sum()/base.qtd_aprovada.sum()),
        "top5_municipios_pct_diferenca":float(municipal.head(5).diferenca.sum()/d.diferenca_csv_menos_oracle.sum()*100),
        "top10_municipios_pct_diferenca":float(municipal.head(10).diferenca.sum()/d.diferenca_csv_menos_oracle.sum()*100),
        "periodos_equivalentes":periodos,
        "limite":"Mesmas chaves não comprovam conceito equivalente; sem compensação observada não se conclui causa."}
    return base,mensal,municipal,regional,pd.DataFrame(periodos),exemplos,resumo


def executar():
    sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifesto = json.loads((ANTERIOR/"manifesto_fechamento.json").read_text(encoding="utf-8"))
    # Reusar apenas evidências íntegras; não repetir SELECTs nem recálculo dos índices.
    for nome,meta in manifesto["artefatos_locais"].items():
        if sha(ANTERIOR/nome) != meta["sha256"]: raise ValueError(f"Evidência alterada: {nome}")
    pares = pd.read_csv(ANTERIOR/"conciliacao_chaves.csv",dtype={"codigo_ibge7":str,"codigo_ibge6":str})
    mapa = pd.read_csv(ANTERIOR/"correspondencia_ibge.csv",dtype={"codigo_ibge7":str})
    tabelas = diagnosticar(pares,mapa)
    nomes = ["pares_observados_diagnostico","diferencas_por_competencia","diferencas_por_municipio",
             "diferencas_por_mesorregiao","periodos_equivalentes","exemplos_rastreaveis"]
    origem_hash = sha(ANTERIOR/"conciliacao_chaves.csv")
    for nome,tabela in zip(nomes,tabelas[:-1]):
        if nome=="exemplos_rastreaveis":
            tabela = tabela.copy();tabela["arquivo_evidencia"]="data/auditoria_20261114_lote2/conciliacao_chaves.csv"
            tabela["arquivo_sha256"]=origem_hash
        tabela.to_csv(SAIDA/(nome+".csv"),index=False)
    resumo = tabelas[-1]
    (SAIDA/"diagnostico_resumo.json").write_text(json.dumps(resumo,ensure_ascii=False,indent=2),encoding="utf-8")
    # Inventário opaco dos modelos: hash/tempo do arquivo não vinculam uma rodada.
    artefatos = [{"arquivo":p.relative_to(RAIZ).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)}
                for p in (RAIZ/"models").iterdir() if p.is_file()]
    metricas=json.loads((RAIZ/"models/metricas.json").read_text(encoding="utf-8"))
    predicoes=pd.read_csv(ANTERIOR/"oracle_leitura/c02_predicao.csv")
    indices=pd.read_csv(ANTERIOR/"oracle_leitura/c03_indice.csv")
    rastreabilidade={"tipo":"observacao_legada_sem_run_id","vinculo_demonstrado":False,
        "artefatos":artefatos,"campos_metricas":list(metricas),
        "declaracoes_metricas":{"modelo_principal":metricas.get("modelo_principal"),"municipios":metricas.get("n_municipios_teste")},
        "verificacao_sidecar_do_legado":validar_manifesto_rodada(metricas),
        "observacoes_exportacao":{"previsoes":len(predicoes),"indices":len(indices),
            "competencias":sorted(predicoes.ano_mes.unique().tolist()),
            "horarios_previsoes_sem_fuso_inferido":sorted(predicoes.atualizado_em.unique().tolist()),
            "horarios_indice_sem_fuso_inferido":sorted(indices.atualizado_em.unique().tolist()),
            "baseline_zeros_armazenados":int(predicoes.previsto_baseline.eq(0).sum()),
            "baseline_ausentes_armazenados":int(predicoes.previsto_baseline.isna().sum())},
        "lacunas":["run_id","hash_painel_treino","periodos_treino_teste","alvos_e_coorte_avaliacao",
                    "model_id_e_pesos_identificados","scalers_vinculados","previsoes_vinculadas_ao_modelo","indice_e_resposta_API_da_mesma_rodada"],
        "nao_executado":["desserializacao_joblib","treinamento","previsao","Oracle","API","recalculo_indice"]}
    (SAIDA/"rastreabilidade_atual.json").write_text(json.dumps(rastreabilidade,ensure_ascii=False,indent=2),encoding="utf-8")
    return resumo


if __name__=="__main__": print(json.dumps(executar(),ensure_ascii=False,indent=2))
