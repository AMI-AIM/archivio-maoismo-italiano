# Wikidata: elemento per l'AMI

Dichiarazioni per creare su Wikidata l'elemento dell'archivio. Identificativi
verificati sull'API di Wikidata il 05/12/2026.

## Prima di creare

1. Cercare "Archivio del Maoismo Italiano" e "maoismo-italiano" su
   <https://www.wikidata.org>: se l'elemento esiste già, si aggiunge a quello.
2. Entrare con il proprio account Wikidata.

## Dichiarazioni

| Proprietà | Valore | Note |
| --- | --- | --- |
| etichetta (it, en) | Archivio del Maoismo Italiano | nome proprio, uguale nelle due lingue |
| descrizione (it) | archivio digitale di fonti primarie sul maoismo in Italia | |
| descrizione (en) | digital archive of primary sources on Maoism in Italy | |
| alias (it, en) | AMI | |
| P31 istanza di | Q1224984 archivio digitale | |
| P17 paese | Q38 Italia | |
| P921 soggetto principale | Q167651 maoismo | |
| P407 lingua dell'opera | Q652 italiano | lingua del sito |
| P1448 nome ufficiale | it: Archivio del Maoismo Italiano | |
| P1813 nome in breve | it: AMI | |
| P856 sito web ufficiale | https://w3id.org/maoismo-italiano/ | link permanente (§21 di CONVENZIONI.md) |
| P8768 catalogo online | https://w3id.org/maoismo-italiano/documenti/ | |
| P1324 repository del codice sorgente | https://github.com/AMI-AIM/archivio-maoismo-italiano | |
| P571 data di fondazione | 2026 (precisione: anno) | primo commit: 22/07/2026 |

Non indicate, di proposito:
- **licenza (P275)**: la licenza MIT copre il codice, non i contenuti; il sito
  non dichiara una licenza per schede e immagini;
- **curatore (P1640)**: richiede un elemento Wikidata per la persona, e
  Wikidata sconsiglia di crearne uno per sé stessi.

## Testo per QuickStatements

<https://quickstatements.toolforge.org>, "Nuovo batch", formato V1 (separatore:
tabulazione). Se QuickStatements non è disponibile per l'account, le stesse
dichiarazioni si inseriscono a mano dalla tabella sopra.

```
CREATE
LAST	Lit	"Archivio del Maoismo Italiano"
LAST	Len	"Archivio del Maoismo Italiano"
LAST	Dit	"archivio digitale di fonti primarie sul maoismo in Italia"
LAST	Den	"digital archive of primary sources on Maoism in Italy"
LAST	Ait	"AMI"
LAST	Aen	"AMI"
LAST	P31	Q1224984
LAST	P17	Q38
LAST	P921	Q167651
LAST	P407	Q652
LAST	P1448	it:"Archivio del Maoismo Italiano"
LAST	P1813	it:"AMI"
LAST	P856	"https://w3id.org/maoismo-italiano/"
LAST	P8768	"https://w3id.org/maoismo-italiano/documenti/"
LAST	P1324	"https://github.com/AMI-AIM/archivio-maoismo-italiano"
LAST	P571	+2026-00-00T00:00:00Z/9
```

## Elemento creato: Q142389006

<https://www.wikidata.org/wiki/Q142389006>, creato il 05/12/2026. Al
controllo dello stesso giorno mancavano ancora P407 (lingua: italiano) e P1324
(repository del codice).

Il sito lo collega con `extra.ami_wikidata` in `mkdocs.yml`: `sameAs` nel
JSON-LD WebSite della home e nella `Collection` (`isPartOf`) di ogni scheda
documento (`core/schema_generator.py`, `tests/test_wikidata.py`). Per
cambiarlo o toglierlo basta quella riga; dopo una modifica che cambia le
schede va aumentata `SCHEDA_TEMPLATE_VERSION` in `core/schede.py`, altrimenti
la cache locale riusa le schede vecchie.
