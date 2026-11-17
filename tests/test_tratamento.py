from io import BytesIO
import json
from unittest.mock import patch

from src.ingestao.http_ibge import municipios_pr
from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO


def test_parana_tem_399_municipios(monkeypatch):
    monkeypatch.setenv("RECORTE", "parana")
    codigos = sorted(MESORREGIAO_POR_CODIGO)
    resposta = [
        {"id": str(codigo), "nome": f"Município sintético {codigo}"}
        for codigo in reversed(codigos)
    ]
    with patch("src.ingestao.http_ibge.urllib.request.urlopen",
               return_value=BytesIO(json.dumps(resposta).encode("utf-8"))) as abrir:
        df = municipios_pr()
    assert len(df) == 399
    assert df["codigo_ibge"].is_unique
    assert df["codigo_ibge"].tolist() == codigos
    assert df["municipio"].tolist() == [f"Município sintético {codigo}" for codigo in codigos]
    assert df.index.tolist() == list(range(399))
    abrir.assert_called_once()
    assert abrir.call_args.args[0].full_url == (
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios"
    )
