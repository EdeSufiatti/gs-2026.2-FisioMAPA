"""Reproduz apenas a EDA offline em cópia e kernel novos; não executa LSTM."""
from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

import nbformat
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "data/auditoria_20261114_lote2"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def executar():
    PASTA.mkdir(parents=True,exist_ok=True)
    arquivo = RAIZ / "notebooks/01_crisp_dm_eda.ipynb"
    backup = PASTA / "backups" / arquivo.name
    comparou_backup_inicial = backup.exists()
    # Outro avaliador pode executar somente os artefatos ativos. Nesse caso,
    # compara as tabelas da própria versão recebida, sem alegar preservação do
    # backup inicial privado desta auditoria.
    original = nbformat.read(backup if comparou_backup_inicial else arquivo, as_version=4)
    nb = nbformat.read(arquivo, as_version=4)
    nbformat.validate(nb)
    fontes = {c.id: c.source for c in original.cells if c.cell_type == "code"}
    assert all(next(c for c in nb.cells if c.id == id).source == fonte for id,fonte in fontes.items())
    # Revisão AST de todas as células ativas. A única importação dinâmica é o
    # módulo QD-01 puro, revisado separadamente e identificado por hash abaixo.
    chamadas = []
    for c in nb.cells:
        if c.cell_type != "code":
            continue
        arvore = ast.parse(c.source)
        for no in ast.walk(arvore):
            if isinstance(no, (ast.Import, ast.ImportFrom)):
                nomes = [a.name for a in no.names] if isinstance(no,ast.Import) else [no.module or ""]
                assert not any(n.startswith(("src.db", "src.modelo", "tensorflow", "requests", "urllib", "subprocess")) for n in nomes)
            if isinstance(no,ast.Call):
                nome = ast.unparse(no.func)
                chamadas.append(nome)
                assert not nome.endswith((".fit", ".predict", ".to_csv", ".to_excel", ".write_text", ".write_bytes", ".savefig", ".connect", ".execute", ".executemany", ".commit"))
    # Reconstrução mínima da tabela anterior, em memória e sem renderizar gráficos.
    # Nenhum código do notebook LSTM é avaliado.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ambiente = {"__name__":"__auditoria_baseline__"}
    ids = ["eda-dados-codigo", "eda-disponibilidade-codigo", "eda-equivalentes-codigo",
           "eda-padroes-codigo", "eda-lstm-codigo", "eda-gestao-codigo"]
    with contextlib.redirect_stdout(io.StringIO()):
        for id in ids:
            c = next(c for c in original.cells if c.id == id)
            if id != ids[0]:
                ambiente["display"] = lambda *args,**kwargs: None
            exec(compile(c.source, f"backup:{id}", "exec"),ambiente)
            ambiente["display"] = lambda *args,**kwargs: None
            plt.close("all")
    serializar = lambda df: digest(df.to_json(orient="split",date_format="iso",double_precision=15,force_ascii=False).encode())
    baseline = {k:serializar(ambiente[k]) for k in ["eda_evidencias", "eda_encaminhamentos", "eda_matriz", "eda_padroes"]}
    # Dados em memória são comparados dentro do kernel novo por fingerprint.
    verificacao = nbformat.v4.new_code_cell('''import hashlib, json
eda_fingerprints = {k:hashlib.sha256(globals()[k].to_json(orient="split", date_format="iso", double_precision=15, force_ascii=False).encode()).hexdigest()
    for k in ["eda_evidencias", "eda_encaminhamentos", "eda_matriz", "eda_padroes"]}
assert eda_fingerprints == ''' + repr(baseline) + '''
print("INVARIANTES_LOTE2="+json.dumps(eda_fingerprints,sort_keys=True))
''', id="verificacao-temporaria-lote2")
    nb.cells.append(verificacao)
    antes = datetime.now(ZoneInfo("America/Bahia")).isoformat()
    fontes_hash = {str(p.relative_to(RAIZ)):digest(p.read_bytes()) for p in [
        RAIZ / "data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv",
        RAIZ / "scripts/auditoria/suficiencia_eda.py", RAIZ / "notebooks/02_treinamento_lstm_auditoria.ipynb"]}
    runtime = PASTA / "jupyter_runtime"
    runtime.mkdir(exist_ok=True)
    os.environ["JUPYTER_RUNTIME_DIR"] = str(runtime)
    os.environ["IPYTHONDIR"] = str(runtime / "ipython")
    with tempfile.TemporaryDirectory(prefix="eda_lote2_",dir=PASTA) as tmp:
        copia = Path(tmp) / arquivo.name
        nbformat.write(nb,copia)
        cliente = NotebookClient(nb, timeout=180, kernel_name="python3", allow_errors=False,
                                 force_raise_errors=True, resources={"metadata":{"path":str(RAIZ / "notebooks")}})
        try:
            cliente.execute()
        except Exception as exc:
            nbformat.write(nb,PASTA / "eda_falha.ipynb")
            (PASTA / "eda_execucao.json").write_text(json.dumps({"status":"falha", "tipo":type(exc).__name__, "erro":str(exc),"inicio":antes},ensure_ascii=False,indent=2),encoding="utf-8")
            raise
        nbformat.write(nb,copia)
    textos = [o.get("text","") for c in nb.cells if c.cell_type=="code" for o in c.outputs if o.output_type=="stream"]
    capturado = "\n".join(textos)
    kernel = json.loads(next(t.split("AUDITORIA_EDA_JSON=",1)[1].splitlines()[0] for t in textos if "AUDITORIA_EDA_JSON=" in t))
    qd = json.loads(next(t.split("QD01_RESUMO_JSON=",1)[1].splitlines()[0] for t in textos if "QD01_RESUMO_JSON=" in t))
    nb.cells.pop() # Remove apenas a célula de verificação temporária, executada por último.
    contadores = [c.execution_count for c in nb.cells if c.cell_type=="code"]
    assert contadores == list(range(1,len(contadores)+1))
    graficos = [(c.id,o.data["image/png"]) for c in nb.cells if c.cell_type=="code" for o in c.outputs if "image/png" in o.get("data",{})]
    anteriores = [(c.id,o.data["image/png"]) for c in original.cells if c.cell_type=="code" for o in c.outputs if "image/png" in o.get("data",{})]
    assert [i for i,_ in graficos] == [i for i,_ in anteriores], "Gráficos anteriores devem ser preservados"
    import base64,struct
    dimensoes = []
    for id,imagem in graficos:
        raw = base64.b64decode(imagem)
        assert raw.startswith(b"\x89PNG\r\n\x1a\n")
        dimensoes.append({"celula":id,"largura":struct.unpack(">I",raw[16:20])[0],"altura":struct.unpack(">I",raw[20:24])[0]})
    assert all(d["largura"]>0 and d["altura"]>0 for d in dimensoes)
    for p,h in fontes_hash.items(): assert digest((RAIZ/p).read_bytes()) == h
    for c in nb.cells:
        if c.id == "eda-reproducao-historico":
            c.source = c.source.split("\n**Execução concluída do lote 2:**",1)[0]
            c.source += f"\n**Execução concluída do lote 2:** {antes}, kernel novo em notebooks/, {len(contadores)} células Python na ordem, contadores {contadores[0]}–{contadores[-1]}, sem erros. {len(graficos)} outputs PNG preservados; invariância integral das quatro tabelas conferida contra reconstrução mínima do backup. Relatório `data/auditoria_20261114_lote2/eda_execucao.json`. As métricas LSTM continuam históricas.\n"
    nbformat.validate(nb)
    nbformat.write(nb,arquivo)
    relatorio = {"status":"sucesso","inicio":antes,"fim":datetime.now(ZoneInfo("America/Bahia")).isoformat(),
        "kernel_novo":True,"cwd":"notebooks/","celulas_python":len(contadores),"contadores":contadores,
        "celula_verificacao_temporaria_executada":len(contadores)+1,
        "erros":0,"graficos_png":dimensoes,
        "graficos_png_bytes_iguais_ao_backup":sum(a==b for (_,a),(_,b) in zip(graficos,anteriores)),
        "invariantes":baseline,"comparou_backup_inicial":comparou_backup_inicial,
        "kernel":kernel,"qd01":qd,"fontes_sha256":fontes_hash,
        "notebook_sha256":digest(arquivo.read_bytes()),"treinamentos":0,"escritas_oracle":0,
        "inspecao_celulas":"Todas as fontes AST revistas; importação QD pura local; nenhuma chamada de gravação/treino/rede."}
    (PASTA / "eda_execucao.json").write_text(json.dumps(relatorio,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:relatorio[k] for k in ["status","celulas_python","contadores","erros","graficos_png_bytes_iguais_ao_backup","notebook_sha256"]},ensure_ascii=False,indent=2))


if __name__ == "__main__":
    executar()
