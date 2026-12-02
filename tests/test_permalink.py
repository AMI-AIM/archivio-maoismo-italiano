"""Link permanente (extra.ami_permalink in mkdocs.yml, w3id.org)."""
import unittest

from tests import _percorsi  # noqa: F401
from core import site_config
from core.raccolta import url_citazione_html
from core.site_config import leggi_permalink


class TestPermalink(unittest.TestCase):
    def test_lettura_da_mkdocs(self):
        self.assertEqual(leggi_permalink('extra:\n  ami_permalink: ""\n'), "")
        self.assertEqual(leggi_permalink("extra:\n  generator: false\n"), "")
        for riga in ('  ami_permalink: "https://w3id.org/maoismo-italiano/"',
                     "  ami_permalink: https://w3id.org/maoismo-italiano  # w3id"):
            with self.subTest(riga=riga):
                self.assertEqual(leggi_permalink("extra:\n" + riga + "\n"),
                                 "https://w3id.org/maoismo-italiano")

    def test_solo_https(self):
        with self.assertRaises(RuntimeError):
            leggi_permalink('extra:\n  ami_permalink: "http://w3id.org/x/"\n')

    def test_link_con_e_senza_w3id(self):
        originale = site_config.PERMALINK_URL
        try:
            site_config.PERMALINK_URL = site_config.SITE_URL
            self.assertEqual(site_config.permalink("documenti/AMI-0001/"),
                             site_config.site_url("documenti/AMI-0001/"))
            site_config.PERMALINK_URL = "https://w3id.org/maoismo-italiano"
            self.assertEqual(site_config.permalink("documenti/AMI-0001/"),
                             "https://w3id.org/maoismo-italiano/documenti/AMI-0001/")
            self.assertEqual(site_config.permalink(), "https://w3id.org/maoismo-italiano/")
        finally:
            site_config.PERMALINK_URL = originale

    def test_url_che_va_a_capo_dopo_le_barre(self):
        self.assertEqual(
            url_citazione_html("https://ami-aim.github.io/archivio-maoismo-italiano/"),
            '<span class="citazione-url"><span>https://</span><wbr><span>ami-aim.github.io/</span>'
            '<wbr><span>archivio-maoismo-italiano/</span></span>')


if __name__ == "__main__":
    unittest.main()
