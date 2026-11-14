"""Obtém metadados SIDRA e um recorte de dez valores; não atualiza cadastro."""
import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parents[2]
URLS = {
    "ibge_9514_metadados.json": "https://servicodados.ibge.gov.br/api/v3/agregados/9514/metadados",
    "ibge_9514_exemplo_curitiba.json": "https://servicodados.ibge.gov.br/api/v3/agregados/9514/periodos/2022/variaveis/93?" + urllib.parse.urlencode({
        "localidades":"N6[4106902]", "classificacao":"287[93095,93096,93097,93098,49108,49109,60040,60041,6653,100362]|2[6794]|286[113635]"}),
}

if __name__ == "__main__":
    pasta = RAIZ / "data/auditoria_20261114_lote3"
    registros = []
    for nome,url in URLS.items():
        raw = urllib.request.urlopen(url,timeout=25).read()
        if raw[:2] == b"\x1f\x8b": raw = gzip.decompress(raw)
        dados = json.loads(raw)
        with (pasta/nome).open("xb") as f: f.write(raw)
        registros.append({"url":url,"arquivo":nome,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
    (pasta/"ibge_consulta_manifesto.json").write_text(json.dumps({"instante":datetime.now(ZoneInfo("America/Bahia")).isoformat(),"consultas":registros},ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(registros,ensure_ascii=False,indent=2))
