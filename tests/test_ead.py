"""Scrittura dei file XML (core/ead_export.py)."""
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tests import _percorsi  # noqa: F401
from core.ead_export import _scrivi


class TestScritturaXml(unittest.TestCase):
    def test_fine_riga_lf_su_ogni_sistema(self):
        # Su Windows i CRLF cambierebbero il peso del file mostrato nel sito.
        radice = ET.Element("{urn:prova}a")
        ET.SubElement(radice, "{urn:prova}b").text = "unità"
        with tempfile.TemporaryDirectory() as tmp:
            percorso = Path(tmp) / "dati" / "prova.xml"
            _scrivi(radice, str(percorso), "urn:prova")
            contenuto = percorso.read_bytes()
        self.assertIn(b"\n", contenuto)
        self.assertNotIn(b"\r", contenuto)
        self.assertIn("unità".encode("utf-8"), contenuto)


if __name__ == "__main__":
    unittest.main()
