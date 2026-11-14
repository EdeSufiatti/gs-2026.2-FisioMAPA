"""Camada analítica local do CSV DATASUS; somente biblioteca padrão, sem Oracle.

Execute da raiz: python -B scripts/qualidade_datasus_csv.py
As saídas são criadas exclusivamente, nunca sobrescritas. --validar-apenas não grava.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
FONTE = Path("data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv")
DESTINO = Path("data/qualidade_datasus")
NOME_CSV = "FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv"
NOME_MANIFESTO = "manifesto_qualidade.json"
SHA256_ESPERADO = "376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1"
VERSAO = "qualidade-datasus-csv-v1"
CAMPOS_ORIGINAIS = (
    "codigo_ibge6", "municipio", "mes_processamento", "qtd_aprovada",
    "subgrupo_sigtap", "status_dado",
)
CAMPOS_QUALIDADE = (
    "disponibilidade_valor", "valor_disponivel", "proporcao_ausencias_municipio",
    "proporcao_ausencias_mes", "mes_anterior_calendario", "comparabilidade_mes_anterior",
    "diferenca_absoluta_mes_anterior", "variacao_percentual_mes_anterior",
    "mudanca_expressiva_50pct", "adequacao_temporal_modelagem",
    "periodo_modelagem_original", "periodo_entrada_teste_principal",
    "periodo_alvo_teste_principal", "janelas_historicas_ate_2026_04",
    "janela_teste_completa", "municipio_elegivel_experimento_principal", "fonte_sha256",
)
ENTRADAS_TESTE = ("2026-02", "2026-03", "2026-04")
ALVOS_TESTE = ("2026-05", "2026-06", "2026-07")


def sha256(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def meses_entre(inicio: str, fim: str) -> list[str]:
    ano, mes = map(int, inicio.split("-"))
    meses = []
    while f"{ano:04}-{mes:02}" <= fim:
        meses.append(f"{ano:04}-{mes:02}")
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return meses


MESES = meses_entre("2023-09", "2026-08")
MESES_PRINCIPAL = MESES[:-1]


def mes_anterior(mes: str) -> str:
    ano, numero = map(int, mes.split("-"))
    return f"{ano - 1:04}-12" if numero == 1 else f"{ano:04}-{numero - 1:02}"


def decimal_texto(valor: Decimal) -> str:
    return format(valor.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP), "f")


def proporcao(numerador: int, denominador: int) -> str:
    return decimal_texto(Decimal(numerador) / Decimal(denominador))


def classificar_disponibilidade(valor: str) -> str:
    if valor == "":
        return "ausente"
    if not isinstance(valor, str) or not re.fullmatch(r"[0-9]+", valor):
        raise ValueError("Quantidade deve ser inteira não negativa ou campo vazio.")
    return "zero_observado" if int(valor) == 0 else "positivo_observado"


def validar_registros(registros: list[dict[str, str]]) -> None:
    """Valida sem normalizar, completar grade ou alterar qualquer valor."""
    if not registros:
        raise ValueError("CSV vazio.")
    chaves = set()
    nomes = {}
    for numero, linha in enumerate(registros, 2):
        if tuple(linha) != CAMPOS_ORIGINAIS or any(v is None for v in linha.values()):
            raise ValueError(f"Linha {numero}: estrutura divergente.")
        codigo, mes = linha["codigo_ibge6"], linha["mes_processamento"]
        if not re.fullmatch(r"41[0-9]{4}", codigo):
            raise ValueError(f"Linha {numero}: código IBGE6 fora do formato PR.")
        if (not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", mes)
                or mes.startswith("0000")):
            raise ValueError(f"Linha {numero}: mês inválido.")
        nome = linha["municipio"]
        if not nome or nome.strip() != nome or nomes.get(codigo, nome) != nome:
            raise ValueError(f"Linha {numero}: nome municipal inconsistente.")
        nomes[codigo] = nome
        if linha["subgrupo_sigtap"] != "0302":
            raise ValueError(f"Linha {numero}: subgrupo diferente de 0302.")
        classe = classificar_disponibilidade(linha["qtd_aprovada"])
        status = "sem_valor_exibido_tabnet" if classe == "ausente" else "observado"
        if linha["status_dado"] != status:
            raise ValueError(f"Linha {numero}: status incompatível com quantidade.")
        chave = codigo, mes
        if chave in chaves:
            raise ValueError(f"Linha {numero}: duplicata município/mês.")
        chaves.add(chave)


def carregar_referencia(caminho: Path) -> tuple[list[dict[str, str]], bytes]:
    bruto = caminho.read_bytes()
    if sha256(bruto) != SHA256_ESPERADO or len(bruto) != 720910:
        raise ValueError("Fonte divergente: tamanho ou SHA-256 diferente da referência.")
    leitor = csv.DictReader(io.StringIO(bruto.decode("utf-8-sig"), newline=""), delimiter=";")
    if tuple(leitor.fieldnames or ()) != CAMPOS_ORIGINAIS:
        raise ValueError("Cabeçalho divergente.")
    registros = list(leitor)
    validar_registros(registros)
    codigos = {r["codigo_ibge6"] for r in registros}
    meses = sorted({r["mes_processamento"] for r in registros})
    ausencias = sum(r["qtd_aprovada"] == "" for r in registros)
    if (len(registros), len(codigos), meses, ausencias) != (14292, 397, MESES, 3634):
        raise ValueError("Dimensões, calendário ou ausências divergentes da referência.")
    # Unicidade e produto cartesiano com cardinalidade 397 x 36 comprovam a grade.
    return registros, bruto


def comparar_valores(anterior: str | None, atual: str) -> dict[str, str]:
    """Recebe somente o mês anterior do calendário; nunca atravessa uma lacuna."""
    resultado = {
        "comparabilidade_mes_anterior": "sem_registro_mes_anterior",
        "diferenca_absoluta_mes_anterior": "", "variacao_percentual_mes_anterior": "",
        "mudanca_expressiva_50pct": "nao_avaliavel",
    }
    classificar_disponibilidade(atual)
    if anterior is None:
        return resultado
    classificar_disponibilidade(anterior)
    if anterior == "" or atual == "":
        resultado["comparabilidade_mes_anterior"] = "valor_ausente_no_par"
        return resultado
    antes, agora = int(anterior), int(atual)
    diferenca = agora - antes
    resultado["diferenca_absoluta_mes_anterior"] = str(diferenca)
    if antes == 0:
        resultado["comparabilidade_mes_anterior"] = "par_observado_base_zero"
        return resultado
    resultado.update({
        "comparabilidade_mes_anterior": "par_observado_base_positiva",
        "variacao_percentual_mes_anterior": decimal_texto(Decimal(diferenca) * 100 / antes),
        "mudanca_expressiva_50pct": (
            "queda" if diferenca * 2 <= -antes else
            "aumento" if diferenca * 2 >= antes else "nao"
        ),
    })
    return resultado


def selecionar_municipios(registros: list[dict[str, str]]) -> dict[str, dict]:
    series = defaultdict(dict)
    for r in registros:
        series[r["codigo_ibge6"]][r["mes_processamento"]] = r["qtd_aprovada"]
    resultado = {}
    for codigo, serie in sorted(series.items()):
        def completa(meses):
            return all(serie.get(m) not in (None, "") for m in meses)

        historicas = sum(
            completa(MESES_PRINCIPAL[i - 5:i + 1])
            for i in range(5, len(MESES_PRINCIPAL)) if MESES_PRINCIPAL[i] <= "2026-04"
        )
        teste = completa(ENTRADAS_TESTE + ALVOS_TESTE)
        resultado[codigo] = {
            "janelas_historicas_ate_2026_04": historicas,
            "entradas_teste_completas": completa(ENTRADAS_TESTE),
            "alvos_teste_completos": completa(ALVOS_TESTE),
            "janela_teste_completa": teste,
            "elegivel": teste and historicas >= 8,
        }
    return resultado


def construir_camada(registros: list[dict[str, str]]) -> tuple[list[dict], dict]:
    validar_registros(registros)
    selecao = selecionar_municipios(registros)
    indice = {(r["codigo_ibge6"], r["mes_processamento"]): r for r in registros}
    por_mes, por_municipio = defaultdict(list), defaultdict(list)
    for r in registros:
        por_mes[r["mes_processamento"]].append(r)
        por_municipio[r["codigo_ibge6"]].append(r)

    def resumo(grupo):
        ausentes = sum(r["qtd_aprovada"] == "" for r in grupo)
        zeros = sum(r["qtd_aprovada"] != "" and int(r["qtd_aprovada"]) == 0 for r in grupo)
        return {"registros": len(grupo), "ausencias": ausentes, "zeros_observados": zeros,
                "positivos_observados": len(grupo) - ausentes - zeros,
                "proporcao_ausencias": proporcao(ausentes, len(grupo)),
                "soma_quantidades_observadas": sum(int(r["qtd_aprovada"]) for r in grupo
                                                  if r["qtd_aprovada"] != "")}

    meses = [{"mes_processamento": m, **resumo(g)} for m, g in sorted(por_mes.items())]
    municipios = [{"codigo_ibge6": c, "municipio": g[0]["municipio"], **resumo(g), **selecao[c]}
                  for c, g in sorted(por_municipio.items())]
    prop_mes = {r["mes_processamento"]: r["proporcao_ausencias"] for r in meses}
    prop_mun = {r["codigo_ibge6"]: r["proporcao_ausencias"] for r in municipios}
    derivados = []
    for r in registros:
        codigo, mes = r["codigo_ibge6"], r["mes_processamento"]
        anterior = indice.get((codigo, mes_anterior(mes)))
        s = selecao[codigo]
        derivados.append({
            **r,
            "disponibilidade_valor": classificar_disponibilidade(r["qtd_aprovada"]),
            "valor_disponivel": str(int(r["qtd_aprovada"] != "")),
            "proporcao_ausencias_municipio": prop_mun[codigo],
            "proporcao_ausencias_mes": prop_mes[mes],
            "mes_anterior_calendario": mes_anterior(mes),
            **comparar_valores(anterior["qtd_aprovada"] if anterior else None, r["qtd_aprovada"]),
            "adequacao_temporal_modelagem": (
                "pendente_verificacao_agosto_2026" if mes == "2026-08"
                else "periodo_experimento_original_sem_garantia_completude"
            ),
            "periodo_modelagem_original": str(int(mes in MESES_PRINCIPAL)),
            "periodo_entrada_teste_principal": str(int(mes in ENTRADAS_TESTE)),
            "periodo_alvo_teste_principal": str(int(mes in ALVOS_TESTE)),
            "janelas_historicas_ate_2026_04": str(s["janelas_historicas_ate_2026_04"]),
            "janela_teste_completa": str(int(s["janela_teste_completa"])),
            "municipio_elegivel_experimento_principal": str(int(s["elegivel"])),
            "fonte_sha256": SHA256_ESPERADO,
        })

    comparacoes = []
    for mes in sorted(por_mes):
        anterior = mes_anterior(mes)
        if anterior not in por_mes:
            continue
        antes = {r["codigo_ibge6"]: int(r["qtd_aprovada"]) for r in por_mes[anterior]
                 if r["qtd_aprovada"] != ""}
        agora = {r["codigo_ibge6"]: int(r["qtd_aprovada"]) for r in por_mes[mes]
                 if r["qtd_aprovada"] != ""}
        comuns = sorted(antes.keys() & agora.keys())
        soma_antes = sum(antes[c] for c in comuns)
        soma_agora = sum(agora[c] for c in comuns)
        comparacoes.append({
            "mes_anterior": anterior, "mes_atual": mes, "municipios_comuns_observados": len(comuns),
            "soma_anterior_grupo_comum": soma_antes, "soma_atual_grupo_comum": soma_agora,
            "variacao_percentual_grupo_comum": (
                decimal_texto(Decimal(soma_agora - soma_antes) * 100 / soma_antes)
                if soma_antes else None),
            "municipios_observados_so_anterior": len(antes.keys() - agora.keys()),
            "municipios_observados_so_atual": len(agora.keys() - antes.keys()),
            "quedas_pelo_menos_50pct": sum(antes[c] > 0 and agora[c] * 2 <= antes[c] for c in comuns),
        })
    elegiveis = [c for c, s in selecao.items() if s["elegivel"]]
    estatisticas = {
        "inventario": {**resumo(registros), "municipios": len(por_municipio),
                       "meses": sorted(por_mes)},
        "por_mes": meses, "por_municipio": municipios,
        "comparacoes_mensais_grupo_comum": comparacoes,
        "mudancas_descritivas": dict(sorted(Counter(r["mudanca_expressiva_50pct"] for r in derivados).items())),
        "selecao_experimento_principal": {
            "meses": MESES_PRINCIPAL, "entradas_teste": ENTRADAS_TESTE, "alvos_teste": ALVOS_TESTE,
            "alvos_teste_completos": sum(s["alvos_teste_completos"] for s in selecao.values()),
            "janela_teste_completa": sum(s["janela_teste_completa"] for s in selecao.values()),
            "municipios_elegiveis": len(elegiveis), "codigos_elegiveis": elegiveis,
            "sha256_codigos_ordenados_separados_virgula": sha256(",".join(elegiveis).encode("ascii")),
            "janelas_historicas_dos_elegiveis": sum(selecao[c]["janelas_historicas_ate_2026_04"] for c in elegiveis),
            "criterio": "6 meses consecutivos observados (3 entradas + 3 alvos); mínimo 8 janelas com último alvo <= 2026-04 e teste 2026-02 a 2026-07 completo",
            "ressalva": "Janelas históricas de seleção não equivalem ao ajuste efetivo da LSTM após validação temporal; janelas sobrepostas não são independentes.",
        },
    }
    return derivados, estatisticas


def serializar_csv(derivados: list[dict]) -> bytes:
    texto = io.StringIO(newline="")
    escritor = csv.DictWriter(texto, fieldnames=CAMPOS_ORIGINAIS + CAMPOS_QUALIDADE,
                              delimiter=";", lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(derivados)
    return texto.getvalue().encode("utf-8")


def executar(fonte: Path = RAIZ / FONTE, destino: Path | None = RAIZ / DESTINO) -> dict:
    registros, bruto = carregar_referencia(fonte)
    derivados, estatisticas = construir_camada(registros)
    selecao = estatisticas["selecao_experimento_principal"]
    if (selecao["alvos_teste_completos"], selecao["janela_teste_completa"],
            selecao["municipios_elegiveis"], selecao["janelas_historicas_dos_elegiveis"]) != (252, 215, 197, 4622):
        raise ValueError("Seleção divergente do diagnóstico do experimento principal.")
    if any([r[c] for c in CAMPOS_ORIGINAIS] != [d[c] for c in CAMPOS_ORIGINAIS]
           for r, d in zip(registros, derivados)) or len(registros) != len(derivados):
        raise ValueError("Falha na preservação integral dos campos originais.")
    csv_bytes = serializar_csv(derivados)
    manifesto = {
        "versao_transformacao": VERSAO,
        "fonte": {"caminho_referencia": FONTE.as_posix(), "sha256": sha256(bruto),
                  "bytes": len(bruto), "separador": ";", "codificacao_leitura": "utf-8-sig",
                  "arquivo_antecedente_declarado": "sia_cnv_qbpr172611177_12_157_238.csv",
                  "referencia_temporal_declarada": "mes_processamento",
                  "referencia_territorial_declarada": "municipio_residencia",
                  "proveniencia": "Conferência independente informada pela responsável; arquivo antecedente não reaberto por este script."},
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "derivado": {"arquivo": NOME_CSV, "sha256": sha256(csv_bytes), "bytes": len(csv_bytes),
                     "codificacao": "utf-8", "separador": ";", "fim_linha": "LF",
                     "campos_originais_preservados": CAMPOS_ORIGINAIS,
                     "campos_acrescentados": CAMPOS_QUALIDADE},
        "validacoes": {"hash_referencia": "ok", "estrutura_tipos_status": "ok",
                       "duplicatas_municipio_mes": 0, "grade_397_por_36": "ok",
                       "campos_originais_e_ordem": "preservados"},
        "transformacoes": [
            "Leitura textual sem imputação, normalização, agregação ou inclusão de linhas.",
            "Ausência = campo vazio; zero observado = inteiro zero com status observado; positivo = inteiro > 0.",
            "Proporções de ausência municipais sobre 36 meses e mensais sobre 397 municípios.",
            "Diferença e percentual somente em pares do mesmo município, meses adjacentes, ambos observados; percentual indefinido com base zero.",
            "Mudança expressiva descritiva = variação absoluta >= 50%, sem teste estatístico ou inferência causal; arredondamento apenas na apresentação (6 casas, HALF_UP).",
            "Comparações mensais usam a interseção de municípios observados nos dois meses, sem garantir equivalência administrativa da produção.",
            "Flags de período descrevem calendário do protocolo, não participação efetiva de cada registro no ajuste.",
        ],
        "pendencias": [
            "Adequação de agosto/2026 à modelagem pendente; não comprova competência incompleta nem queda da necessidade assistencial.",
            "Flórida (410810) e Rio Bom (412210) ausentes do CSV; motivo não determinado, sem linhas artificiais.",
            "Mês de processamento não equivale a mês de atendimento; não substituir por CSV de outra referência temporal.",
            "Divergências Oracle não conciliadas; nenhum acesso Oracle realizado por esta camada.",
            "Produção aprovada não mede demanda reprimida ou insuficiência; população, oferta, acesso e referências CNES/IBGE exigem análise própria.",
        ],
        "resultados": estatisticas,
    }
    # Verifica a fonte novamente antes de qualquer criação de saída.
    if fonte.read_bytes() != bruto:
        raise ValueError("Fonte mudou durante a análise; nenhuma saída foi criada.")
    if destino is not None:
        destino = Path(destino)
        caminhos = [destino / NOME_CSV, destino / NOME_MANIFESTO]
        if destino.exists():
            raise FileExistsError("Saída já existe; escolha um diretório novo. Nenhum arquivo sobrescrito.")
        manifesto_bytes = (json.dumps(manifesto, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        destino.mkdir(parents=True, exist_ok=False)
        # Reserva os dois nomes em modo exclusivo antes de escrever conteúdo.
        with caminhos[0].open("xb") as csv_saida, caminhos[1].open("xb") as json_saida:
            csv_saida.write(csv_bytes)
            json_saida.write(manifesto_bytes)
    return manifesto


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=DESTINO,
                        help="Diretório novo, relativo à raiz do repositório (ou absoluto).")
    parser.add_argument("--validar-apenas", action="store_true", help="Valida e resume sem gravar arquivos.")
    args = parser.parse_args()
    destino = args.saida if args.saida.is_absolute() else RAIZ / args.saida
    try:
        manifesto = executar(destino=None if args.validar_apenas else destino)
    except (OSError, ValueError, csv.Error) as erro:
        parser.exit(1, f"Falha: {erro}\n")
    inventario = manifesto["resultados"]["inventario"]
    print(json.dumps({"fonte_sha256": manifesto["fonte"]["sha256"],
                      "registros": inventario["registros"], "municipios": inventario["municipios"],
                      "meses": len(inventario["meses"]), "ausencias": inventario["ausencias"],
                      "municipios_elegiveis": manifesto["resultados"]["selecao_experimento_principal"]["municipios_elegiveis"],
                      "saida": None if args.validar_apenas else str(destino)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
