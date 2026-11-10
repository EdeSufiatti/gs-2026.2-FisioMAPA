from src.ingestao.amostra import gerar


def test_amostra_tem_20_municipios_e_36_meses():
    serie, cadastro = gerar()
    assert cadastro["codigo_ibge"].nunique() == 20
    assert serie.groupby("codigo_ibge")["ano_mes"].nunique().min() == 36
    assert serie["simulado"].all()
