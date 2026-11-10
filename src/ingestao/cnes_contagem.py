"""Resumo local de identificadores CNES, sem inferir pessoas sem identificação."""

from __future__ import annotations

from collections.abc import Iterable


def resumir_registros_cnes(
    registros: Iterable[tuple[int, str | int | None]],
) -> dict[int, dict[str, int]]:
    """Conte IDs distintos por município e preserve registros sem ID à parte.

    IDs não nulos são convertidos em texto, preservando campos DBF numéricos;
    apenas espaços nas pontas são removidos. Um ID pode aparecer em municípios
    diferentes e conta uma vez em cada município.
    ``sem_identificador`` conta registros, sem presumir profissionais distintos.
    Assim, zero em ``identificados`` não significa ausência de profissionais.
    O iterável é consumido uma única vez; IDs ficam apenas na memória da função.
    """
    vistos: dict[int, set[str]] = {}
    resumo: dict[int, dict[str, int]] = {}

    for codigo_ibge, identificador in registros:
        if codigo_ibge not in resumo:
            resumo[codigo_ibge] = {"identificados": 0, "sem_identificador": 0}
            vistos[codigo_ibge] = set()

        identificador_limpo = (
            str(identificador).strip() if identificador is not None else ""
        )
        if not identificador_limpo:
            resumo[codigo_ibge]["sem_identificador"] += 1
        elif identificador_limpo not in vistos[codigo_ibge]:
            vistos[codigo_ibge].add(identificador_limpo)
            resumo[codigo_ibge]["identificados"] += 1

    return resumo
