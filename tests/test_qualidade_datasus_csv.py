"""Testes exclusivos da camada CSV: sem ingestão, rede, Oracle ou treinamento."""
import copy
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import qualidade_datasus_csv as qualidade


def registro(mes="2026-01", quantidade="1", codigo="410010"):
    return dict(zip(qualidade.CAMPOS_ORIGINAIS, (
        codigo, "MUNICIPIO TESTE", mes, quantidade, "0302",
        "sem_valor_exibido_tabnet" if quantidade == "" else "observado",
    )))


class TestSemanticaQualidade(unittest.TestCase):
    def test_ausente_zero_positivo_preservados_como_texto(self):
        linhas = [registro("2026-01", "0007"), registro("2026-02", "0"), registro("2026-03", "")]
        antes = copy.deepcopy(linhas)
        derivado, _ = qualidade.construir_camada(linhas)
        self.assertEqual(linhas, antes)
        self.assertEqual([r["disponibilidade_valor"] for r in derivado],
                         ["positivo_observado", "zero_observado", "ausente"])
        self.assertEqual([r["valor_disponivel"] for r in derivado], ["1", "1", "0"])
        self.assertEqual([r["qtd_aprovada"] for r in derivado], ["0007", "0", ""])
        self.assertTrue(all(r["codigo_ibge6"] == "410010" for r in derivado))

    def test_inconsistencias_bloqueiam_sem_correcao_silenciosa(self):
        alteracoes = [
            {"codigo_ibge6": "4100103"}, {"codigo_ibge6": "x410010"},
            {"mes_processamento": "2026-13"}, {"mes_processamento": "2026-1"},
            {"qtd_aprovada": "-1"}, {"qtd_aprovada": "1.5"}, {"qtd_aprovada": "NaN"},
            {"qtd_aprovada": " "}, {"qtd_aprovada": None}, {"qtd_aprovada": ""},
            {"subgrupo_sigtap": "302"}, {"status_dado": "desconhecido"}, {"extra": "x"},
        ]
        for alteracao in alteracoes:
            with self.subTest(alteracao=alteracao):
                linha = registro()
                linha.update(alteracao)
                with self.assertRaises(ValueError):
                    qualidade.validar_registros([linha])
        with self.assertRaises(ValueError):
            qualidade.validar_registros([registro(), registro()])
        outra = registro("2026-02")
        outra["municipio"] = "NOME DIVERGENTE"
        with self.assertRaises(ValueError):
            qualidade.validar_registros([registro(), outra])

    def test_comparacao_nao_atravessa_lacuna_ou_valor_ausente(self):
        derivado, _ = qualidade.construir_camada([
            registro("2025-12", "10"), registro("2026-01", ""),
            registro("2026-02", "2"), registro("2026-04", "20"),
        ])
        self.assertEqual(derivado[2]["mes_anterior_calendario"], "2026-01")
        self.assertEqual(derivado[2]["comparabilidade_mes_anterior"], "valor_ausente_no_par")
        self.assertEqual(derivado[3]["comparabilidade_mes_anterior"], "sem_registro_mes_anterior")
        self.assertTrue(all(r["variacao_percentual_mes_anterior"] == "" for r in derivado))

    def test_percentual_base_zero_e_limiar_inclusivo(self):
        for anterior, atual, diferenca, percentual, mudanca in (
            ("0", "0", "0", "", "nao_avaliavel"),
            ("0", "10", "10", "", "nao_avaliavel"),
            ("10", "0", "-10", "-100.000000", "queda"),
            ("10", "5", "-5", "-50.000000", "queda"),
            ("10", "15", "5", "50.000000", "aumento"),
            ("10", "14", "4", "40.000000", "nao"),
        ):
            with self.subTest(anterior=anterior, atual=atual):
                r = qualidade.comparar_valores(anterior, atual)
                self.assertEqual(r["diferenca_absoluta_mes_anterior"], diferenca)
                self.assertEqual(r["variacao_percentual_mes_anterior"], percentual)
                self.assertEqual(r["mudanca_expressiva_50pct"], mudanca)

    def test_grupo_mensal_comum_nao_confunde_mudanca_de_cobertura(self):
        linhas = [registro("2026-01", "100", "410010"), registro("2026-02", "50", "410010"),
                  registro("2026-01", "1000", "410020"), registro("2026-02", "", "410020")]
        _, resumo = qualidade.construir_camada(linhas)
        comparacao = resumo["comparacoes_mensais_grupo_comum"][0]
        self.assertEqual(comparacao["municipios_comuns_observados"], 1)
        self.assertEqual(comparacao["soma_anterior_grupo_comum"], 100)
        self.assertEqual(comparacao["soma_atual_grupo_comum"], 50)
        self.assertEqual(comparacao["variacao_percentual_grupo_comum"], "-50.000000")
        self.assertEqual(comparacao["municipios_observados_so_anterior"], 1)

    def test_selecao_oito_janelas_e_corte_abril_sem_contar_alvos_teste(self):
        meses = qualidade.meses_entre("2025-04", "2026-07")
        oito = [registro(m) for m in meses]
        sete = [registro(m, codigo="410020") for m in meses[1:]]
        s = qualidade.selecionar_municipios(oito + sete)
        self.assertEqual(s["410010"]["janelas_historicas_ate_2026_04"], 8)
        self.assertTrue(s["410010"]["elegivel"])
        self.assertEqual(s["410020"]["janelas_historicas_ate_2026_04"], 7)
        self.assertFalse(s["410020"]["elegivel"])
        zero = [registro(m, "0" if m == "2025-10" else "1") for m in meses]
        self.assertTrue(qualidade.selecionar_municipios(zero)["410010"]["elegivel"])

    def test_teste_incompleto_nao_se_torna_elegivel_por_historico_longo(self):
        linhas = [registro(m, "" if m == "2026-03" else "1") for m in qualidade.MESES]
        s = qualidade.selecionar_municipios(linhas)["410010"]
        self.assertGreaterEqual(s["janelas_historicas_ate_2026_04"], 8)
        self.assertTrue(s["alvos_teste_completos"])
        self.assertFalse(s["janela_teste_completa"])
        self.assertFalse(s["elegivel"])


class TestReferenciaEArtefatos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonte = qualidade.RAIZ / qualidade.FONTE
        cls.registros, cls.bruto = qualidade.carregar_referencia(cls.fonte)
        cls.derivado, cls.resumo = qualidade.construir_camada(cls.registros)

    def test_dimensoes_hash_ausencias_e_quantidades(self):
        inventario = self.resumo["inventario"]
        self.assertEqual(len(self.bruto), 720910)
        self.assertEqual(qualidade.sha256(self.bruto), qualidade.SHA256_ESPERADO)
        self.assertEqual(inventario["registros"], 14292)
        self.assertEqual(inventario["municipios"], 397)
        self.assertEqual(inventario["meses"], qualidade.MESES)
        self.assertEqual(inventario["ausencias"], 3634)
        self.assertEqual(inventario["zeros_observados"], 0)
        self.assertEqual(inventario["positivos_observados"], 10658)
        self.assertEqual(inventario["soma_quantidades_observadas"], 7335994)
        self.assertEqual(self.fonte.read_bytes(), self.bruto)

    def test_todos_campos_originais_e_ordem_no_csv_serializado(self):
        bruto = qualidade.serializar_csv(self.derivado)
        lidos = list(csv.DictReader(io.StringIO(bruto.decode("utf-8")), delimiter=";"))
        self.assertEqual(len(lidos), 14292)
        self.assertEqual([{c: r[c] for c in qualidade.CAMPOS_ORIGINAIS} for r in lidos], self.registros)
        self.assertEqual(len({r["codigo_ibge6"] for r in lidos}), 397)
        self.assertEqual(sorted({r["mes_processamento"] for r in lidos}), qualidade.MESES)
        self.assertEqual(sum(r["qtd_aprovada"] == "" for r in lidos), 3634)
        self.assertTrue(all(r["fonte_sha256"] == qualidade.SHA256_ESPERADO for r in lidos))

    def test_selecao_principal_e_pendencias_temporais_territoriais(self):
        s = self.resumo["selecao_experimento_principal"]
        self.assertEqual(len(s["meses"]), 35)
        self.assertEqual(s["alvos_teste_completos"], 252)
        self.assertEqual(s["janela_teste_completa"], 215)
        self.assertEqual(s["municipios_elegiveis"], 197)
        self.assertEqual(s["janelas_historicas_dos_elegiveis"], 4622)
        self.assertEqual(s["sha256_codigos_ordenados_separados_virgula"],
                         "c7589dab3bc896459a3b25cf41b2fd0852dd26321a3f84b7db441061214fcc29")
        agosto = [r for r in self.derivado if r["mes_processamento"] == "2026-08"]
        self.assertEqual(len(agosto), 397)
        self.assertTrue(all(r["periodo_modelagem_original"] == "0" and
                            r["adequacao_temporal_modelagem"] == "pendente_verificacao_agosto_2026"
                            for r in agosto))
        codigos = {r["codigo_ibge6"] for r in self.derivado}
        self.assertFalse({"410810", "412210"} & codigos)

    def test_agosto_comparavel_apenas_no_grupo_comum(self):
        agosto = self.resumo["comparacoes_mensais_grupo_comum"][-1]
        self.assertEqual(agosto["municipios_comuns_observados"], 260)
        self.assertEqual(agosto["soma_anterior_grupo_comum"], 205741)
        self.assertEqual(agosto["soma_atual_grupo_comum"], 87498)
        self.assertEqual(agosto["municipios_observados_so_anterior"], 46)
        self.assertEqual(agosto["municipios_observados_so_atual"], 39)

    def test_saidas_reproduziveis_e_recusa_de_sobrescrita(self):
        with tempfile.TemporaryDirectory() as temporario:
            a, b = Path(temporario) / "a", Path(temporario) / "b"
            qualidade.executar(self.fonte, a)
            qualidade.executar(self.fonte, b)
            for nome in (qualidade.NOME_CSV, qualidade.NOME_MANIFESTO):
                self.assertEqual((a / nome).read_bytes(), (b / nome).read_bytes())
            manifesto = json.loads((a / qualidade.NOME_MANIFESTO).read_text(encoding="utf-8"))
            self.assertEqual(manifesto["derivado"]["sha256"], qualidade.sha256((a / qualidade.NOME_CSV).read_bytes()))
            antes = {p.name: p.read_bytes() for p in a.iterdir()}
            with self.assertRaises(FileExistsError):
                qualidade.executar(self.fonte, a)
            self.assertEqual({p.name: p.read_bytes() for p in a.iterdir()}, antes)
            self.assertEqual(self.fonte.read_bytes(), self.bruto)

    def test_fonte_divergente_interrompe_antes_de_criar_saida(self):
        with tempfile.TemporaryDirectory() as temporario:
            fonte, destino = Path(temporario) / "alterada.csv", Path(temporario) / "nao_criado"
            alterado = self.bruto.replace(b";4;0302;", b";5;0302;", 1)
            self.assertNotEqual(alterado, self.bruto)
            fonte.write_bytes(alterado)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                qualidade.executar(fonte, destino)
            self.assertFalse(destino.exists())
            self.assertEqual(fonte.read_bytes(), alterado)

    def test_cli_fora_da_raiz_e_validacao_sem_escrita(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario) / "nao_criado"
            processo = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(qualidade.RAIZ / "scripts/qualidade_datasus_csv.py"),
                 "--validar-apenas", "--saida", str(destino)],
                cwd=temporario, capture_output=True, text=True, encoding="utf-8", check=True,
            )
            self.assertEqual(json.loads(processo.stdout)["registros"], 14292)
            self.assertFalse(destino.exists())
            self.assertEqual(self.fonte.read_bytes(), self.bruto)


if __name__ == "__main__":
    unittest.main()
