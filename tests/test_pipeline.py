"""Pipeline unica (scripts/pipeline.py) e versioni bloccate (requirements.lock)."""
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.pipeline import (FASI, FILE_DA_COPIARE, SCRIPT_GENERAZIONE, SCRIPTS_DIR, Fase,
                              copia_file_seo, esegui)

ROOT = Path(__file__).resolve().parents[1]


def _pacchetti(nome_file):
    righe = (ROOT / nome_file).read_text(encoding="utf-8").splitlines()
    return [r.strip() for r in righe if r.strip() and not r.startswith("#")]


def _nome(requisito):
    return re.split(r"[<>=!~;\[ ]", requisito, maxsplit=1)[0].lower().replace("_", "-")


class TestPipeline(unittest.TestCase):
    def test_fasi_uniche_e_script_esistenti(self):
        chiavi = [f.chiave for f in FASI]
        self.assertEqual(len(chiavi), len(set(chiavi)))
        for script, _ in SCRIPT_GENERAZIONE:
            self.assertTrue((SCRIPTS_DIR / script).is_file(), script)

    def test_si_ferma_alla_prima_fase_fallita(self):
        with tempfile.TemporaryDirectory() as tmp:
            segno = Path(tmp) / "eseguita"
            fasi = [Fase("a", "A", [sys.executable, "-c", "raise SystemExit(3)"]),
                    Fase("b", "B", [sys.executable, "-c", f"open({str(segno)!r}, 'w')"])]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(esegui(fasi), 3)
            self.assertFalse(segno.exists())

    def test_copia_file_seo(self):
        with tempfile.TemporaryDirectory() as tmp:
            build, site = Path(tmp) / "build", Path(tmp) / "site"
            build.mkdir()
            site.mkdir()
            self.assertEqual(copia_file_seo(build, site), list(FILE_DA_COPIARE))
            for nome in FILE_DA_COPIARE:
                (build / nome).write_text("AMI", encoding="utf-8")
            (site / "sitemap.xml").write_text("MkDocs", encoding="utf-8")
            self.assertEqual(copia_file_seo(build, site), [])
            self.assertEqual((site / "sitemap.xml").read_text(encoding="utf-8"), "AMI")


class TestLock(unittest.TestCase):
    def test_versioni_esatte_e_dipendenze_dirette_presenti(self):
        bloccati = _pacchetti("requirements.lock")
        for riga in bloccati:
            self.assertRegex(riga, r"^[A-Za-z0-9_.-]+==[A-Za-z0-9.]+$")
        dirette = {_nome(r) for r in _pacchetti("requirements.txt")}
        self.assertEqual(dirette - {_nome(r) for r in bloccati}, set())


if __name__ == "__main__":
    unittest.main()
