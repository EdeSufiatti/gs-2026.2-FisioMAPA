"""Preparação pura do painel SIA, sem banco, logs, arquivos ou configuração.

Ausências e erros impedem a entrega do painel analítico; não são imputados,
recortados, somados ou removidos. Validade local não comprova origem oficial.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from numbers import Integral, Real
import re

import pandas as pd

from src.ingestao.sia_qualidade import (
    auditar_competencias, validar_competencia, validar_quantidade,
)


COLUNAS_PAINEL = (
    "codigo_ibge", "municipio", "ano_mes", "atendimentos", "lat", "lon",
    "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k", "simulado",
)
ATRIBUTOS_MUNICIPAIS = (
    "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas", "fisios_por_10k",
)
# A ingestão arredonda a taxa a duas casas e o schema usa NUMBER(10,2).
# Meia unidade da última casa, mais 1e-12 absoluto para representação numérica.
# Não se usa tolerância relativa, que permitiria erros maiores em taxas altas.
TOLERANCIA_TAXA_10K = Decimal("0.005000000001")
# Ausência declarada pela fonte (TabNet não exibiu valor). Só é aceita quando o
# chamador declara explicitamente o contrato alinhado à EDA; nunca vira zero.
STATUS_OBSERVADO = "observado"
STATUS_AUSENTE_DECLARADO = "sem_valor_exibido_tabnet"
LIMITES_ATRIBUTOS = {
    "pct_idosos": (0, 1), "lat": (-90, 90), "lon": (-180, 180),
}


class PainelInvalidoError(ValueError):
    def __init__(self, relatorio: dict) -> None:
        self.relatorio = relatorio
        super().__init__(
            "Painel analítico bloqueado por problemas de dados, cobertura ou continuidade. "
            "Diagnóstico disponível no atributo 'relatorio'; nenhuma imputação foi aplicada."
        )


def _codigo(valor: object) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral)):
        raise ValueError("Código IBGE deve ser inteiro ou texto com sete dígitos.")
    if not re.fullmatch(r"[1-9][0-9]{6}", str(valor)):
        raise ValueError("Código IBGE deve conter sete dígitos.")
    return int(valor)


def _nulo(valor: object) -> bool:
    return pd.api.types.is_scalar(valor) and bool(pd.isna(valor))


def _numero_cadastral(valor: object) -> Decimal:
    """Compara representações numéricas sem reescrever o atributo original."""
    if isinstance(valor, bool) or not isinstance(valor, (Integral, Real, Decimal)):
        raise ValueError("Atributo municipal deve ser numérico.")
    try:
        numero = Decimal(str(valor))
    except InvalidOperation as exc:
        raise ValueError("Representação numérica cadastral inválida.") from exc
    if not numero.is_finite():
        raise ValueError("Atributo municipal deve ser finito.")
    return numero


def _regra_atributo(coluna: str, numero: Decimal) -> str | None:
    """Informa a regra violada, sem arredondar ou transformar o atributo."""
    if coluna == "populacao" and (
        numero <= 0 or numero != numero.to_integral_value()
    ):
        return "inteiro_positivo"
    if coluna == "fisioterapeutas" and (
        numero < 0 or numero != numero.to_integral_value()
    ):
        return "inteiro_nao_negativo"
    if coluna == "fisios_por_10k" and numero < 0:
        return "nao_negativo"
    if coluna in LIMITES_ATRIBUTOS:
        inferior, superior = LIMITES_ATRIBUTOS[coluna]
        if not inferior <= numero <= superior:
            return "intervalo_" + str(inferior) + "_" + str(superior)
    return None


def _taxa_consistente(populacao: Decimal, fisioterapeutas: Decimal, taxa: Decimal) -> bool:
    """Compara racionais exatos, sem depender da precisão global de Decimal.

    Equivale a abs(taxa - fisioterapeutas / populacao * 10000) <= tolerância.
    Só recebe atributos finitos e com os domínios previamente validados.
    """
    populacao_exata = Fraction(populacao)
    return abs(Fraction(taxa) * populacao_exata - Fraction(fisioterapeutas) * 10000) <= (
        Fraction(TOLERANCIA_TAXA_10K) * populacao_exata
    )


def _referencias(codigos, competencias, minimo):
    if minimo is not None and (
        isinstance(minimo, bool) or not isinstance(minimo, Integral) or minimo <= 0
    ):
        raise ValueError("minimo_municipios deve ser um inteiro positivo.")
    codigos_ref = None
    if codigos is not None:
        try:
            codigos_iter = iter(codigos)
        except TypeError as exc:
            raise ValueError("Referência municipal deve ser uma coleção de códigos.") from exc
        codigos_lista = [_codigo(codigo) for codigo in codigos_iter]
        if not codigos_lista or len(codigos_lista) != len(set(codigos_lista)):
            raise ValueError("Referência municipal deve ser não vazia e sem duplicatas.")
        codigos_ref = tuple(sorted(codigos_lista))
        if minimo is not None and minimo > len(codigos_ref):
            raise ValueError("Mínimo municipal excede o catálogo explicitamente informado.")
    competencias_ref = None
    if competencias is not None:
        try:
            meses_iter = iter(competencias)
        except TypeError as exc:
            raise ValueError("Referência mensal deve ser uma coleção de competências.") from exc
        meses = [validar_competencia(mes) for mes in meses_iter]
        if not meses or len(meses) != len(set(meses)) or auditar_competencias(meses)["lacunas"]:
            raise ValueError("Referência mensal deve ser não vazia, distinta e contínua.")
        competencias_ref = tuple(sorted(meses))
    return codigos_ref, competencias_ref, minimo


def auditar_painel(
    painel: pd.DataFrame,
    *,
    codigos_esperados: Iterable[int] | None = None,
    competencias_esperadas: Iterable[str] | None = None,
    minimo_municipios: int | None = None,
    aceitar_ausencias_declaradas: bool = False,
) -> dict:
    """Devolve diagnóstico sem alterar o DataFrame e sem corrigir seus valores.

    Ocorrências usam posições ordinais das linhas, inclusive com índice repetido.
    Sem referência de período, verifica somente os extremos observados. Sem
    catálogo municipal explícito, não identifica municípios inteiramente ausentes.
    A referência mínima é uma guarda local, não uma certificação oficial.
    O cadastro do contrato atual é um snapshot único; conflitos exigem revisão.
    Janelas de até 36 meses são suportadas sem exigir ou fabricar esse histórico.
    Limites e taxa municipal são validados sem modificar os valores recebidos.
    pct_idosos é a proporção IBGE de 0 a 1; porcentagem é apenas apresentação.
    Com ``aceitar_ausencias_declaradas=True`` (contrato EDA), uma quantidade NULL
    com ``status_dado='sem_valor_exibido_tabnet'`` é ausência legítima da fonte:
    permanece NULL, é contada à parte e não bloqueia o painel. Qualquer outra
    ausência continua bloqueando. Status e quantidade precisam ser coerentes.
    """
    codigos_ref, meses_ref, minimo = _referencias(
        codigos_esperados, competencias_esperadas, minimo_municipios,
    )
    if not isinstance(painel, pd.DataFrame):
        raise ValueError("O painel deve ser um DataFrame.")
    relatorio = {
        "versao": "painel-v2", "valido": False, "linhas": len(painel),
        "colunas_ausentes": tuple(c for c in COLUNAS_PAINEL if c not in painel),
        "ocorrencias": {}, "duplicidades": (), "pares_ausentes": {},
        "municipios_ausentes": (), "municipios_fora_escopo": (),
        "cobertura_por_competencia": {}, "cobertura_por_municipio": {},
        "divergencias_cadastrais": (), "municipios_observados": (),
        "inconsistencias_atributos_municipais": (),
        "criterio_taxa_10k": {
            "formula": "fisioterapeutas / populacao * 10000",
            "tolerancia_absoluta": str(TOLERANCIA_TAXA_10K),
            "casas_decimais_origem": 2, "margem_representacao": "0.000000000001",
        },
        "competencias_observadas": (), "competencias_fora_escopo": (),
        "codigos_esperados": codigos_ref, "competencias_esperadas": meses_ref or (),
        "periodo_inferido": meses_ref is None,
        "referencia_municipal": "catalogo_explicito" if codigos_ref is not None else (
            "minimo_declarado" if minimo is not None else "observados_sem_referencia"
        ),
        "completude_oficial": "nao_verificada", "procedencia_oficial": "nao_verificada",
        "historico": {
            "meses_observados": 0, "meses_esperados": len(meses_ref or ()),
            "capacidade_testada_meses": 36, "disponibilidade_real": "nao_verificada",
        },
        "aceita_ausencias_declaradas": bool(aceitar_ausencias_declaradas),
        "contadores": {"zeros_armazenados": 0, "quantidades_ausentes": 0,
                       "ausencias_declaradas": 0,
                       "quantidades_invalidas": 0, "duplicidades": 0, "pares_ausentes": 0},
    }
    ocorrencias: dict[str, list[int]] = defaultdict(list)
    if painel.empty:
        ocorrencias["painel_vazio"] = []
    if relatorio["colunas_ausentes"]:
        ocorrencias["colunas_ausentes"] = []
    if painel.columns.duplicated().any():
        ocorrencias["colunas_duplicadas"] = []
    if "colunas_ausentes" in ocorrencias or "colunas_duplicadas" in ocorrencias:
        relatorio["ocorrencias"] = {chave: tuple(posicoes) for chave, posicoes in ocorrencias.items()}
        return relatorio

    pares: dict[tuple[int, str], list[int]] = defaultdict(list)
    codigos_observados: set[int] = set()
    meses_observados: set[str] = set()
    meses_por_codigo: dict[int, set[str]] = defaultdict(set)
    codigos_por_mes: dict[str, set[int]] = defaultdict(set)
    quantidades_por_status = {
        status: defaultdict(set)
        for status in ("valida", "ausente", "invalida", "ausente_declarada")
    }
    cadastro_por_codigo: dict[int, dict[str, set]] = defaultdict(lambda: defaultdict(set))
    posicoes_por_codigo: dict[int, list[int]] = defaultdict(list)
    inconsistencias_atributos = []
    for posicao, registro in enumerate(painel.to_dict("records")):
        codigo = mes = None
        try:
            codigo = _codigo(registro["codigo_ibge"])
            codigos_observados.add(codigo)
        except ValueError:
            ocorrencias["codigos_invalidos"].append(posicao)
        try:
            mes = validar_competencia(registro["ano_mes"])
            meses_observados.add(mes)
        except ValueError:
            ocorrencias["competencias_invalidas"].append(posicao)
        quantidade = registro["atendimentos"]
        status_dado = registro.get("status_dado") if "status_dado" in registro else None
        status_quantidade = "valida"
        if _nulo(quantidade) or (isinstance(quantidade, str) and not quantidade.strip()):
            if aceitar_ausencias_declaradas and status_dado == STATUS_AUSENTE_DECLARADO:
                status_quantidade = "ausente_declarada"
                relatorio["contadores"]["ausencias_declaradas"] += 1
            else:
                ocorrencias["quantidades_ausentes"].append(posicao)
                status_quantidade = "ausente"
        else:
            try:
                valor = validar_quantidade(quantidade)
                relatorio["contadores"]["zeros_armazenados"] += valor == 0
            except ValueError:
                ocorrencias["quantidades_invalidas"].append(posicao)
                status_quantidade = "invalida"
            if status_dado is not None and not _nulo(status_dado) and status_dado != STATUS_OBSERVADO:
                ocorrencias["status_dado_inconsistente"].append(posicao)
        flag = registro["simulado"]
        if not isinstance(flag, (bool, Integral)) or flag not in (0, 1):
            ocorrencias["flags_invalidas"].append(posicao)
        elif flag:
            ocorrencias["registros_simulados"].append(posicao)
        nome = registro["municipio"]
        if not isinstance(nome, str) or not nome.strip():
            ocorrencias["cadastro_ausente_ou_incompleto"].append(posicao)
        if any(_nulo(registro[coluna]) for coluna in ATRIBUTOS_MUNICIPAIS):
            ocorrencias["cadastro_incompleto"].append(posicao)
        cadastro_invalido = False
        valores_cadastrais = {}
        atributos_validos = {}
        if isinstance(nome, str) and nome.strip():
            valores_cadastrais["municipio"] = nome
        for coluna in ATRIBUTOS_MUNICIPAIS:
            if _nulo(registro[coluna]):
                continue  # Nulidade já diagnosticada, sem inventar um valor.
            try:
                numero = _numero_cadastral(registro[coluna])
            except ValueError:
                regra = "numero_finito"
            else:
                valores_cadastrais[coluna] = numero
                regra = _regra_atributo(coluna, numero)
                if regra is None:
                    atributos_validos[coluna] = numero
            if regra is not None:
                inconsistencias_atributos.append({
                    "registro": posicao, "codigo_ibge": codigo,
                    "campo": coluna, "regra": regra,
                })
                cadastro_invalido = True
        if all(coluna in atributos_validos for coluna in (
            "populacao", "fisioterapeutas", "fisios_por_10k",
        )) and not _taxa_consistente(
            atributos_validos["populacao"], atributos_validos["fisioterapeutas"],
            atributos_validos["fisios_por_10k"],
        ):
            inconsistencias_atributos.append({
                "registro": posicao, "codigo_ibge": codigo,
                "campo": "fisios_por_10k", "regra": "coerencia_populacao_fisioterapeutas",
            })
            cadastro_invalido = True
        if cadastro_invalido:
            ocorrencias["cadastro_invalido"].append(posicao)
        if codigo is not None:
            posicoes_por_codigo[codigo].append(posicao)
            for coluna, valor in valores_cadastrais.items():
                cadastro_por_codigo[codigo][coluna].add(valor)
        if "qualidade" in registro and (
            not isinstance(registro["qualidade"], str) or registro["qualidade"] != "observado"
        ):
            ocorrencias["qualidade_nao_observada"].append(posicao)
        if codigo is not None and mes is not None:
            pares[(codigo, mes)].append(posicao)
            meses_por_codigo[codigo].add(mes)
            codigos_por_mes[mes].add(codigo)
            quantidades_por_status[status_quantidade][codigo].add(mes)

    if meses_ref is None:
        auditoria = auditar_competencias(meses_observados)
        meses_ref = tuple(sorted(set(auditoria["observadas"]) | set(auditoria["lacunas"])))
    escopo = set(codigos_ref) if codigos_ref is not None else codigos_observados
    # O contrato atual repete um único snapshot cadastral por município. Misturar
    # snapshots exige revisão; não se elege um atributo "correto" por frequência.
    divergencias = []
    for codigo, atributos in sorted(cadastro_por_codigo.items()):
        campos = tuple(sorted(campo for campo, valores in atributos.items() if len(valores) > 1))
        if campos:
            posicoes = tuple(posicoes_por_codigo[codigo])
            divergencias.append({"codigo_ibge": codigo, "campos": campos, "posicoes": posicoes})
            ocorrencias["divergencias_cadastrais"].extend(posicoes)
    relatorio.update({
        "municipios_observados": tuple(sorted(codigos_observados)),
        "competencias_observadas": tuple(sorted(meses_observados)),
        "competencias_esperadas": meses_ref,
        "divergencias_cadastrais": tuple(divergencias),
        "inconsistencias_atributos_municipais": tuple(inconsistencias_atributos),
        "municipios_ausentes": tuple(sorted(escopo - codigos_observados)),
        "municipios_fora_escopo": tuple(sorted(codigos_observados - escopo)),
        "competencias_fora_escopo": tuple(sorted(meses_observados - set(meses_ref))),
        "duplicidades": tuple(
            {"codigo_ibge": codigo, "ano_mes": mes, "registros": len(posicoes)}
            for (codigo, mes), posicoes in sorted(pares.items()) if len(posicoes) > 1
        ),
        "pares_ausentes": {
            codigo: tuple(sorted(set(meses_ref) - meses_por_codigo.get(codigo, set())))
            for codigo in sorted(escopo)
            if set(meses_ref) - meses_por_codigo.get(codigo, set())
        },
    })
    meses_esperados = set(meses_ref)
    relatorio["historico"].update({
        "meses_observados": len(meses_observados), "meses_esperados": len(meses_ref),
    })
    duplicidades_por_codigo = defaultdict(int)
    for duplicidade in relatorio["duplicidades"]:
        duplicidades_por_codigo[duplicidade["codigo_ibge"]] += 1
    for codigo in sorted(escopo | codigos_observados):
        meses_presentes = meses_por_codigo.get(codigo, set())
        ausentes = tuple(sorted(meses_esperados - meses_presentes))
        relatorio["cobertura_por_municipio"][codigo] = {
            "competencias_com_registro": len(meses_presentes & meses_esperados),
            "competencias_esperadas": len(meses_ref), "competencias_ausentes": ausentes,
            "suficiente": not ausentes and codigo in escopo,
            "competencias_com_quantidade_valida": len(
                quantidades_por_status["valida"].get(codigo, set()) & meses_esperados
            ),
            "competencias_com_quantidade_ausente": tuple(sorted(
                quantidades_por_status["ausente"].get(codigo, set()) & meses_esperados
            )),
            "competencias_com_ausencia_declarada": tuple(sorted(
                quantidades_por_status["ausente_declarada"].get(codigo, set()) & meses_esperados
            )),
            "competencias_com_quantidade_invalida": tuple(sorted(
                quantidades_por_status["invalida"].get(codigo, set()) & meses_esperados
            )),
            "duplicidades": duplicidades_por_codigo[codigo],
        }
    minimo_efetivo = minimo if minimo is not None else (len(escopo) if codigos_ref is not None else None)
    for mes in meses_ref:
        n = len(codigos_por_mes.get(mes, set()) & escopo)
        relatorio["cobertura_por_competencia"][mes] = {
            "municipios_com_registro": n, "minimo_esperado": minimo_efetivo,
            "municipios_com_quantidade_valida": sum(
                mes in quantidades_por_status["valida"].get(codigo, set()) for codigo in escopo
            ),
            "suficiente": minimo_efetivo is None or n >= minimo_efetivo,
        }
    relatorio["ocorrencias"] = {chave: tuple(posicoes) for chave, posicoes in ocorrencias.items()}
    relatorio["contadores"].update({
        "quantidades_ausentes": len(ocorrencias.get("quantidades_ausentes", ())),
        "quantidades_invalidas": len(ocorrencias.get("quantidades_invalidas", ())),
        "duplicidades": len(relatorio["duplicidades"]),
        "pares_ausentes": sum(len(meses) for meses in relatorio["pares_ausentes"].values()),
    })
    relatorio["valido"] = not (
        ocorrencias or relatorio["duplicidades"] or relatorio["pares_ausentes"]
        or relatorio["municipios_ausentes"] or relatorio["municipios_fora_escopo"]
        or relatorio["competencias_fora_escopo"]
        or any(not cobertura["suficiente"] for cobertura in relatorio["cobertura_por_competencia"].values())
    )
    return relatorio


def preparar_painel(painel: pd.DataFrame, **criterios) -> pd.DataFrame:
    """Retorna cópia validada e ordenada ou erro contendo o relatório completo."""
    relatorio = auditar_painel(painel, **criterios)
    if not relatorio["valido"]:
        raise PainelInvalidoError(relatorio)
    preparado = painel.copy(deep=True)
    preparado["codigo_ibge"] = [_codigo(valor) for valor in painel["codigo_ibge"]]
    if criterios.get("aceitar_ausencias_declaradas"):
        # Ausência declarada permanece None (JSON null), nunca zero.
        preparado["atendimentos"] = pd.Series(
            [None if _nulo(valor) else validar_quantidade(valor) for valor in painel["atendimentos"]],
            index=painel.index, dtype=object,
        )
    else:
        preparado["atendimentos"] = [validar_quantidade(valor) for valor in painel["atendimentos"]]
    preparado["simulado"] = [bool(valor) for valor in painel["simulado"]]
    preparado = preparado.sort_values(["codigo_ibge", "ano_mes"]).reset_index(drop=True)
    preparado.attrs = deepcopy(painel.attrs)
    preparado.attrs["validacao_painel"] = relatorio
    return preparado
