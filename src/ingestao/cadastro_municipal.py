"""AT-07: prepara os 399 municípios PR e carrega somente REABMAP_MUNICIPIO.

Uso futuro, após criar a tabela pelo SQL Developer e configurar a conta própria:
    python -m src.ingestao.cadastro_municipal --gravar

Sem --gravar: coleta e valida as fontes externas, mas não acessa Oracle.
--help não acessa rede, Oracle ou arquivos de credenciais. preparar_cadastro é
puro; dados de teste devem ser injetados nessa função. Esta rotina não executa
o pipeline, treino, DDL ou logs em outras tabelas.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from decimal import Decimal
import json
from numbers import Integral, Real
import re
import sys

import pandas as pd

from src.ingestao import datasus_pr, http_ibge
from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO

ATRIBUTOS = ("lat", "lon", "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k")
COLUNAS_IBGE = ("codigo_ibge", "municipio", "lat", "lon", "populacao", "pct_idosos", "fonte", "simulado")


class CadastroMunicipalInvalidoError(ValueError):
    """Dados inconsistentes: a carga é bloqueada antes da persistência."""


def _codigo(valor) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral)) or not re.fullmatch(r"41[0-9]{5}", str(valor)):
        raise CadastroMunicipalInvalidoError("Código IBGE PR deve ser inteiro ou texto com sete dígitos.")
    return int(valor)


def _nulo(valor) -> bool:
    return pd.api.types.is_scalar(valor) and bool(pd.isna(valor))


def _numero(valor, campo: str) -> Decimal | None:
    if _nulo(valor):
        return None
    if isinstance(valor, bool) or not isinstance(valor, (Integral, Real, Decimal)):
        raise CadastroMunicipalInvalidoError(f"{campo}: esperado número ou ausência.")
    numero = Decimal(str(valor))
    if not numero.is_finite():
        raise CadastroMunicipalInvalidoError(f"{campo}: número deve ser finito.")
    limites = {"lat": (-90, 90), "lon": (-180, 180), "pct_idosos": (0, 1),
               "populacao": (1, 10**12 - 1), "fisioterapeutas": (0, 10**8 - 1),
               "fisios_por_10k": (0, Decimal("99999999.99"))}
    minimo, maximo = limites[campo]
    if not minimo <= numero <= maximo:
        raise CadastroMunicipalInvalidoError(f"{campo}: valor fora do domínio do cadastro.")
    if campo in {"populacao", "fisioterapeutas"} and numero != numero.to_integral_value():
        raise CadastroMunicipalInvalidoError(f"{campo}: contagem deve ser inteira.")
    return numero


def _texto(valor, campo: str, limite: int) -> str:
    if not isinstance(valor, str) or not valor.strip() or len(valor.encode("utf-8")) > limite:
        raise CadastroMunicipalInvalidoError(f"{campo}: texto obrigatório, limitado a {limite} bytes UTF-8.")
    return valor.strip()


def _fonte_cnes(cnes: pd.Series) -> dict:
    fontes = cnes.attrs.get("fontes_cnes")
    if not isinstance(fontes, list) or len(fontes) != 1 or not isinstance(fontes[0], dict):
        raise CadastroMunicipalInvalidoError("CNES exige identificação do arquivo, competência e URL PR.")
    fonte = fontes[0]
    nome = fonte.get("arquivo")
    referencia = re.fullmatch(r"PFPR(\d{2})(0[1-9]|1[0-2])[a-zA-Z]?\.dbc", nome, re.I) if isinstance(nome, str) else None
    if not referencia:
        raise CadastroMunicipalInvalidoError("Arquivo CNES PR inválido.")
    ano = int(referencia[1])
    ano += 2000 if ano < 50 else 1900
    if fonte.get("competencia") != f"{ano}-{referencia[2]}":
        raise CadastroMunicipalInvalidoError("Competência CNES diverge do arquivo processado.")
    url = f"https://{datasus_pr.FTP_HOST}{datasus_pr.CNES_PF_DIR}/{nome}"
    if fonte.get("url") != url:
        raise CadastroMunicipalInvalidoError("URL CNES incompatível com o arquivo DATASUS.")
    return {"arquivo": nome, "competencia": fonte["competencia"], "url": url}


def _cobertura_cnes(cnes: pd.Series, fonte: dict) -> dict:
    """Valida a evidência antes de interpretar ausência no agregado como zero."""
    diagnosticos = cnes.attrs.get("diagnostico_cnes", [])
    if not isinstance(diagnosticos, list) or len(diagnosticos) > 1:
        raise CadastroMunicipalInvalidoError("Cobertura CNES deve corresponder a um único arquivo PR.")
    cobertura = {}
    for diagnostico in diagnosticos:
        if not isinstance(diagnostico, dict) or diagnostico.get("arquivo") != fonte["arquivo"]:
            raise CadastroMunicipalInvalidoError("Cobertura CNES diverge do arquivo da fonte identificada.")
        municipios = diagnostico.get("por_municipio", {})
        if not isinstance(municipios, dict):
            raise CadastroMunicipalInvalidoError("Cobertura CNES por município inválida.")
        for codigo, contadores in municipios.items():
            codigo = _codigo(codigo)
            if codigo not in MESORREGIAO_POR_CODIGO or codigo in cobertura:
                raise CadastroMunicipalInvalidoError("Cobertura CNES com código desconhecido ou duplicado.")
            campos = ("registros_no_arquivo", "registros_cbo_2236")
            if not isinstance(contadores, dict) or any(
                isinstance(contadores.get(c), bool) or not isinstance(contadores.get(c), Integral)
                or contadores[c] < 0 for c in campos
            ):
                raise CadastroMunicipalInvalidoError("Cobertura CNES exige contadores inteiros não negativos.")
            total, elegiveis = (int(contadores[c]) for c in campos)
            if elegiveis > total:
                raise CadastroMunicipalInvalidoError("Cobertura CNES tem mais registros elegíveis que registros no arquivo.")
            cobertura[codigo] = dict(zip(campos, (total, elegiveis)))
    return cobertura


def preparar_cadastro(ibge: pd.DataFrame, cnes: pd.Series) -> pd.DataFrame:
    """Integra cópias dos agregados, sem I/O, distinguindo zero de ausência.

    IBGE deve conter o catálogo completo PR; CNES pode ser esparso ou vazio,
    desde que a obtenção tenha sido concluída e identificada nos metadados.
    Sem linha no agregado, só há zero se o mesmo arquivo comprovar registros
    municipais e nenhum CBO 2236. Ausência explícita ou sem cobertura fica NULL.
    pct_idosos é proporção 0..1, não porcentagem. Validação não certifica origem.
    """
    if not isinstance(ibge, pd.DataFrame) or ibge.columns.duplicated().any() or not set(COLUNAS_IBGE) <= set(ibge.columns):
        raise CadastroMunicipalInvalidoError("Cadastro IBGE sem as colunas obrigatórias ou com colunas duplicadas.")
    if not isinstance(cnes, pd.Series):
        raise CadastroMunicipalInvalidoError("CNES deve ser uma Series agregada por código IBGE.")
    fonte_cnes = _fonte_cnes(cnes)
    cadastro = ibge.loc[:, list(COLUNAS_IBGE)].copy(deep=True)
    codigos = [_codigo(c) for c in cadastro["codigo_ibge"]]
    if len(codigos) != len(set(codigos)):
        raise CadastroMunicipalInvalidoError("Cadastro IBGE com códigos duplicados.")
    if len(codigos) != 399 or set(codigos) != set(MESORREGIAO_POR_CODIGO):
        raise CadastroMunicipalInvalidoError("Cadastro deve conter exatamente os 399 códigos IBGE do Paraná.")
    cadastro["codigo_ibge"] = codigos
    cadastro["municipio"] = [_texto(v, "municipio", 80) for v in cadastro["municipio"]]
    fontes_ibge = [_texto(v, "fonte IBGE", 240) for v in cadastro["fonte"]]
    if len(set(fontes_ibge)) != 1 or any(
        not all(token in fonte for token in ("IBGE", "UF 41", "6579", "9514", "2022", "malha"))
        or not re.search(r"6579 \(\d{4}\)", fonte) for fonte in fontes_ibge
    ):
        raise CadastroMunicipalInvalidoError("Fonte IBGE deve identificar UF 41, ano populacional, Censo 2022 e malha.")
    if any(not isinstance(v, (bool, Integral)) or v != 0 for v in cadastro["simulado"]):
        raise CadastroMunicipalInvalidoError("Cadastro operacional exige simulado=0 explícito.")
    mesorregioes = [MESORREGIAO_POR_CODIGO[c] for c in codigos]
    if "mesorregiao" in ibge:
        for informada, esperada in zip(ibge["mesorregiao"], mesorregioes):
            if not _nulo(informada) and informada != esperada:
                raise CadastroMunicipalInvalidoError("Mesorregião informada diverge do catálogo PR.")
    cadastro["mesorregiao"] = mesorregioes

    codigos_cnes = [_codigo(c) for c in cnes.index]
    if len(codigos_cnes) != len(set(codigos_cnes)):
        raise CadastroMunicipalInvalidoError("CNES com códigos duplicados.")
    if not set(codigos_cnes) <= set(codigos):
        raise CadastroMunicipalInvalidoError("CNES contém código fora do catálogo PR.")
    contagem = dict(zip(codigos_cnes, cnes.tolist()))
    cobertura_cnes = _cobertura_cnes(cnes, fonte_cnes)
    fisios, taxas, zeros_comprovados = [], [], []
    for rec in cadastro.to_dict("records"):
        numeros = {campo: _numero(rec[campo], campo) for campo in ATRIBUTOS[:4]}
        quantidade = _numero(contagem.get(rec["codigo_ibge"]), "fisioterapeutas")
        cobertura = cobertura_cnes.get(rec["codigo_ibge"])
        if cobertura is not None:
            elegiveis = cobertura["registros_cbo_2236"]
            if elegiveis > 0 and (quantidade is None or quantidade == 0):
                raise CadastroMunicipalInvalidoError("CNES inconsistente: registros elegíveis sem contagem positiva. Confira a agregação.")
            if quantidade is not None and quantidade > elegiveis:
                raise CadastroMunicipalInvalidoError("Contagem CNES excede os registros elegíveis da cobertura.")
            if cobertura["registros_no_arquivo"] > 0 and elegiveis == 0:
                # O agregado filtrado é esparso; uma ausência explícita não é
                # substituída, pois pode representar dado indisponível.
                if rec["codigo_ibge"] not in contagem:
                    quantidade = Decimal(0)
                if quantidade == 0:
                    zeros_comprovados.append({"codigo_ibge": rec["codigo_ibge"], "municipio": rec["municipio"],
                                              **fonte_cnes, **cobertura})
        populacao = numeros["populacao"]
        taxa = None if quantidade is None or populacao is None else (quantidade * 10000 / populacao).quantize(Decimal("0.01"))
        _numero(taxa, "fisios_por_10k")
        fisios.append(None if quantidade is None else int(quantidade))
        taxas.append(None if taxa is None else float(taxa))
    cadastro["fisioterapeutas"] = pd.array(fisios, dtype="Int64")
    cadastro["fisios_por_10k"] = pd.array(taxas, dtype="Float64")
    sufixo = f"; CNES {fonte_cnes['arquivo']} ({fonte_cnes['competencia']}); IDs unicos CBO 2236/municipio"
    cadastro["fonte"] = [_texto(f + sufixo, "fonte integrada", 240) for f in fontes_ibge]
    cadastro["simulado"] = 0
    cadastro.attrs = {"fontes": {"ibge": fontes_ibge[0], "cnes": fonte_cnes},
                      "metodologia_cnes": "IDs distintos CBO 2236 por município; oferta total, sem recorte exclusivo SUS",
                      "tratamento_ausencias": "NULL quando indisponível; ausência no agregado CNES só vira zero com cobertura comprovada",
                      "zeros_cnes_comprovados": zeros_comprovados,
                      "ausencias_explicitas_cnes": [c for c, valor in contagem.items() if _nulo(valor)]}
    cadastro.attrs["diagnostico_ibge"] = deepcopy(ibge.attrs.get("diagnostico_ibge", {}))
    cadastro.attrs["diagnostico_cnes"] = deepcopy(cnes.attrs.get("diagnostico_cnes", []))
    return cadastro.sort_values("codigo_ibge").reset_index(drop=True)


def diagnosticar_ausencias(cadastro: pd.DataFrame) -> dict:
    """Explica lacunas usando apenas metadados agregados; não acessa fontes."""
    ibge = cadastro.attrs.get("diagnostico_ibge", {})
    causas_ibge = {d["codigo_ibge"]: d for d in ibge.get("municipios_sem_percentual", [])}
    cobertura_cnes = {}
    for arquivo in cadastro.attrs.get("diagnostico_cnes", []):
        cobertura_cnes.update({_codigo(c): v for c, v in arquivo.get("por_municipio", {}).items()})
    detalhes = {campo: [] for campo in ATRIBUTOS}
    for rec in cadastro.to_dict("records"):
        codigo = rec["codigo_ibge"]
        for campo in ATRIBUTOS:
            if not _nulo(rec[campo]):
                continue
            evidencia = {}
            if campo == "pct_idosos":
                evidencia = deepcopy(causas_ibge.get(codigo, {}))
                motivo = evidencia.pop("motivo", "percentual_nao_retornado_pelo_ibge")
                evidencia.pop("codigo_ibge", None)
            elif campo in {"fisioterapeutas", "fisios_por_10k"}:
                if campo == "fisios_por_10k" and _nulo(rec["populacao"]):
                    motivo = "populacao_ausente_para_calcular_taxa"
                elif codigo in cadastro.attrs.get("ausencias_explicitas_cnes", []):
                    motivo = "valor_explicitamente_ausente_na_serie_cnes"
                    evidencia = dict(cobertura_cnes.get(codigo, {}))
                elif codigo not in cobertura_cnes:
                    motivo = "ausencia_na_serie_cnes_sem_diagnostico_da_fonte"
                else:
                    evidencia = dict(cobertura_cnes[codigo])
                    if evidencia["registros_no_arquivo"] == 0:
                        motivo = "municipio_nao_encontrado_no_arquivo_cnes"
                    elif evidencia["registros_cbo_2236"] == 0:
                        motivo = "municipio_presente_sem_registro_cbo_2236"
                    else:
                        motivo = "inconsistencia_entre_contagem_e_registros_cnes"
            else:
                motivo = "atributo_nao_retornado_pelo_ibge"
            detalhes[campo].append({"codigo_ibge": codigo, "municipio": rec["municipio"],
                                   "motivo": motivo, **evidencia})
    return detalhes


def obter_cadastro() -> pd.DataFrame:
    """Coleta explicitamente UF 41, independentemente de RECORTE."""
    ibge = http_ibge.cadastro_oficial(somente_pr=True)
    # Bloquear catálogo inválido antes de iniciar o download CNES.
    codigos = [_codigo(c) for c in ibge["codigo_ibge"]]
    if len(codigos) != 399 or len(set(codigos)) != 399 or set(codigos) != set(MESORREGIAO_POR_CODIGO):
        raise CadastroMunicipalInvalidoError("IBGE não retornou o catálogo completo e único do Paraná.")
    cnes = datasus_pr.baixar_cnes_fisioterapeutas(codigos, somente_pr=True, temporario_isolado=True)
    return preparar_cadastro(ibge, cnes)


def executar(*, persistir: bool = False) -> dict:
    """Coleta/valida; somente persistir=True acessa e grava a tabela municipal."""
    cadastro = obter_cadastro()
    # A preparação já distingue zeros comprovados de lacunas; estas continuam
    # impedindo completude, inclusive quando falta população para calcular taxa.
    ausencias = {campo: int(cadastro[campo].isna().sum()) for campo in ATRIBUTOS}
    resumo = {"municipios": len(cadastro), "mesorregioes": int(cadastro["mesorregiao"].nunique()),
              "ausencias": ausencias, "completo_para_pipeline": not any(ausencias.values()),
              "fontes": deepcopy(cadastro.attrs["fontes"]), "persistido": False}
    resumo["ausencias_detalhadas"] = diagnosticar_ausencias(cadastro)
    resumo["zeros_cnes_comprovados"] = deepcopy(cadastro.attrs.get("zeros_cnes_comprovados", []))
    resumo["diagnostico_ibge"] = deepcopy(cadastro.attrs.get("diagnostico_ibge", {}))
    resumo["diagnostico_cnes"] = [
        {k: deepcopy(v) for k, v in d.items() if k != "por_municipio"}
        for d in cadastro.attrs.get("diagnostico_cnes", [])
    ]
    if persistir:
        from src.db.persistencia import gravar_municipios

        resumo["linhas_processadas"] = gravar_municipios(cadastro, criar_tabelas=False)
        resumo["persistido"] = True
    return resumo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gravar", action="store_true", help="Grava na tabela municipal já criada manualmente. Sem esta opção, só coleta/valida (usa rede).")
    args = parser.parse_args(argv)
    try:
        resumo = executar(persistir=args.gravar)
    except ValueError as exc:
        print(f"Carga municipal bloqueada: {exc}", file=sys.stderr)
        return 1
    except Exception:
        # Exceções Oracle podem incluir usuário/DSN. Nunca imprimir seu texto.
        print("Carga municipal não concluída. Confira dependências, fontes externas, configuração Oracle e a tabela criada no SQL Developer.", file=sys.stderr)
        return 1
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
