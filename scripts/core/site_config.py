"""Configurazione di pubblicazione condivisa dai generatori Python.

La sorgente autorevole resta ``site_url`` in ``mkdocs.yml``: in questo modo il
repository puo' essere pubblicato sotto un percorso diverso senza modificare
ogni generatore.
"""

import os
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

_ROOT_DIR = Path(__file__).resolve().parents[2]
_MKDOCS_CONFIG = _ROOT_DIR / "mkdocs.yml"


def _read_site_url():
    content = _MKDOCS_CONFIG.read_text(encoding="utf-8")
    match = re.search(r"^site_url:\s*([^\s#]+)", content, re.MULTILINE)
    if not match:
        raise RuntimeError("site_url non trovato in mkdocs.yml")
    return match.group(1).rstrip("/")


def leggi_permalink(testo):
    """Valore di extra.ami_permalink in un mkdocs.yml (senza "/" finale), o ''."""
    match = re.search(r"^[ \t]+ami_permalink:[ \t]*[\"']?([^\"'\s#]*)", testo, re.MULTILINE)
    valore = match.group(1).rstrip("/") if match else ""
    if valore and not valore.startswith("https://"):
        raise RuntimeError(f"ami_permalink in mkdocs.yml deve iniziare con https:// ({valore})")
    return valore


def leggi_wikidata(testo):
    """Q-codice di extra.ami_wikidata in un mkdocs.yml, o ''."""
    match = re.search(r"^[ \t]+ami_wikidata:[ \t]*[\"']?([^\"'\s#]*)", testo, re.MULTILINE)
    valore = match.group(1) if match else ""
    if valore and not re.fullmatch(r"Q[1-9][0-9]*", valore):
        raise RuntimeError(f"ami_wikidata in mkdocs.yml deve essere un Q-codice ({valore})")
    return valore


SITE_URL = _read_site_url()
SITE_PATH = urlparse(SITE_URL).path.rstrip("/")
# Base dei link permanenti (citazioni, EAD3/EAC-CPF): w3id.org se configurato.
PERMALINK_URL = leggi_permalink(_MKDOCS_CONFIG.read_text(encoding="utf-8")) or SITE_URL
# Elemento Wikidata dell'archivio, come URL (sameAs nel JSON-LD), o ''.
_WIKIDATA_ID = leggi_wikidata(_MKDOCS_CONFIG.read_text(encoding="utf-8"))
WIKIDATA_ARCHIVIO = f"https://www.wikidata.org/wiki/{_WIKIDATA_ID}" if _WIKIDATA_ID else ""


def site_path(path=""):
    """Restituisce un URL assoluto nel sito, partendo dal suo path configurato."""
    suffix = str(path).lstrip("/")
    return f"{SITE_PATH}/{suffix}" if suffix else SITE_PATH or "/"


def data_pubblicazione():
    """Data da scrivere nei file generati (lastmod della sitemap, data di
    conversione in EAD3/EAC-CPF).

    Di norma è la data di oggi. Se è impostata la variabile d'ambiente
    SOURCE_DATE_EPOCH (secondi dal 1/1/1970, convenzione standard delle
    "reproducible builds"), si usa quella: due generazioni con gli stessi
    dati producono allora file identici anche in giorni diversi. La usano i
    controlli automatici che confrontano due generazioni.
    """
    epoch = os.environ.get("SOURCE_DATE_EPOCH", "").strip()
    if epoch.isdigit():
        return datetime.fromtimestamp(int(epoch), tz=timezone.utc).date()
    return date.today()


def site_url(path=""):
    """Restituisce un URL canonico, partendo da ``site_url`` di MkDocs."""
    suffix = str(path).lstrip("/")
    return f"{SITE_URL}/{suffix}" if suffix else SITE_URL


def permalink(path=""):
    """Link permanente da citare: come site_url(), ma con la base di
    extra.ami_permalink (w3id.org) quando e' impostata in mkdocs.yml."""
    suffix = str(path).lstrip("/")
    return f"{PERMALINK_URL}/{suffix}" if suffix else f"{PERMALINK_URL}/"


def url_assoluto(indirizzo):
    """Rende assoluto un indirizzo interno ("/archivio.../x.webp"); quelli già
    assoluti restano uguali. Serve dove un percorso relativo non vale (JSON-LD)."""
    return urljoin(f"{SITE_URL}/", indirizzo)
