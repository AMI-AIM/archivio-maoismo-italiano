# Convenzioni del codice (technical debt register)

Questo documento registra le **discordanze note** nel codice di AMI e le regole
da seguire per non aggravarle. Ogni voce indica lo stato attuale e la direzione
consigliata per i nuovi contributi. Revisione del 10/10/2026: tolte le voci
risolte, aggiornate quelle superate dal codice, sezioni rinumerate.

## 1. Percorsi degli asset
- Negli URL generati dagli script usare sempre `site_path('...')`
  (`scripts/core/site_config.py`, URL derivati da `site_url` di `mkdocs.yml`):
  un percorso che inizia con "/" senza il prefisso del progetto si rompe su
  GitHub Pages (lo segnala `controlla_sito.py`, §15).
- Tutti i fogli di stile si caricano da un solo canale, `extra_css` di
  `mkdocs.yml` (extra, documenti, galleria, archivio, argomenti, home,
  soggetti, soggetti-indice). I generatori non inseriscono più `<link>` ai CSS.
  Un nuovo foglio va aggiunto lì, nell'ordine giusto della cascata.

## 2. Stile CSS
Fonte unica: i fogli in `assets/stylesheets/*.css`, con i token `--ami-*`
(blocco `:root` di `extra.css`). Sono asset statici versionati;
`sync_assets.py` li copia in `build/` e fallisce se home.css, archivio.css,
argomenti.css o fonts.css mancano. Nessuno script generatore né template di
`overrides/` contiene blocchi `<style>`.
Stili `style="..."` nell'HTML generato: ne resta uno solo, voluto, il
gradiente delle card dei percorsi senza immagine (`argomenti.py`), perché il
colore viene dai dati. Per nascondere un elemento usare l'attributo `hidden`
(e, se il foglio gli dà un `display`, una regola `[hidden] { display: none }`),
non `style="display:none"`.
Decisioni prese (set. 2026):
- **Solo light mode**: il tema scuro MkDocs slate e' abbandonato; `mkdocs.yml`
  fissa `scheme: default` senza toggle e i selettori slate sono stati rimossi
  da `extra.css`. Non reintrodurli.
- **Rosso brand = `#b71c1c`**, definito una sola volta come
  `--md-primary-fg-color` in `extra.css`; ovunque si usa la variabile.
  `palette.primary: red` di MkDocs resta solo per i componenti nativi del tema.
Stili della home (consolidati a dic. 2026): stanno tutti in `home.css`, titoli
di sezione, copertine in caricamento o in errore e date delle persone compresi.
In `extra.css` restano solo le parti condivise: banner, righe di catalogo,
avatar «a timbro» e anelli di focus. Non ridefinirvi classi della sola home.
Verificato confrontando gli stili calcolati di tutti gli elementi della home,
prima e dopo, a sei larghezze (da 375 a 1400px): nessuna differenza.

### 2.1 Scala tipografica unificata (token `--ami-font-size-*`)
Definita in `extra.css` nel blocco `:root`. Material porta la radice a 20px
(125%), quindi 1rem = 20px. Tutti i CSS custom usano i token, non valori grezzi:
- font-size: 2xs 0.65 (13px) · xs 0.7 (14px) · sm 0.75 (15px) · base 0.8 (16px)
  · md 0.9 (18px) · lg 1.05 (21px) · xl 1.3 (26px) · 2xl 1.8 (36px)
  · 3xl 2.2 (44px) rem; `lead` 1.1rem per l'apertura del Progetto
- line-height: tight 1.2 · snug 1.35 · normal 1.5 · relaxed 1.6
- letter-spacing: tighter -0.02 · tight -0.01 · normal 0 · wide 0.03 · wider 0.05 (em)
- pesi: `--fw-title` 900 · `--fw-heading` 750 · `--fw-emph` 600 ·
  `--fw-text` 400 · `--fw-label` 700
Eccezioni deliberate NON tokenizzate: display enormi di argomenti.css (5.5rem,
4rem), `line-height: 1`/`2` strutturali, px nei componenti nativi del tema.
Nei commenti dei CSS indicare i px con la radice a 20px (sm = 15px, non 14):
alcuni commenti di home.css riportano ancora i valori vecchi.
Regola: nuovo CSS va in `assets/stylesheets/`, parametrizzato con `--ami-*`.
Prima di aggiungere una regola, verificare che la classe esista negli output
dei generatori (in passato sono stati rimossi molti selettori mai usati).

## 3. Frontend JavaScript
- Script vanilla senza build step: niente minificazione né dipendenze.
- Ogni script è caricato solo dalle pagine che lo usano (blocco `scripts` di
  `overrides/main.html`) e controlla comunque la presenza dei propri elementi.
- `getElementById` per gli elementi con id, `querySelector` per il resto:
  entrambi vanno bene, non è un debito da rimborsare.

## 4. Pipeline unica: `scripts/pipeline.py` (dic. 2026)
Le fasi (file statici, persone, organizzazioni, documenti, percorsi, galleria,
MkDocs, copia di sitemap e JSON, controllo) sono elencate **solo** in `FASI` di
`scripts/pipeline.py`. La usano:
- il Launcher, che mostra ogni fase con la propria interfaccia;
- GitHub Actions (`python scripts/pipeline.py`): nel log ogni fase è un gruppo
  richiudibile, e quella che fallisce viene segnalata per nome;
- `tests/confronto.py`, per le sole fasi di generazione.

Per aggiungere o spostare una fase si modifica solo quel file. Supera la scelta
del 29/09/2026 di tenere due elenchi separati: le fasi restano distinte nei log.
La copia di sitemap, robots e JSON da `build/` a `site/`, prima solo su GitHub,
ora avviene anche in locale: `site/` contiene la stessa sitemap pubblicata.

### Pubblicazione git del Launcher
`git_sync_pubblicazione()` esegue `pull --rebase --autostash → add → commit → push`.
**Dal 04/10/2026 l'add è selettivo**: solo i percorsi di `PERCORSI_PUBBLICATI`
(in testa a `Launcher.py`: oggi comprende anche `documentazione/` e `tests/`); i file
modificati altrove vengono elencati a schermo ma non committati. Per pubblicare
un nuovo file o cartella in radice, aggiungerlo alla lista.
Il pull iniziale
recupera i commit fatti altrove (es. merge GitHub) prima di spingere, evitando il
rifiuto non-fast-forward. Testato con remoto bare locale (storia divergente +
worktree sporco: rebase lineare, modifiche preservate, push ricevuto).

## 5. Date
Convenzione di data entry italiana `gg/mm/aaaa`. `utils.formatta_data` accetta
solo formati non ambigui (`aaaa-mm-gg`, `aaaa-mm`, `mm/aaaa`, anni e date
incerte come `196?`) e `gg/mm/aaaa`: "05/12/1970" è sempre il 5 dicembre.
Il vecchio ripiego anglofono `mm/gg/aaaa` è stato **tolto** (10/10/2026):
nessuna data del Catalogo lo usava. Una data anglofona va convertita
direttamente nel foglio. Non aggiungere formati ambigui; ogni nuovo formato
vuole un caso in `tests/test_formati.py` (c'è già quello che verifica che
"12/25/1968" non venga letto come 25 dicembre).

## 6. Dipendenze Python
Dipendenze dirette: `requirements.txt` (pandas, openpyxl, requests, Pillow, mkdocs,
mkdocs-material, lxml, rich, rjsmin), con intervalli di versione bloccati sulla major
(04/10/2026). In particolare `mkdocs<2`: MkDocs 2.0 non è compatibile con
Material for MkDocs. Per aggiornare una dipendenza alla major successiva,
alzare il limite e verificare il sito in locale prima di pubblicare.
**Pillow È una dipendenza** (la scelta di settembre è stata superata):
`core/miniature.py` la usa per generare le miniature WebP delle copertine
scaricate da Internet Archive; se manca, la funzione degrada senza errori
ma le miniature non vengono prodotte. L'avatar `placeholder.webp` resta
invece un asset statico in `assets/immagini/profili/`, copiato da
`sync_assets.py`. `lxml` serve alla validazione XSD di EAD3/EAC-CPF
(`core/ead_export.py`, schemi in `scripts/schemi/`). `rjsmin` (dic. 2026,
senza dipendenze) comprime gli script di `site/javascripts/` a fine build
(hook `scripts/hooks/minifica_css.py`): i sorgenti in `assets/` restano
commentati. Se manca, gli script si pubblicano non compressi.

**Versioni esatte: `requirements.lock`** (dic. 2026), con tutte le dipendenze,
dirette e indirette. Lo installano la CI e chi lavora in locale. La prima
versione riprende i pacchetti del deploy riuscito del 29/10/2026. Contiene
anche `colorama` e `tzdata`, quindi vale sia su Linux sia su Windows. Per
aggiornarlo, in un ambiente virtuale nuovo e vuoto:
1. `pip install -r requirements.txt`, poi `pip check`;
2. copiare le righe di `pip freeze` in `requirements.lock`, lasciando
   l'intestazione e controllando che `colorama` e `tzdata` ci siano ancora;
3. lanciare i test e guardare il sito in locale, poi pubblicare.

`tests/test_pipeline.py` controlla che le versioni siano esatte e che le
dipendenze dirette ci siano tutte. Il lock non contiene hash dei pacchetti.

### Versione Python
Unica fonte: il file `.python-version` nella radice (oggi **3.14**, la versione
usata in locale). GitHub Actions lo legge (`python-version-file` in deploy.yml)
e il Launcher avvisa all'avvio se il Python locale è diverso. Per cambiare
versione: aggiornare solo `.python-version` (verificato il 06/10/2026 che tutte
le dipendenze di requirements.txt hanno pacchetti per 3.14 su Windows e Linux).

## 7. Naming IT/EN misto
Funzioni/pubblico in italiano (`formatta_data`, `scarica_descrizione_ia`),
moduli/meccanismi in inglese (`validator`, `cache_manager`, `json_optimizer`).
Non normalizzare ora (rischio regressioni > beneficio); mantenere coerenza
nel modulo che si tocca.

## 8. Documentazione CLI
Il riferimento completo dei comandi e' il docstring di `Launcher.py` e
la sezione «Gestione del sito: il Launcher» di `README.md` (ott. 2026:
`comandi.txt` è stato fuso nel README e questo file spostato in
`documentazione/`). Aggiornare il README a ogni nuova opzione.

## 9. Font: self-hosted, niente Google Fonts a runtime
I font (Fraunces, Archivo, Courier Prime) sono serviti in locale da
`assets/fonts/*.woff2` + `assets/stylesheets/fonts.css`, caricato solo dal
`<head>` di `overrides/main.html`. Vietato reintrodurre link a
`fonts.googleapis.com`/`fonts.gstatic.com`: il CSS remoto è render-blocking.
Strategia attuale (decisione confermata dal manutentore il 10/10/2026):
`font-display: swap` su tutte le facce, con preload dei due file variabili
(`fraunces-variable.woff2`, `archivo-variable.woff2`), che coprono tutti i pesi.
Con file locali e precaricati lo scambio col fallback è di norma impercettibile;
`block` teneva il testo invisibile fino a 3 s con rete lenta. Le strategie
precedenti (`block` con tre preload, poi `optional`) non vanno ripristinate
senza una nuova decisione del manutentore.
File attuali: `fraunces-variable`, `fraunces-400-italic`, `archivo-variable`,
`courier-prime-400-normal`, `courier-prime-400-italic`, `courier-prime-700-normal`
(il browser scarica solo le facce usate nella pagina). Per cambiare font
sostituire a mano i woff2 e aggiornare `fonts.css`; `sync_assets.py` copia
`fonts/` in `build/` e fallisce se `fonts.css` o i woff2 mancano.

## 10. Export CSV dei dati e messaggi di commit
`scripts/core/export_dati.py`, chiamato dal Launcher subito dopo la
validazione, esporta ogni foglio di `data/dati.xlsx` in `data/export/<foglio>.csv`
(UTF-8 con BOM, apribili in Excel). Scopo: cronologia leggibile riga per riga
su GitHub (l'xlsx è binario) e copia dei dati in formato aperto.
- I CSV sono **derivati**: non modificarli a mano, la fonte resta l'xlsx.
- Il confronto con la versione in HEAD (chiave = prima colonna del foglio)
  produce il messaggio di commit, es. `Dati: Catalogo +2 ~1, Persone -1`,
  con l'elenco degli ID nel corpo.
- La CI non usa i CSV: la generazione del sito legge sempre l'xlsx.
- `.gitattributes` (`* text=auto`) normalizza i fine riga: nel repository LF,
  su Windows CRLF.

## 11. Lettura dei dati: `core/dati.py` (ott. 2026)
Tutti gli script leggono `dati.xlsx` con `leggi_foglio('Catalogo')` (o un
altro foglio): il file viene letto una sola volta per processo, ogni cella è
testo (`dtype=str`, vuoti = `''`), le colonne sono ripulite dagli spazi e,
di default, in minuscolo (`colonne='originali'` per averle come in Excel).
- Regola: **mai più `pd.read_excel` negli script**; usare `leggi_foglio`.
- Un foglio mancante solleva `ErroreDati` (prima alcuni moduli restituivano
  in silenzio un DataFrame vuoto e il sito usciva senza dati o senza link).
- Ogni chiamata restituisce una copia: modificarla non tocca gli altri moduli.
- Verificato al momento dell'introduzione: il sito generato è identico byte
  per byte a quello prodotto dalla versione precedente.

## 12. Errori e avvisi: `core/esito.py` (ott. 2026)
- **ERRORE** = sito rotto o incompleto: lo script esce con codice 1, il
  Launcher non pubblica, GitHub Actions fallisce. **AVVISO** = da sistemare,
  non blocca.
- Negli script: `sys.exit(esito.esegui_script('nome', main))` come punto
  d'ingresso; nelle fasi `esito.passo("descrizione", funzione, ...,
  bloccante=True/False)`; nei moduli `esito.avviso(...)` / `esito.errore(...)`.
  Non usare più `print("[WARN] ...")`: un avviso stampato e basta si perde.
- Classificazione in `generatore.py`: bloccanti schede, indice, JSON di
  ricerca, home, caricamento dati; non bloccanti EAD3/EAC-CPF (anche XML non
  valido rispetto allo schema), scheda raccolta, sitemap, ottimizzazione,
  cache. Le miniature non scaricabili sono un avviso.
- Riepilogo: ogni script aggiunge le sue voci a `.riepilogo-build.json`
  (escluso da Git); il Launcher lo azzera all'avvio e lo stampa prima di
  pubblicare. `python -m scripts.core.esito` mostra quello dell'ultima
  esecuzione. Su GitHub Actions le voci finiscono anche nel riepilogo del run.

## 13. Validazione: `core/validator.py` (riscritto ott. 2026)
Ogni problema riporta foglio, riga di Excel e colonna. Livelli: ERRORE
(blocca), AVVISO, NOTA (informazione, es. nomi citati senza scheda, che per
scelta restano senza link). Controlli principali:
- tutti i fogli: presenza dei fogli e di **tutte** le colonne, anche quelle che
  il sito non mostra (`COLONNE_ATTESE`: eliminarne una è un ERRORE, una
  colonna nuova non ancora in elenco è una NOTA), testi provvisori (TODO, DA FARE, ??) fuori dalle date;
- Catalogo: ID unici e nel formato AMI-0001, titolo, tipo, livello, data
  riconoscibile, Data_normalizzata ISO e coerente con Data, URL di Internet
  Archive (e item non ripetuti), immagine per ogni percorso, nomi di autore
  e organizzazione con scheda, forme varianti usate al posto della forma
  autorizzata;
- Persone/Organizzazioni: ID AMI-P-/AMI-O-, nomi unici, indirizzi di pagina
  non in conflitto, estremi cronologici (1968, 196?, ????) e loro ordine,
  file immagine esistente, Wikidata/VIAF ben formati;
- Relazioni: ID esistenti, nome coerente con la scheda, ID mancante per
  entità che una scheda ce l'hanno, categoria ISAAR, formato delle date,
  relazioni ripetute;
- Raccolta: codici ISAD ben formati e non ripetuti;
- controlli scientifici (dic. 2026), sempre AVVISI: segnalano un caso da
  verificare, non un errore. Norma diversa da quelle ammesse (`NORME_AMMESSE`);
  stesso codice Wikidata o VIAF su più record; nome senza scheda quasi uguale a
  quello di una persona (`SOGLIA_NOMI_SIMILI`). Quest'ultimo non vale per le
  organizzazioni: gruppi diversi hanno spesso nomi quasi identici.

Le fonti per ora non si controllano: le regole arriveranno con i relativi campi.

Se Persone o Organizzazioni hanno problemi strutturali, i controlli
incrociati si saltano (eviterebbero centinaia di falsi allarmi).
Solo controllo dei dati, senza generare nulla: `python -m scripts.core.validator`.

## 14. Generazione deterministica (ott. 2026)
A parità di dati, la generazione deve produrre file identici: è ciò che
permette di confrontare due versioni del sito e di accorgersi di modifiche
involontarie. Regole:
- mai iterare un `set` per produrre output: usare `sorted(...)` oppure
  `list(dict.fromkeys(...))` (toglie i doppioni conservando l'ordine);
- a parità di conteggio, ordinare per nome (es. le "persone più presenti"
  della home: prima `most_common()` sceglieva a caso tra i pari);
- per le date scritte nei file usare `site_config.data_pubblicazione()`, non
  `date.today()`: rispetta SOURCE_DATE_EPOCH, così due generazioni di prova
  con la stessa data sono confrontabili byte per byte. Dal 10/10/2026 la usa
  anche l'hook `hooks/colophon.py` (data «aggiornato il …» del footer).
- se una pagina mostra il peso di un file generato, quel file va scritto con
  fine riga LF su ogni sistema (in binario o con `newline="\n"`). Su Windows i
  CRLF lo rendono più pesante: a dic. 2026 l'EAD3 risultava di 21 kB su
  Windows e 20 su GitHub, e il golden test falliva.

Verificato: generazioni con PYTHONHASHSEED diversi e stessa SOURCE_DATE_EPOCH
producono una cartella build/ identica.

## 15. Controllo del sito finito: `scripts/controlla_sito.py` (ott. 2026)
Gira dopo `mkdocs build`, sia nel Launcher (prima del push) sia su GitHub
Actions (prima del deploy). Sono ERRORI, e bloccano la pubblicazione:
- pagine principali o schede documento mancanti;
- indirizzi della sitemap (build/sitemap.xml) senza pagina;
- JSON-LD non valido, o schede di documenti, persone e organizzazioni che non
  descrivono la propria entità esattamente una volta. Quella descrizione la
  scrivono solo i generatori (`core/schema_generator.py`), non `main.html`;
- documenti.json/soggetti.json illeggibili o con un numero di documenti
  diverso dal Catalogo;
- link, immagini e srcset interni che puntano a file inesistenti, o che
  iniziano con "/" senza il prefisso del progetto (rotti su GitHub Pages).
I link esterni non vengono controllati (servirebbe la rete).
Primo risultato (06/10/2026): la sitemap elencava 4 schede inesistenti
(persone/organizzazioni senza documenti collegati, che per scelta non hanno
pagina); corretto in `generatore.genera_sitemap`.

## 16. Menu e conferma del Launcher (ott. 2026)
- Senza argomenti e con un terminale interattivo (doppio click) il Launcher
  mostra un menu; senza terminale (lancio da un altro programma) pubblica
  come prima. `interattivo()` usa `sys.stdin.isatty()`.
- Struttura di `Launcher.py`: `prepara()` (dipendenze, validazione, export
  CSV), `invalida_cache()`, `genera_sito()` (fasi di
  `scripts/pipeline.py`, riepilogo), `pubblica()` (riepilogo di ciò che cambia,
  conferma, pull/commit/push). `aggiorna()` le esegue in sequenza;
  `anteprima()` usa prepara(esporta=False) + genera_sito() + `mkdocs serve`
  su una porta libera; `solo_validazione()` non genera nulla.
- La conferma arriva PRIMA del `git pull`: rispondendo no non si tocca né il
  repository locale né GitHub. `--si` la salta.
- Nuove voci di menu: aggiungerle a `VOCI_MENU` e a `menu()`, e documentarle
  nel README (sezione «Gestione del sito: il Launcher»).

## 17. Interfaccia del Launcher: `core/interfaccia.py` (ott. 2026)
- Libreria `rich` (in requirements.txt). Senza rich il Launcher funziona
  comunque con un output testuale semplice, così può segnalare le
  dipendenze mancanti.
- Ogni fase: `with ui.fase("Nome") as stato:` (spinner, poi ✓/✗ e durata;
  `stato["dettaglio"]` è il testo grigio a destra). I comandi esterni con
  `ui.esegui([...])`, le funzioni Python che stampano con `ui.cattura(f, ...)`:
  il loro output va nel registro `log/launcher_*.log` (ultimi 30), non a
  schermo. Con `--dettagli` tutto torna a schermo.
- Gruppi e numeri (ott. 2026): `ui.blocco("Generazione")` stampa il titolo
  di un gruppo di fasi; `ui.contatore = (n, totale)` fa comparire «3/9»
  accanto alla fase (rimetterlo a `None` alla fine, in un `finally`). Errori,
  avvisi e note con posizione passano da `ui.messaggio(...)`, che allinea il
  testo a capo e mette in colonne gli elenchi lunghi («…: A, B, C, D»).
- Testata del menu: `stato_progetto()` (ultima pubblicazione, file da
  pubblicare, commit non inviati, Excel aperto) usa solo comandi git di
  lettura con `--no-optional-locks`, senza rete; lo schermo si ripulisce a
  ogni ritorno al menu (`ui.pulisci()`).
- Testo variabile dentro stringhe con markup rich (nomi, messaggi, file):
  passarlo sempre da `ui.esc()`, altrimenti parentesi quadre come "[m-l]"
  vengono lette come stili.
- Ai processi figli il Launcher passa PYTHONIOENCODING=utf-8: l'output con
  lettere accentate arriva intatto nel registro anche su Windows.

## 18. build/ e site/ ripartono da zero (ott. 2026)
`Launcher.genera_sito()` svuota build/ e site/ prima di generare, come
avviene su GitHub Actions. Prima vi restavano file non più prodotti dal
codice (vecchi font, PNG dei percorsi, documenti_chunk_*.json, lazy-load.js),
che finivano nell'anteprima e potevano nascondere un'immagine mancante in
assets/ (argomenti.py la cerca anche in build/). Effetto collaterale: in
locale la cache "schede saltate" di crea_schede non entra più in gioco
(richiede che il file esista già), costo ~1 s. Se lo svuotamento fallisce
su Windows è quasi sempre perché l'anteprima è ancora aperta.
Rimosso codice mai usato: JSONOptimizer.compress_json,
SchemaGenerator.breadcrumb_schema, argomenti.ESCLUDI_DALLA_RICERCA, una
variabile in schede.py (verificato: sito generato identico).

## 19. Test automatici: cartella `tests/` (ott. 2026)
- Libreria standard `unittest`, nessuna dipendenza in più. I file
  `tests/test_*.py` importano i moduli come gli script (`core.*`, tramite
  `tests/_percorsi.py`). Si lanciano con
  `python -m unittest discover -s tests -t .` (anche su GitHub Actions,
  prima della validazione: se falliscono il deploy si ferma).
- `tests/confronto.py` (golden test, voce 6 del menu e, da dic. 2026, anche
  GitHub Actions: con differenze il sito non viene pubblicato): genera
  il sito da `tests/dati_prova.xlsx` in una cartella temporanea, con data e
  ordine fissi, e confronta i file .md/.json/.xml/.txt di build/ (esclusi
  quelli copiati tali e quali da assets/) con `tests/riferimento/`. Dopo una
  modifica voluta all'aspetto delle pagine: `python -m tests.confronto --aggiorna`.
- `tests/dati_prova.xlsx` è un estratto di dati.xlsx (9 documenti, uno per
  tipo più date particolari) senza URL né nomi file: niente rete. Si rifà
  con `python -m tests.crea_dati_prova` (poi aggiornare il riferimento).
- Il riferimento è stato creato su Linux con Python 3.14: se al primo
  confronto su Windows compaiono differenze dovute solo al sistema (es.
  separatori di percorso), vanno accettate una volta con --aggiorna.
- Nuove convenzioni (es. un nuovo formato di data) = nuovo caso in
  `test_formati.py`; nuovi controlli del validatore = nuovo caso in
  `test_validatore.py`.

## 20. Menu a tendina in dati.xlsx (ott. 2026)
Convalida a elenco (errore bloccante in Excel) su Catalogo.Tipo,
Catalogo.Livello, Catalogo.Titolo_attribuito e Relazioni.Categoria_ISAAR,
righe 2-5000. I valori ammessi coincidono con quelli del validatore
(`TIPI_DOCUMENTO`, `LIVELLI`, `SI_NO`, `CATEGORIE_ISAAR`): se si aggiunge un
valore, aggiornare entrambi (in Excel: Dati > Convalida dati).

## 21. Link permanente: w3id.org (dic. 2026)
Le citazioni («Cita questo documento», «Come citare l'AMI») e i riferimenti
nei file EAD3/EAC-CPF usano `site_config.permalink()`, con la base di
`extra.ami_permalink` in `mkdocs.yml`. Se è vuoto si usa `site_url`. Il resto
del sito (navigazione, sitemap, JSON-LD, Open Graph) usa sempre `site_url`.

L'identificativo è `https://w3id.org/maoismo-italiano/`. Rimanda al sito con un
302 e mantiene il resto del percorso, quindi
`https://w3id.org/maoismo-italiano/documenti/AMI-0001/` porta alla scheda.
Il file di regole è nel repository di w3id, `ids/maoismo-italiano/.htaccess`
(pull request perma-id/w3id.org#7377, accettata a dic. 2026).

Per attivarlo, **solo dopo** che la pull request su
github.com/perma-id/w3id.org è stata accettata e il reindirizzamento funziona:
1. `curl -sI https://w3id.org/maoismo-italiano/documenti/AMI-0001/` deve
   rispondere 302 con `location:` verso la scheda su github.io;
2. in `mkdocs.yml`: `ami_permalink: "https://w3id.org/maoismo-italiano/"`;
3. voce 6 del Launcher: accettare il nuovo riferimento (cambiano citazioni,
   EAD3 ed EAC-CPF), poi pubblicare.

Se il sito cambia indirizzo (dominio proprio, altro hosting), non si tocca
`ami_permalink`: si aggiorna la destinazione nel file `.htaccess` di w3id, con
una nuova pull request, e le citazioni già pubblicate continuano a funzionare.

## 22. Manifesti IIIF (dic. 2026)
Internet Archive pubblica per ogni item un manifesto IIIF (Presentation API
3.0): l'elenco ordinato delle pagine, che Mirador, Universal Viewer o Tropy
aprono per confrontare, annotare e citare le pagine. AMI non produce nulla, ne
riporta solo l'indirizzo (`core/iiif.py`):
- nella scheda, azione «Manifesto IIIF» sotto il visore. Il link segue la
  convenzione IIIF del drag-and-drop (`?manifest=`): si trascina dentro un
  visualizzatore; con un clic apre il manifesto;
- in EAD3, un secondo `<dao>` con `localtype="iiif-manifest"`, accanto a quello
  della pagina di Internet Archive;
- nel JSON-LD, `associatedMedia` con `encodingFormat` del profilo IIIF 3.0.

Solo per i documenti a immagini (anche l'audio): per Testo, Testo_bilingue e
Trascrizione Internet Archive non ha immagini e risponde con un errore
(`TIPI_SENZA_IMMAGINI`). Verificato a dic. 2026 su tutti i 110 item del
Catalogo. I dati di prova del golden test non hanno link a Internet Archive:
il link nella scheda lo controlla `tests/test_iiif.py`.

## 23. Elemento Wikidata dell'archivio (dic. 2026)
L'AMI è su Wikidata come Q142389006. Il sito lo collega con `extra.ami_wikidata`
in `mkdocs.yml`: `sameAs` nel JSON-LD WebSite della home e nella `Collection`
(`isPartOf`) di ogni scheda documento (`core/schema_generator.py`,
`tests/test_wikidata.py`). Per cambiarlo o toglierlo basta quella riga.

Una modifica che cambia le schede documento ma non i dati della riga va
accompagnata da un aumento di `SCHEDA_TEMPLATE_VERSION` in `core/schede.py`:
altrimenti la cache locale riusa le schede vecchie. Il golden test non se ne
accorge, perché rigenera sempre da zero.

## 24. File preparatori fuori dal repository (dic. 2026)
Piani, bozze, materiali inviati a servizi esterni e documenti di lavoro restano
sul disco ma non nel repository: sono elencati nella sezione 9 di
`.gitignore` (`plans/`, `documentazione/w3id/`, `documentazione/wikidata.md`,
`DESIGN.md`). Un nuovo file di questo tipo va aggiunto lì. Il Launcher
pubblica solo i percorsi di `PERCORSI_PUBBLICATI`.

## 25. Motori di ricerca: radice del dominio e IndexNow (dic. 2026)
I motori di ricerca leggono `robots.txt` solo alla radice del dominio:
`site/robots.txt` del progetto (sotto `/archivio-maoismo-italiano/`) viene
ignorato, e con esso la sitemap che dichiara. Per questo esiste un secondo
repository, **AMI-AIM/ami-aim.github.io** (GitHub Pages, ramo `main`), con:
- `robots.txt`: dichiara `.../archivio-maoismo-italiano/sitemap.xml`;
- `index.html`: rimanda all'archivio (prima la radice dava 404);
- `032ef118deb3cc7d7aac782d3cf4a6b7.txt`: chiave IndexNow. Alla radice vale
  per tutto il dominio; è pubblica per definizione.

**IndexNow** (Bing, e attraverso Bing DuckDuckGo, Ecosia e altri; Yandex,
Seznam, Naver). Dopo ogni deploy, `scripts/indexnow.py` confronta `site/` con
il deploy precedente (ramo `gh-pages`, letto prima del push) e segnala le
pagine nuove, cambiate o eliminate. La data «aggiornato il …» del piè di
pagina cambia a ogni build e viene ignorata. Attende che la prima pagina sia
online nella versione nuova, poi invia. Un errore non annulla la pubblicazione
(`continue-on-error`) e compare come avviso nel riepilogo di GitHub Actions.
Google non aderisce a IndexNow: per Google valgono la sitemap e Search Console.
Prima segnalazione completa (176 pagine): 06/12/2026, risposta 202.

Se si cambia la chiave, va cambiata in entrambi i repository (`CHIAVE` in
`scripts/indexnow.py` e il file alla radice). Se il footer cambia la frase
«aggiornato il», va aggiornata `_DATA_AGGIORNAMENTO` in `scripts/indexnow.py`,
altrimenti ogni pubblicazione segnala tutte le pagine.
