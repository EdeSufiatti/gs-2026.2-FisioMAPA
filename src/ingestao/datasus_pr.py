"""Download oficial DATASUS → agregação em memória → Oracle.

Arquivos SIA: PA{UF}{AA}{MM}.dbc (PA = produção ambulatorial).
Arquivos CNES: PF{UF}{AA}{MM}.dbc.

IMPORTANTE (disco):
- NÃO persiste .dbc/.dbf no projeto.
- Baixa para diretório temporário, agrega só fisioterapia (SIGTAP 03.02),
  devolve o DataFrame agregado e APAGA os arquivos locais na hora.
- Cada .dbf expandido pode passar de 1 GB; deixar no disco esgota o C:.
"""
from __future__ import annotations

import re
import sys
import tempfile
import time
import urllib.request
from ftplib import FTP
from pathlib import Path

import pandas as pd

from src.ingestao.cnes_contagem import resumir_registros_cnes
from src.ingestao.sia_qualidade import competencia_do_nome_sia, resumir_registros_sia

FTP_HOST = "ftp.datasus.gov.br"
HTTP_BASE = "http://ftp.datasus.gov.br"
SIA_DIR = "/dissemin/publicos/SIASUS/200801_/Dados"
CNES_PF_DIR = "/dissemin/publicos/CNES/200508_/Dados/PF"
SIGTAP_FISIO = "0302"
CBO_FISIO = "2236"
UA = "ReabMap-FIAP/1.0 (projeto academico)"
UFS_SIGLA = [
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT",
    "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]


def ano_mes_do_sia(nome: str) -> str | None:
    """Extrai AAAA-MM apenas de um nome SIA completo com mês válido."""
    try:
        return competencia_do_nome_sia(nome)
    except ValueError:
        return None


def _ftp() -> FTP:
    ftp = FTP(timeout=300)
    ftp.connect(FTP_HOST, 21, timeout=120)
    ftp.login()
    ftp.set_pasv(True)
    return ftp


def _listar(diretorio: str, prefixo: str) -> list[str]:
    ftp = _ftp()
    try:
        ftp.cwd(diretorio)
        nomes: list[str] = []
        ftp.retrlines(f"NLST {prefixo}*", nomes.append)
    finally:
        try:
            ftp.quit()
        except Exception:
            ftp.close()
    return sorted({n.split("/")[-1] for n in nomes if n.lower().endswith(".dbc")})


def _meses_recentes(nomes: list[str], prefixo: str, n: int) -> list[str]:
    """Devolve arquivos das N competências mais recentes (pode haver PAPR2603a + PAPR2603b)."""
    padrao = re.compile(rf"^{re.escape(prefixo)}(\d{{2}})(\d{{2}})[a-zA-Z]?\.dbc$", re.I)
    por_mes: dict[tuple[int, int], list[str]] = {}
    for nome in nomes:
        m = padrao.match(nome)
        if not m:
            continue
        aa, mm = int(m.group(1)), int(m.group(2))
        ano = 2000 + aa if aa < 50 else 1900 + aa
        por_mes.setdefault((ano, mm), []).append(nome)
    chaves = sorted(por_mes.keys())[-n:]
    escolhidos: list[str] = []
    for chave in chaves:
        escolhidos.extend(sorted(por_mes[chave]))
    return escolhidos


def _fmt_mb(n: int | float) -> str:
    return f"{n / (1024 * 1024):.1f} MB"


def _barra_progresso(recebido: int, total: int | None, nome: str, final: bool = False) -> None:
    if total and total > 0:
        pct = min(100.0, 100.0 * recebido / total)
        msg = f"\rBaixando {nome}… {_fmt_mb(recebido)}/{_fmt_mb(total)} ({pct:5.1f}%)"
    else:
        msg = f"\rBaixando {nome}… {_fmt_mb(recebido)}"
    if final:
        sys.stdout.write(msg + "\n")
    else:
        sys.stdout.write(msg.ljust(72))
    sys.stdout.flush()


def _callback_progresso(arq, total: int | None, nome: str):
    """Callback de escrita com progresso no terminal (FTP/HTTP)."""
    estado = {"recebido": 0, "ultimo": 0.0, "ultimo_pct": -1}

    def escrever(bloco: bytes) -> None:
        arq.write(bloco)
        estado["recebido"] += len(bloco)
        agora = time.monotonic()
        pct = int(100 * estado["recebido"] / total) if total and total > 0 else None
        # Atualiza a cada ~0.4s ou a cada 1% (ou no fim implícito pelo caller).
        if agora - estado["ultimo"] < 0.4 and pct is not None and pct == estado["ultimo_pct"]:
            return
        estado["ultimo"] = agora
        if pct is not None:
            estado["ultimo_pct"] = pct
        _barra_progresso(estado["recebido"], total, nome)

    return escrever, estado


def _baixar_para(diretorio: str, nome: str, destino: Path) -> Path:
    """Baixa um .dbc oficial para `destino` (deve ser caminho temporário)."""
    tmp = destino.with_suffix(destino.suffix + ".part")
    try:
        ftp = _ftp()
        try:
            ftp.cwd(diretorio)
            total: int | None = None
            try:
                total = ftp.size(nome)
            except Exception:
                total = None
            with tmp.open("wb") as arq:
                escrever, estado = _callback_progresso(arq, total, nome)
                _barra_progresso(0, total, nome)
                ftp.retrbinary(f"RETR {nome}", escrever, blocksize=1024 * 512)
                _barra_progresso(estado["recebido"], total or estado["recebido"], nome, final=True)
        finally:
            try:
                ftp.quit()
            except Exception:
                ftp.close()
        tmp.replace(destino)
        print(f"OK {nome} ({destino.stat().st_size} bytes)", flush=True)
        return destino
    except Exception as ftp_exc:
        print(f"\nFTP falhou ({ftp_exc}); tentando HTTP…", flush=True)
        for base in (HTTP_BASE, "https://ftp.datasus.gov.br"):
            url = f"{base}{diretorio}/{nome}"
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=600) as resp, tmp.open("wb") as arq:
                    hdr = resp.headers.get("Content-Length")
                    total = int(hdr) if hdr and hdr.isdigit() else None
                    escrever, estado = _callback_progresso(arq, total, nome)
                    _barra_progresso(0, total, nome)
                    while True:
                        bloco = resp.read(1024 * 512)
                        if not bloco:
                            break
                        escrever(bloco)
                    _barra_progresso(estado["recebido"], total or estado["recebido"], nome, final=True)
                tmp.replace(destino)
                print(f"OK HTTP {nome} ({destino.stat().st_size} bytes)", flush=True)
                return destino
            except Exception:
                continue
        raise RuntimeError(f"Não foi possível baixar {nome} do DATASUS.") from ftp_exc


def _ibge7(codigo6, mapa: dict[str, int]) -> int | None:
    chave = re.sub(r"\D", "", str(codigo6))[:6]
    return mapa.get(chave)


def mapa_ibge6_para_7(codigos7: list[int]) -> dict[str, int]:
    # A relação depende de um catálogo: rejeitar formato inválido e colisões.
    mapa = {}
    for codigo in codigos7:
        texto = str(codigo)
        if not re.fullmatch(r"[1-9][0-9]{6}", texto):
            raise ValueError("Catálogo IBGE exige códigos inteiros de sete dígitos.")
        if texto[:6] in mapa:
            raise ValueError("Catálogo IBGE duplicado ou ambíguo em seis dígitos.")
        mapa[texto[:6]] = int(texto)
    return mapa


def _dbc_para_dbf_temp(dbc: Path, pasta: Path) -> Path:
    import pyreaddbc

    dbf = pasta / (dbc.stem + ".dbf")
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    return dbf


def _agregar_sia_streaming(dbf: Path, nome: str, mapa: dict[str, int]) -> pd.DataFrame:
    """Valida e agrega produção aprovada por residência, sem imputar registros."""
    competencia_arquivo = competencia_do_nome_sia(nome)
    from dbfread import DBF

    tabela = DBF(str(dbf), encoding="iso-8859-1", load=False)
    campos = {c.upper(): c for c in tabela.field_names}
    proc = campos.get("PA_PROC_ID")
    # Produção realizada e município do estabelecimento não são substitutos
    # automáticos de produção aprovada e município de residência.
    qtd = campos.get("PA_QTDAPR")
    mun = campos.get("PA_MUNPCN")
    cmp_col = campos.get("PA_CMP")
    if not proc or not qtd or not mun or not cmp_col:
        raise RuntimeError(
            f"{nome} exige PA_PROC_ID, PA_QTDAPR, PA_MUNPCN e PA_CMP: {tabela.field_names}"
        )
    resumo = resumir_registros_sia(
        tabela, mapa, competencia_arquivo=competencia_arquivo, nome_arquivo=nome,
        campo_procedimento=proc, campo_quantidade=qtd, campo_municipio=mun,
        campo_competencia=cmp_col,
    )
    agreg = pd.DataFrame(resumo.linhas, columns=[
        "codigo_ibge", "ano_mes", "atendimentos", "fonte", "qualidade", "registros_observados",
    ])
    agreg["simulado"] = False
    agreg.attrs["arquivo"] = nome
    agreg.attrs["auditoria_sia"] = dict(resumo.contadores)
    return agreg


def _temp_dir_ingestao() -> Path:
    try:
        from src.ingestao.disco import melhor_temp_dir

        return melhor_temp_dir()
    except Exception:
        return Path(tempfile.gettempdir())


def processar_sia_arquivo(nome: str, mapa: dict[str, int]) -> pd.DataFrame:
    """Baixa 1 PAPR, agrega fisioterapia, apaga arquivos locais e devolve só o agregado."""
    competencia_do_nome_sia(nome)  # Rejeitar nome/competência antes de qualquer I/O.
    try:
        from src.ingestao.disco import aguardar_espaco

        aguardar_espaco()
    except Exception:
        pass
    with tempfile.TemporaryDirectory(prefix="reabmap_sia_", dir=str(_temp_dir_ingestao())) as tmp:
        pasta = Path(tmp)
        dbc = _baixar_para(SIA_DIR, nome, pasta / nome)
        dbf = _dbc_para_dbf_temp(dbc, pasta)
        # Apaga o .dbc assim que o .dbf existe — libera ~100 MB cedo.
        try:
            dbc.unlink(missing_ok=True)
        except OSError:
            pass
        agreg = _agregar_sia_streaming(dbf, nome, mapa)
        # TemporaryDirectory remove o .dbf ao sair.
    print(f"SIA {nome}: {len(agreg)} municípios com fisioterapia (arquivos locais apagados)", flush=True)
    return agreg


class ContagemCNESIncompletaError(RuntimeError):
    """Impede publicar registros sem ID como uma contagem de profissionais."""

    def __init__(self, nome: str, resumo: dict[int, dict[str, int]]) -> None:
        # Apenas agregados municipais; nenhum identificador profissional é exposto.
        self.resumo = {codigo: dict(valores) for codigo, valores in resumo.items()}
        sem_id = sum(valores["sem_identificador"] for valores in resumo.values())
        municipios = sum(valores["sem_identificador"] > 0 for valores in resumo.values())
        super().__init__(
            f"{nome}: {sem_id} registros CNES sem identificador em {municipios} municípios. "
            "Contagem não publicada: definir metodologia para os registros sem identificação. "
            "Resumo municipal disponível no atributo 'resumo' da exceção."
        )


def processar_cnes_arquivo(
    nome: str, mapa: dict[str, int], *, temporario_isolado: bool = False,
) -> pd.Series:
    """Conta IDs únicos da família CBO 2236 por município e apaga arquivos locais.

    Mantém a Series inteira legada apenas quando todos os registros filtrados
    têm ID. Caso contrário, lança ContagemCNESIncompletaError com o resumo
    agregado, sem converter registros sem ID em pessoas ou zeros.
    temporario_isolado usa só a pasta desta execução, sem a limpeza legada
    de outros arquivos DBC/DBF no temporário geral.
    """
    from dbfread import DBF

    if not temporario_isolado:
        try:
            from src.ingestao.disco import aguardar_espaco

            aguardar_espaco()
        except Exception:
            pass
    diretorio = None if temporario_isolado else str(_temp_dir_ingestao())
    with tempfile.TemporaryDirectory(prefix="reabmap_cnes_", dir=diretorio) as tmp:
        pasta = Path(tmp)
        dbc = _baixar_para(CNES_PF_DIR, nome, pasta / nome)
        dbf = _dbc_para_dbf_temp(dbc, pasta)
        try:
            dbc.unlink(missing_ok=True)
        except OSError:
            pass
        tabela = DBF(str(dbf), encoding="iso-8859-1", load=False)
        campos = {c.upper(): c for c in tabela.field_names}
        cbo = campos.get("CBO") or campos.get("COD_CBO") or campos.get("PF_CBO")
        mun = campos.get("CODUFMUN") or campos.get("CO_MUNICIPIO") or campos.get("PF_MUN")
        prof = campos.get("CPF_PROF") or campos.get("CPF") or campos.get("CO_PROFISSIONAL")
        if not cbo or not mun:
            raise RuntimeError(f"{nome} sem colunas CNES-PF: {tabela.field_names}")

        # Cobertura antes do filtro CBO: nenhuma ausência vira contagem zero.
        cobertura = {codigo: {"registros_no_arquivo": 0, "registros_cbo_2236": 0}
                     for codigo in mapa.values()}
        codigos_nao_reconhecidos = 0

        def registros_fisioterapia():
            nonlocal codigos_nao_reconhecidos
            for row in tabela:
                codigo_cbo = re.sub(r"\D", "", str(row.get(cbo) or ""))
                bruto = str(row.get(mun) or "").strip()
                codigo = _ibge7(row.get(mun), mapa)
                reconhecido = (re.fullmatch(r"[0-9]{6,7}", bruto) is not None
                               and codigo is not None and (len(bruto) == 6 or codigo == int(bruto)))
                if reconhecido:
                    cobertura[codigo]["registros_no_arquivo"] += 1
                else:
                    codigos_nao_reconhecidos += 1
                if not codigo_cbo.startswith(CBO_FISIO):
                    continue
                if temporario_isolado and not re.fullmatch(r"[0-9]{6,7}", bruto):
                    raise ValueError("CNES exige código municipal de seis ou sete dígitos.")
                if temporario_isolado and len(bruto) == 7 and codigo != int(bruto):
                    raise ValueError("CNES contém código IBGE de sete dígitos divergente do catálogo.")
                if codigo is not None:
                    cobertura[codigo]["registros_cbo_2236"] += 1
                    yield int(codigo), row.get(prof) if prof else None
                elif temporario_isolado:
                    raise ValueError("CNES contém código municipal sem correspondência no catálogo fornecido.")

        resumo = resumir_registros_cnes(registros_fisioterapia())
        if any(valores["sem_identificador"] for valores in resumo.values()):
            raise ContagemCNESIncompletaError(nome, resumo)
        contagem = pd.Series(
            {codigo: valores["identificados"] for codigo, valores in resumo.items()},
            dtype=int,
        )
    contagem = contagem.rename("fisioterapeutas")
    contagem.attrs["diagnostico_cnes"] = {
        "arquivo": nome, "municipios_com_registros": sum(v["registros_no_arquivo"] > 0 for v in cobertura.values()),
        "registros_codigo_nao_reconhecido": codigos_nao_reconhecidos, "por_municipio": cobertura,
    }
    print(f"CNES {nome}: fisioterapeutas em {int((contagem > 0).sum())} municípios (cache apagado)", flush=True)
    return contagem


def baixar_cnes_fisioterapeutas(
    codigos7: list[int], *, somente_pr: bool = False, temporario_isolado: bool = False,
) -> pd.Series:
    """Obtém CNES e identifica o arquivo/competência em attrs['fontes_cnes']."""
    from src.ingestao.recorte import recorte_atual

    mapa = mapa_ibge6_para_7(codigos7)
    ufs = UFS_SIGLA if not somente_pr and recorte_atual() == "brasil" else ["PR"]
    partes: list[pd.Series] = []
    fontes: list[dict[str, str]] = []
    diagnosticos = []
    for uf in ufs:
        try:
            nomes = _meses_recentes(_listar(CNES_PF_DIR, f"PF{uf}"), f"PF{uf}", 1)
        except Exception as exc:
            raise RuntimeError(f"Falha de obtenção CNES PF{uf}; consolidação interrompida.") from exc
        if not nomes:
            raise RuntimeError(f"Arquivo CNES PF{uf} ausente; consolidação interrompida.")
        if somente_pr and len(nomes) != 1:
            raise ValueError("CNES PR com múltiplos arquivos na competência; seleção ambígua.")
        nome = nomes[-1]
        referencia = re.fullmatch(rf"PF{uf}(\d{{2}})(0[1-9]|1[0-2])[a-zA-Z]?\.dbc", nome, re.I)
        if not referencia:
            raise ValueError("Nome/competência do arquivo CNES inválido.")
        ano = int(referencia[1])
        ano += 2000 if ano < 50 else 1900
        try:
            opcoes = {"temporario_isolado": True} if temporario_isolado else {}
            partes.append(processar_cnes_arquivo(nome, mapa, **opcoes))
            diagnostico = partes[-1].attrs.get("diagnostico_cnes")
            if diagnostico is not None:
                diagnosticos.append(diagnostico)
        except ContagemCNESIncompletaError:
            # Não permitir que um arquivo incompleto seja omitido e depois vire
            # zero no merge de baixar.py; a decisão metodológica está pendente.
            raise
        except Exception as exc:
            raise RuntimeError(f"Falha de processamento CNES PF{uf}; consolidação interrompida.") from exc
        fontes.append({"arquivo": nome, "competencia": f"{ano}-{referencia[2]}",
                       "url": f"https://{FTP_HOST}{CNES_PF_DIR}/{nome}"})
    if not partes:
        raise RuntimeError("O FTP do DATASUS não listou arquivos CNES-PF utilizáveis.")
    juntos = pd.concat(partes)
    if not juntos.index.is_unique:
        raise ValueError("Município CNES repetido entre arquivos; não somar estoques.")
    resultado = juntos.sort_index().rename("fisioterapeutas")
    resultado.attrs["fontes_cnes"] = fontes
    resultado.attrs["diagnostico_cnes"] = diagnosticos
    return resultado


# Compatibilidade com imports antigos do pipeline.
def _baixar(diretorio: str, nome: str) -> Path:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo/processar_cnes_arquivo — sem cache local permanente.")


def _agregar_sia_dbc(caminho: Path, nome: str, mapa: dict[str, int]) -> pd.DataFrame:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo — evita .dbf permanentes no disco.")
