"""Elemento Wikidata dell'archivio (extra.ami_wikidata in mkdocs.yml)."""
import unittest

from tests import _percorsi  # noqa: F401
from core import schema_generator
from core.site_config import leggi_wikidata


class TestWikidata(unittest.TestCase):
    def test_lettura_da_mkdocs(self):
        self.assertEqual(leggi_wikidata('extra:\n  ami_wikidata: ""\n'), "")
        self.assertEqual(leggi_wikidata("extra:\n  generator: false\n"), "")
        self.assertEqual(leggi_wikidata('extra:\n  ami_wikidata: "Q142389006"  # AMI\n'), "Q142389006")

    def test_solo_q_codici(self):
        for valore in ("142389006", "P31", "https://www.wikidata.org/wiki/Q1"):
            with self.subTest(valore=valore), self.assertRaises(RuntimeError):
                leggi_wikidata(f'extra:\n  ami_wikidata: "{valore}"\n')

    def test_collezione_nelle_schede(self):
        originale = schema_generator.WIKIDATA_ARCHIVIO
        def collezione():
            return schema_generator.SchemaGenerator.document_schema(
                ami_id="AMI-0001", titolo="Prova", descrizione="", tipo="libro", autori=[],
                organizzazioni=[], data_pubblicazione="", keywords=[])["isPartOf"]
        try:
            schema_generator.WIKIDATA_ARCHIVIO = "https://www.wikidata.org/wiki/Q142389006"
            self.assertEqual(collezione()["sameAs"], "https://www.wikidata.org/wiki/Q142389006")
            schema_generator.WIKIDATA_ARCHIVIO = ""
            self.assertNotIn("sameAs", collezione())
        finally:
            schema_generator.WIKIDATA_ARCHIVIO = originale


if __name__ == "__main__":
    unittest.main()
