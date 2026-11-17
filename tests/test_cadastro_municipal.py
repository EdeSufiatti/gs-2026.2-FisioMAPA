"""AT-07: catálogo sintético, rede proibida e conexões Oracle falsas."""
from contextlib import contextmanager
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import socket
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import dotenv
import oracledb
import pandas as pd
import pytest

from src.ingestao import cadastro_municipal as cadastro, datasus_pr, http_ibge
from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO

CODIGOS = sorted(MESORREGIAO_POR_CODIGO)
FONTE_IBGE = (
    "IBGE Localidades UF 41; estimativa populacional agregado 6579 (2026); "
    "Censo 2022 SIDRA 9514 (60 anos ou mais); malha IBGE (centroide)"
)


@pytest.fixture(autouse=True)
def proibir_io_real(monkeypatch):
    proibido = Mock(side_effect=AssertionError("Rede, credenciais e Oracle reais proibidos"))
    monkeypatch.setattr(socket.socket, "connect", proibido)
    monkeypatch.setattr(socket, "create_connection", proibido)
    monkeypatch.setattr(datasus_pr, "_ftp", proibido)
    monkeypatch.setattr(datasus_pr.urllib.request, "urlopen", proibido)
    monkeypatch.setattr(oracledb, "connect", proibido)
    monkeypatch.setattr(dotenv, "load_dotenv", proibido)
    return proibido


@pytest.fixture
def ibge():
    return pd.DataFrame({
        "codigo_ibge": pd.Series(CODIGOS, dtype=object),
        "municipio": [f"Município sintético {i}" for i in range(399)],
        "lat": pd.Series([-25.0] * 399, dtype=object),
        "lon": pd.Series([-52.0] * 399, dtype=object),
        "populacao": pd.Series([12000] * 399, dtype=object),
        "pct_idosos": pd.Series([0.1] * 399, dtype=object),
        "fonte": FONTE_IBGE, "simulado": pd.Series([0] * 399, dtype=object),
    })


def serie_cnes(valores=None):
    serie = pd.Series({CODIGOS[0]: 3, CODIGOS[1]: 0, CODIGOS[2]: None} if valores is None else valores, dtype=object)
    nome = "PFPR2608.dbc"
    serie.attrs["fontes_cnes"] = [{"arquivo": nome, "competencia": "2026-08",
        "url": f"https://{datasus_pr.FTP_HOST}{datasus_pr.CNES_PF_DIR}/{nome}"}]
    return serie


@pytest.fixture
def cnes_com_zero_comprovado():
    """Reproduz a cobertura informada de Uniflor, sem dados pessoais/rede."""
    cnes = serie_cnes({codigo: 2 for codigo in CODIGOS if codigo != 4128302})
    nome = "PFPR2609.dbc"
    cnes.attrs["fontes_cnes"] = [{"arquivo": nome, "competencia": "2026-09",
        "url": f"https://{datasus_pr.FTP_HOST}{datasus_pr.CNES_PF_DIR}/{nome}"}]
    cobertura = {codigo: {"registros_no_arquivo": 2, "registros_cbo_2236": 2} for codigo in CODIGOS}
    cobertura[4128302] = {"registros_no_arquivo": 74, "registros_cbo_2236": 0}
    cnes.attrs["diagnostico_cnes"] = [{"arquivo": nome, "municipios_com_registros": 399,
        "registros_codigo_nao_reconhecido": 0, "por_municipio": cobertura}]
    return cnes


def test_integra_399_sem_imputar_e_sem_alterar_fontes(ibge, proibir_io_real):
    cnes = serie_cnes()
    original_ibge, original_cnes = ibge.copy(deep=True), cnes.copy(deep=True)
    resultado = cadastro.preparar_cadastro(ibge, cnes)
    assert len(resultado) == resultado.codigo_ibge.nunique() == 399
    assert resultado.mesorregiao.nunique() == 10
    assert resultado.codigo_ibge.tolist() == CODIGOS
    assert resultado.fisioterapeutas.iloc[:2].tolist() == [3, 0]
    assert resultado.fisios_por_10k.iloc[:2].tolist() == [2.5, 0]
    assert resultado.fisioterapeutas.iloc[2:].isna().all()
    assert resultado.fisios_por_10k.iloc[2:].isna().all()
    assert resultado.fonte.str.contains("CNES PFPR2608.dbc (2026-08)", regex=False).all()
    assert resultado.attrs["fontes"]["cnes"] == cnes.attrs["fontes_cnes"][0]
    pd.testing.assert_frame_equal(ibge, original_ibge)
    pd.testing.assert_series_equal(cnes, original_cnes)
    proibir_io_real.assert_not_called()


def test_cnes_vazio_identificado_preserva_399_ausencias(ibge):
    resultado = cadastro.preparar_cadastro(ibge, serie_cnes({}))
    assert resultado.fisioterapeutas.isna().sum() == 399
    assert resultado.fisios_por_10k.isna().sum() == 399


def test_preserva_ausencias_ibge_e_arredonda_taxa(ibge):
    ibge.loc[0, ["populacao", "lat", "lon", "pct_idosos"]] = None
    ibge.loc[1, "populacao"] = 3000
    resultado = cadastro.preparar_cadastro(ibge, serie_cnes({CODIGOS[0]: 3, CODIGOS[1]: 1}))
    assert resultado.loc[0, ["populacao", "lat", "lon", "pct_idosos", "fisios_por_10k"]].isna().all()
    assert resultado.loc[0, "fisioterapeutas"] == 3
    assert resultado.loc[1, "fisios_por_10k"] == 3.33


@pytest.mark.parametrize("campo,valor", [
    ("populacao", 0), ("populacao", -1), ("populacao", 1.5), ("populacao", True),
    ("populacao", "12000"), ("populacao", float("inf")), ("populacao", 10**12),
    ("lat", 91), ("lon", -181), ("pct_idosos", 1.01), ("pct_idosos", -0.1),
    ("municipio", ""), ("municipio", "x" * 81), ("simulado", 1), ("simulado", None),
    ("simulado", 0.5), ("simulado", "0"),
])
def test_atributos_invalidos_bloqueiam(ibge, campo, valor):
    ibge.loc[0, campo] = valor
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
        cadastro.preparar_cadastro(ibge, serie_cnes())


@pytest.mark.parametrize("valor", [-1, 1.5, True, "3", float("inf"), 10**8])
def test_contagens_cnes_invalidas_bloqueiam(ibge, valor):
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
        cadastro.preparar_cadastro(ibge, serie_cnes({CODIGOS[0]: valor}))


@pytest.mark.parametrize("valor", [str(CODIGOS[0])[:6], float(CODIGOS[0]), True, 4199999, "4205407"])
def test_codigo_ibge_invalido_ou_fora_catalogo(ibge, valor):
    ibge.loc[0, "codigo_ibge"] = valor
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
        cadastro.preparar_cadastro(ibge, serie_cnes())


def test_codigos_textuais_normalizados_e_duplicatas_rejeitadas(ibge):
    ibge["codigo_ibge"] = ibge.codigo_ibge.astype(str)
    assert cadastro.preparar_cadastro(ibge, serie_cnes()).codigo_ibge.tolist() == CODIGOS
    ibge["codigo_ibge"] = ibge.codigo_ibge.astype(object)
    ibge.loc[1, "codigo_ibge"] = CODIGOS[0]
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError, match="duplicados"):
        cadastro.preparar_cadastro(ibge, serie_cnes())


def test_catalogo_incompleto_e_colunas_duplicadas(ibge):
    for entrada in [ibge.iloc[:-1], ibge.drop(columns="populacao"), pd.concat([ibge, ibge[["lat"]]], axis=1)]:
        with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
            cadastro.preparar_cadastro(entrada, serie_cnes())


def test_cnes_duplicado_e_codigo_desconhecido(ibge):
    for indices in [[CODIGOS[0], str(CODIGOS[0])], [4199999], [4205407]]:
        cnes = pd.Series([1] * len(indices), index=indices, dtype=object).rename_axis(None)
        cnes.attrs = deepcopy(serie_cnes().attrs)
        with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
            cadastro.preparar_cadastro(ibge, cnes)


def test_mesorregiao_confere_mapa_e_nao_corrige_divergencia(ibge):
    ibge["mesorregiao"] = ibge.codigo_ibge.map(MESORREGIAO_POR_CODIGO)
    assert cadastro.preparar_cadastro(ibge, serie_cnes()).mesorregiao.tolist() == ibge.mesorregiao.tolist()
    ibge.loc[0, "mesorregiao"] = "Outra mesorregião"
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError, match="Mesorregião"):
        cadastro.preparar_cadastro(ibge, serie_cnes())


@pytest.mark.parametrize("alteracao", ["sem_metadata", "competencia", "arquivo", "url", "ibge", "ano_ibge", "fonte_longa"])
def test_fontes_obrigatorias_e_coerentes(ibge, alteracao):
    cnes = serie_cnes()
    if alteracao == "sem_metadata":
        cnes.attrs.clear()
    elif alteracao in {"competencia", "arquivo", "url"}:
        cnes.attrs["fontes_cnes"][0][alteracao] = "incompatível"
    elif alteracao == "ibge":
        ibge["fonte"] = "origem desconhecida"
    elif alteracao == "ano_ibge":
        ibge["fonte"] = FONTE_IBGE.replace("6579 (2026)", "6579")
    else:
        ibge["fonte"] = FONTE_IBGE + "x" * 150
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
        cadastro.preparar_cadastro(ibge, cnes)


def colunas_oracle():
    numeros = [("CODIGO_IBGE", 7, 0, "N"), ("LAT", 9, 6, "Y"), ("LON", 9, 6, "Y"),
               ("POPULACAO", 12, 0, "Y"), ("PCT_IDOSOS", 8, 6, "Y"),
               ("FISIOTERAPEUTAS", 8, 0, "Y"), ("FISIOS_POR_10K", 10, 2, "Y"), ("SIMULADO", 1, 0, "N")]
    return [(c, "NUMBER", p, s, 0, n) for c, p, s, n in numeros] + [
        ("MUNICIPIO", "VARCHAR2", None, None, 80, "N"),
        ("MESORREGIAO", "VARCHAR2", None, None, 80, "Y"),
        ("FONTE", "VARCHAR2", None, None, 240, "Y"),
        ("ATUALIZADO_EM", "DATE", None, None, 0, "Y"),
    ]


@contextmanager
def persistencia_falsa(colunas=None, pk=None):
    conn, cur = MagicMock(), MagicMock()
    conn.__enter__.return_value = conn
    conn.cursor.return_value.__enter__.return_value = cur
    estado = {}
    def consultar(sql):
        assert sql.lstrip().upper().startswith("SELECT")
        estado["rows"] = (colunas_oracle() if colunas is None else colunas) if "user_tab_columns" in sql else ([('CODIGO_IBGE',)] if pk is None else pk)
    cur.execute.side_effect = consultar
    cur.fetchall.side_effect = lambda: estado["rows"]
    ddl = Mock(side_effect=AssertionError("DDL proibido"))
    conectar = Mock(return_value=conn)
    with patch.dict(sys.modules, {"src.db.conexao": SimpleNamespace(conectar=conectar),
                                "src.db.criar_schema": SimpleNamespace(garantir_schema=ddl)}):
        spec = importlib.util.spec_from_file_location("persistencia_at07_falsa", Path(__file__).resolve().parents[1] / "src/db/persistencia.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield mod, conn, cur, ddl


def test_merge_sem_ddl_preserva_null_zero_e_outras_tabelas(ibge):
    preparado = cadastro.preparar_cadastro(ibge, serie_cnes())
    with persistencia_falsa() as (mod, conn, cur, ddl):
        assert mod.gravar_municipios(preparado, criar_tabelas=False) == 399
        sql, binds = cur.executemany.call_args.args
        assert "MERGE INTO reabmap_municipio" in sql
        assert "ON (t.codigo_ibge = :codigo_ibge)" in sql
        assert "DELETE" not in sql.upper() and "REABMAP_SIA" not in sql.upper()
        assert len({r['codigo_ibge'] for r in binds}) == 399
        assert binds[1]["fisioterapeutas"] == binds[1]["fisios_por_10k"] == 0
        assert binds[2]["fisioterapeutas"] is binds[2]["fisios_por_10k"] is None
        conn.commit.assert_called_once()
        conn.rollback.assert_not_called()
        ddl.assert_not_called()


@pytest.mark.parametrize("defeito", ["ausente", "coluna", "tipo", "nullable", "pk"])
def test_tabela_manual_incompativel_impede_merge(ibge, defeito):
    colunas, pk = colunas_oracle(), None
    if defeito == "ausente": colunas = []
    elif defeito == "coluna": colunas = [r for r in colunas if r[0] != "MESORREGIAO"]
    elif defeito == "tipo": colunas[0] = ("CODIGO_IBGE", "VARCHAR2", None, None, 7, "N")
    elif defeito == "nullable": colunas[2] = ("LON", "NUMBER", 9, 6, 0, "N")
    else: pk = []
    with persistencia_falsa(colunas, pk) as (mod, conn, cur, ddl):
        with pytest.raises(ValueError):
            mod.gravar_municipios(cadastro.preparar_cadastro(ibge, serie_cnes()), criar_tabelas=False)
        cur.executemany.assert_not_called()
        conn.commit.assert_not_called()
        conn.rollback.assert_called_once()
        ddl.assert_not_called()


def test_falha_no_merge_faz_rollback(ibge):
    with persistencia_falsa() as (mod, conn, cur, ddl):
        cur.executemany.side_effect = RuntimeError("falha sintética")
        with pytest.raises(RuntimeError):
            mod.gravar_municipios(cadastro.preparar_cadastro(ibge, serie_cnes()), criar_tabelas=False)
        conn.rollback.assert_called_once()
        conn.commit.assert_not_called()
        ddl.assert_not_called()


def test_execucao_completa_com_coletores_e_oracle_falsos(ibge):
    with persistencia_falsa() as (mod, conn, cur, ddl), \
         patch.dict(sys.modules, {"src.db.persistencia": mod}), \
         patch.object(http_ibge, "cadastro_oficial", return_value=ibge) as obter_ibge, \
         patch.object(datasus_pr, "baixar_cnes_fisioterapeutas", return_value=serie_cnes()) as obter_cnes:
        resultado = cadastro.executar(persistir=True)
        obter_ibge.assert_called_once_with(somente_pr=True)
        obter_cnes.assert_called_once_with(CODIGOS, somente_pr=True, temporario_isolado=True)
        assert resultado["persistido"] and resultado["linhas_processadas"] == 399
        assert resultado["ausencias"]["fisioterapeutas"] == 397
        assert resultado["completo_para_pipeline"] is False
        ddl.assert_not_called()


def test_sem_gravar_nao_importa_persistencia_ou_conecta(ibge, proibir_io_real):
    with patch.dict(sys.modules, {"src.db.persistencia": None}), \
         patch.object(http_ibge, "cadastro_oficial", return_value=ibge), \
         patch.object(datasus_pr, "baixar_cnes_fisioterapeutas", return_value=serie_cnes()):
        assert cadastro.executar()["persistido"] is False
    proibir_io_real.assert_not_called()


def test_catalogo_ibge_invalido_impede_cnes_e_persistencia(ibge):
    with patch.object(http_ibge, "cadastro_oficial", return_value=ibge.iloc[:-1]), \
         patch.object(datasus_pr, "baixar_cnes_fisioterapeutas") as cnes:
        with pytest.raises(cadastro.CadastroMunicipalInvalidoError): cadastro.executar(persistir=True)
        cnes.assert_not_called()


def test_falha_cnes_impede_persistencia(ibge):
    gravar = Mock(side_effect=AssertionError("Persistência proibida após falha de coleta"))
    with patch.dict(sys.modules, {"src.db.persistencia": SimpleNamespace(gravar_municipios=gravar)}), \
         patch.object(http_ibge, "cadastro_oficial", return_value=ibge), \
         patch.object(datasus_pr, "baixar_cnes_fisioterapeutas", side_effect=RuntimeError("CNES indisponível")):
        with pytest.raises(RuntimeError): cadastro.executar(persistir=True)
        gravar.assert_not_called()


def test_cli_help_e_flag_de_escrita(capsys):
    with patch.object(cadastro, "executar", return_value={"persistido": True}) as executar:
        with pytest.raises(SystemExit) as exc: cadastro.main(["--help"])
        assert exc.value.code == 0
        executar.assert_not_called()
        assert cadastro.main([]) == 0
        executar.assert_called_once_with(persistir=False)
        executar.reset_mock()
        assert cadastro.main(["--gravar"]) == 0
        executar.assert_called_once_with(persistir=True)


def test_cli_nao_expoe_excecao_de_conexao(capsys):
    with patch.object(cadastro, "executar", side_effect=RuntimeError("MARCADOR_PRIVADO_SINTETICO")):
        assert cadastro.main(["--gravar"]) == 1
    capturado = capsys.readouterr()
    assert "MARCADOR_PRIVADO" not in capturado.out + capturado.err


def test_ibge_pr_independe_de_recorte_nacional(ibge):
    dados = [{"id": c, "nome": "Sintético"} for c in CODIGOS]
    with patch.object(http_ibge, "_recorte_nacional", return_value=True), \
         patch.object(http_ibge, "_get_json", return_value=dados) as obter:
        assert http_ibge._ufs(somente_pr=True) == [41]
        assert len(http_ibge.municipios_pr(somente_pr=True)) == 399
        assert "/estados/41/municipios" in obter.call_args.args[0]


def test_cnes_pr_identifica_arquivo_e_nao_baixa_outras_ufs():
    with patch("src.ingestao.recorte.recorte_atual", return_value="brasil"), \
         patch.object(datasus_pr, "_listar", return_value=["PFPR2607.dbc", "PFPR2608.dbc"]) as listar, \
         patch.object(datasus_pr, "processar_cnes_arquivo", return_value=pd.Series({CODIGOS[0]: 2})) as processar:
        resultado = datasus_pr.baixar_cnes_fisioterapeutas(CODIGOS, somente_pr=True, temporario_isolado=True)
        listar.assert_called_once_with(datasus_pr.CNES_PF_DIR, "PFPR")
        assert processar.call_args.kwargs == {"temporario_isolado": True}
        assert resultado.attrs["fontes_cnes"][0]["competencia"] == "2026-08"


def test_cnes_pr_arquivos_ambiguos_bloqueiam():
    with patch.object(datasus_pr, "_listar", return_value=["PFPR2608a.dbc", "PFPR2608b.dbc"]), \
         patch.object(datasus_pr, "processar_cnes_arquivo") as processar:
        with pytest.raises(ValueError, match="ambígua"):
            datasus_pr.baixar_cnes_fisioterapeutas(CODIGOS, somente_pr=True)
        processar.assert_not_called()


@pytest.mark.parametrize("defeito", [None, "sem_identificador", "codigo_desconhecido"])
def test_processamento_cnes_reutiliza_deduplicacao_sem_limpeza_ampla(defeito):
    codigo = str(CODIGOS[0])[:6] if defeito != "codigo_desconhecido" else "999999"
    identificador = None if defeito == "sem_identificador" else "id_sintetico"
    tabela = MagicMock()
    tabela.field_names = ["CBO", "CODUFMUN", "CPF_PROF"]
    tabela.__iter__.return_value = iter([{"CBO": "223605", "CODUFMUN": codigo, "CPF_PROF": identificador}] * 2)
    limpar = Mock(side_effect=AssertionError("Limpeza ampla proibida"))
    with patch.dict(sys.modules, {"dbfread": SimpleNamespace(DBF=Mock(return_value=tabela)),
                                 "src.ingestao.disco": SimpleNamespace(aguardar_espaco=limpar)}), \
         patch.object(datasus_pr, "_temp_dir_ingestao", side_effect=limpar), \
         patch.object(datasus_pr.tempfile, "TemporaryDirectory") as temporario, \
         patch.object(datasus_pr, "_baixar_para", return_value=Mock(spec=Path)), \
         patch.object(datasus_pr, "_dbc_para_dbf_temp", return_value=Path("sintetico.dbf")):
        temporario.return_value.__enter__.return_value = "temporario_sintetico"
        if defeito:
            erro = datasus_pr.ContagemCNESIncompletaError if defeito == "sem_identificador" else ValueError
            with pytest.raises(erro): datasus_pr.processar_cnes_arquivo("PFPR2608.dbc", {str(CODIGOS[0])[:6]: CODIGOS[0]}, temporario_isolado=True)
        else:
            resultado = datasus_pr.processar_cnes_arquivo("PFPR2608.dbc", {str(CODIGOS[0])[:6]: CODIGOS[0]}, temporario_isolado=True)
            assert resultado.to_dict() == {CODIGOS[0]: 1}
        temporario.assert_called_once_with(prefix="reabmap_cnes_", dir=None)
        limpar.assert_not_called()


def test_cnes_distingue_zero_com_cobertura_de_municipio_sem_registro(ibge):
    tabela = MagicMock()
    tabela.field_names = ["CBO", "CODUFMUN", "CPF_PROF"]
    tabela.__iter__.return_value = iter([
        {"CBO": "223605", "CODUFMUN": str(CODIGOS[0])[:6], "CPF_PROF": "id_sintetico"},
        {"CBO": "223605", "CODUFMUN": str(CODIGOS[0]), "CPF_PROF": "id_sintetico"},
        {"CBO": "225125", "CODUFMUN": str(CODIGOS[1]), "CPF_PROF": "outro_sintetico"},
        {"CBO": "225125", "CODUFMUN": str(CODIGOS[2])[:6] + str((CODIGOS[2] + 1) % 10), "CPF_PROF": "codigo_invalido"},
    ])
    proibido = Mock(side_effect=AssertionError("Limpeza/rede proibida"))
    with patch.dict(sys.modules, {"dbfread": SimpleNamespace(DBF=Mock(return_value=tabela)),
                                 "src.ingestao.disco": SimpleNamespace(aguardar_espaco=proibido)}), \
         patch.object(datasus_pr, "_listar", return_value=["PFPR2608.dbc"]), \
         patch.object(datasus_pr, "_temp_dir_ingestao", side_effect=proibido), \
         patch.object(datasus_pr.tempfile, "TemporaryDirectory") as temporario, \
         patch.object(datasus_pr, "_baixar_para", return_value=Mock(spec=Path)), \
         patch.object(datasus_pr, "_dbc_para_dbf_temp", return_value=Path("sintetico.dbf")):
        temporario.return_value.__enter__.return_value = "temporario_sintetico"
        cnes = datasus_pr.baixar_cnes_fisioterapeutas(CODIGOS, somente_pr=True, temporario_isolado=True)
    assert cnes.to_dict() == {CODIGOS[0]: 1}
    auditoria = cnes.attrs["diagnostico_cnes"][0]
    assert auditoria["por_municipio"][CODIGOS[0]] == {"registros_no_arquivo": 2, "registros_cbo_2236": 2}
    assert auditoria["por_municipio"][CODIGOS[1]] == {"registros_no_arquivo": 1, "registros_cbo_2236": 0}
    assert auditoria["por_municipio"][CODIGOS[2]] == {"registros_no_arquivo": 0, "registros_cbo_2236": 0}
    assert auditoria["municipios_com_registros"] == 2
    assert auditoria["registros_codigo_nao_reconhecido"] == 1
    preparado = cadastro.preparar_cadastro(ibge, cnes)
    assert preparado.fisioterapeutas.iloc[1] == preparado.fisios_por_10k.iloc[1] == 0
    assert preparado.fisioterapeutas.iloc[2:].isna().all()
    assert preparado.fisios_por_10k.iloc[2:].isna().all()
    detalhes = cadastro.diagnosticar_ausencias(preparado)["fisioterapeutas"]
    assert detalhes[0]["codigo_ibge"] == CODIGOS[2]
    assert detalhes[0]["motivo"] == "municipio_nao_encontrado_no_arquivo_cnes"
    assert "CPF_PROF" not in json.dumps(detalhes)
    with patch.object(cadastro, "obter_cadastro", return_value=preparado):
        resumo = cadastro.executar()
    assert resumo["completo_para_pipeline"] is False
    assert resumo["zeros_cnes_comprovados"][0]["codigo_ibge"] == CODIGOS[1]
    assert resumo["zeros_cnes_comprovados"][0]["registros_no_arquivo"] == 1
    assert "por_municipio" not in resumo["diagnostico_cnes"][0]
    assert resumo["ausencias_detalhadas"]["fisioterapeutas"] == detalhes
    json.dumps(resumo, allow_nan=False)
    proibido.assert_not_called()


def test_resumo_ibge_explica_faixa_ausente_e_preserva_nulo(ibge):
    ibge.loc[0, "pct_idosos"] = None
    ibge.attrs["diagnostico_ibge"] = {"zeros_absolutos_sidra": 135, "municipios_com_zero_absoluto": 125,
        "municipios_sem_percentual": [{"codigo_ibge": CODIGOS[0], "motivo": "faixas_etarias_sem_valor",
                                      "faixas_sem_valor": ["6653"], "simbolos_sem_valor": {"6653": "..."}}]}
    preparado = cadastro.preparar_cadastro(ibge, serie_cnes())
    ibge.attrs["diagnostico_ibge"]["municipios_sem_percentual"].clear()
    with patch.object(cadastro, "obter_cadastro", return_value=preparado):
        resumo = cadastro.executar()
    causa = resumo["ausencias_detalhadas"]["pct_idosos"][0]
    assert causa["codigo_ibge"] == CODIGOS[0] and causa["municipio"] == preparado.municipio.iloc[0]
    assert causa["motivo"] == "faixas_etarias_sem_valor"
    assert causa["simbolos_sem_valor"] == {"6653": "..."}
    assert pd.isna(preparado.pct_idosos.iloc[0])
    assert resumo["ausencias"]["pct_idosos"] == 1
    assert resumo["completo_para_pipeline"] is False
    json.dumps(resumo, allow_nan=False)


@pytest.mark.parametrize("contagem", [{}, {CODIGOS[0]: 0}])
def test_cnes_com_elegiveis_sem_contagem_bloqueia_integracao(ibge, contagem):
    cnes = serie_cnes(contagem)
    cnes.attrs["diagnostico_cnes"] = [{"arquivo": "PFPR2608.dbc", "por_municipio": {
        CODIGOS[0]: {"registros_no_arquivo": 1, "registros_cbo_2236": 1}}}]
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError, match="registros elegíveis"):
        cadastro.preparar_cadastro(ibge, cnes)


def test_uniflor_zero_comprovado_preserva_evidencias_e_completa_cadastro(ibge, cnes_com_zero_comprovado, proibir_io_real):
    cnes = cnes_com_zero_comprovado
    ibge.loc[ibge.codigo_ibge == 4128302, "municipio"] = "Uniflor"
    original_ibge, original_cnes = ibge.copy(deep=True), cnes.copy(deep=True)
    preparado = cadastro.preparar_cadastro(ibge, cnes)
    uniflor = preparado.set_index("codigo_ibge").loc[4128302]
    assert uniflor.fisioterapeutas == uniflor.fisios_por_10k == 0
    assert preparado.fisios_por_10k.iloc[0] == 1.67
    assert preparado.attrs["diagnostico_cnes"] == cnes.attrs["diagnostico_cnes"]
    with patch.object(cadastro, "obter_cadastro", return_value=preparado):
        resumo = cadastro.executar()
    assert resumo["completo_para_pipeline"] is True
    assert resumo["municipios"] == 399 and resumo["mesorregioes"] == 10
    assert resumo["ausencias"] == dict.fromkeys(cadastro.ATRIBUTOS, 0)
    assert resumo["persistido"] is False
    assert resumo["zeros_cnes_comprovados"] == [{"codigo_ibge": 4128302, "municipio": "Uniflor",
        **cnes.attrs["fontes_cnes"][0], "registros_no_arquivo": 74, "registros_cbo_2236": 0}]
    assert all(not detalhes for detalhes in resumo["ausencias_detalhadas"].values())
    json.dumps(resumo, allow_nan=False)
    pd.testing.assert_frame_equal(ibge, original_ibge)
    pd.testing.assert_series_equal(cnes, original_cnes)
    assert cnes.attrs == original_cnes.attrs
    cnes.attrs["diagnostico_cnes"][0]["por_municipio"][4128302]["registros_no_arquivo"] = 999
    assert preparado.attrs["diagnostico_cnes"][0]["por_municipio"][4128302]["registros_no_arquivo"] == 74
    resumo["zeros_cnes_comprovados"][0]["municipio"] = "alteração externa"
    assert preparado.attrs["zeros_cnes_comprovados"][0]["municipio"] == "Uniflor"
    proibir_io_real.assert_not_called()


@pytest.mark.parametrize("caso", ["sem_diagnostico", "sem_municipio", "sem_registros", "ausencia_explicita"])
def test_cnes_ausencia_real_nao_vira_zero(ibge, cnes_com_zero_comprovado, caso):
    cnes = cnes_com_zero_comprovado
    if caso == "sem_diagnostico":
        cnes.attrs.pop("diagnostico_cnes")
    elif caso == "sem_municipio":
        del cnes.attrs["diagnostico_cnes"][0]["por_municipio"][4128302]
    elif caso == "sem_registros":
        cnes.attrs["diagnostico_cnes"][0]["por_municipio"][4128302]["registros_no_arquivo"] = 0
    else:
        cnes.loc[4128302] = None
    preparado = cadastro.preparar_cadastro(ibge, cnes)
    uniflor = preparado.set_index("codigo_ibge").loc[4128302]
    assert pd.isna(uniflor.fisioterapeutas) and pd.isna(uniflor.fisios_por_10k)
    assert preparado.attrs["zeros_cnes_comprovados"] == []
    with patch.object(cadastro, "obter_cadastro", return_value=preparado):
        resumo = cadastro.executar()
    assert resumo["completo_para_pipeline"] is False
    assert resumo["ausencias"]["fisioterapeutas"] == resumo["ausencias"]["fisios_por_10k"] == 1
    detalhe = resumo["ausencias_detalhadas"]["fisioterapeutas"][0]
    if caso == "ausencia_explicita":
        assert detalhe["motivo"] == "valor_explicitamente_ausente_na_serie_cnes"
        assert detalhe["registros_no_arquivo"] == 74 and detalhe["registros_cbo_2236"] == 0
    elif caso == "sem_registros":
        assert detalhe["motivo"] == "municipio_nao_encontrado_no_arquivo_cnes"
    else:
        assert detalhe["motivo"] == "ausencia_na_serie_cnes_sem_diagnostico_da_fonte"


@pytest.mark.parametrize("campo", ["lat", "lon", "populacao", "pct_idosos"])
def test_zero_cnes_nao_flexibiliza_ausencias_ibge(ibge, cnes_com_zero_comprovado, campo):
    ibge.loc[ibge.codigo_ibge == 4128302, campo] = None
    preparado = cadastro.preparar_cadastro(ibge, cnes_com_zero_comprovado)
    uniflor = preparado.set_index("codigo_ibge").loc[4128302]
    assert uniflor.fisioterapeutas == 0
    if campo == "populacao":
        assert pd.isna(uniflor.fisios_por_10k)
        assert cadastro.diagnosticar_ausencias(preparado)["fisios_por_10k"][0]["motivo"] == "populacao_ausente_para_calcular_taxa"
    else:
        assert uniflor.fisios_por_10k == 0
    with patch.object(cadastro, "obter_cadastro", return_value=preparado):
        resumo = cadastro.executar()
    assert resumo["completo_para_pipeline"] is False and resumo["ausencias"][campo] == 1


@pytest.mark.parametrize("valor", [None, -1, True, 74.0, "74"])
@pytest.mark.parametrize("campo", ["registros_no_arquivo", "registros_cbo_2236"])
def test_cobertura_cnes_rejeita_contadores_invalidos(ibge, cnes_com_zero_comprovado, campo, valor):
    cnes_com_zero_comprovado.attrs["diagnostico_cnes"][0]["por_municipio"][4128302][campo] = valor
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError, match="contadores inteiros"):
        cadastro.preparar_cadastro(ibge, cnes_com_zero_comprovado)


@pytest.mark.parametrize("defeito", ["arquivo", "elegiveis_excedem_total", "contagem_excede_elegiveis",
    "contagem_positiva_sem_elegiveis", "codigo_desconhecido", "codigo_duplicado", "diagnostico_duplicado"])
def test_cobertura_cnes_inconsistente_bloqueia_integracao(ibge, cnes_com_zero_comprovado, defeito):
    cnes = cnes_com_zero_comprovado
    diagnostico = cnes.attrs["diagnostico_cnes"][0]
    cobertura = diagnostico["por_municipio"]
    if defeito == "arquivo":
        diagnostico["arquivo"] = "PFPR2608.dbc"
    elif defeito == "elegiveis_excedem_total":
        cobertura[CODIGOS[0]]["registros_cbo_2236"] = 3
    elif defeito == "contagem_excede_elegiveis":
        cnes.loc[CODIGOS[0]] = 3
    elif defeito == "contagem_positiva_sem_elegiveis":
        cnes.loc[4128302] = 1
    elif defeito == "codigo_desconhecido":
        cobertura[4199999] = {"registros_no_arquivo": 1, "registros_cbo_2236": 0}
    elif defeito == "codigo_duplicado":
        cobertura[str(4128302)] = dict(cobertura[4128302])
    else:
        cnes.attrs["diagnostico_cnes"].append(deepcopy(diagnostico))
    with pytest.raises(cadastro.CadastroMunicipalInvalidoError):
        cadastro.preparar_cadastro(ibge, cnes)
