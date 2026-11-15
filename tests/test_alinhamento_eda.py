"""Contrato do alinhamento Oracle ↔ EDA (carga, painel, protocolo e índice).

Sem Oracle: usa o CSV canônico versionado e DataFrames sintéticos.
"""
import pandas as pd
import pytest

from src.ingestao import carga_eda
from src.modelo import protocolo_eda as p
from src.tratamento.painel import PainelInvalidoError, auditar_painel, preparar_painel


@pytest.fixture(scope="module")
def carga():
    return carga_eda.preparar_carga(carga_eda.ler_csv_eda())


def test_carga_reproduz_contagens_da_eda(carga):
    assert carga_eda.resumir(carga) == carga_eda.ESPERADO
    assert set(carga["status_dado"]) == {"observado", "sem_valor_exibido_tabnet"}
    ausentes = carga["atendimentos"].isna()
    assert (ausentes == carga["status_dado"].eq("sem_valor_exibido_tabnet")).all()
    assert not (carga.loc[~ausentes, "atendimentos"] == 0).any()  # nenhum zero fabricado


def test_carga_exclui_florida_e_rio_bom_sem_linhas_artificiais(carga):
    assert not set(carga["codigo_ibge"]) & set(carga_eda.CODIGOS_FORA_TABNET)
    assert carga["codigo_ibge"].between(4100000, 4199999).all()
    assert tuple(sorted(carga["ano_mes"].unique())) == carga_eda.COMPETENCIAS


def test_carga_bloqueia_ausencia_incoerente():
    csv = carga_eda.ler_csv_eda()
    csv.loc[csv.index[0], "status_dado"] = "sem_valor_exibido_tabnet"
    with pytest.raises(carga_eda.CargaEDAInvalidaError):
        carga_eda.preparar_carga(csv)


def test_carga_bloqueia_zero_no_lugar_de_ausencia():
    csv = carga_eda.ler_csv_eda()
    i = csv.index[csv["qtd_aprovada"].isna()][0]
    csv.loc[i, "qtd_aprovada"] = 0
    with pytest.raises(carga_eda.CargaEDAInvalidaError):
        carga_eda.preparar_carga(csv)


def test_comparacao_par_a_par_detecta_divergencia(carga):
    oracle = carga.copy()
    assert carga_eda.comparar_com_csv(oracle, carga)["igualdade_100pct"]
    oracle = oracle.astype({"atendimentos": object})
    i = oracle.index[oracle["atendimentos"].isna()][0]
    oracle.loc[i, "atendimentos"] = 0  # zero no lugar de ausência
    assert not carga_eda.comparar_com_csv(oracle, carga)["igualdade_100pct"]


def _painel_sintetico(status="sem_valor_exibido_tabnet"):
    linhas = []
    for codigo in (4101002, 4102604):
        for mes, valor in (("2026-01", 10), ("2026-02", None), ("2026-03", 0)):
            linhas.append(dict(codigo_ibge=codigo, municipio=f"M{codigo}", ano_mes=mes,
                               atendimentos=valor, lat=-25.0, lon=-52.0, populacao=1000,
                               pct_idosos=0.1, fisioterapeutas=1, fisios_por_10k=10.0,
                               simulado=0, status_dado=status if valor is None else "observado"))
    return pd.DataFrame(linhas).astype({"atendimentos": object})


def test_painel_aceita_ausencia_declarada_somente_quando_pedido():
    painel = _painel_sintetico()
    assert not auditar_painel(painel)["valido"]
    preparado = preparar_painel(painel, aceitar_ausencias_declaradas=True)
    assert preparado["atendimentos"].isna().sum() == 2
    assert preparado.attrs["validacao_painel"]["contadores"]["ausencias_declaradas"] == 2


def test_painel_bloqueia_nulo_sem_status_declarado():
    with pytest.raises(PainelInvalidoError):
        preparar_painel(_painel_sintetico(status="observado"), aceitar_ausencias_declaradas=True)


def test_painel_bloqueia_status_ausente_com_valor():
    painel = _painel_sintetico()
    painel.loc[0, "status_dado"] = "sem_valor_exibido_tabnet"
    assert not auditar_painel(painel, aceitar_ausencias_declaradas=True)["valido"]


def test_protocolo_reproduz_selecao_e_metricas_deterministicas_da_eda(carga):
    matriz = p.matriz_serie(carga)
    assert p.COMPETENCIA_INCOMPLETA not in matriz.columns
    assert len(p.elegiveis(matriz, p.RODADA_ACADEMICA)) == 197
    r = p.executar_rodada(matriz, p.RODADA_ACADEMICA, usar_lstm=False)
    assert r.diagnostico["amostras_janelas"] == 4622
    assert r.diagnostico["amostras_ajuste"] == 4066
    assert r.diagnostico["amostras_validacao"] == 187
    assert r.diagnostico["janelas_intermediarias_descartadas"] == 369
    assert r.diagnostico["observacoes_teste"] == 591
    assert r.metricas["media_movel"]["mae"] == pytest.approx(212.60, abs=0.005)
    assert r.metricas["media_movel"]["rmse"] == pytest.approx(603.81, abs=0.005)
    assert r.metricas["ridge"]["mae"] == pytest.approx(328.64, abs=0.01)
    assert r.metricas["ridge"]["rmse"] == pytest.approx(1649.72, abs=0.05)
    assert p.modelo_por_menor_mae(r.metricas) == "media_movel"


def test_rodada_operacional_nao_usa_agosto_e_nao_imputa(carga):
    matriz = p.matriz_serie(carga)
    r = p.executar_rodada(matriz, p.RODADA_OPERACIONAL, usar_lstm=False)
    assert r.y_test is None and r.metricas == {}
    assert r.rodada.meses_entrada == ["2026-05", "2026-06", "2026-07"]
    assert matriz.loc[r.codigos, r.rodada.meses_entrada].notna().all().all()
    assert len(r.codigos) == 216
    assert (r.previsoes["media_movel"] >= 0).all()


def test_indice_operacional_so_para_municipios_com_previsao():
    from src.indice import calcular_indice_operacional

    cadastro = pd.DataFrame([
        dict(codigo_ibge=c, municipio=f"M{c}", lat=-25.0, lon=-52.0, populacao=1000 * (i + 1),
             pct_idosos=0.1 + i / 100, fisioterapeutas=i, fisios_por_10k=i * 10 / (i + 1), simulado=0)
        for i, c in enumerate((4101002, 4102604, 4102752))
    ])
    meses = ["2026-08", "2026-09", "2026-10"]
    pred = pd.DataFrame([dict(codigo_ibge=c, municipio=f"M{c}", ano_mes=m, previsto=10.0 + k, simulado=False)
                         for k, c in enumerate((4101002, 4102604)) for m in meses])
    idx = calcular_indice_operacional(pred, cadastro, meses_previstos=meses)
    assert set(idx["codigo_ibge"]) == {4101002, 4102604}
    assert idx["indice_vazio"].between(0, 100).all()
    assert "nao_clinica" in idx.attrs["auditoria_indice"]["conceito"]
