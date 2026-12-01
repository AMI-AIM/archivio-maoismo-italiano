"""
Pipeline di costruzione del sito: unico elenco ordinato delle fasi.

La usano il Launcher (che mostra ogni fase con la propria interfaccia),
GitHub Actions (.github/workflows/deploy.yml) e il confronto con il sito di
riferimento (tests/confronto.py, solo le fasi di generazione). Per aggiungere,
togliere o spostare una fase basta modificare questo file.

Ordine della generazione: sync_assets per primo; persone e org PRIMA di
generatore; argomenti DOPO generatore (aggiorna la sitemap appena creata);
galleria per ultima.

Uso (di norma la lanciano il Launcher e GitHub Actions):
    python scripts/pipeline.py               tutte le fasi, in ordine
    python scripts/pipeline.py --fase mkdocs una sola fase
    python scripts/pipeline.py --elenco      elenco delle fasi

Ogni fase è un processo separato: alla prima che fallisce la pipeline si
ferma e ne riporta il codice di uscita. Su GitHub Actions ogni fase è un
gruppo richiudibile del log, e quella fallita viene segnalata per nome.
build/ e site/ non vengono svuotate qui: lo fa il Launcher, mentre su GitHub
si parte sempre da una copia pulita.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

ROOT_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT_DIR / "scripts"

# Material for MkDocs stampa un lungo avviso su MkDocs 2.0: requirements.txt
# blocca già mkdocs<2, quindi lo silenziamo.
ENV_MKDOCS = {"NO_MKDOCS_2_WARNING": "true"}

# File scritti dai generatori in build/ che devono arrivare identici in site/:
# MkDocs sostituirebbe sitemap.xml con la propria.
FILE_DA_COPIARE = ("sitemap.xml", "sitemap.txt", "robots.txt", "documenti.json", "soggetti.json")

# (script in scripts/, nome mostrato)
SCRIPT_GENERAZIONE = [
    ("sync_assets.py", "File statici"),
    ("persone.py", "Schede persone"),
    ("org.py", "Schede organizzazioni"),
    ("generatore.py", "Documenti, archivio, home"),
    ("argomenti.py", "Percorsi tematici"),
    ("galleria.py", "Galleria"),
]


class Fase(NamedTuple):
    chiave: str
    nome: str
    comando: list
    cartella: Path = ROOT_DIR
    ambiente: dict = {}


FASI = [
    *(Fase(script.removesuffix(".py"), nome, [sys.executable, script], SCRIPTS_DIR)
      for script, nome in SCRIPT_GENERAZIONE),
    Fase("mkdocs", "Costruzione del sito (MkDocs)",
         [sys.executable, "-m", "mkdocs", "build", "--quiet"], ambiente=ENV_MKDOCS),
    Fase("file-seo", "Sitemap, robots e JSON",
         [sys.executable, str(Path(__file__).resolve()), "--copia-file-seo"]),
    Fase("controllo", "Controllo del sito",
         [sys.executable, str(SCRIPTS_DIR / "controlla_sito.py"), str(ROOT_DIR / "site")]),
]


def copia_file_seo(build=ROOT_DIR / "build", site=ROOT_DIR / "site"):
    """Copia FILE_DA_COPIARE da build/ a site/. Restituisce i nomi di quelli mancanti."""
    mancanti = [nome for nome in FILE_DA_COPIARE if not (build / nome).is_file()]
    if mancanti:
        return mancanti
    for nome in FILE_DA_COPIARE:
        shutil.copyfile(build / nome, site / nome)
    return []


def esegui(fasi):
    """Esegue le fasi in ordine; restituisce 0 o il codice della prima fallita."""
    su_github = os.environ.get("GITHUB_ACTIONS") == "true"
    for fase in fasi:
        print(f"::group::{fase.nome}" if su_github else f"\n=== {fase.nome}", flush=True)
        codice = subprocess.run(fase.comando, cwd=fase.cartella,
                                env={**os.environ, **fase.ambiente}).returncode
        if su_github:
            print("::endgroup::", flush=True)
        if codice:
            messaggio = f"fase «{fase.nome}» ({fase.chiave}) fallita con codice {codice}"
            print(f"::error::{messaggio}" if su_github else f"ERRORE: {messaggio}", flush=True)
            return codice
    return 0


def main(argomenti=None):
    parser = argparse.ArgumentParser(description="Costruisce il sito AMI.")
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument("--fase", choices=[f.chiave for f in FASI], help="esegue una sola fase")
    gruppo.add_argument("--elenco", action="store_true", help="mostra le fasi ed esce")
    gruppo.add_argument("--copia-file-seo", action="store_true", help=argparse.SUPPRESS)
    opzioni = parser.parse_args(argomenti)

    if opzioni.elenco:
        for fase in FASI:
            print(f"{fase.chiave:<12} {fase.nome}")
        return 0
    if opzioni.copia_file_seo:
        mancanti = copia_file_seo()
        if mancanti:
            print(f"ERRORE: mancano in build/: {', '.join(mancanti)}")
            return 1
        print(f"Copiati in site/: {', '.join(FILE_DA_COPIARE)}")
        return 0
    return esegui([f for f in FASI if opzioni.fase in (None, f.chiave)])


if __name__ == "__main__":
    # Su Windows la console può non essere UTF-8 (accenti, «»).
    for flusso in (sys.stdout, sys.stderr):
        if hasattr(flusso, "reconfigure"):
            flusso.reconfigure(encoding="utf-8")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    sys.exit(main())
