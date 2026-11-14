"""Integração CNES/IBGE/persistência com rede, disco e Oracle substituídos."""
from contextlib import ExitStack
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import numpy as np
import pandas as pd
from src.ingestao import datasus_pr,http_ibge


class TestAusenciasCNES(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_integracao_ingestao36 import TestLoteSintetico36Meses
        TestLoteSintetico36Meses.setUpClass()
        cls.baixar = TestLoteSintetico36Meses.baixar

    def enriquecer(self,contagem,populacao=None):
        cadastro = pd.DataFrame({'codigo_ibge':[4106902,4113700], 'populacao':populacao or [1000,2000],
            'fonte':['IBGE teste']*2,'fisioterapeutas':[99,99],'fisios_por_10k':[99,99]})
        with ExitStack() as stack:
            stack.enter_context(patch.object(self.baixar,'aguardar_espaco'))
            stack.enter_context(patch.object(self.baixar,'limpar_lixo_reabmap'))
            stack.enter_context(patch.object(self.baixar,'melhor_temp_dir',return_value=Path('.')))
            stack.enter_context(patch.object(self.baixar,'baixar_cnes_fisioterapeutas',return_value=contagem))
            return self.baixar._enriquecer_cnes(cadastro)

    def test_sem_correspondencia_preserva_ausencia_e_zero_explicito(self):
        for valor in [0,2]:
            s = pd.Series({4106902:valor},name='fisioterapeutas')
            d = self.enriquecer(s)
            self.assertEqual(d.loc[0,'fisioterapeutas'],valor)
            self.assertEqual(d.loc[0,'fisios_por_10k'],valor*10)
            self.assertTrue(pd.isna(d.loc[1,'fisioterapeutas']))
            self.assertTrue(pd.isna(d.loc[1,'fisios_por_10k']))

    def test_populacao_invalida_nao_gera_taxa(self):
        for pop in [0,-1,np.nan,np.inf]:
            with self.subTest(pop=pop):
                d = self.enriquecer(pd.Series({4106902:2},name='fisioterapeutas'),[pop,2000])
                self.assertTrue(pd.isna(d.loc[0,'fisios_por_10k']))

    def test_estoque_duplicado_ou_invalido_bloqueia(self):
        for s in [pd.Series([1,2],index=[4106902,4106902],name='fisioterapeutas'),
                  pd.Series({4106902:-1},name='fisioterapeutas'),
                  pd.Series({4106902:1.5},name='fisioterapeutas')]:
            with self.subTest(serie=s.to_dict()),self.assertRaises(ValueError): self.enriquecer(s)

    def test_cadastro_ibge_nao_inventa_estoque(self):
        base = pd.DataFrame({'codigo_ibge':[4106902], 'municipio':['Teste']})
        with patch.object(http_ibge,'_recorte_nacional',return_value=True), \
             patch.object(http_ibge,'municipios_pr',return_value=base), \
             patch.object(http_ibge,'populacao_estimada',return_value=(pd.DataFrame({'codigo_ibge':[4106902],'populacao':[1000]}),'2026')), \
             patch.object(http_ibge,'percentual_idosos_censo',return_value=pd.DataFrame({'codigo_ibge':[4106902],'pct_idosos':[0.2]})), \
             patch.object(http_ibge,'coordenadas_municipios',return_value=pd.DataFrame({'codigo_ibge':[4106902],'lat':[-25.0],'lon':[-49.0]})):
            d = http_ibge.cadastro_oficial()
        self.assertTrue(d.fisioterapeutas.isna().all())
        self.assertTrue(d.fisios_por_10k.isna().all())

    def test_bind_nulo_versus_zero_somente_conexao_falsa(self):
        proibido = Mock(side_effect=AssertionError('Oracle real proibido'))
        conn = MagicMock()
        conectar = Mock(return_value=conn)
        raiz = Path(__file__).resolve().parents[1]
        with patch.dict(sys.modules,{'src.db.conexao':SimpleNamespace(conectar=conectar),
                                    'src.db.criar_schema':SimpleNamespace(garantir_schema=Mock()),
                                    'oracledb':SimpleNamespace(connect=proibido)}):
            spec = importlib.util.spec_from_file_location('_persistencia_cnes_teste',raiz/'src/db/persistencia.py')
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            mod.gravar_municipios(pd.DataFrame({'codigo_ibge':[4106902,4113700],'municipio':['A','B'],
                                               'fisioterapeutas':[pd.NA,0],'fisios_por_10k':[pd.NA,0]}))
        binds = conn.__enter__.return_value.cursor.return_value.__enter__.return_value.executemany.call_args.args[1]
        self.assertIsNone(binds[0]['fisioterapeutas'])
        self.assertIsNone(binds[0]['fisios_por_10k'])
        self.assertEqual(binds[1]['fisioterapeutas'],0)
        proibido.assert_not_called()

    def test_falha_de_uf_nao_publica_consolidacao_parcial(self):
        for etapa in ['listar','processar']:
            with self.subTest(etapa=etapa),ExitStack() as stack:
                stack.enter_context(patch('src.ingestao.recorte.recorte_atual',return_value='brasil'))
                stack.enter_context(patch.object(datasus_pr,'UFS_SIGLA',['PR','SC']))
                stack.enter_context(patch.object(datasus_pr,'_listar',side_effect=([['PFPR2601.dbc'],OSError('falha teste')] if etapa=='listar' else [['PFPR2601.dbc'],['PFSC2601.dbc']])))
                stack.enter_context(patch.object(datasus_pr,'processar_cnes_arquivo',side_effect=[pd.Series({4106902:2}),OSError('falha teste')]))
                with self.assertRaises(RuntimeError): datasus_pr.baixar_cnes_fisioterapeutas([4106902,4205407])

    def test_catalogo_ibge_nao_colide_nem_trunca(self):
        for codigos in [[4106902,4106902],[4106902,4106903],[410690],[4106902.5]]:
            with self.subTest(codigos=codigos),self.assertRaises(ValueError): datasus_pr.mapa_ibge6_para_7(codigos)

    def censo(self,faixas,total='1000'):
        def bloco(chave,valor):
            return {'classificacoes':[{'id':'287','categoria':{chave:'teste'}},
                                     {'id':'2','categoria':{'6794':'Total'}},
                                     {'id':'286','categoria':{'113635':'Total'}}],
                    'series':[{'localidade':{'id':'4106902'},'serie':{'2022':valor}}]}
        blocos=[bloco('100362',total)]+[bloco(k,v) for k,v in faixas.items()]
        with patch.object(http_ibge,'_ufs',return_value=[41]), \
             patch.object(http_ibge,'_get_json',return_value=[{'id':'93','unidade':'Pessoas','resultados':blocos}]):
            return http_ibge.percentual_idosos_censo()

    def test_censo_faixa_ausente_nao_vira_zero_ou_proporcao_parcial(self):
        completas={k:'1' for k in http_ibge.IDADES_60MAIS.split(',')}
        self.assertEqual(self.censo(completas).pct_idosos.item(),0.009)
        for incompletas in [{},{**completas,'93095':'-'},{k:v for k,v in completas.items() if k!='93095'}]:
            with self.subTest(faixas=incompletas):
                self.assertTrue(pd.isna(self.censo(incompletas).pct_idosos.item()))
        self.assertEqual(self.censo({k:'0' for k in completas}).pct_idosos.item(),0.0)

    def test_censo_valor_invalido_ou_soma_superior_total_bloqueia(self):
        for valor in ['-1','inf','1.5']:
            with self.subTest(valor=valor),self.assertRaises(ValueError):self.censo({'93095':valor})
        with self.assertRaises(ValueError):self.censo({k:'200' for k in http_ibge.IDADES_60MAIS.split(',')})


if __name__ == '__main__': unittest.main()
