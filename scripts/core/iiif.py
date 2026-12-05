"""Manifesti IIIF dei documenti (Presentation API 3.0).

Internet Archive pubblica per ogni item un manifesto IIIF, che elenca le
pagine in ordine con titolo e metadati: qualunque visualizzatore IIIF
(Mirador, Universal Viewer, Tropy...) lo apre e permette di confrontare,
annotare e citare le pagine. Qui non si produce nulla: si costruisce solo
l'indirizzo del manifesto, da mostrare nella scheda e da esportare in EAD3
e JSON-LD.

Verificato a dic. 2026 su tutti gli item del Catalogo: il manifesto
risponde per ogni documento a immagini (anche l'audio); per i documenti di
solo testo Internet Archive risponde con un errore, percio' quei tipi non
hanno il link.
"""
import re
from urllib.parse import quote

# Profilo del media type dei manifesti IIIF 3.0 (usato in JSON-LD).
CONTESTO_IIIF = "http://iiif.io/api/presentation/3/context.json"
FORMATO_IIIF = f'application/ld+json;profile="{CONTESTO_IIIF}"'

# Tipi del Catalogo che su Internet Archive sono file di testo, senza
# immagini: il loro manifesto non esiste.
TIPI_SENZA_IMMAGINI = {"testo", "testo_bilingue", "trascrizione"}


def identificativo_ia(url):
    """Identificativo dell'item da un URL archive.org/details/..., o None."""
    match = re.search(r"archive\.org/details/([^/?#]+)", str(url or ""))
    return match.group(1) if match else None


def manifesto_iiif(identificativo, tipo):
    """URL del manifesto IIIF dell'item, o None se il documento non ne ha."""
    tipo = str(tipo or "").strip().lower().replace(" ", "_")
    if not identificativo or tipo in TIPI_SENZA_IMMAGINI:
        return None
    return f"https://iiif.archive.org/iiif/3/{quote(identificativo, safe='')}/manifest.json"


def link_trascinabile(manifesto):
    """Link del manifesto secondo la convenzione IIIF del drag-and-drop:
    il parametro ?manifest= permette di trascinarlo dentro un visualizzatore.
    Aperto con un clic, mostra il manifesto stesso."""
    return f"{manifesto}?manifest={quote(manifesto, safe=':/')}"
