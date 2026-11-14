"""Obtém somente o catálogo público municipal PR, para conciliação IBGE6/7."""
import gzip
import hashlib
import json
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

URL = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios"

if __name__ == "__main__":
    destino = Path(__file__).resolve().parents[2] / "data/auditoria_20261114_lote2"
    raw = urllib.request.urlopen(URL, timeout=25).read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    linhas = json.loads(raw)
    assert len(linhas) == 399 and len({r['id'] for r in linhas}) == 399
    with (destino / "ibge_municipios_pr.json").open("xb") as arquivo:
        arquivo.write(raw)
    with (destino / "ibge_catalogo_manifesto.json").open("x", encoding="utf-8") as arquivo:
        json.dump({"url": URL, "data": datetime.now(ZoneInfo("America/Bahia")).isoformat(),
                   "sha256": hashlib.sha256(raw).hexdigest(), "municipios": len(linhas)}, arquivo, indent=2)
    print("Catálogo oficial IBGE: 399 municípios; unicidade conferida.")
