"""Regressões locais IBGE e baseline; Oracle/rede integralmente substituídos."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,MagicMock,patch

import numpy as np
import pandas as pd
from src.ingestao import http_ibge
from scripts.auditoria.rastreabilidade_operacional import validar_manifesto_rodada
from scripts.auditoria.diagnostico_lote3 import diagnosticar

RAIZ=Path(__file__).resolve().parents[1]


class TestIBGECenso2022(unittest.TestCase):
    def resposta(self):
        def bloco(k,v):return {'classificacoes':[
            {'id':'287','categoria':{k:'idade'}},{'id':'2','categoria':{'6794':'Total'}},
            {'id':'286','categoria':{'113635':'Total'}}],
            'series':[{'localidade':{'id':'4106902'},'serie':{'2022':v}}]}
        return [{'id':'93','unidade':'Pessoas','resultados':
            [bloco('100362','1000')]+[bloco(k,'10') for k in http_ibge.IDADES_60MAIS.split(',')]}]

    def calcular(self,dados):
        with patch.object(http_ibge,'_ufs',return_value=[41]),patch.object(http_ibge,'_get_json',return_value=dados):
            return http_ibge.percentual_idosos_censo()

    def test_completo_denominador_mesmo_censo(self):
        self.assertEqual(self.calcular(self.resposta()).pct_idosos.item(),0.09)

    def test_nove_zeros_observados_validos(self):
        r=self.resposta()
        for b in r[0]['resultados'][1:]:b['series'][0]['serie']['2022']='0'
        self.assertEqual(self.calcular(r).pct_idosos.item(),0)

    def test_incompleto_nao_calcula_proporcao_parcial(self):
        r=self.resposta();r[0]['resultados'].pop()
        self.assertTrue(pd.isna(self.calcular(r).pct_idosos.item()))

    def test_ausencias_reconhecidas_e_resposta_vazia(self):
        for ausente in [None,'','...','..','X','x']:
            r=self.resposta();r[0]['resultados'][1]['series'][0]['serie']['2022']=ausente
            with self.subTest(ausente=ausente):self.assertTrue(pd.isna(self.calcular(r).pct_idosos.item()))
        r=self.resposta();r[0]['resultados']=[]
        self.assertTrue(self.calcular(r).empty)

    def test_total_ausente_zero_invalido(self):
        for ausente in [None,'','...','..','X','x','-','0']:
            r=self.resposta();r[0]['resultados'][0]['series'][0]['serie']['2022']=ausente
            with self.subTest(ausente=ausente):self.assertTrue(self.calcular(r).empty)
        for invalido in ['-1','NaN','inf','1.5','valor_desconhecido']:
            r=self.resposta();r[0]['resultados'][0]['series'][0]['serie']['2022']=invalido
            with self.subTest(invalido=invalido),self.assertRaises(ValueError):self.calcular(r)

    def test_total_e_faixa_duplicados_inclusive_ausentes(self):
        for i in [0,1]:
            for valor in ['10',None]:
                r=self.resposta();b=deepcopy(r[0]['resultados'][i]);b['series'][0]['serie']['2022']=valor
                r[0]['resultados'].append(b)
                with self.subTest(i=i,valor=valor),self.assertRaises(ValueError):self.calcular(r)

    def test_periodo_variavel_unidade_e_classificacoes_incompativeis(self):
        variantes=[]
        r=self.resposta();r[0]['id']='1000093';variantes.append(r)
        r=self.resposta();r[0]['unidade']='%';variantes.append(r)
        r=self.resposta();r[0]['resultados'][1]['series'][0]['serie']={'2023':'10'};variantes.append(r)
        r=self.resposta();r[0]['resultados'][1]['classificacoes'][1]['categoria']={'4':'Homens'};variantes.append(r)
        r=self.resposta();r[0]['resultados'][1]['classificacoes'][2]['categoria']={'outro':'subconjunto'};variantes.append(r)
        r=self.resposta();r[0]['resultados'][1]['classificacoes'].pop();variantes.append(r)
        for r in variantes:
            with self.subTest(resposta=r),self.assertRaises(ValueError):self.calcular(r)

    def test_referencia_oficial_obtida_sem_nova_rede(self):
        p=RAIZ/'data/auditoria_20261114_lote3/ibge_9514_metadados.json'
        if not p.exists():self.skipTest('Metadados oficiais de auditoria locais indisponíveis')
        meta=json.loads(p.read_bytes())
        self.assertEqual(meta['periodicidade']['inicio'],2022)
        self.assertEqual(meta['periodicidade']['fim'],2022)
        categorias={str(c['id']):{str(x['id']):x['nome'] for x in c['categorias']} for c in meta['classificacoes']}
        self.assertEqual(categorias['2']['6794'],'Total')
        self.assertEqual(categorias['286']['113635'],'Total')
        self.assertTrue(set(http_ibge.IDADES_60MAIS.split(',')) <= set(categorias['287']))
        real=json.loads((p.parent/'ibge_9514_exemplo_curitiba.json').read_bytes())
        self.assertTrue(0<self.calcular(real).pct_idosos.item()<1)


class TestPersistenciaBaseline(unittest.TestCase):
    def setUp(self):
        self.conexao=MagicMock();self.conectar=Mock(return_value=self.conexao)
        proibido=Mock(side_effect=AssertionError('Oracle/configuração reais proibidos'))
        self.stack=patch.dict(sys.modules,{'src.db.conexao':SimpleNamespace(conectar=self.conectar),
            'src.db.criar_schema':SimpleNamespace(garantir_schema=proibido),
            'oracledb':SimpleNamespace(connect=proibido)})
        self.stack.start();self.addCleanup(self.stack.stop)
        spec=importlib.util.spec_from_file_location('_persistencia_lote3_falsa',RAIZ/'src/db/persistencia.py')
        self.mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.mod)

    def dados(self,baseline=0,principal=12):
        return pd.DataFrame([{'codigo_ibge':4106902,'municipio':'Teste','ano_mes':'2026-09',
                              'previsto':principal,'previsto_baseline':baseline,'simulado':False}])

    def binds(self):
        return self.conexao.__enter__.return_value.cursor.return_value.__enter__.return_value.executemany.call_args.args[1]

    def test_baseline_zero_principal_positivo_e_inverso(self):
        for baseline,principal in [(0,12),(12,0),(0,0)]:
            self.mod.gravar_predicoes(self.dados(baseline,principal))
            self.assertEqual(self.binds()[0][3:5],[float(principal),float(baseline)])

    def test_baseline_ausente_e_coluna_opcional_permanecem_null(self):
        for valor in [None,pd.NA,np.nan]:
            self.mod.gravar_predicoes(self.dados(valor));self.assertIsNone(self.binds()[0][4])
        self.mod.gravar_predicoes(self.dados().drop(columns='previsto_baseline'))
        self.assertIsNone(self.binds()[0][4])

    def test_baseline_invalido_nao_conecta_nem_apaga(self):
        for valor in [-1,np.inf,-np.inf,'', '3',True,[1]]:
            with self.subTest(valor=valor),self.assertRaises(ValueError):self.mod.gravar_predicoes(self.dados(valor))
        self.conectar.assert_not_called()

    def test_principal_ausente_invalido_nao_usa_baseline(self):
        for valor in [None,pd.NA,np.nan,-1,np.inf,'2',True]:
            with self.subTest(valor=valor),self.assertRaises(ValueError):self.mod.gravar_predicoes(self.dados(10,valor))
        self.conectar.assert_not_called()

    def test_ultima_linha_invalida_bloqueia_lote_inteiro(self):
        lote=pd.concat([self.dados(),self.dados(-1)],ignore_index=True)
        with self.assertRaises(ValueError):self.mod.gravar_predicoes(lote)
        self.conectar.assert_not_called()

    def test_lote_vazio_nao_apaga_previsoes(self):
        self.assertEqual(self.mod.gravar_predicoes(pd.DataFrame()),0)
        self.conectar.assert_not_called()


class TestContratoRastreabilidade(unittest.TestCase):
    def manifesto(self):
        h='a'*64
        return {'versao_contrato':'fisiomapa-rodada-v1','rodada_id':'fixture_sintetica',
            'gerado_em':'2026-11-14T10:00:00-03:00',
            'fonte':{'origem':'fixture sintética','versao':'v1','painel_sha256':h,'codigo_sha256':h},
            'modelos':{'mm':{'familia':'media_movel','versao':'v1','parametros':{'janela':3},
                'transformacoes':[],'inicio':'2025-01','fim':'2026-05','coorte_treino_sha256':h}},
            'avaliacao':{'inicio':'2026-06','fim':'2026-08','coorte_sha256':h,'alvos_sha256':h,
                'n_alvos':3,'unidade':'procedimentos','metricas':[{'modelo_id':'mm','coorte_sha256':h,
                'alvos_sha256':h,'n_alvos':3,'unidade':'procedimentos','mae':1.0}]},
            'previsoes':{'inicio':'2026-09','fim':'2026-11','n_municipios':1,'n_linhas':3,
                'coorte_sha256':h,'sha256':h,'modelo_id':'mm'},
            'indice':{'sha256':h,'previsoes_sha256':h,'coorte_sha256':h,'formula_versao':'fixture'}}

    def test_fixture_completa_valida_sem_certificar_origem_ou_execucao(self):
        r=validar_manifesto_rodada(self.manifesto())
        self.assertTrue(r['estrutura_e_declaracoes_validas'],r)
        self.assertFalse(r['execucao_comprovada']);self.assertFalse(r['procedencia_oficial_certificada'])

    def test_artefato_metricas_legado_nao_fabrica_rodada(self):
        legado=json.loads((RAIZ/'models/metricas.json').read_text(encoding='utf-8'))
        self.assertFalse(validar_manifesto_rodada(legado)['estrutura_e_declaracoes_validas'])

    def test_coorte_alvos_e_indice_divergentes_rejeitados(self):
        for campo in ['coorte_sha256','alvos_sha256','n_alvos']:
            m=self.manifesto();m['avaliacao']['metricas'][0][campo]='incompatível'
            self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])
        m=self.manifesto();m['indice']['previsoes_sha256']='b'*64
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])

    def test_datas_metricas_e_hash_invalidos(self):
        for valor in [np.nan,np.inf,-1]:
            m=self.manifesto();m['avaliacao']['metricas'][0]['mae']=valor
            self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])
        m=self.manifesto();m['gerado_em']='2026-11-14T10:00:00'
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])
        m=self.manifesto();m['modelos']['mm']['fim']='2026-06'
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])
        m=self.manifesto();m['fonte']['painel_sha256']='abc'
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])

    def test_modelo_aprendido_sem_pesos_scaler_e_api_divergente(self):
        m=self.manifesto();m['modelos']['mm']['familia']='ridge'
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])
        m=self.manifesto();m['api']={'rodada_id':'outra','indice_sha256':'a'*64,'resposta_sha256':'a'*64}
        self.assertFalse(validar_manifesto_rodada(m)['estrutura_e_declaracoes_validas'])


class TestDiagnosticoEvidencias(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=RAIZ/'data/auditoria_20261114_lote2'
        if not (p/'conciliacao_chaves.csv').exists():raise unittest.SkipTest('Requer evidências locais, sem novo SELECT')
        cls.pares=pd.read_csv(p/'conciliacao_chaves.csv',dtype={'codigo_ibge7':str})
        cls.mapa=pd.read_csv(p/'correspondencia_ibge.csv',dtype={'codigo_ibge7':str})
        cls.resultado=diagnosticar(cls.pares,cls.mapa)

    def test_reconciliacao_dos_1546_pares_e_acumulados(self):
        base,mes,mun,reg,periodos,exemplos,r=self.resultado
        self.assertEqual((r['pares_divergentes'],r['municipios_divergentes'],r['diferenca_total']),(1546,235,18679))
        self.assertEqual(r['oracle_maior'],0)
        for t in [mes,mun,reg]:self.assertEqual(t.diferenca.sum(),18679)
        self.assertEqual(periodos.total_csv.tolist(),[1204439,1170586])
        self.assertEqual(periodos.diferenca.tolist(),[2900,1865])

    def test_base_zero_indefinida_e_ausencias_nao_imputadas(self):
        base=self.resultado[0]
        zeros=base[base.atendimentos.eq(0)]
        self.assertEqual(len(zeros),204)
        self.assertTrue(zeros.diferenca_pct_base_oracle.isna().all())
        self.assertTrue(zeros.diferenca_pct_base_csv.eq(100).all())
        self.assertEqual(len(base),10658)
        self.assertFalse(base.qtd_aprovada.isna().any())

    def test_duplicata_de_chave_bloqueia_diagnostico(self):
        with self.assertRaises(ValueError):diagnosticar(pd.concat([self.pares,self.pares.iloc[:1]]),self.mapa)


if __name__=='__main__':unittest.main()
