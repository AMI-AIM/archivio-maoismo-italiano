// ============================================================
// NAVIGAZIONE: drawer mobile + menu a tendina dell'header
// ============================================================
// Gestisce in modo accessibile i due menu costruiti in
// overrides/partials/header.html:
//
// 1) DRAWER MOBILE. Lo stato vive nel checkbox #__drawer (lo stesso che
//    usano Material e il CSS). Il pulsante hamburger lo commuta e tiene
//    sincronizzato aria-expanded; all'apertura il focus entra nel menu,
//    resta intrappolato al suo interno (Tab / Maiusc+Tab) e alla chiusura
//    (Esc, pulsante "Chiudi", tocco sull'overlay) torna all'hamburger.
//    Mentre e' aperto il resto della pagina e' inerte (il lettore di
//    schermo resta nel menu) e non scorre.
//
// 2) DROPDOWN DELL'HEADER ("Archivio"). Pattern "disclosure": il trigger
//    e' un <button> con aria-expanded; si apre con clic, Invio, Spazio o
//    freccia giu' (non al passaggio del mouse: l'apertura al passaggio
//    faceva si' che il clic successivo richiudesse il menu). Si chiude con
//    Esc (il focus torna al trigger), con un clic fuori o quando il focus
//    esce dalla voce.
(function () {
  "use strict";

  /* ------------------------------------------------------------
     1) DRAWER MOBILE
     ------------------------------------------------------------ */
  var toggle = document.getElementById("__drawer");
  var hamburger = document.getElementById("hamburger-btn");
  var drawer = document.getElementById("custom-drawer");
  var closeBtn = document.getElementById("drawer-close");

  if (toggle && hamburger && drawer) {
    var focusabili = function () {
      return Array.prototype.slice.call(
        drawer.querySelectorAll('a[href], button:not([disabled])')
      );
    };

    // Pagina sotto il menu: inerte e ferma finche' il drawer e' aperto.
    // Si rendono inerti i figli diretti del body tranne il drawer, il suo
    // overlay, i checkbox di stato e gli script; si ricordano quelli toccati
    // per restituirli tali e quali.
    var resiInerti = [];
    var bloccaPagina = function (blocca) {
      document.documentElement.classList.toggle("ami-drawer-aperto", blocca);
      if (blocca) {
        Array.prototype.forEach.call(document.body.children, function (el) {
          if (el === drawer || el.id === "drawer-overlay" || el.tagName === "SCRIPT" ||
              el.tagName === "INPUT" || el.inert) return;
          el.inert = true;
          resiInerti.push(el);
        });
      } else {
        resiInerti.forEach(function (el) { el.inert = false; });
        resiInerti = [];
      }
    };

    // Allinea ARIA e focus allo stato del checkbox. "restituisci" indica
    // se, in chiusura, il focus deve tornare all'hamburger (non serve
    // quando la chiusura nasce da un clic su un link del menu).
    var sincronizza = function (restituisci) {
      var aperto = toggle.checked;
      hamburger.setAttribute("aria-expanded", aperto ? "true" : "false");
      hamburger.setAttribute("aria-label", aperto ? "Chiudi il menu" : "Apri il menu");
      bloccaPagina(aperto);
      if (aperto) {
        var primo = drawer.querySelector(".md-drawer__link--active") ||
          drawer.querySelector(".md-drawer__link") || focusabili()[0];
        // Il drawer diventa visibile con la transizione: si attende un
        // frame perche' visibility:hidden impedirebbe il focus.
        window.requestAnimationFrame(function () {
          if (primo) primo.focus({ preventScroll: true });
        });
      } else if (restituisci) {
        // Il focus torna all'hamburger se era nel menu o se si e' perso
        // (tocco sull'overlay: l'etichetta non trattiene il focus, che
        // finirebbe sul body).
        var attivo = document.activeElement;
        if (!attivo || attivo === document.body || drawer.contains(attivo)) {
          hamburger.focus();
        }
      }
    };

    var impostaDrawer = function (aperto, restituisci) {
      if (toggle.checked === aperto) return;
      toggle.checked = aperto;
      sincronizza(restituisci);
    };

    hamburger.addEventListener("click", function () {
      impostaDrawer(!toggle.checked, true);
    });

    if (closeBtn) {
      closeBtn.addEventListener("click", function () {
        impostaDrawer(false, true);
        hamburger.focus();
      });
    }

    // Overlay (label for="__drawer") e qualsiasi altro cambio nativo.
    toggle.addEventListener("change", function () {
      sincronizza(true);
    });

    // Un link interno chiude il drawer prima della navigazione: evita
    // che resti aperto tornando indietro con la cache del browser.
    drawer.addEventListener("click", function (event) {
      if (event.target.closest("a[href]")) impostaDrawer(false, false);
    });

    document.addEventListener("keydown", function (event) {
      if (!toggle.checked) return;

      if (event.key === "Escape") {
        event.preventDefault();
        impostaDrawer(false, true);
        hamburger.focus();
        return;
      }

      // Trappola del focus: il menu e' modale mentre l'overlay copre la
      // pagina, quindi Tab non deve finire sui contenuti sottostanti.
      if (event.key === "Tab") {
        var elementi = focusabili();
        if (!elementi.length) return;
        var primo = elementi[0];
        var ultimo = elementi[elementi.length - 1];
        if (event.shiftKey && document.activeElement === primo) {
          event.preventDefault();
          ultimo.focus();
        } else if (!event.shiftKey && document.activeElement === ultimo) {
          event.preventDefault();
          primo.focus();
        } else if (!drawer.contains(document.activeElement)) {
          event.preventDefault();
          primo.focus();
        }
      }
    });

    // Passando al layout desktop con il drawer aperto (rotazione del
    // tablet, finestra allargata) il menu va chiuso: su desktop e' nascosto.
    var mqDesktop = window.matchMedia("(min-width: 769px)");
    var suCambioLayout = function (e) {
      if (e.matches) impostaDrawer(false, false);
    };
    if (mqDesktop.addEventListener) {
      mqDesktop.addEventListener("change", suCambioLayout);
    } else if (mqDesktop.addListener) {
      mqDesktop.addListener(suCambioLayout);
    }

    // Ritorno con il tasto "indietro" (bfcache): riallinea lo stato.
    window.addEventListener("pageshow", function () {
      if (toggle.checked) impostaDrawer(false, false);
      else sincronizza(false);
    });

    sincronizza(false);
  }

  /* ------------------------------------------------------------
     OMBRA DELL'HEADER: solo quando la pagina e' scorsa
     ------------------------------------------------------------ */
  var testata = document.querySelector(".md-header");
  if (testata) {
    var inAttesa = false;
    var aggiornaOmbra = function () {
      inAttesa = false;
      testata.classList.toggle("ami-header--scorsa", window.scrollY > 0);
    };
    window.addEventListener("scroll", function () {
      if (inAttesa) return;
      inAttesa = true;
      window.requestAnimationFrame(aggiornaOmbra);
    }, { passive: true });
    aggiornaOmbra();
  }

  /* ------------------------------------------------------------
     2) DROPDOWN DELL'HEADER
     ------------------------------------------------------------ */
  var voci = Array.prototype.slice.call(
    document.querySelectorAll(".md-header__nav-item--dropdown")
  );
  if (!voci.length) return;

  var chiudiTutte = function (tranne) {
    voci.forEach(function (voce) {
      if (voce !== tranne) impostaVoce(voce, false);
    });
  };

  var impostaVoce = function (voce, aperta) {
    var trigger = voce.querySelector(".md-header__nav-link--dropdown");
    voce.classList.toggle("is-open", aperta);
    if (trigger) trigger.setAttribute("aria-expanded", aperta ? "true" : "false");
  };

  voci.forEach(function (voce) {
    var trigger = voce.querySelector(".md-header__nav-link--dropdown");
    var menu = voce.querySelector(".md-header__dropdown-menu");
    if (!trigger || !menu) return;

    var link = function () {
      return Array.prototype.slice.call(menu.querySelectorAll("a[href]"));
    };
    trigger.addEventListener("click", function (event) {
      var aperta = !voce.classList.contains("is-open");
      chiudiTutte(voce);
      // Aperto da tastiera (Invio/Spazio danno un click con detail 0):
      // niente animazione, il menu compare subito (extra.css).
      voce.classList.toggle("is-da-tastiera", event.detail === 0);
      impostaVoce(voce, aperta);
    });

    trigger.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        chiudiTutte(voce);
        voce.classList.add("is-da-tastiera");
        impostaVoce(voce, true);
        var primo = link()[0];
        if (primo) primo.focus();
      }
    });

    // Frecce su/giu' tra le voci del menu aperto, Home/Fine alla prima e
    // all'ultima (Tab funziona comunque).
    menu.addEventListener("keydown", function (event) {
      var tasti = ["ArrowDown", "ArrowUp", "Home", "End"];
      if (tasti.indexOf(event.key) === -1) return;
      var elenco = link();
      var i = elenco.indexOf(document.activeElement);
      if (i === -1) return;
      event.preventDefault();
      var prossimo;
      if (event.key === "Home") prossimo = elenco[0];
      else if (event.key === "End") prossimo = elenco[elenco.length - 1];
      else if (event.key === "ArrowDown") prossimo = elenco[(i + 1) % elenco.length];
      else prossimo = elenco[(i - 1 + elenco.length) % elenco.length];
      prossimo.focus();
    });

    voce.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && voce.classList.contains("is-open")) {
        event.preventDefault();
        impostaVoce(voce, false);
        trigger.focus();
      }
    });

    // Il focus esce dalla voce (Tab oltre l'ultimo link): si chiude.
    voce.addEventListener("focusout", function (event) {
      if (!voce.contains(event.relatedTarget)) impostaVoce(voce, false);
    });
  });

  document.addEventListener("click", function (event) {
    voci.forEach(function (voce) {
      if (!voce.contains(event.target)) impostaVoce(voce, false);
    });
  });
})();

// ============================================================
// "IL PROGETTO" — COME CITARE L'AMI
// ============================================================
// Stessi formati e stesso pannello di "Cita questo documento" nelle
// schede (documenti.js): Chicago, MLA, BibTeX, Semplice, con la data di
// consultazione di oggi. Senza JavaScript resta la forma semplice scritta
// in progetto.md, con "[data di consultazione]".
(function () {
  var testo = document.getElementById("progetto-citazione-testo");
  if (!testo) return;
  var pannello = testo.parentNode;
  var schede = pannello.querySelector(".citazione-tabs");

  // Formato cambiato col puntatore: il testo nuovo entra sfocato in 150ms
  // (documenti.css, .is-entrata); da tastiera (detail 0) cambia subito.
  // La classe si toglie a fine animazione.
  function entraTesto(event) {
    testo.classList.remove("is-entrata");
    if (!event || event.detail === 0) return;
    void testo.offsetWidth;
    testo.classList.add("is-entrata");
  }
  testo.addEventListener("animationend", function (e) {
    if (e.target === testo) testo.classList.remove("is-entrata");
  });
  var pulsante = document.getElementById("progetto-citazione-copia");

  // Link da citare: <meta name="ami-permalink"> (overrides/main.html), cioe'
  // il link permanente di w3id.org se configurato in mkdocs.yml.
  var meta = document.querySelector('meta[name="ami-permalink"]');
  var URL_AMI = (meta && meta.content) || "https://ami-aim.github.io/archivio-maoismo-italiano/";
  if (URL_AMI.slice(-1) !== "/") URL_AMI += "/";
  // A video l'URL va a capo solo dopo le "/" (non sul trattino di
  // "archivio-maoismo", che sembrerebbe una sillabazione); il testo
  // copiato resta l'URL esatto. Stessa forma di raccolta.url_citazione_html.
  var URL_HTML = '<span class="citazione-url"><span>https://</span>' +
    URL_AMI.replace(/^https:\/\//, "").split("/").filter(Boolean).map(function (parte) {
      return "<wbr><span>" + parte.replace(/[&<>"]/g, "") + "/</span>";
    }).join("") + "</span>";
  var TITOLO = "Archivio del Maoismo Italiano (AMI)";
  var oggi = new Date();
  var iso = oggi.getFullYear() + "-" + String(oggi.getMonth() + 1).padStart(2, "0") +
    "-" + String(oggi.getDate()).padStart(2, "0");
  var it = iso;
  try {
    it = new Intl.DateTimeFormat("it-IT", { day: "numeric", month: "long", year: "numeric" }).format(oggi);
  } catch (e) { /* resta la data ISO */ }

  // Sito web curato: il curatore al posto dell'autore ("a cura di",
  // MLA "curatore"), nessun anno di pubblicazione (non dichiarato).
  var formati = {
    chicago: "Masci, Ivan, a cura di. <em>" + TITOLO + "</em>. Consultato il " + it + ". " + URL_HTML + ".",
    mla: "Masci, Ivan, curatore. <em>" + TITOLO + "</em>, " + URL_HTML + ". Consultato il " + it + ".",
    // @online (biblatex): risorsa web; nessun anno, perche' quello di
    // pubblicazione del sito non e' dichiarato (urldate = consultazione).
    bibtex: [
      "@online{ami,",
      "  title = {Archivio del Maoismo Italiano ({AMI})},",
      "  editor = {Masci, Ivan},",
      "  url = {" + URL_HTML + "},",
      "  urldate = {" + iso + "}",
      "}"
    ].join("\n"),
    semplice: "Masci, Ivan (a cura di), <em>" + TITOLO + "</em>, " + URL_HTML + ", consultato il " + it + "."
  };
  var corrente = "chicago";

  function mostra(formato) {
    corrente = formato;
    testo.innerHTML = formati[formato];
    if (!schede) return;
    schede.querySelectorAll(".citazione-tab").forEach(function (b) {
      var attivo = b.dataset.formato === formato;
      b.classList.toggle("citazione-tab--active", attivo);
      b.setAttribute("aria-pressed", attivo ? "true" : "false");
    });
  }

  if (schede) {
    schede.hidden = false;
    schede.querySelectorAll(".citazione-tab").forEach(function (b) {
      b.addEventListener("click", function (event) {
        mostra(b.dataset.formato);
        entraTesto(event);
      });
    });
  }
  mostra(corrente);

  if (!pulsante || !navigator.clipboard) return;
  var etichetta = pulsante.querySelector(".citazione-copia__etichetta") || pulsante;
  var originale = etichetta.textContent;
  pulsante.hidden = false;
  pulsante.setAttribute("aria-live", "polite");

  // Cambia la parola e la fa entrare sfocata (documenti.css, .is-entrata):
  // la classe va tolta e rimessa per far ripartire l'animazione.
  function cambiaEtichetta(nuovo) {
    etichetta.classList.remove("is-entrata");
    void etichetta.offsetWidth;
    etichetta.textContent = nuovo;
    etichetta.classList.add("is-entrata");
  }

  pulsante.addEventListener("click", function () {
    var semplice = testo.innerText;
    var copia = (window.ClipboardItem && corrente !== "bibtex")
      ? navigator.clipboard.write([new ClipboardItem({
          "text/html": new Blob([testo.innerHTML], { type: "text/html" }),
          "text/plain": new Blob([semplice], { type: "text/plain" })
        })])
      : navigator.clipboard.writeText(semplice);
    copia.then(function () {
      cambiaEtichetta("Copiato");
      pulsante.classList.add("is-copiato");
      setTimeout(function () {
        cambiaEtichetta(originale);
        pulsante.classList.remove("is-copiato");
      }, 1500);
    }).catch(function () {
      // Appunti non disponibili: si seleziona il testo e lo si dice.
      var range = document.createRange();
      range.selectNodeContents(testo);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      cambiaEtichetta("Testo selezionato: copialo");
      setTimeout(function () { cambiaEtichetta(originale); }, 3000);
    });
  });
})();

// Scheda della raccolta ("Il progetto"): su telefono parte chiusa, il
// sommario dice quanti campi contiene. Su desktop resta aperta.
(function () {
  var scheda = document.querySelector("details.scheda-raccolta");
  if (!scheda) return;
  if (window.matchMedia("(max-width: 600px)").matches) {
    scheda.open = false;
  }
  // "Nascondi i campi" in fondo alla scheda aperta: chiude e riporta al
  // sommario, cosi' non si resta a meta' pagina.
  var chiudi = scheda.querySelector(".scheda-raccolta__chiudi-fondo");
  var sommario = scheda.querySelector("summary");
  if (chiudi && sommario) {
    chiudi.addEventListener("click", function () {
      scheda.open = false;
      sommario.scrollIntoView({ block: "center" });
      sommario.focus({ preventScroll: true });
    });
  }
})();
