from src.ingestao.http_ibge import municipios_pr


def test_parana_tem_399_municipios():
    df = municipios_pr()
    assert len(df) == 399
    assert df["codigo_ibge"].is_unique
