"""Adaptador de tratamento isolado, sem Oracle, configuração real ou escrita."""
from types import ModuleType
import sys
import unittest
from unittest.mock import Mock, patch

import pandas as pd

from src.tratamento import limpar
from src.tratamento.painel import PainelInvalidoError


CODIGOS = (4101002, 4102604)


def painel_sintetico():
    return pd.DataFrame([{
        "codigo_ibge": codigo, "municipio": "Município sintético", "ano_mes": mes,
        "atendimentos": quantidade, "lat": -25.0, "lon": -52.0,
        "populacao": 1000, "pct_idosos": 0.15, "fisioterapeutas": 1,
        "fisios_por_10k": 10.0, "simulado": 0,
    } for codigo in CODIGOS for mes, quantidade in (("2026-01", 0), ("2026-02", 12))])


def modulo(nome, **atributos):
    resultado = ModuleType(nome)
    for chave, valor in atributos.items():
        setattr(resultado, chave, valor)
    return resultado


class TestTratamentoSemEscrita(unittest.TestCase):
    def setUp(self):
        self.proibido = Mock(side_effect=AssertionError("Banco/configuração/escrita real proibidos"))
        self.modulos = {
            "src.db.conexao": modulo("src.db.conexao", conectar=self.proibido),
            "src.db.persistencia": modulo(
                "src.db.persistencia", ler_painel=self.proibido, registrar_log=self.proibido,
            ),
            "dotenv": modulo("dotenv", load_dotenv=self.proibido),
        }
        contexto = patch.dict(sys.modules, self.modulos)
        contexto.start()
        self.addCleanup(contexto.stop)
        self.addCleanup(self.proibido.assert_not_called)

    def test_painel_fornecido_prepara_sem_leitura_ou_log(self):
        entrada = painel_sintetico().iloc[::-1].copy()
        original = entrada.copy(deep=True)
        saida = limpar.executar(
            entrada, codigos_esperados=CODIGOS,
            competencias_esperadas=["2026-01", "2026-02"],
        )
        self.assertEqual(saida["atendimentos"].tolist(), [0, 12, 0, 12])
        self.assertEqual(saida["simulado"].tolist(), [False] * 4)
        self.assertTrue(saida.attrs["validacao_painel"]["valido"])
        pd.testing.assert_frame_equal(entrada, original)

    def test_leitor_injetado_e_chamado_uma_vez_sem_escrita(self):
        leitor = Mock(return_value=painel_sintetico())
        saida = limpar.executar(leitor=leitor, codigos_esperados=CODIGOS)
        leitor.assert_called_once_with()
        self.assertEqual(len(saida), 4)

    def test_caminho_legado_faz_apenas_leitura_simulada_sem_registrar_log(self):
        leitor = Mock(return_value=painel_sintetico())
        sys.modules["src.db.persistencia"].ler_painel = leitor
        saida = limpar.executar(codigos_esperados=CODIGOS)
        leitor.assert_called_once_with()
        self.assertEqual(len(saida), 4)

    def test_recorte_legado_insuficiente_bloqueia_por_competencia(self):
        recorte = modulo(
            "src.ingestao.recorte", CODIGOS_SUDOESTE=frozenset(CODIGOS),
            n_municipios_esperado=lambda: 399, recorte_atual=lambda: "parana",
        )
        with patch.dict(sys.modules, {"src.ingestao.recorte": recorte}):
            with self.assertRaises(PainelInvalidoError) as contexto:
                limpar.executar(painel_sintetico())
        cobertura = contexto.exception.relatorio["cobertura_por_competencia"]
        self.assertEqual(cobertura["2026-01"]["minimo_esperado"], 399)
        self.assertFalse(cobertura["2026-02"]["suficiente"])

    def test_sudoeste_legado_exige_identidade_apesar_de_contagem_igual(self):
        recorte = modulo(
            "src.ingestao.recorte", CODIGOS_SUDOESTE=frozenset(CODIGOS),
            n_municipios_esperado=lambda: 2, recorte_atual=lambda: "sudoeste",
        )
        entrada = painel_sintetico()
        entrada.loc[entrada["codigo_ibge"] == CODIGOS[1], "codigo_ibge"] = 4106902
        with patch.dict(sys.modules, {"src.ingestao.recorte": recorte}):
            with self.assertRaises(PainelInvalidoError) as contexto:
                limpar.executar(entrada)
        self.assertEqual(contexto.exception.relatorio["municipios_ausentes"], (CODIGOS[1],))
        self.assertEqual(contexto.exception.relatorio["municipios_fora_escopo"], (4106902,))

    def test_referencia_legada_e_resolvida_apos_leitura_carregar_configuracao(self):
        estado = {"recorte": "sudoeste"}
        recorte = modulo(
            "src.ingestao.recorte", CODIGOS_SUDOESTE=frozenset(CODIGOS),
            n_municipios_esperado=lambda: 399 if estado["recorte"] == "parana" else 2,
            recorte_atual=lambda: estado["recorte"],
        )

        def ler_com_configuracao_tardia():
            estado["recorte"] = "parana"  # Simula o efeito da carga, sem ler .env.
            return painel_sintetico()

        sys.modules["src.db.persistencia"].ler_painel = ler_com_configuracao_tardia
        with patch.dict(sys.modules, {"src.ingestao.recorte": recorte}):
            with self.assertRaises(PainelInvalidoError) as contexto:
                limpar.executar()
        self.assertEqual(
            contexto.exception.relatorio["cobertura_por_competencia"]["2026-01"]["minimo_esperado"], 399,
        )

    def test_valor_invalido_bloqueia_sem_correcao_ou_log(self):
        entrada = painel_sintetico()
        entrada.loc[0, "atendimentos"] = -1
        leitor = Mock(return_value=entrada)
        with self.assertRaises(PainelInvalidoError) as contexto:
            limpar.executar(leitor=leitor, minimo_municipios=2)
        self.assertEqual(contexto.exception.relatorio["ocorrencias"]["quantidades_invalidas"], (0,))
        self.assertEqual(entrada.loc[0, "atendimentos"], -1)

    def test_lacuna_bloqueia_painel_antes_dos_consumidores(self):
        entrada = painel_sintetico().drop(index=3)
        with self.assertRaises(PainelInvalidoError) as contexto:
            limpar.executar(entrada, codigos_esperados=CODIGOS)
        self.assertEqual(contexto.exception.relatorio["pares_ausentes"], {CODIGOS[1]: ("2026-02",)})

    def test_duas_fontes_sao_rejeitadas_sem_chamar_leitor(self):
        leitor = Mock()
        with self.assertRaises(ValueError):
            limpar.executar(painel_sintetico(), leitor=leitor, minimo_municipios=2)
        leitor.assert_not_called()


if __name__ == "__main__":
    unittest.main()
