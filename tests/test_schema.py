"""Dati strutturati schema.org (core/schema_generator.py)."""
import unittest

from tests import _percorsi  # noqa: F401
from core.schema_generator import SchemaGenerator
from core.site_config import SITE_URL, site_path


def schema_documento(tipo, **altri):
    return SchemaGenerator.document_schema(
        ami_id="AMI-0001", titolo="Prova", descrizione="", tipo=tipo, autori=[],
        organizzazioni=[], data_pubblicazione="1968", keywords=[], **altri)


class TestSchema(unittest.TestCase):
    def test_tipo_dei_documenti(self):
        attesi = {"periodico": "PublicationIssue", "giornale": "PublicationIssue",
                  "rivista": "PublicationIssue", "articolo": "Article",
                  "libro": "CreativeWork", "foto": "CreativeWork"}
        for tipo, atteso in attesi.items():
            with self.subTest(tipo=tipo):
                self.assertEqual(schema_documento(tipo)["@type"], atteso)

    def test_immagini_con_url_assoluto(self):
        interna = site_path("immagini/profili/mao.webp")
        attesa = f"{SITE_URL}/immagini/profili/mao.webp"
        persona = SchemaGenerator.person_schema("Mao", "", interna, "mao", 1, "")
        ente = SchemaGenerator.organization_schema("PCC", "", "", interna, "pcc", 1, "")
        self.assertEqual(persona["image"], attesa)
        self.assertEqual(ente["logo"], attesa)

    def test_url_esterno_invariato(self):
        esterno = "https://archive.org/services/img/prova"
        self.assertEqual(schema_documento("foto", immagine_url=esterno)["image"], esterno)


if __name__ == "__main__":
    unittest.main()
