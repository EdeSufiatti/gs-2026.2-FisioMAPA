"""Contrato das tabelas e da ingestão com resposta HTTP sintética, sem serviços reais."""
from io import BytesIO
import json
from unittest.mock import patch

from src.db.schema_sql import OBJETOS_ESPERADOS
from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO


def test_schema_sql_lista_objetos_documentados():
    assert "REABMAP_MUNICIPIO" in OBJETOS_ESPERADOS
    assert "REABMAP_SIA_MENSAL" in OBJETOS_ESPERADOS
    assert "REABMAP_PREDICAO" in OBJETOS_ESPERADOS
    assert "REABMAP_INDICE" in OBJETOS_ESPERADOS
    assert "REABMAP_INGESTAO_LOG" in OBJETOS_ESPERADOS


def test_ibge_lista_399_municipios_pr(monkeypatch):
    from src.ingestao.http_ibge import municipios_pr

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
    assert set(df.columns) >= {"codigo_ibge", "municipio"}
    assert df["codigo_ibge"].tolist() == codigos
    assert df["municipio"].tolist() == [f"Município sintético {codigo}" for codigo in codigos]
    abrir.assert_called_once()
    assert abrir.call_args.args[0].full_url == (
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios"
    )
