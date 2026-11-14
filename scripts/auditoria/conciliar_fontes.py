"""Conciliação local dos SELECTs VAL-01 e CSV; nunca conecta ou altera fontes."""
from pathlib import Path
import hashlib
import json
import unicodedata

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "data/auditoria_20261114_lote2"


def conciliar():
    origem = RAIZ / "data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv"
    assert hashlib.sha256(origem.read_bytes()).hexdigest() == "376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1"
    csv = pd.read_csv(origem, sep=";", dtype={"codigo_ibge6": str, "subgrupo_sigtap": str})
    catalogo = pd.DataFrame([{"codigo_ibge7": str(r["id"]), "codigo_ibge6": str(r["id"])[:6],
                             "nome_catalogo": r["nome"],
                             "mesorregiao": r["microrregiao"]["mesorregiao"]["nome"]}
                            for r in json.loads((PASTA / "ibge_municipios_pr.json").read_bytes())])
    assert len(catalogo) == 399
    assert catalogo.codigo_ibge6.is_unique and catalogo.codigo_ibge7.is_unique
    norm = lambda s: ''.join(c for c in unicodedata.normalize('NFKD', s.upper()) if not unicodedata.combining(c))
    csv = csv.merge(catalogo, on="codigo_ibge6", how="left", validate="many_to_one")
    assert csv.codigo_ibge7.notna().all()
    nomes_diferentes = csv.loc[csv.municipio.map(norm).ne(csv.nome_catalogo.map(norm)), ["codigo_ibge6", "municipio", "nome_catalogo"]].drop_duplicates()
    # Conferência independente do mapa local, não apenas dos seis primeiros dígitos.
    from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO
    assert {int(r.codigo_ibge7): r.mesorregiao for r in catalogo.itertuples()} == MESORREGIAO_POR_CODIGO
    banco = PASTA / "oracle_leitura"
    sia = pd.read_csv(banco / "c01_sia.csv", dtype={"codigo_ibge": str}).rename(columns={"codigo_ibge": "codigo_ibge7", "ano_mes": "mes_processamento"})
    assert not sia.duplicated(["codigo_ibge7", "mes_processamento"]).any()
    assert set(sia.codigo_ibge7) == set(catalogo.codigo_ibge7)
    pares = csv.merge(sia, on=["codigo_ibge7", "mes_processamento"], how="outer", validate="one_to_one", indicator=True)
    pares["situacao_numerica"] = np.select([
        pares._merge.eq("right_only"), pares._merge.eq("left_only"),
        pares.qtd_aprovada.isna() & pares.atendimentos.eq(0),
        pares.qtd_aprovada.gt(0) & pares.atendimentos.eq(0),
        pares.qtd_aprovada.eq(pares.atendimentos),
    ], ["Exclusivo Oracle", "Exclusivo CSV", "Ausência CSV / zero Oracle", "Positivo CSV / zero Oracle", "Quantidades numericamente iguais"], default="Quantidades diferentes")
    pares["classe_divergencia"] = pares.situacao_numerica.map({
        "Exclusivo Oracle": "Não conciliadas",
        "Exclusivo CSV": "Não conciliadas",
        "Ausência CSV / zero Oracle": "Potencialmente explicadas, exigindo evidência adicional",
        "Positivo CSV / zero Oracle": "Não conciliadas",
        "Quantidades numericamente iguais": "Sem divergência numérica; equivalência semântica não comprovada",
        "Quantidades diferentes": "Não conciliadas",
    })
    pares["limite"] = "PA_MVM/processamento difere conceitualmente de PA_CMP/realização; fontes legadas sem arquivo/hash por par."
    pares["encaminhamento"] = "Conferir extrator antecedente e microdados versionados antes de saneamento; não substituir histórico."
    pares.to_csv(PASTA / "conciliacao_chaves.csv", index=False)
    catalogo.to_csv(PASTA / "correspondencia_ibge.csv", index=False)
    nomes_diferentes.to_csv(PASTA / "grafias_municipais.csv", index=False)
    pred = pd.read_csv(banco / "c02_predicao.csv")
    indice = pd.read_csv(banco / "c03_indice.csv").set_index("codigo_ibge")
    mun = pd.read_csv(banco / "q14.csv").set_index("codigo_ibge")
    assert not pred.duplicated(["codigo_ibge", "ano_mes"]).any()
    total = pred.groupby("codigo_ibge").previsto.sum(min_count=3)
    checks = pd.DataFrame(index=indice.index)
    checks["diferenca_demanda_3m"] = indice.demanda_3m - total
    checks["diferenca_demanda_por_10k"] = indice.demanda_por_10k - indice.demanda_3m / mun.populacao * 10000
    checks["diferenca_taxa_cnes"] = indice.fisios_por_10k - mun.fisios_por_10k
    checks["diferenca_idosos"] = indice.pct_idosos - mun.pct_idosos
    z = lambda s: (s-s.mean())/s.std(ddof=0) if s.std(ddof=0) else s*0
    bruto = z(indice.demanda_por_10k) - z(indice.fisios_por_10k) + 0.5*z(indice.pct_idosos)
    recalculado = ((bruto-bruto.min())/(bruto.max()-bruto.min())*100).round(1) if bruto.max()!=bruto.min() else pd.Series(50.0,index=indice.index)
    checks["diferenca_indice_atual"] = indice.indice_vazio - recalculado
    checks["faixa_atual"] = pd.cut(indice.indice_vazio, [-0.1,33,66,100.1], labels=["baixa","media","alta"]).astype(str)
    checks["faixa_divergente"] = checks.faixa_atual.ne(indice.prioridade)
    checks.to_csv(PASTA / "auditoria_produtos_derivados.csv")
    resumo = {
        "csv": {"linhas":len(csv),"municipios":csv.codigo_ibge6.nunique(),"ausencias":int(csv.qtd_aprovada.isna().sum())},
        "oracle": {"linhas_sia":len(sia),"municipios_sia_pr":sia.codigo_ibge7.nunique(),"zeros":int(sia.atendimentos.eq(0).sum()),"nulos":int(sia.atendimentos.isna().sum())},
        "situacoes":{k:int(v) for k,v in pares.situacao_numerica.value_counts().items()},
        "classes":{k:int(v) for k,v in pares.classe_divergencia.value_counts().items()},
        "grafias_divergentes":len(nomes_diferentes),
        "meses_preditos":sorted(pred.ano_mes.unique().tolist()),
        "predicoes":len(pred), "indices":len(indice),
        "produtos":{c: {"max_abs":float(checks[c].abs().max()), "pares_acima_0_0002":int(checks[c].abs().gt(0.0002).sum())} for c in checks if c.startswith("diferenca")},
        "faixas_divergentes":int(checks.faixa_divergente.sum()),
        "zeros_cnes_pr":int(mun.fisioterapeutas.eq(0).sum()),
        "origem": "SELECTs individuais 14/11/2026; sem snapshot global ou escrita Oracle",
    }
    (PASTA / "conciliacao_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo


if __name__ == "__main__":
    import sys
    sys.path.insert(0,str(RAIZ))
    print(json.dumps(conciliar(), ensure_ascii=False, indent=2))
