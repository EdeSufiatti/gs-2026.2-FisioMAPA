"""Download oficial DATASUS → agregação em memória → Oracle.

Arquivos SIA: PAPR{AA}{MM}.dbc (PA = produção ambulatorial; UF = PR).
Arquivos CNES: PFPR{AA}{MM}.dbc.

IMPORTANTE (disco):
- NÃO persiste .dbc/.dbf no projeto.
- Baixa para diretório temporário, agrega só fisioterapia (SIGTAP 03.02),
  devolve o DataFrame agregado e APAGA os arquivos locais na hora.
- Cada .dbf expandido pode passar de 1 GB; deixar no disco esgota o C:.
"""
from __future__ import annotations

import re
import tempfile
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


def _baixar_para(diretorio: str, nome: str, destino: Path) -> Path:
    """Baixa um .dbc oficial para `destino` (deve ser caminho temporário)."""
    print(f"Baixando {nome} (temporário)…", flush=True)
    tmp = destino.with_suffix(destino.suffix + ".part")
    try:
        ftp = _ftp()
        try:
            ftp.cwd(diretorio)
            with tmp.open("wb") as arq:
                ftp.retrbinary(f"RETR {nome}", arq.write, blocksize=1024 * 512)
        finally:
            try:
                ftp.quit()
            except Exception:
                ftp.close()
        tmp.replace(destino)
        print(f"OK {nome} ({destino.stat().st_size} bytes)", flush=True)
        return destino
    except Exception as ftp_exc:
        print(f"FTP falhou ({ftp_exc}); tentando HTTP…", flush=True)
        for base in (HTTP_BASE, "https://ftp.datasus.gov.br"):
            url = f"{base}{diretorio}/{nome}"
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=600) as resp, tmp.open("wb") as arq:
                    while True:
                        bloco = resp.read(1024 * 512)
                        if not bloco:
                            break
                        arq.write(bloco)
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

    m = re.search(r"PAPR(\d{2})(\d{2})", nome, re.I)
    ano_mes_arquivo = f"{2000 + int(m.group(1))}-{m.group(2)}" if m else None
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


def processar_sia_arquivo(nome: str, mapa: dict[str, int]) -> pd.DataFrame:
    """Baixa 1 PAPR, agrega fisioterapia, apaga arquivos locais e devolve só o agregado."""
    with tempfile.TemporaryDirectory(prefix="reabmap_sia_") as tmp:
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

    with tempfile.TemporaryDirectory(prefix="reabmap_cnes_") as tmp:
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
    mapa = mapa_ibge6_para_7(codigos7)
    nomes = _meses_recentes(_listar(CNES_PF_DIR, "PFPR"), "PFPR", 1)
    if not nomes:
        raise RuntimeError("O FTP do DATASUS não listou arquivos PFPR (CNES, Paraná).")
    return processar_cnes_arquivo(nomes[-1], mapa)


# Compatibilidade com imports antigos do pipeline.
def _baixar(diretorio: str, nome: str) -> Path:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo/processar_cnes_arquivo — sem cache local permanente.")


def _agregar_sia_dbc(caminho: Path, nome: str, mapa: dict[str, int]) -> pd.DataFrame:  # pragma: no cover
    raise RuntimeError("Use processar_sia_arquivo — evita .dbf permanentes no disco.")
