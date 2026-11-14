"""Valida notebooks e inventaria a entrega sem executar células, ML ou Oracle.

Uso na raiz: python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py
Para comparar com o início do lote 4, acrescente:
  --referencia logs/auditoria_20261114_lote4/backups
--saida cria dois arquivos novos; recusa nomes existentes, sem sobrescrever evidências.
"""
from __future__ import annotations

import argparse
import ast
import base64
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess

import nbformat

RAIZ = Path(__file__).resolve().parents[2]
VIEW = 'application/vnd.jupyter.widget-view+json'
STATE = 'application/vnd.jupyter.widget-state+json'
NOTEBOOKS = ['notebooks/01_crisp_dm_eda.ipynb',
             'notebooks/02_treinamento_lstm_auditoria.ipynb']
# Dependências efetivamente lidas, incluindo leituras estáticas sem importação.
EDA = {
    'data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv': 'CSV original; também é a entrada científica da LSTM',
    'data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv': 'Derivado lido; seis campos originais e flags',
    'data/qualidade_datasus/manifesto_qualidade.json': 'Hashes, contagens e lista dos 197',
    'scripts/qualidade_datasus_csv.py': 'Bytes/hash lidos; não executado pelo notebook',
    'scripts/auditoria/suficiencia_eda.py': 'Importação dinâmica local QD-01; pandas e NumPy',
    'src/ingestao/mesorregioes_pr_map.py': 'Catálogo regional por leitura de bytes/AST',
    'src/ingestao/http_ibge.py': 'Somente leitura textual de metadados',
    'src/ingestao/datasus_pr.py': 'Somente leitura textual de metadados',
    'src/ingestao/cnes_contagem.py': 'Somente leitura textual de metadados',
    'src/db/schema.sql': 'Somente leitura textual de metadados',
    NOTEBOOKS[1]: 'JSON/documentação LSTM, sem execução',
}
APOIO = {
    NOTEBOOKS[0]: 'Notebook EDA, código e outputs',
    'requirements-notebooks-eda.txt': 'Ambiente EDA observado no lote 2',
    'requirements-notebooks-ml.txt': 'Inventário ML histórico/local; não é lock validado',
    'scripts/auditoria/reproduzir_eda.py': 'Runner histórico; grava notebook/lote 2; executar somente em cópia futura',
    'scripts/auditoria/validar_entrega_notebooks.py': 'Esta validação offline; não executa células',
    'tests/test_qualidade_datasus_csv.py': 'Testes locais da qualidade',
    'tests/test_suficiencia_eda.py': 'Testes locais QD-01',
    'tests/test_auditoria_lote2.py': 'Preservação; outros métodos dependem de arquivo local Oracle e são opcionais',
    'docs/qualidade_datasus_csv.md': 'Dicionário da camada de qualidade',
    'docs/AUDITORIA_CONSOLIDADA_DADOS.md': 'Relatório/checklist vigente',
    'docs/CONTRATO_DADOS_E_INTERPRETACAO.md': 'Semântica, fórmulas e aceite',
    'docs/GUIA_INTERPRETACAO_GESTOR.md': 'Interpretação e encaminhamento à dashboard',
    'docs/EVOLUCOES_FUTURAS_DADOS.md': 'Evoluções e limites',
    'docs/PLANO_VALIDACAO_REAL_VAL01.md': 'Protocolo histórico de leitura, sem executar Oracle',
    'data/auditoria_20261114_lote2/eda_execucao.json': 'Evidência histórica do kernel limpo EDA',
    'config/contrato.md': 'Contrato acadêmico preexistente',
    'README.md': 'Inspecionado pela seção 20 LSTM; sincronização futura',
    '.gitignore': 'Regras de exclusão inspecionadas; sincronização futura',
    'requirements.txt': 'Inspecionado pela seção 20 LSTM; operacional preservado',
    'requirements-api.txt': 'Requisitos operacionais preservados',
}
ENGENHARIA = [
    'src/db/persistencia.py', 'tests/test_cnes_ausencias.py',
    'tests/test_lote3_correcao.py', 'tests/test_painel_leitura.py',
    'scripts/auditoria/diagnostico_lote3.py',
    'scripts/auditoria/rastreabilidade_operacional.py',
    'scripts/auditoria/metadados_ibge_lote3.py',
    'scripts/auditoria/conciliar_fontes.py',
    'scripts/auditoria/executar_val01_leitura.py',
    'scripts/auditoria/obter_catalogo_ibge.py',
    'scripts/auditoria/val01_select.sql', 'src/ingestao/baixar.py',
]


def sha(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def texto(c: dict) -> str:
    s = c['source']
    return ''.join(s) if isinstance(s, list) else s


def git(*args: str, entrada: str | None = None) -> str:
    r = subprocess.run(['git', '--no-optional-locks', *args], cwd=RAIZ,
                       input=entrada, capture_output=True, text=True, encoding='utf-8')
    if r.returncode not in (0, 1):
        raise RuntimeError(r.stderr)
    return r.stdout


def validar_notebook(nome: str, referencia: Path | None) -> dict:
    atual = json.loads((RAIZ / nome).read_text(encoding='utf-8'))
    nbformat.validate(nbformat.from_dict(atual))
    codigos = [c for c in atual['cells'] if c['cell_type'] == 'code']
    for c in codigos:
        ast.parse(texto(c), filename=f'{nome}:{c["id"]}')
    png = [sha(base64.b64decode(o['data']['image/png']))
           for c in codigos for o in c.get('outputs', []) if 'image/png' in o.get('data', {})]
    estados = atual.get('metadata', {}).get('widgets', {}).get(STATE, {}).get('state', {})
    widgets = []
    for c in codigos:
        for j, o in enumerate(c.get('outputs', [])):
            if VIEW in o.get('data', {}):
                view = o['data'][VIEW]
                widgets.append({'celula': c['id'], 'output': j, 'contador': c['execution_count'],
                                'view': view, 'metadata_output': o.get('metadata', {}),
                                'estado_correspondente': view['model_id'] in estados})
    resultado = {
        'celulas': len(atual['cells']), 'python': len(codigos),
        'contadores': [c['execution_count'] for c in codigos],
        'json_nbformat_ast': 'aprovado', 'png_sha256': png,
        'outputs': sum(len(c.get('outputs', [])) for c in codigos),
        'mime': dict(Counter(k for c in codigos for o in c.get('outputs', []) for k in o.get('data', {}))),
        'metadata_widgets_presente': 'widgets' in atual.get('metadata', {}),
        'modelos_widget_com_estado': len(estados), 'widgets': widgets,
        'interacao_testada': False, 'comparacao_inicio_lote4': 'nao realizada',
    }
    if referencia is not None:
        antigo = json.loads((referencia / nome).read_text(encoding='utf-8'))
        assert atual['metadata'] == antigo['metadata'], nome
        assert [c for c in antigo['cells'] if c['cell_type'] == 'code'] == codigos, nome
        novos = {c['id']: c for c in atual['cells']}
        assert len(novos) == len(atual['cells']), 'IDs repetidos'
        for c in antigo['cells']:
            d = novos[c['id']]
            assert {k: v for k, v in c.items() if k != 'source'} == {k: v for k, v in d.items() if k != 'source'}
        resultado['comparacao_inicio_lote4'] = 'codigo_outputs_contadores_metadata_integralmente_iguais'
        resultado['markdown_alteradas'] = [c['id'] for c in antigo['cells']
                                            if c['cell_type'] == 'markdown' and c['source'] != novos[c['id']]['source']]
        resultado['markdown_adicionadas'] = [c['id'] for c in atual['cells'] if c['id'] not in {x['id'] for x in antigo['cells']}]
        assert all(c['cell_type'] == 'markdown' for c in atual['cells'] if c['id'] in resultado['markdown_adicionadas'])
    if nome == NOTEBOOKS[0]:
        assert len(codigos) == 15 and len(png) == 8
        assert resultado['contadores'] == list(range(1, 16))
        assert not widgets
        assert any(c['id'] == 'eda-qd01-codigo' for c in codigos)
    else:
        assert len(codigos) == 33 and len(widgets) == 5
        estatica = next(c for c in atual['cells'] if c['id'] == 'lstm-leitura-estatica-lote4')
        assert estatica['cell_type'] == 'markdown'
        # As duas tabelas centrais são cópias literais dos textos históricos.
        for cid in ['359e1bf4', '1e1816e5']:
            fonte = texto(next(c for c in atual['cells'] if c['id'] == cid))
            tabela = next(b for b in fonte.split('\n\n') if b.startswith('|'))
            assert tabela in texto(estatica)
    return resultado


def inventariar() -> dict:
    head = set(git('ls-tree', '-r', '--name-only', 'HEAD').splitlines())
    indice = set(git('ls-files').splitlines())
    papeis = {**EDA, **APOIO, **{p: 'Engenharia lotes anteriores; não é dependência da EDA/ML' for p in ENGENHARIA}}
    itens = {}
    for nome, papel in papeis.items():
        p = RAIZ / nome
        regra = git('check-ignore', '--no-index', '-v', '--', nome).strip()
        itens[nome] = {
            'papel': papel, 'dependencia_execucao_eda': nome in EDA or nome == NOTEBOOKS[0],
            'existe': p.is_file(), 'sha256': sha(p.read_bytes()) if p.is_file() else None,
            'bytes': p.stat().st_size if p.is_file() else None,
            'em_head': nome in head, 'no_indice': nome in indice, 'regra_ignore': regra or None,
            'status_git': git('status', '--short', '--', nome).rstrip(),
            'destinacao': 'versionar codigo/documento; dados agregados via excecao especifica ou pacote identificado' if not nome.endswith('.csv') else 'dados agregados: decidir entrega e preservar hash; nao publicar automaticamente',
        }
    obrigatorios = [p for p in EDA if p not in head]
    return {
        'gerado_utc': datetime.now(timezone.utc).isoformat(), 'head_local': git('rev-parse', 'HEAD').strip(),
        'remoto_verificado': False, 'clone_head_suficiente_para_eda': not obrigatorios,
        'dependencias_eda_fora_head': obrigatorios, 'arquivos': itens,
        'nao_incluir_no_pacote_academico_por_padrao': [
            '.env e credenciais', '.aws/', 'logs/ e runtime Jupyter',
            'exports Oracle e snapshots operacionais sem necessidade',
            'models/*.joblib sem vinculo com o experimento', 'backups locais integrais',
        ],
        'nota': 'Inventário local; presença em HEAD/índice e regra ignore são estados distintos. Nenhum staging/publicação realizado.',
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--referencia', type=Path)
    parser.add_argument('--saida', type=Path, help='Pasta para dois novos arquivos de evidências')
    args = parser.parse_args()
    if args.saida is not None and any((args.saida / n).exists() for n in ('validacao.json', 'inventario_entrega.json')):
        parser.error('Um arquivo de saída já existe; nenhuma evidência será sobrescrita.')
    resultado = {
        'gerado_utc': datetime.now(timezone.utc).isoformat(),
        'python_validador': platform.python_version(), 'nbformat': importlib.metadata.version('nbformat'),
        'celulas_executadas': 0, 'treinamentos': 0, 'inferencias': 0, 'conexoes_oracle': 0,
        'notebooks': {p: validar_notebook(p, args.referencia) for p in NOTEBOOKS},
    }
    inv = inventariar()
    faltam = [p for p, r in inv['arquivos'].items() if r['dependencia_execucao_eda'] and not r['existe']]
    assert not faltam, faltam
    resultado['dependencias_eda_locais_presentes'] = True
    manifesto = json.loads((RAIZ / 'data/qualidade_datasus/manifesto_qualidade.json').read_text(encoding='utf-8'))
    for nome, esperado in [
        ('data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv', manifesto['fonte']['sha256']),
        ('data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv', manifesto['derivado']['sha256']),
        ('scripts/qualidade_datasus_csv.py', manifesto['script_sha256']),
    ]:
        assert inv['arquivos'][nome]['sha256'] == esperado, nome
    resultado['hashes_manifesto_qualidade'] = 'aprovados'
    if args.saida is not None:
        args.saida.mkdir(parents=True, exist_ok=True)
        for nome, dados in [('validacao.json', resultado), ('inventario_entrega.json', inv)]:
            with (args.saida / nome).open('x', encoding='utf-8') as arq:
                arq.write(json.dumps(dados, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
