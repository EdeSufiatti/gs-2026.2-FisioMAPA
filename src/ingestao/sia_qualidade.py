"""Validação pura do SIA, sem rede, banco, arquivos ou configuração de ambiente.

Ausência de linha não comprova produção zero. Somente uma quantidade zero
explicitamente observada em um registro válido gera um agregado igual a zero.
O módulo não identifica duplicações de microdados: não há chave confiável para
deduplicar registros pelo conteúdo de município, competência e quantidade.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from numbers import Integral, Real
import re
from typing import Iterable, Mapping


MAX_ATENDIMENTOS = 999_999_999_999  # REABMAP_SIA_MENSAL.ATENDIMENTOS NUMBER(12).


def validar_competencia(valor: str) -> str:
    """Exige a representação canônica AAAA-MM e uma competência calendárica."""
    if not isinstance(valor, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", valor):
        raise ValueError("Competência deve usar o formato AAAA-MM.")
    try:
        date(int(valor[:4]), int(valor[5:]), 1)
    except ValueError as exc:
        raise ValueError("Competência fora do calendário válido.") from exc
    return valor


def competencia_do_nome_sia(nome: str) -> str:
    """Extrai a competência de PA{UF}{AA}{MM}[letra].dbc, usando 2000 + AA."""
    if not isinstance(nome, str):
        raise ValueError("Nome de arquivo SIA inválido.")
    encontrado = re.fullmatch(r"PA[A-Z]{2}([0-9]{2})([0-9]{2})[a-z]?\.dbc", nome, re.I)
    if encontrado is None:
        raise ValueError("Nome de arquivo SIA inválido.")
    ano, mes = encontrado.groups()
    return validar_competencia(f"{2000 + int(ano):04d}-{mes}")


def validar_quantidade(valor: object) -> int:
    """Valida inteiro não negativo que caiba em NUMBER(12), preservando zero."""
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral, Real, Decimal)):
        raise ValueError("Quantidade deve ser um inteiro observado, não nulo.")
    if isinstance(valor, str) and not valor.strip():
        raise ValueError("Quantidade ausente.")
    try:
        numero = Decimal(str(valor).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Quantidade numérica inválida.") from exc
    if not numero.is_finite():
        raise ValueError("Quantidade deve ser finita.")
    if numero < 0 or numero > MAX_ATENDIMENTOS:
        raise ValueError("Quantidade fora do intervalo de NUMBER(12) não negativo.")
    if numero != numero.to_integral_value():
        raise ValueError("Quantidade fracionária não é permitida.")
    return int(numero)


def auditar_competencias(
    valores: Iterable[str], esperadas: Iterable[str] | None = None,
) -> dict[str, tuple[str, ...]]:
    """Relata lacunas sem inferir início, fim ou completude oficial da série.

    Sem ``esperadas``, verifica apenas o intervalo entre a primeira e a última
    competência observada. Com ``esperadas``, usa o conjunto explicitamente
    informado, inclusive quando nenhuma competência foi observada.
    """
    frequencias = Counter(validar_competencia(valor) for valor in valores)
    observadas = set(frequencias)
    if esperadas is None:
        esperadas_set: set[str] = set()
        if observadas:
            inicio = min(observadas)
            fim = max(observadas)
            primeiro = (int(inicio[:4]) - 1) * 12 + int(inicio[5:]) - 1
            ultimo = (int(fim[:4]) - 1) * 12 + int(fim[5:]) - 1
            for ordinal in range(primeiro, ultimo + 1):
                ano, mes = divmod(ordinal, 12)
                esperadas_set.add(f"{ano + 1:04d}-{mes + 1:02d}")
    else:
        esperadas_set = {validar_competencia(valor) for valor in esperadas}
    return {
        "observadas": tuple(sorted(observadas)),
        "duplicadas": tuple(sorted(valor for valor, n in frequencias.items() if n > 1)),
        "lacunas": tuple(sorted(esperadas_set - observadas)),
        "extras": tuple(sorted(observadas - esperadas_set)),
    }


@dataclass
class ResumoSIA:
    """Agregados observados e contadores de qualidade, sem registros brutos."""

    linhas: list[dict[str, object]]
    contadores: dict[str, int]
    nome_arquivo: str
    competencia_arquivo: str
    fonte: str


class SIAInvalidoError(ValueError):
    """Bloqueia publicação parcial; o resumo agregado permite auditar a falha."""

    def __init__(self, resumo: ResumoSIA) -> None:
        self.resumo = resumo
        super().__init__(
            f"{resumo.nome_arquivo}: {resumo.contadores['invalidos']} registros SIA "
            "inválidos; publicação bloqueada. Contadores agregados no atributo 'resumo'."
        )


def _ausente(valor: object) -> bool:
    return valor is None or (isinstance(valor, str) and not valor.strip())


def _municipio6(valor: object) -> str:
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral)):
        raise ValueError("Código municipal deve ter seis dígitos.")
    codigo = str(valor).strip()
    if not re.fullmatch(r"[0-9]{6}", codigo):
        raise ValueError("Código municipal deve ter seis dígitos.")
    return codigo


def _competencia_registro(valor: object) -> str:
    if isinstance(valor, bool) or not isinstance(valor, (str, Integral)):
        raise ValueError("PA_CMP deve usar AAAAMM.")
    texto = str(valor).strip()
    if not re.fullmatch(r"[0-9]{6}", texto):
        raise ValueError("PA_CMP deve usar AAAAMM.")
    return validar_competencia(f"{texto[:4]}-{texto[4:]}")


def resumir_registros_sia(
    registros: Iterable[Mapping[str, object]],
    mapa: Mapping[str, int],
    *,
    competencia_arquivo: str,
    nome_arquivo: str,
    campo_procedimento: str,
    campo_quantidade: str,
    campo_municipio: str,
    campo_competencia: str,
) -> ResumoSIA:
    """Agrega registros de fisioterapia em uma passagem, com validação estrita.

    Registros de outro procedimento ou de município válido fora do recorte são
    contabilizados como filtros. Município malformado e quantidade/competência
    ausente, inválida ou divergente impedem publicar todo o arquivo. Divergência
    temporal não é corrigida automaticamente: revisões exigem decisão explícita.
    """
    competencia_arquivo = validar_competencia(competencia_arquivo)
    campos = (campo_procedimento, campo_quantidade, campo_municipio, campo_competencia)
    if not all(isinstance(campo, str) and campo.strip() for campo in campos):
        raise ValueError("Todos os campos SIA devem ser informados explicitamente.")
    if competencia_do_nome_sia(nome_arquivo) != competencia_arquivo:
        raise ValueError("Competência informada difere do nome do arquivo SIA.")
    fonte = (
        f"DATASUS SIA/SUS;arquivo={nome_arquivo};cmp={competencia_arquivo};SIGTAP=0302;"
        f"qtd={campo_quantidade};mun={campo_municipio};campo_cmp={campo_competencia};"
        "qualidade=observado;validacao=sia-v1"
    )
    try:
        fonte_bytes = fonte.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("Metadados de origem SIA devem usar ASCII.") from exc
    if len(fonte_bytes) > 240:
        raise ValueError("Metadados de origem SIA excedem o limite de fonte (240).")

    contadores = dict.fromkeys((
        "lidos", "fora_fisioterapia", "fisioterapia", "fora_recorte", "no_recorte",
        "observados", "zeros_observados", "municipio_invalido", "quantidade_ausente",
        "quantidade_invalida", "competencia_ausente", "competencia_invalida",
        "competencia_divergente", "total_excede_limite", "invalidos",
    ), 0)
    somas: dict[int, int] = defaultdict(int)
    frequencias: dict[int, int] = defaultdict(int)

    for registro in registros:
        contadores["lidos"] += 1
        procedimento = str(registro.get(campo_procedimento) or "")
        if not procedimento.startswith("0302"):
            contadores["fora_fisioterapia"] += 1
            continue
        contadores["fisioterapia"] += 1
        try:
            codigo6 = _municipio6(registro.get(campo_municipio))
        except ValueError:
            contadores["municipio_invalido"] += 1
            contadores["invalidos"] += 1
            continue
        codigo7 = mapa.get(codigo6)
        if codigo7 is None:
            contadores["fora_recorte"] += 1
            continue
        contadores["no_recorte"] += 1
        invalido = False

        quantidade_bruta = registro.get(campo_quantidade)
        quantidade = None
        if _ausente(quantidade_bruta):
            contadores["quantidade_ausente"] += 1
            invalido = True
        else:
            try:
                quantidade = validar_quantidade(quantidade_bruta)
            except ValueError:
                contadores["quantidade_invalida"] += 1
                invalido = True

        competencia_bruta = registro.get(campo_competencia)
        if _ausente(competencia_bruta):
            contadores["competencia_ausente"] += 1
            invalido = True
        else:
            try:
                competencia = _competencia_registro(competencia_bruta)
            except ValueError:
                contadores["competencia_invalida"] += 1
                invalido = True
            else:
                if competencia != competencia_arquivo:
                    contadores["competencia_divergente"] += 1
                    invalido = True

        if not invalido and somas[int(codigo7)] + quantidade > MAX_ATENDIMENTOS:
            contadores["total_excede_limite"] += 1
            invalido = True
        if invalido:
            contadores["invalidos"] += 1
            continue
        somas[int(codigo7)] += quantidade
        frequencias[int(codigo7)] += 1
        contadores["observados"] += 1
        contadores["zeros_observados"] += quantidade == 0

    linhas = [{
        "codigo_ibge": codigo,
        "ano_mes": competencia_arquivo,
        "atendimentos": total,
        "fonte": fonte,
        "qualidade": "observado",
        "registros_observados": frequencias[codigo],
    } for codigo, total in sorted(somas.items()) if frequencias[codigo]]
    resumo = ResumoSIA(linhas, contadores, nome_arquivo, competencia_arquivo, fonte)
    if contadores["invalidos"]:
        raise SIAInvalidoError(resumo)
    return resumo
