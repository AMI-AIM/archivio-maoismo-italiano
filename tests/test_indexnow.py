"""Segnalazioni IndexNow (scripts/indexnow.py), senza rete."""
import unittest

from tests import _percorsi  # noqa: F401
import indexnow as ix
from core.site_config import SITE_URL

BASE = SITE_URL.rstrip("/") + "/"


def sitemap(*percorsi):
    righe = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>2026-12-06</lastmod></url>" for p in percorsi)
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{righe}</urlset>').encode()


def pagina(corpo, data="5 dicembre 2026"):
    return f"<main>{corpo}</main><footer><span>110 documenti &middot; aggiornato il {data}</span></footer>".encode()


class TestIndexNow(unittest.TestCase):
    def test_percorsi_dei_file(self):
        self.assertEqual(ix.percorso_file(BASE), "index.html")
        self.assertEqual(ix.percorso_file(BASE + "documenti/AMI-0001/"), "documenti/AMI-0001/index.html")
        self.assertEqual(ix.percorso_file(BASE + "dati/ami-ead.xml"), "dati/ami-ead.xml")
        self.assertIsNone(ix.percorso_file("https://example.org/altro/"))

    def test_la_data_del_pie_di_pagina_non_conta(self):
        self.assertEqual(ix.normalizza(pagina("A", "3 dicembre 2026")),
                         ix.normalizza(pagina("A", "6 dicembre 2026")))
        self.assertNotEqual(ix.normalizza(pagina("A")), ix.normalizza(pagina("B")))

    def test_pagine_nuove_cambiate_ed_eliminate(self):
        vecchio = {"index.html": pagina("home", "3 dicembre 2026"),
                   "documenti/AMI-0001/index.html": pagina("scheda 1"),
                   "documenti/AMI-0002/index.html": pagina("scheda 2"),
                   "persone/tolta/index.html": pagina("tolta")}
        nuovo = {"index.html": pagina("home", "6 dicembre 2026"),         # solo la data
                 "documenti/AMI-0001/index.html": pagina("scheda 1 bis"),  # cambiata
                 "documenti/AMI-0002/index.html": pagina("scheda 2"),      # uguale
                 "documenti/AMI-0003/index.html": pagina("scheda 3")}      # nuova
        urls = ix.pagine_cambiate(
            sitemap("", "documenti/AMI-0001/", "documenti/AMI-0002/", "documenti/AMI-0003/"), nuovo.get,
            sitemap("", "documenti/AMI-0001/", "documenti/AMI-0002/", "persone/tolta/"), vecchio.get)
        self.assertEqual(urls, [BASE + "documenti/AMI-0001/", BASE + "documenti/AMI-0003/",
                                BASE + "persone/tolta/"])

    def test_primo_deploy_segnala_tutto(self):
        nuovo = {"index.html": pagina("home")}
        self.assertEqual(ix.pagine_cambiate(sitemap(""), nuovo.get, None, lambda p: None), [BASE])

    def test_chiave_alla_radice_del_dominio(self):
        # La chiave alla radice del dominio vale per tutto il sito (anche la
        # sottocartella del progetto); deve avere almeno 8 caratteri esadecimali.
        self.assertRegex(ix.CHIAVE, r"^[0-9a-f]{8,128}$")
        self.assertEqual(ix.KEY_LOCATION, f"https://{ix.HOST}/{ix.CHIAVE}.txt")
        self.assertTrue(BASE.startswith(f"https://{ix.HOST}/"))


if __name__ == "__main__":
    unittest.main()
