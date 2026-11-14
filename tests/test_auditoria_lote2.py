"""Segurança SELECT e conferência de evidências existentes, sem rede/Oracle."""
import hashlib
import json
from pathlib import Path
import unittest

import nbformat
import pandas as pd
from scripts.auditoria.executar_val01_leitura import consultas_val01,validar_select

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / 'data/auditoria_20261114_lote2'


class TestAuditoriaLote2(unittest.TestCase):
    def test_protocolo17_somente_leitura_e_funcoes_proibidas(self):
        d = consultas_val01((RAIZ/'scripts/auditoria/val01_select.sql').read_text(encoding='utf-8'))
        self.assertEqual(len(d),17)
        for sql in ['SELECT app.escrever() FROM dual','SELECT f_desconhecida() FROM dual',
                    'SELECT x FROM t FOR UPDATE','SELECT seq.NEXTVAL FROM dual',
                    'DELETE FROM t','SELECT x FROM t; DELETE FROM t']:
            with self.subTest(sql=sql),self.assertRaises(ValueError):validar_select(sql)

    def test_backups_e_preservacao_python_outputs_lstm(self):
        if not (PASTA/'manifesto_inicial.json').exists():
            self.skipTest('Requer arquivo local de evidências/backup deste lote; teste não cria backup retrospectivo')
        manifesto = json.loads((PASTA/'manifesto_inicial.json').read_text(encoding='utf-8'))
        for nome in ['01_crisp_dm_eda.ipynb','02_treinamento_lstm_auditoria.ipynb']:
            b = PASTA/'backups'/nome
            self.assertEqual(hashlib.sha256(b.read_bytes()).hexdigest(),manifesto['notebooks/'+nome]['sha256'])
            nb = nbformat.read(RAIZ/'notebooks'/nome,as_version=4); nbformat.validate(nb)
            antigo = nbformat.read(b,as_version=4)
            fontes = {c.id:c.source for c in antigo.cells if c.cell_type=='code'}
            self.assertTrue(all(next(c for c in nb.cells if c.id==id).source==s for id,s in fontes.items()))
            if nome.startswith('02'):
                self.assertEqual([c for c in antigo.cells if c.cell_type=='code'],[c for c in nb.cells if c.cell_type=='code'])

    def test_evidencias_oracle_sem_consulta_e_correspondencia_validada(self):
        if not (PASTA/'conciliacao_resumo.json').exists():self.skipTest('Requer evidência local de conciliação; não consulta banco')
        manifesto = json.loads((PASTA/'oracle_leitura/manifesto.json').read_text(encoding='utf-8'))
        self.assertEqual(manifesto['status'],'consultado')
        self.assertEqual(len(manifesto['consultas']),20)
        for c in manifesto['consultas']:
            arquivo = PASTA/'oracle_leitura'/c['arquivo']
            self.assertEqual(hashlib.sha256(arquivo.read_bytes()).hexdigest(),c['sha256'])
        pares = pd.read_csv(PASTA/'conciliacao_chaves.csv')
        self.assertFalse(pares.duplicated(['codigo_ibge7','mes_processamento']).any())
        self.assertEqual(pares.situacao_numerica.value_counts().to_dict(),{
            'Quantidades numericamente iguais':9112,'Ausência CSV / zero Oracle':3634,
            'Quantidades diferentes':1342,'Positivo CSV / zero Oracle':204,'Exclusivo Oracle':72})
        mapa = pd.read_csv(PASTA/'correspondencia_ibge.csv',dtype=str)
        self.assertEqual(len(mapa),399)
        self.assertTrue(mapa.codigo_ibge6.is_unique and mapa.codigo_ibge7.is_unique)


if __name__=='__main__':unittest.main()
