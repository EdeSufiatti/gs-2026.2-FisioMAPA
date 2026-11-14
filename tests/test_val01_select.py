"""Guardas estaticas da auditoria; sem driver, rede ou conexao Oracle."""
from pathlib import Path
import re
import unittest


RAIZ = Path(__file__).resolve().parents[1]
CAMINHO_SQL = RAIZ / "scripts" / "auditoria" / "val01_select.sql"


def _sem_comentarios_e_literais(sql: str) -> str:
    return re.sub(r"--[^\n]*|'(?:''|[^'])*'", " ", sql)


class TestAuditoriaVAL01Select(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sql = CAMINHO_SQL.read_text(encoding="utf-8")
        cls.codigo = _sem_comentarios_e_literais(cls.sql)
        cls.consultas = [c.strip() for c in cls.codigo.split(";") if c.strip()]

    def test_todas_as_17_consultas_comecam_com_select_ou_with(self):
        self.assertEqual(17, len(self.consultas))
        for consulta in self.consultas:
            with self.subTest(consulta=consulta[:60]):
                self.assertRegex(consulta, r"(?i)^(SELECT|WITH)\b")

    def test_proibe_escrita_transacao_execucao_e_sequences(self):
        proibidos = (
            r"\b(?:INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE|RENAME|"
            r"GRANT|REVOKE|COMMIT|ROLLBACK|SAVEPOINT|BEGIN|DECLARE|EXECUTE|CALL|"
            r"SET|SPOOL|DEFINE|VARIABLE|HOST|DISCONNECT|EXIT|QUIT|"
            r"NEXTVAL|CURRVAL|INTO|LOCK)\b|\bFOR\s+UPDATE\b|"
            r"\bCONNECT\b(?!\s+BY\b)|"
            r"\b(?:DBMS_\w*|UTL_\w*|JAVA\w*)\b|@|&|/\*|\*/"
        )
        self.assertIsNone(re.search(proibidos, self.codigo, re.IGNORECASE))

    def test_proibe_chamadas_qualificadas_e_funcoes_fora_da_allowlist(self):
        self.assertIsNone(re.search(r"\b\w+\.\w+\s*\(", self.codigo))
        # AS/IN/OVER/GROUP e similares identificam sintaxe, nao funcoes externas.
        permitidas = {
            "REGEXP_LIKE", "SUBSTR", "COUNT", "SUM", "MIN", "MAX", "TRUNC",
            "TO_CHAR", "TO_NUMBER", "LPAD", "MOD", "AVG", "MEDIAN",
            "PERCENTILE_CONT", "LAG", "TRIM", "INSTR", "ROUND", "CAST",
            "AS", "IN", "OVER", "GROUP", "EXISTS", "WHERE", "AND", "OR",
            "VARCHAR2", "THEN",
        }
        chamadas = set(re.findall(r"\b([A-Z_][A-Z_0-9]*)\s*\(", self.codigo.upper()))
        self.assertEqual(set(), chamadas - permitidas)

    def test_binds_explicitos_sem_interpolacao(self):
        self.assertEqual(
            {"inicio", "fim", "uf_ibge"},
            set(re.findall(r":([a-z_]+)", self.codigo)),
        )
        self.assertNotRegex(self.codigo, r"\$|\{\{|\}\}|%s")

    def test_sem_select_estrela_nem_conversao_de_datas(self):
        self.assertNotRegex(self.codigo, r"(?i)\bSELECT\s+(?:\w+\.)?\*")
        self.assertNotRegex(self.codigo, r"(?i)\b(?:TO_DATE|TO_TIMESTAMP)\s*\(")

    def test_conversoes_numericas_guardadas_por_validacao_em_case(self):
        conversoes = re.findall(r"(?is)CASE\s+WHEN\s+REGEXP_LIKE\(.*?\bEND\b", self.sql)
        self.assertEqual(5, sum("TO_NUMBER" in c.upper() for c in conversoes))
        self.assertEqual(10, self.codigo.upper().count("TO_NUMBER("))
        for caso in conversoes:
            if "TO_NUMBER" in caso.upper():
                self.assertIn("BETWEEN '0001' AND '9999'", caso)


if __name__ == "__main__":
    unittest.main()
