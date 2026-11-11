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
from collections import defaultdict
from ftplib import FTP
from pathlib import Path

import pandas as pd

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
    """Extrai AAAA-MM do nome PA{UF}{AA}{MM}[letra].dbc."""
    m = re.search(r"PA[A-Z]{2}(\d{2})(\d{2})", nome, re.I)
    if not m:
        return None
    return f"{2000 + int(m.group(1))}-{m.group(2)}"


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
    return {str(int(c))[:6]: int(c) for c in codigos7}


def _dbc_para_dbf_temp(dbc: Path, pasta: Path) -> Path:
    import pyreaddbc

    dbf = pasta / (dbc.stem + ".dbf")
    pyreaddbc.dbc2dbf(str(dbc), str(dbf))
    return dbf


def _agregar_sia_streaming(dbf: Path, nome: str, mapa: dict[str, int]) -> pd.DataFrame:
    """Lê o DBF em streaming e agrega só SIGTAP 03.02 — não carrega o arquivo inteiro em RAM."""
    from dbfread import DBF

    tabela = DBF(str(dbf), encoding="iso-8859-1", load=False)
    campos = {c.upper(): c for c in tabela.field_names}
    proc = campos.get("PA_PROC_ID")
    qtd = campos.get("PA_QTDAPR") or campos.get("PA_QTDPRO")
    mun = campos.get("PA_MUNPCN") or campos.get("PA_UFMUN")
    cmp_col = campos.get("PA_CMP")
    if not proc or not qtd or not mun:
        raise RuntimeError(f"{nome} sem colunas SIA-PA: {tabela.field_names}")

    ano_mes_arquivo = ano_mes_do_sia(nome)
    somas: dict[tuple[int, str], float] = defaultdict(float)

    for row in tabela:
        codigo_proc = str(row.get(proc) or "")
        if not codigo_proc.startswith(SIGTAP_FISIO):
            continue
        codigo = _ibge7(row.get(mun), mapa)
        if codigo is None:
            continue
        if cmp_col and row.get(cmp_col) is not None:
            cmp = re.sub(r"\D", "", str(row.get(cmp_col)))[:6]
            if len(cmp) == 6:
                ano_mes = f"{cmp[:4]}-{cmp[4:6]}"
            else:
                ano_mes = ano_mes_arquivo or "0000-00"
        else:
            ano_mes = ano_mes_arquivo or "0000-00"
        try:
            valor = float(row.get(qtd) or 0)
        except (TypeError, ValueError):
            valor = 0.0
        if valor > 0:
            somas[(int(codigo), ano_mes)] += valor

    if not somas:
        return pd.DataFrame(columns=["codigo_ibge", "ano_mes", "atendimentos"])
    linhas = [
        {"codigo_ibge": k[0], "ano_mes": k[1], "atendimentos": int(round(v))}
        for k, v in somas.items()
    ]
    return pd.DataFrame(linhas)


def _temp_dir_ingestao() -> Path:
    try:
        from src.ingestao.disco import melhor_temp_dir

        return melhor_temp_dir()
    except Exception:
        return Path(tempfile.gettempdir())


def processar_sia_arquivo(nome: str, mapa: dict[str, int]) -> pd.DataFrame:
    """Baixa 1 PAPR, agrega fisioterapia, apaga arquivos locais e devolve só o agregado."""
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


def processar_cnes_arquivo(nome: str, mapa: dict[str, int]) -> pd.Series:
    """Baixa 1 PFPR, conta CBO 2236, apaga arquivos locais."""
    from dbfread import DBF

    try:
        from src.ingestao.disco import aguardar_espaco

        aguardar_espaco()
    except Exception:
        pass
    with tempfile.TemporaryDirectory(prefix="reabmap_cnes_", dir=str(_temp_dir_ingestao())) as tmp:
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

        # Contagem sem guardar CPF/nome no resultado.
        vistos: dict[int, set] = defaultdict(set)
        totais: dict[int, int] = defaultdict(int)
        for row in tabela:
            codigo_cbo = re.sub(r"\D", "", str(row.get(cbo) or ""))
            if not codigo_cbo.startswith(CBO_FISIO):
                continue
            codigo = _ibge7(row.get(mun), mapa)
            if codigo is None:
                continue
            if prof and row.get(prof) is not None:
                vistos[int(codigo)].add(str(row.get(prof)))
            else:
                totais[int(codigo)] += 1
        if vistos:
            contagem = pd.Series({k: len(v) for k, v in vistos.items()}, dtype=int)
        else:
            contagem = pd.Series(totais, dtype=int)
    contagem = contagem.rename("fisioterapeutas")
    print(f"CNES {nome}: fisioterapeutas em {int((contagem > 0).sum())} municípios (cache apagado)", flush=True)
    return contagem


def baixar_cnes_fisioterapeutas(codigos7: list[int]) -> pd.Series:
    from src.ingestao.recorte import recorte_atual

    mapa = mapa_ibge6_para_7(codigos7)
    ufs = UFS_SIGLA if recorte_atual() == "brasil" else ["PR"]
    partes: list[pd.Series] = []
    for uf in ufs:
        try:
            nomes = _meses_recentes(_listar(CNES_PF_DIR, f"PF{uf}"), f"PF{uf}", 1)
        except Exception as exc:
            print(f"Aviso: não listei PF{uf}: {exc}", flush=True)
            continue
        if not nomes:
            print(f"Aviso: DATASUS não listou PF{uf}.", flush=True)
            continue
        try:
            partes.append(processar_cnes_arquivo(nomes[-1], mapa))
        except Exception as exc:
            print(f"Falha no CNES {nomes[-1]}: {exc} — seguindo", flush=True)
    if not partes:
        raise RuntimeError("O FTP do DATASUS não listou arquivos CNES-PF utilizáveis.")
    juntos = pd.concat(partes)
    return juntos.groupby(juntos.index).sum().rename("fisioterapeutas")


# Compatibilidade com imports antigos do pipeline.
def _baixar(diretorio: str, nome: str) -> Path:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo/processar_cnes_arquivo — sem cache local permanente.")


def _agregar_sia_dbc(caminho: Path, nome: str, mapa: dict[str, int]) -> pd.DataFrame:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo — evita .dbf permanentes no disco.")
