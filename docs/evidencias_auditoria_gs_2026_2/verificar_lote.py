"""Auditoria offline: lê artefatos e executa apenas testes locais selecionados.

Não executa notebooks, treinamento, ingestão, Oracle ou serviços. A única saída
persistente deste verificador é um JSON novo nesta pasta; recusa sobrescrita.
Uso, na raiz: python -B -X utf8 docs/evidencias_auditoria_gs_2026_2/verificar_lote.py
"""
from __future__ import annotations

import ast
from collections import defaultdict
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

RAIZ = Path(__file__).resolve().parents[2]
PASTA = Path(__file__).resolve().parent
TESTES = (
    "test_qualidade_datasus_csv.py", "test_suficiencia_eda.py",
    "test_painel_validacao.py", "test_painel_cadastro.py",
    "test_painel_historico.py", "test_painel_limites.py",
    "test_painel_tratamento.py", "test_painel_leitura.py",
    "test_indice_auditoria.py", "test_integracao_persistencia.py",
)


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True,
                          check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def slug(texto):
    texto = re.sub(r"<[^>]+>", "", texto).strip().lower()
    return re.sub(r"[^\w\- ]", "", texto).replace(" ", "-")


def main():
    saida = PASTA / "verificacoes.json"
    if saida.exists():
        raise FileExistsError("A evidência já existe; não será sobrescrita.")
    rastreados = git("ls-files", "-z").decode("utf-8").strip("\0").split("\0")
    resultado = {"rede_oracle_treinamento_notebooks_executados": False,
                 "head": git("rev-parse", "HEAD").decode().strip(),
                 "python": sys.version, "testes_selecionados": [],
                 "sintaxe_python": [], "links_internos_quebrados": [],
                 "links_externos_verificados": False}
    # Apenas compila a AST; não importa nem executa módulos do projeto.
    for f in rastreados:
        if f.endswith(".py"):
            try:
                ast.parse((RAIZ / f).read_text(encoding="utf-8-sig"), filename=f)
                resultado["sintaxe_python"].append({"arquivo": f, "ok": True})
            except SyntaxError as exc:
                resultado["sintaxe_python"].append({"arquivo": f, "ok": False,
                                                   "erro": str(exc)})
    grupos = defaultdict(list)
    for f in rastreados:
        b = (RAIZ / f).read_bytes()
        grupos[(len(b), sha(b))].append(f)
    resultado["duplicatas_rastreadas"] = [
        {"bytes": n, "sha256": h, "arquivos": fs}
        for (n, h), fs in grupos.items() if len(fs) > 1
    ]
    # Links Markdown e src/href HTML, incluindo o README local ainda não rastreado.
    docs = [f for f in rastreados if f.lower().endswith(".md")]
    docs.append("README_FisioMAPA_revisado.md")
    resultado["links_internos_examinados"] = 0
    for f in docs:
        for n, linha in enumerate((RAIZ / f).read_text(encoding="utf-8-sig").splitlines(), 1):
            destinos = re.findall(r"\]\(([^)]+)\)", linha)
            destinos += re.findall(r'(?:src|href)="([^"]+)"', linha)
            for destino in destinos:
                destino = destino.strip().strip("<>")
                url = urlsplit(destino)
                if url.scheme or url.netloc:
                    continue
                resultado["links_internos_examinados"] += 1
                alvo = (RAIZ / f).parent / unquote(url.path) if url.path else RAIZ / f
                erro = None
                if not alvo.exists():
                    erro = "caminho_inexistente"
                elif url.fragment and alvo.suffix.lower() == ".md":
                    titulos = re.findall(r"^#{1,6}\s+(.+)$", alvo.read_text(encoding="utf-8-sig"), re.M)
                    if unquote(url.fragment) not in {slug(t) for t in titulos}:
                        erro = "ancora_nao_encontrada_pela_verificacao_estatica"
                if erro:
                    resultado["links_internos_quebrados"].append(
                        {"arquivo": f, "linha": n, "destino": destino, "erro": erro})
    # Importação de módulo stdlib da qualidade; executar(destino=None) não escreve.
    sys.path.insert(0, str(RAIZ))
    from scripts import qualidade_datasus_csv as q
    m = q.executar(destino=None)
    salvo = json.loads((RAIZ / "data/qualidade_datasus/manifesto_qualidade.json").read_text(encoding="utf-8-sig"))
    derivado = RAIZ / "data/qualidade_datasus" / salvo["derivado"]["arquivo"]
    resultado["qualidade"] = {
        "fonte": m["fonte"], "inventario": m["resultados"]["inventario"],
        "elegiveis": m["resultados"]["selecao_experimento_principal"]["municipios_elegiveis"],
        "script_hash_confere_manifesto": sha((RAIZ / "scripts/qualidade_datasus_csv.py").read_bytes()) == salvo["script_sha256"],
        "derivado_hash_confere_manifesto": sha(derivado.read_bytes()) == salvo["derivado"]["sha256"],
        "manifesto_serializado_recalculado_igual_ao_salvo": json.loads(json.dumps(m)) == salvo,
    }
    fonte = m["fonte"]["caminho_referencia"]
    local = (RAIZ / fonte).read_bytes()
    head = git("show", "HEAD:" + fonte)
    resultado["csv_git"] = {
        "worktree": {"bytes": len(local), "sha256": sha(local), "crlf": local.count(b"\r\n")},
        "head": {"bytes": len(head), "sha256": sha(head), "crlf": head.count(b"\r\n")},
        "head_igual_local_trocando_apenas_crlf_por_lf": head == local.replace(b"\r\n", b"\n"),
    }
    class FonteHead:
        def read_bytes(self):
            return head
    try:
        q.carregar_referencia(FonteHead())
    except ValueError as exc:
        resultado["csv_git"]["validacao_do_blob_head"] = {"ok": False, "erro": str(exc)}
    else:
        resultado["csv_git"]["validacao_do_blob_head"] = {"ok": True}
    resultado["pacotes_locais"] = {}
    for n in ("pandas", "numpy", "scikit-learn", "matplotlib", "nbformat", "nbclient",
              "ipython", "ipykernel", "jupyter-client", "tensorflow", "plotly",
              "ipywidgets", "anywidget", "fastapi", "uvicorn", "oracledb",
              "pyreaddbc", "dbfread", "pyarrow", "python-dotenv", "joblib"):
        try:
            resultado["pacotes_locais"][n] = importlib.metadata.version(n)
        except importlib.metadata.PackageNotFoundError:
            resultado["pacotes_locais"][n] = None
    # Bloqueios adicionais no processo de teste: rede, leitura de .env e TensorFlow.
    # As suítes de persistência já injetam conexões falsas antes de importar.
    runner = '''import sys, unittest
def guarda(evento, args):
    if evento in {"socket.connect", "socket.bind", "socket.getaddrinfo"}:
        raise RuntimeError("Rede proibida nesta auditoria")
    if evento == "open" and isinstance(args[0], str):
        if args[0].replace(chr(92), "/").split("/")[-1] == ".env":
            raise RuntimeError("Leitura de credenciais proibida nesta auditoria")
    if evento == "import" and args[0].split(".")[0] == "tensorflow":
        raise RuntimeError("TensorFlow proibido nesta auditoria")
sys.addaudithook(guarda)
suite = unittest.defaultTestLoader.discover("tests", pattern=sys.argv[1])
r = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(not r.wasSuccessful())
'''
    for nome in TESTES:
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", runner, nome],
                              cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=120)
        resultado["testes_selecionados"].append({"arquivo": nome, "returncode": proc.returncode,
                                                  "stdout": proc.stdout, "stderr": proc.stderr})
        print(nome, "OK" if proc.returncode == 0 else "FALHOU", flush=True)
    inicial = json.loads((PASTA / "estado_inicial.json").read_text(encoding="utf-8"))
    resultado["preservacao"] = {
        "arquivos_conferidos": len(inicial["arquivos_protegidos"]),
        "arquivos_alterados": [f for f, info in inicial["arquivos_protegidos"].items()
                               if sha((RAIZ / f).read_bytes()) != info["sha256"]],
        "indice_git_preservado": sha((RAIZ / ".git/index").read_bytes()) == inicial["git_index_sha256"],
    }
    with saida.open("x", encoding="utf-8", newline="\n") as arq:
        json.dump(resultado, arq, ensure_ascii=False, indent=2)
        arq.write("\n")
    print("Evidências: docs/evidencias_auditoria_gs_2026_2/verificacoes.json")


if __name__ == "__main__":
    main()
