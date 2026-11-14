import unittest

from src.ingestao.cnes_contagem import resumir_registros_cnes


class TestContagemCNES(unittest.TestCase):

    def test_profissional_duplicado(self):
        registros = [
            (4106902, "profissional_001"),
            (4106902, "profissional_001"),
            (4106902, "profissional_002"),
        ]
        resultado = resumir_registros_cnes(registros)

        self.assertEqual(resultado[4106902]["identificados"], 2)

    def test_identificadores_ausentes(self):
        registros = [
            (4106902, "profissional_001"),
            (4106902, None),
            (4106902, ""),
            (4106902, "   "),
        ]
        resultado = resumir_registros_cnes(registros)

        self.assertEqual(resultado[4106902]["identificados"], 1)
        self.assertEqual(resultado[4106902]["sem_identificador"], 3)

    def test_municipios_independentes(self):
        registros = [
            (4106902, "profissional_001"),
            (4113700, "profissional_001"),
            (4113700, None),
        ]
        resultado = resumir_registros_cnes(registros)

        self.assertEqual(resultado[4106902]["identificados"], 1)
        self.assertEqual(resultado[4113700]["identificados"], 1)
        self.assertEqual(resultado[4113700]["sem_identificador"], 1)

    def test_conjunto_misto_preserva_municipio_sem_identificadores(self):
        registros = [
            (4106902, "profissional_001"),
            (4106902, "profissional_001"),
            (4106902, None),
            (4113700, None),
            (4113700, ""),
            (4113700, "   "),
        ]

        self.assertEqual(
            resumir_registros_cnes(registros),
            {
                4106902: {"identificados": 1, "sem_identificador": 1},
                4113700: {"identificados": 0, "sem_identificador": 3},
            },
        )

    def test_todos_identificadores_ausentes(self):
        registros = [
            (4106902, None),
            (4106902, ""),
            (4106902, " \t\n "),
            (4113700, None),
        ]

        self.assertEqual(
            resumir_registros_cnes(registros),
            {
                4106902: {"identificados": 0, "sem_identificador": 3},
                4113700: {"identificados": 0, "sem_identificador": 1},
            },
        )

    def test_registros_sem_id_repetidos_permanecem_como_registros(self):
        self.assertEqual(
            resumir_registros_cnes([(4106902, None)] * 3),
            {4106902: {"identificados": 0, "sem_identificador": 3}},
        )

    def test_colecao_vazia(self):
        self.assertEqual(resumir_registros_cnes([]), {})

    def test_gerador_consumido_uma_unica_vez(self):
        consumidos = []

        def registros():
            for registro in [
                (4106902, "profissional_001"),
                (4106902, "profissional_001"),
                (4106902, None),
                (4113700, "profissional_001"),
            ]:
                consumidos.append(registro)
                yield registro

        resultado = resumir_registros_cnes(registros())

        self.assertEqual(len(consumidos), 4)
        self.assertEqual(
            resultado,
            {
                4106902: {"identificados": 1, "sem_identificador": 1},
                4113700: {"identificados": 1, "sem_identificador": 0},
            },
        )

    def test_gerador_vazio(self):
        self.assertEqual(resumir_registros_cnes(iter(())), {})

    def test_espacos_nas_pontas_nao_criam_profissionais_distintos(self):
        registros = [
            (4106902, "profissional_001"),
            (4106902, "  profissional_001 "),
            (4106902, "\tprofissional_001\n"),
        ]

        self.assertEqual(
            resumir_registros_cnes(registros),
            {4106902: {"identificados": 1, "sem_identificador": 0}},
        )

    def test_normalizacao_preserva_zeros_caixa_e_espacos_internos(self):
        registros = [
            (4106902, "001"),
            (4106902, "1"),
            (4106902, "ID"),
            (4106902, "id"),
            (4106902, "I D"),
            (4106902, " 001 "),
        ]

        self.assertEqual(
            resumir_registros_cnes(registros),
            {4106902: {"identificados": 5, "sem_identificador": 0}},
        )

    def test_id_numerico_deduplica_com_texto_e_zero_nao_e_ausente(self):
        registros = [
            (4106902, 123),
            (4106902, "123"),
            (4106902, " 123 "),
            (4106902, 0),
            (4106902, "0"),
            (4106902, None),
        ]

        self.assertEqual(
            resumir_registros_cnes(registros),
            {4106902: {"identificados": 2, "sem_identificador": 1}},
        )


if __name__ == "__main__":
    unittest.main()
