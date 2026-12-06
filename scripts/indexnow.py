"""
Segnala ai motori di ricerca (IndexNow) le pagine cambiate dall'ultimo deploy.

IndexNow e' il protocollo con cui un sito avvisa Bing, Yandex, Seznam, Naver
e gli altri aderenti che una pagina e' nuova, cambiata o eliminata: la
pagina viene riletta in pochi giorni invece che alla prossima visita del
crawler. Bing alimenta anche DuckDuckGo, Ecosia e la ricerca di vari
assistenti. Google non aderisce: per Google vale la sitemap.

Come funziona
-------------
1. Pagine cambiate: per ogni indirizzo della sitemap si confronta la pagina
   di site/ con quella dell'ultimo deploy (ramo gh-pages, letto con git). La
   data «aggiornato il ...» del pie' di pagina cambia a ogni pubblicazione e
   viene ignorata; il resto deve essere identico. Contano anche le pagine
   nuove e quelle eliminate (presenti solo nella sitemap precedente).
2. Attesa: GitHub Pages pubblica il ramo gh-pages un minuto o due dopo il
   push. Si attende che la prima pagina cambiata sia online nella versione
   nuova, cosi' il motore di ricerca non rilegge quella vecchia.
3. Invio: un'unica richiesta a api.indexnow.org con l'elenco.

La chiave e' il file {CHIAVE}.txt alla radice del dominio (repository
AMI-AIM/ami-aim.github.io, CONVENZIONI.md, §25): e' pubblica per definizione
e dimostra solo che le segnalazioni vengono da questo sito.

Uso (GitHub Actions, dopo il deploy; vedi .github/workflows/deploy.yml):
    python scripts/indexnow.py                  # confronta con origin/gh-pages
    python scripts/indexnow.py --prova          # mostra cosa invierebbe
    python scripts/indexnow.py --tutte --prova  # tutte le pagine della sitemap

Un errore di IndexNow non deve fermare la pubblicazione: lo script lo segnala
ed esce con 0; nel workflow il passo e' comunque continue-on-error.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.site_config import SITE_URL  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ENDPOINT = "https://api.indexnow.org/indexnow"
CHIAVE = "032ef118deb3cc7d7aac782d3cf4a6b7"
HOST = urlparse(SITE_URL).netloc
KEY_LOCATION = f"https://{HOST}/{CHIAVE}.txt"
MAX_URL = 10000  # limite di IndexNow per richiesta

_NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
# Data del pie' di pagina (overrides/partials/footer.html): cambia a ogni build.
_DATA_AGGIORNAMENTO = re.compile(rb"aggiornato il [^<]*")


def url_sitemap(xml):
    """Indirizzi elencati in una sitemap.xml (bytes o str), nell'ordine."""
    if not xml:
        return []
    radice = ET.fromstring(xml)
    return [loc.text.strip() for loc in radice.iterfind("s:url/s:loc", _NS) if loc.text]


def percorso_file(url):
    """File di site/ che corrisponde a un indirizzo del sito, o None."""
    base = SITE_URL.rstrip("/") + "/"
    if not url.startswith(base):
        return None
    resto = url[len(base):]
    if resto == "" or resto.endswith("/"):
        return resto + "index.html"
    return resto


def normalizza(contenuto):
    """Contenuto di una pagina senza le parti che cambiano a ogni build."""
    return _DATA_AGGIORNAMENTO.sub(b"", contenuto) if contenuto is not None else None


def pagine_cambiate(nuova_sitemap, leggi_nuovo, vecchia_sitemap, leggi_vecchio):
    """Indirizzi da segnalare: nuovi o cambiati, poi quelli eliminati.

    leggi_nuovo / leggi_vecchio: funzioni percorso -> bytes (None se manca).
    """
    nuovi = url_sitemap(nuova_sitemap)
    cambiate = []
    for url in nuovi:
        percorso = percorso_file(url)
        if percorso is None:
            continue
        if normalizza(leggi_nuovo(percorso)) != normalizza(leggi_vecchio(percorso)):
            cambiate.append(url)
    presenti = set(nuovi)
    eliminate = [u for u in url_sitemap(vecchia_sitemap) if u not in presenti]
    return cambiate + eliminate


def lettore_git(ref):
    """Funzione percorso -> bytes che legge i file di un ramo (es. gh-pages)."""
    def leggi(percorso):
        r = subprocess.run(["git", "show", f"{ref}:{percorso}"], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return r.stdout if r.returncode == 0 else None
    return leggi


def lettore_cartella(cartella):
    def leggi(percorso):
        f = Path(cartella) / percorso
        return f.read_bytes() if f.is_file() else None
    return leggi


def _scarica(url):
    richiesta = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(richiesta, timeout=30) as risposta:
            return risposta.read()
    except (urllib.error.URLError, TimeoutError):
        return None


def attendi_pubblicazione(url, atteso, massimo=600, intervallo=15):
    """Attende che `url` sia online con il contenuto `atteso` (normalizzato)."""
    if atteso is None:
        return True
    fine = time.monotonic() + massimo
    while True:
        # Parametro casuale: evita la copia in cache della CDN di GitHub
        if normalizza(_scarica(f"{url}?indexnow={int(time.time())}")) == normalizza(atteso):
            return True
        if time.monotonic() >= fine:
            return False
        time.sleep(intervallo)


def invia(urls):
    """Invia l'elenco a IndexNow; restituisce il codice HTTP (0 se irraggiungibile)."""
    corpo = json.dumps({"host": HOST, "key": CHIAVE, "keyLocation": KEY_LOCATION,
                        "urlList": urls[:MAX_URL]}).encode("utf-8")
    richiesta = urllib.request.Request(ENDPOINT, data=corpo, method="POST",
                                       headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(richiesta, timeout=60) as risposta:
            return risposta.status
    except urllib.error.HTTPError as errore:
        return errore.code
    except (urllib.error.URLError, TimeoutError):
        return 0


# Significato dei codici di risposta (documentazione di IndexNow)
ESITI = {
    200: "ricevuto",
    202: "ricevuto; la chiave e' in verifica",
    400: "richiesta non valida",
    403: "chiave non valida o file della chiave non trovato",
    422: "indirizzi non appartenenti al dominio della chiave",
    429: "troppe richieste",
    0: "servizio non raggiungibile",
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sito", default=str(ROOT / "site"), help="cartella del sito costruito")
    parser.add_argument("--precedente", default="origin/gh-pages",
                        help="ramo git con l'ultimo deploy (default: origin/gh-pages)")
    parser.add_argument("--tutte", action="store_true", help="segnala tutte le pagine della sitemap")
    parser.add_argument("--prova", action="store_true", help="mostra l'elenco senza inviarlo")
    parser.add_argument("--attesa", type=int, default=600,
                        help="secondi massimi di attesa della pubblicazione (0 = non attendere)")
    args = parser.parse_args(argv)

    leggi_nuovo = lettore_cartella(args.sito)
    nuova_sitemap = leggi_nuovo("sitemap.xml")
    if not nuova_sitemap:
        print(f"IndexNow: manca {args.sito}/sitemap.xml, nessun invio.")
        return 0

    if args.tutte:
        urls = url_sitemap(nuova_sitemap)
    else:
        leggi_vecchio = lettore_git(args.precedente)
        urls = pagine_cambiate(nuova_sitemap, leggi_nuovo, leggi_vecchio("sitemap.xml"), leggi_vecchio)

    if not urls:
        print("IndexNow: nessuna pagina cambiata dall'ultimo deploy.")
        return 0
    print(f"IndexNow: {len(urls)} pagine da segnalare")
    for url in urls[:20]:
        print(f"  {url}")
    if len(urls) > 20:
        print(f"  ... e altre {len(urls) - 20}")
    if args.prova:
        return 0

    if args.attesa:
        primo = urls[0]
        if not attendi_pubblicazione(primo, leggi_nuovo(percorso_file(primo) or ""), args.attesa):
            print("IndexNow: la versione nuova non risulta ancora online; invio comunque.")

    codice = invia(urls)
    esito = ESITI.get(codice, "risposta inattesa")
    print(f"IndexNow: risposta {codice} ({esito})")
    if codice not in (200, 202):
        # Avviso nel riepilogo di GitHub Actions, senza fermare il deploy
        print(f"::warning title=IndexNow::risposta {codice} ({esito})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
