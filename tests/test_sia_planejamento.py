"""Testes locais com agregados/listagens sinteticos, sem acesso a servicos."""

import unittest

import pandas as pd

from src.ingestao.sia_planejamento import (
    IntegridadeTemporalSIAError,
    SobreposicaoSIAError,
    completar_grade_sia,
    planejar_arquivos_sia,
)


class TestEscopoReprocessamentoSIA(unittest.TestCase):
    nomes = ["PAPR2501.dbc", "PAPR2601.dbc", "PAPR2602a.dbc", "PAPR2602b.dbc"]

    def planejar(self, meses, **opcoes):
        return planejar_arquivos_sia(
            self.nomes, 2, competencias_processar=meses,
            justificativa_escopo="Auditoria direcionada e documentada", **opcoes,
        )

    def test_alcanca_mes_antigo_sem_baixar_meses_nao_solicitados(self):
        plano = self.planejar(["2025-01"], limite_arquivos=1)
        self.assertEqual(plano.arquivos, {"2025-01": "PAPR2501.dbc"})
        self.assertEqual(plano.auditoria_temporal["arquivos_planejados"], 1)
        self.assertEqual(plano.auditoria_temporal["atualidade_oficial"], "nao_verificada")
        self.assertEqual(plano.auditoria_temporal["apto_treinamento"], "nao_avaliado")
        self.assertEqual(plano.auditoria_temporal["competencias_fora_escopo"], ("2026-01", "2026-02"))
        self.assertEqual(plano.auditoria_temporal["ambiguidades_fora_escopo"], {
            "2026-02": ("PAPR2602a.dbc", "PAPR2602b.dbc"),
        })

    def test_meses_explicitos_nao_contiguos_nao_fingem_serie_continua(self):
        plano = self.planejar(["2025-01", "2026-01"], limite_arquivos=2)
        self.assertEqual(set(plano.arquivos), {"2025-01", "2026-01"})
        self.assertEqual(plano.auditoria_temporal["lacunas"], ())
        self.assertIn("2025-02", plano.auditoria_temporal["lacunas_calendario"])

    def test_mes_solicitado_ausente_na_listagem_e_bloqueado(self):
        with self.assertRaises(IntegridadeTemporalSIAError) as contexto:
            self.planejar(["2024-01"])
        self.assertEqual(contexto.exception.auditoria["lacunas"], ("2024-01",))

    def test_escopo_vazio_duplicado_invalido_ou_maior_que_limite_e_rejeitado(self):
        for meses in ([], ["2026-01"] * 2, ["2026-13"], ["2025-01", "2026-01", "2026-02"]):
            with self.subTest(meses=meses), self.assertRaises(ValueError):
                self.planejar(meses)

    def test_escopo_exige_justificativa(self):
        for justificativa in (None, "", "  "):
            with self.subTest(justificativa=justificativa), self.assertRaises(ValueError):
                planejar_arquivos_sia(
                    self.nomes, 2, competencias_processar=["2026-01"],
                    justificativa_escopo=justificativa,
                )

    def test_limite_de_arquivos_e_validado_e_aplicado(self):
        for limite in (True, 0, -1, 1.5, "1"):
            with self.subTest(limite=limite), self.assertRaises(ValueError):
                self.planejar(["2026-01"], limite_arquivos=limite)
        with self.assertRaisesRegex(ValueError, "limite_arquivos"):
            self.planejar(["2025-01", "2026-01"], limite_arquivos=1)


class TestCompletarGradeSIA(unittest.TestCase):
    codigos = [4106902, 4113700]
    competencia = "2026-01"

    def agregado(self, valores=(12,), codigos=None, competencias=None):
        quantidade = len(valores)
        return pd.DataFrame({
            "codigo_ibge": self.codigos[:quantidade] if codigos is None else codigos,
            "ano_mes": [self.competencia] * quantidade if competencias is None else competencias,
            "atendimentos": list(valores),
            "fonte": ["SIA PAPR2601.dbc; SIGTAP 0302; quantidade aprovada"] * quantidade,
        })

    def completar(self, agregado):
        return completar_grade_sia(agregado, self.codigos, self.competencia)

    def test_ausencia_permanece_nula_e_distinta_do_observado(self):
        resultado = self.completar(self.agregado()).set_index("codigo_ibge")

        self.assertEqual(str(resultado["atendimentos"].dtype), "Int64")
        self.assertEqual(resultado.loc[4106902, "atendimentos"], 12)
        self.assertEqual(resultado.loc[4106902, "qualidade"], "observado")
        self.assertTrue(pd.isna(resultado.loc[4113700, "atendimentos"]))
        self.assertEqual(resultado.loc[4113700, "qualidade"], "ausente")
        self.assertEqual(set(resultado["ano_mes"]), {self.competencia})

    def test_ausencia_preserva_arquivo_auditado_sem_inferir_producao(self):
        agregado = self.agregado(())
        agregado.attrs["arquivo"] = "PAPR2601.dbc"
        resultado = self.completar(agregado)
        self.assertTrue(resultado["atendimentos"].isna().all())
        self.assertTrue(resultado["fonte"].str.contains("arquivo=PAPR2601.dbc", regex=False).all())

    def test_zero_observado_e_preservado_com_origem(self):
        agregado = self.agregado((0,))
        resultado = self.completar(agregado).set_index("codigo_ibge")

        self.assertEqual(resultado.loc[4106902, "atendimentos"], 0)
        self.assertEqual(resultado.loc[4106902, "qualidade"], "observado")
        self.assertEqual(resultado.loc[4106902, "fonte"], agregado.loc[0, "fonte"])
        self.assertTrue(pd.isna(resultado.loc[4113700, "atendimentos"]))

    def test_tabela_vazia_nao_declara_producao_zero(self):
        vazio = self.agregado(())
        resultado = self.completar(vazio)

        self.assertEqual(set(resultado["codigo_ibge"]), set(self.codigos))
        self.assertTrue(resultado["atendimentos"].isna().all())
        self.assertEqual(set(resultado["qualidade"]), {"ausente"})
        self.assertEqual(str(resultado["atendimentos"].dtype), "Int64")
        self.assertTrue(resultado["fonte"].map(lambda fonte: isinstance(fonte, str) and bool(fonte.strip()) and len(fonte) <= 240).all())

    def test_tabela_vazia_preserva_colunas_e_diagnostico_da_origem(self):
        vazio = self.agregado(())
        vazio["arquivo_origem"] = pd.Series(dtype="object")
        vazio.attrs["diagnostico_sia"] = {"registros_lidos": 10, "registros_elegiveis": 0}

        resultado = self.completar(vazio)

        self.assertTrue(set(vazio.columns).issubset(resultado.columns))
        self.assertTrue(resultado["arquivo_origem"].isna().all())
        self.assertEqual(resultado.attrs["diagnostico_sia"], vazio.attrs["diagnostico_sia"])

    def test_municipios_observados_nao_significam_completude_oficial(self):
        agregado = self.agregado((0, 15))
        agregado.attrs["diagnostico_sia"] = {"completude_oficial": "nao_verificada"}
        resultado = self.completar(agregado)

        self.assertEqual(set(resultado["qualidade"]), {"observado"})
        self.assertEqual(resultado.attrs["diagnostico_sia"], agregado.attrs["diagnostico_sia"])
        self.assertEqual(resultado.attrs["qualidade_grade"]["completude_oficial"], "nao_verificada")

    def test_preserva_colunas_attrs_e_nao_modifica_entrada(self):
        agregado = self.agregado()
        agregado["arquivo_origem"] = "PAPR2601.dbc"
        agregado.attrs["diagnostico_sia"] = {"registros_lidos": 4, "registros_invalidos": 0}
        antes = agregado.copy(deep=True)

        resultado = self.completar(agregado)

        self.assertTrue(set(agregado.columns).issubset(resultado.columns))
        self.assertEqual(resultado.loc[resultado["codigo_ibge"] == 4106902, "arquivo_origem"].iloc[0], "PAPR2601.dbc")
        self.assertEqual(resultado.attrs["diagnostico_sia"], agregado.attrs["diagnostico_sia"])
        pd.testing.assert_frame_equal(agregado, antes)

    def test_duplicatas_municipio_competencia_nao_sao_somadas(self):
        agregado = self.agregado((12, 12), codigos=[4106902, 4106902])

        with self.assertRaises(ValueError):
            self.completar(agregado)

    def test_quantidades_invalidas_nao_se_tornam_zero(self):
        for valor in (None, pd.NA, "invalido", -1, 0.5, float("inf"), float("nan"), True):
            with self.subTest(valor=repr(valor)):
                with self.assertRaises(ValueError):
                    self.completar(self.agregado((valor,)))

    def test_qualidade_invalida_ou_ausente_nao_e_reclassificada_como_observada(self):
        for qualidade in ("ausente", "invalido", None):
            with self.subTest(qualidade=qualidade):
                agregado = self.agregado((0,))
                agregado["qualidade"] = qualidade
                with self.assertRaises(ValueError):
                    self.completar(agregado)

    def test_fonte_vazia_ou_ausente_bloqueia_observados(self):
        for fonte in (None, "", "  \t "):
            with self.subTest(fonte=repr(fonte)):
                agregado = self.agregado()
                agregado["fonte"] = fonte
                with self.assertRaises(ValueError):
                    self.completar(agregado)

        with self.assertRaises(ValueError):
            self.completar(self.agregado().drop(columns="fonte"))

    def test_fonte_acima_do_limite_em_bytes_nao_e_truncada(self):
        for fonte in ("x" * 241, "á" * 121):
            with self.subTest(bytes=len(fonte.encode("utf-8"))):
                agregado = self.agregado()
                agregado["fonte"] = fonte
                with self.assertRaises(ValueError):
                    self.completar(agregado)

    def test_competencia_divergente_nao_e_descartada_silenciosamente(self):
        agregado = self.agregado((12, 20), competencias=["2026-01", "2025-12"])

        with self.assertRaises(ValueError):
            self.completar(agregado)

    def test_formato_invalido_da_competencia_de_destino_e_rejeitado(self):
        for competencia in ("2026-00", "2026-13", "202601", "2026-1", " 2026-01 ", None):
            with self.subTest(competencia=competencia):
                with self.assertRaises(ValueError):
                    completar_grade_sia(self.agregado(), self.codigos, competencia)

    def test_codigos_duplicados_na_grade_nao_duplicam_producao(self):
        with self.assertRaises(ValueError):
            completar_grade_sia(self.agregado(), [4106902, 4106902], self.competencia)

    def test_codigos_ibge_invalidos_nao_entram_na_grade_ou_nos_observados(self):
        for codigo in (True, "municipio", 410690, None):
            with self.subTest(codigo=repr(codigo)):
                with self.assertRaises(ValueError):
                    completar_grade_sia(self.agregado(), [codigo], self.competencia)
                with self.assertRaises(ValueError):
                    self.completar(self.agregado(codigos=[codigo]))


class TestPlanejarArquivosSIA(unittest.TestCase):
    def test_seleciona_competencias_recentes_e_preserva_auditoria(self):
        plano = planejar_arquivos_sia([
            "PAPR2512.dbc", "PAPR2602.dbc", "PAPR2601.dbc",
        ], 2)

        self.assertEqual(plano.arquivos, {
            "2026-01": "PAPR2601.dbc", "2026-02": "PAPR2602.dbc",
        })
        self.assertIsInstance(plano.auditoria_temporal, dict)
        self.assertTrue(plano.auditoria_temporal)

    def test_passagem_de_ano_e_sequencia_mensal_valida(self):
        plano = planejar_arquivos_sia(["PAPR2512.dbc", "PAPR2601.dbc"], 2)

        self.assertEqual(set(plano.arquivos), {"2025-12", "2026-01"})

    def test_nome_repetido_na_listagem_nao_produz_sobreposicao(self):
        plano = planejar_arquivos_sia(["PAPR2601.dbc", "PAPR2601.dbc"], 1)

        self.assertEqual(plano.arquivos, {"2026-01": "PAPR2601.dbc"})

    def test_n_meses_deve_ser_inteiro_positivo(self):
        for quantidade in (0, -1, True, False, 1.5, "1", None):
            with self.subTest(quantidade=repr(quantidade)):
                with self.assertRaises(ValueError):
                    planejar_arquivos_sia(["PAPR2601.dbc"], quantidade)

    def test_nomes_invalidos_ou_outra_uf_sao_rejeitados(self):
        for nome in (
            "PASC2601.dbc", "PAPR2600.dbc", "PAPR2613.dbc",
            "PAPR2601.txt", "PAPR202601.dbc", "PAPR2601ab.dbc",
            "../PAPR2601.dbc", "arquivo.dbc",
        ):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    planejar_arquivos_sia([nome], 1)

    def test_lacuna_dentro_da_janela_selecionada_impede_plano(self):
        with self.assertRaises(IntegridadeTemporalSIAError) as contexto:
            planejar_arquivos_sia(["PAPR2601.dbc", "PAPR2603.dbc"], 2)

        self.assertIsInstance(contexto.exception.auditoria, dict)
        self.assertTrue(contexto.exception.auditoria)

    def test_lacuna_fora_da_janela_selecionada_nao_altera_janela(self):
        plano = planejar_arquivos_sia([
            "PAPR2510.dbc", "PAPR2601.dbc", "PAPR2602.dbc",
        ], 2)

        self.assertEqual(set(plano.arquivos), {"2026-01", "2026-02"})

    def test_menos_competencias_que_solicitado_preserva_diagnostico(self):
        for nomes in ([], ["PAPR2601.dbc"], ["PAPR2601.dbc"] * 2):
            with self.subTest(nomes=nomes):
                with self.assertRaises(IntegridadeTemporalSIAError) as contexto:
                    planejar_arquivos_sia(nomes, 2)
                self.assertIsInstance(contexto.exception.auditoria, dict)
                self.assertTrue(contexto.exception.auditoria)

    def test_arquivos_distintos_do_mes_exigem_decisao_explicita(self):
        for nomes in (
            ["PAPR2601a.dbc", "PAPR2601b.dbc"],
            ["PAPR2601.dbc", "PAPR2601a.dbc"],
            ["PAPR2601b.dbc", "PAPR2601a.dbc"],
        ):
            with self.subTest(nomes=nomes):
                with self.assertRaises(SobreposicaoSIAError):
                    planejar_arquivos_sia(nomes, 1)

    def test_escolha_controlada_registra_todas_as_alternativas(self):
        nomes = ["PAPR2601b.dbc", "PAPR2601a.dbc", "PAPR2601b.dbc"]
        plano = planejar_arquivos_sia(
            nomes, 1,
            arquivos_escolhidos={"2026-01": "PAPR2601b.dbc"},
            justificativa="Escolha sintetica para testar decisao auditavel; sem ingestao.",
        )

        self.assertEqual(plano.arquivos, {"2026-01": "PAPR2601b.dbc"})
        self.assertEqual(set(plano.alternativas["2026-01"]), set(nomes))
        self.assertIsInstance(plano.alternativas["2026-01"], tuple)
        self.assertTrue(plano.auditoria_temporal)

    def test_escolha_sem_justificativa_nao_libera_sobreposicao(self):
        for justificativa in (None, "", " \t "):
            with self.subTest(justificativa=repr(justificativa)):
                with self.assertRaises(ValueError):
                    planejar_arquivos_sia(
                        ["PAPR2601a.dbc", "PAPR2601b.dbc"], 1,
                        arquivos_escolhidos={"2026-01": "PAPR2601b.dbc"},
                        justificativa=justificativa,
                    )

    def test_justificativa_sem_escolha_nao_libera_sobreposicao(self):
        with self.assertRaises(SobreposicaoSIAError):
            planejar_arquivos_sia(
                ["PAPR2601a.dbc", "PAPR2601b.dbc"], 1,
                justificativa="Nao substitui a escolha de um arquivo.",
            )

    def test_escolha_de_arquivo_inexistente_e_rejeitada(self):
        with self.assertRaises(ValueError):
            planejar_arquivos_sia(
                ["PAPR2601a.dbc", "PAPR2601b.dbc"], 1,
                arquivos_escolhidos={"2026-01": "PAPR2601c.dbc"},
                justificativa="Escolha sintetica invalida.",
            )


if __name__ == "__main__":
    unittest.main()
