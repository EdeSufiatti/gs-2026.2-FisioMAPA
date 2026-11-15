"""Semântica dos campos SIA e catálogo de mesorregiões, sem download nem Oracle."""
from collections import Counter
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

from src.ingestao import datasus_pr
from src.ingestao.mesorregioes_pr_map import CONTAGEM_POR_MESO, MESORREGIAO_POR_CODIGO
from src.ingestao.recorte import CODIGOS_SUDOESTE
from src.ingestao.sia_qualidade import SIAInvalidoError


class TestSemanticaCamposOficiais(unittest.TestCase):
    def agregar(self, registro, campos=None):
        tabela = MagicMock()
        tabela.field_names = campos or list(registro)
        tabela.__iter__.return_value = iter([registro])
        with patch.dict(sys.modules, {"dbfread": SimpleNamespace(DBF=Mock(return_value=tabela))}):
            return datasus_pr._agregar_sia_streaming(
                Path("arquivo_sintetico.dbf"), "PAPR2610.dbc", {"410690": 4106902, "411370": 4113700},
            )

    def registro(self, **alteracoes):
        return {"PA_PROC_ID": "0302050019", "PA_QTDAPR": 3, "PA_QTDPRO": 999,
                "PA_MUNPCN": "410690", "PA_UFMUN": "411370", "PA_CMP": "202610", **alteracoes}

    def test_producao_aprovada_e_residencia_prevalecem_sobre_outros_campos(self):
        resultado = self.agregar(self.registro())
        self.assertEqual(resultado[["codigo_ibge", "atendimentos"]].to_dict("records"), [
            {"codigo_ibge": 4106902, "atendimentos": 3},
        ])
        self.assertIn("qtd=PA_QTDAPR", resultado.iloc[0]["fonte"])
        self.assertIn("mun=PA_MUNPCN", resultado.iloc[0]["fonte"])

    def test_ausencia_de_quantidade_aprovada_nao_usa_apresentada(self):
        for valor in (None, "", "invalida", -1):
            with self.subTest(valor=valor), self.assertRaises(SIAInvalidoError):
                self.agregar(self.registro(PA_QTDAPR=valor))

    def test_ausencia_de_residencia_nao_usa_municipio_do_atendimento(self):
        for valor in (None, "", "invalido"):
            with self.subTest(valor=valor), self.assertRaises(SIAInvalidoError):
                self.agregar(self.registro(PA_MUNPCN=valor))

    def test_coluna_alternativa_nao_substitui_campo_essencial_ausente(self):
        registro = self.registro()
        for campo in ("PA_QTDAPR", "PA_MUNPCN"):
            with self.subTest(campo=campo), self.assertRaises(RuntimeError):
                self.agregar(registro, campos=[c for c in registro if c != campo])


class TestCatalogoMesorregioesIntegrado(unittest.TestCase):
    def test_catalogo_estatico_tem_399_codigos_e_contagens_internamente_consistentes(self):
        self.assertEqual(len(MESORREGIAO_POR_CODIGO), 399)
        self.assertEqual(Counter(MESORREGIAO_POR_CODIGO.values()), CONTAGEM_POR_MESO)
        self.assertTrue(all(str(codigo).startswith("41") and len(str(codigo)) == 7
                            for codigo in MESORREGIAO_POR_CODIGO))

    def test_sudoeste_preserva_catalogo_auditado_de_37_municipios(self):
        sudoeste = {codigo for codigo, meso in MESORREGIAO_POR_CODIGO.items()
                    if meso == "Sudoeste Paranaense"}
        self.assertEqual(sudoeste, CODIGOS_SUDOESTE)
        self.assertEqual(len(sudoeste), 37)


if __name__ == "__main__":
    unittest.main()
