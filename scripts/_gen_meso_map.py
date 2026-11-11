"""Gera src/ingestao/mesorregioes_pr_map.py com mapa IBGE offline (399 mun PR)."""
from __future__ import annotations

import sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_RAIZ))

from src.ingestao.recorte import TOTAL_MUNICIPIOS_PR, mesorregioes_pr

DEST = _RAIZ / "src" / "ingestao" / "mesorregioes_pr_map.py"


def main() -> None:
    regs = mesorregioes_pr()
    mapa: dict[int, str] = {}
    for r in regs:
        for c in r["codigos"]:
            mapa[int(c)] = str(r["nome"])
    if len(mapa) != TOTAL_MUNICIPIOS_PR:
        raise SystemExit(f"Esperado {TOTAL_MUNICIPIOS_PR}, obteve {len(mapa)}")

    linhas = [
        '"""Mapa codigo_ibge → mesorregião IBGE (PR). Gerado offline; fonte: servicodados.ibge.gov.br."""',
        "from __future__ import annotations",
        "",
        "MESORREGIAO_POR_CODIGO: dict[int, str] = {",
    ]
    for codigo in sorted(mapa):
        nome = mapa[codigo].replace("\\", "\\\\").replace('"', '\\"')
        linhas.append(f'    {codigo}: "{nome}",')
    linhas.append("}")
    linhas.append("")
    linhas.append("CONTAGEM_POR_MESO: dict[str, int] = {")
    for r in sorted(regs, key=lambda x: x["nome"]):
        nome = str(r["nome"]).replace('"', '\\"')
        linhas.append(f'    "{nome}": {r["n"]},')
    linhas.append("}")
    linhas.append("")
    DEST.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"gravado {DEST} ({len(mapa)} mun)")
    for r in sorted(regs, key=lambda x: x["id"]):
        print(f"  {r['id']} {r['nome']}: {r['n']}")


if __name__ == "__main__":
    main()
