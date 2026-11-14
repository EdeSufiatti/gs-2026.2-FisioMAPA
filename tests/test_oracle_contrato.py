"""Contrato das tabelas e da ingestão oficial (sem CSV / sem simulados)."""
from src.db.schema_sql import OBJETOS_ESPERADOS


def test_schema_sql_lista_objetos_documentados():
    assert "REABMAP_MUNICIPIO" in OBJETOS_ESPERADOS
    assert "REABMAP_SIA_MENSAL" in OBJETOS_ESPERADOS
    assert "REABMAP_PREDICAO" in OBJETOS_ESPERADOS
    assert "REABMAP_INDICE" in OBJETOS_ESPERADOS
    assert "REABMAP_INGESTAO_LOG" in OBJETOS_ESPERADOS


def test_ibge_lista_399_municipios_pr():
    from src.ingestao.http_ibge import municipios_pr

    df = municipios_pr()
    assert len(df) == 399
    assert set(df.columns) >= {"codigo_ibge", "municipio"}
