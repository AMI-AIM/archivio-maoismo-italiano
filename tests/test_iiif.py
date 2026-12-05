"""Manifesti IIIF dei documenti (core/iiif.py)."""
import unittest

from tests import _percorsi  # noqa: F401
from core.iiif import FORMATO_IIIF, identificativo_ia, link_trascinabile, manifesto_iiif
from core.schema_generator import SchemaGenerator

MANIFESTO = "https://iiif.archive.org/iiif/3/nuova-unita-1965-04/manifest.json"


class TestIiif(unittest.TestCase):
    def test_identificativo_da_url(self):
        self.assertEqual(identificativo_ia("https://archive.org/details/nuova-unita-1965-04?x=1"),
                         "nuova-unita-1965-04")
        self.assertIsNone(identificativo_ia("#"))
        self.assertIsNone(identificativo_ia(None))

    def test_manifesto_solo_per_documenti_a_immagini(self):
        for tipo in ("Periodico", "opuscolo", "Foto", "Manifesto", "Audio"):
            with self.subTest(tipo=tipo):
                self.assertEqual(manifesto_iiif("nuova-unita-1965-04", tipo), MANIFESTO)
        # Su Internet Archive i testi non hanno immagini: nessun manifesto
        for tipo in ("Testo", "Testo_bilingue", "testo bilingue", "Trascrizione"):
            with self.subTest(tipo=tipo):
                self.assertIsNone(manifesto_iiif("nuova-unita-1965-04", tipo))
        self.assertIsNone(manifesto_iiif(None, "Periodico"))

    def test_link_trascinabile(self):
        # Convenzione IIIF del drag-and-drop: ?manifest= con l'URL del manifesto
        self.assertEqual(link_trascinabile(MANIFESTO), f"{MANIFESTO}?manifest={MANIFESTO}")

    def test_json_ld(self):
        def schema(**extra):
            return SchemaGenerator.document_schema(
                ami_id="AMI-0001", titolo="Prova", descrizione="", tipo="periodico",
                autori=[], organizzazioni=[], data_pubblicazione="", keywords=[], **extra)
        media = schema(manifesto_iiif=MANIFESTO)["associatedMedia"]
        self.assertEqual(media["contentUrl"], MANIFESTO)
        self.assertEqual(media["encodingFormat"], FORMATO_IIIF)
        self.assertNotIn("associatedMedia", schema())

    def test_azione_nella_scheda(self):
        from core.schede import _link_iiif
        a = _link_iiif(MANIFESTO)
        self.assertIn(f'href="{MANIFESTO}?manifest={MANIFESTO}"', a)
        self.assertIn("Manifesto IIIF", a)
        self.assertIn('rel="noopener"', a)


if __name__ == "__main__":
    unittest.main()
