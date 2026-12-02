# 005 — Make swapped text enter visibly (citation format, original/translation)

- **Status**: DONE (2026-12-02; verified in headless Chromium; feel check on a real screen pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02, including plans 001-004; find anchors by content, line numbers are approximate)
- **Severity**: LOW (missed opportunity)
- **Category**: Missed opportunities
- **Estimated scope**: 4 files (`assets/javascripts/documenti.js`, `assets/javascripts/navigazione.js`, `assets/stylesheets/documenti.css`, `DESIGN.md`), ~50 lines

## Problem

Three controls replace a block of text instantly, with no sign that anything happened:

1. **Citation format tabs on document pages** (Chicago, MLA, BibTeX, Semplice). Clicking a tab rewrites `.citazione-testo` with `innerHTML`. Chicago and MLA look alike, so readers can't tell the text changed.

   ```js
   // assets/javascripts/documenti.js:~628 — current
   var tabs = panel.querySelectorAll('.citazione-tab');
   tabs.forEach(function (tab) {
     tab.addEventListener('click', function () {
       currentFormat = this.dataset.formato;
       if (!citations) {
         citations = buildCitations(payload);
       }
       renderFormat();
     });
   });
   ```
   (`renderFormat()` does `textElement.innerHTML = citations[currentFormat] || …`; `textElement` is the `.citazione-testo` div.)

2. **The same tabs on "Il progetto"** (`assets/javascripts/navigazione.js`, block "IL PROGETTO — COME CITARE L'AMI"). Here `testo` is `#progetto-citazione-testo`, which also has the class `citazione-testo`:

   ```js
   // assets/javascripts/navigazione.js:~336 — current
   if (schede) {
     schede.hidden = false;
     schede.querySelectorAll(".citazione-tab").forEach(function (b) {
       b.addEventListener("click", function () { mostra(b.dataset.formato); });
     });
   }
   ```

3. **Original/translation switch on document pages** (`.lingua-btn`). It toggles `hidden` on the `[data-lingua-content]` blocks (class `lingua-content`):

   ```js
   // assets/javascripts/documenti.js:~562 — current
   buttons.forEach(function (button) {
     button.addEventListener('click', function () {
       var lingua = this.dataset.lingua;
       buttons.forEach(function (b) {
         b.classList.toggle('lingua-btn--active', b === button);
       });
       contents.forEach(function (content) {
         content.hidden = content.dataset.linguaContent !== lingua;
       });
     });
   });
   ```

## Target

- After a **pointer** click, the new text enters in **150ms**: opacity from 0
  and `filter: blur(2px)` to normal, with `var(--ami-ease-out)`
  (`cubic-bezier(0.23, 1, 0.32, 1)`, `assets/stylesheets/extra.css:9`).
  It reuses the existing keyframes `ami-etichetta-entra`
  (`from { opacity: 0; filter: blur(2px); }`, `assets/stylesheets/documenti.css`),
  which the "Copia" label already uses.
- After a **keyboard** activation (Enter or Space give a `click` with
  `event.detail === 0`), the text changes instantly, with no animation.
- The first render, when the panel opens or the page loads, never animates.
  Only the click handlers trigger it.
- The class is removed when the animation ends, so it never replays when a
  hidden panel or a hidden language block becomes visible again. An element
  coming back from `display: none` restarts any animation still applied to it.
- **Reduced motion**: opacity only, with no blur, using the existing keyframes
  `ami-etichetta-entra-ridotta` (`from { opacity: 0; }`). Keyframe animations
  are not affected by Material's reduced-motion rule, which only removes
  transitions, so no `!important` is needed.
- Rapid switching restarts the entrance each time. That's correct here: each
  switch brings in new text.

## Repo conventions to follow

- The "Copia" label already restarts a keyframe entrance by removing the class,
  forcing a reflow and adding it again. Exemplar, `assets/javascripts/documenti.js:~683`:

  ```js
  function cambiaEtichetta(testo) {
    etichetta.classList.remove('is-entrata');
    void etichetta.offsetWidth;
    etichetta.textContent = testo;
    etichetta.classList.add('is-entrata');
  }
  ```

- Pointer-only animation via `event.detail === 0` is already used by the
  "Archivio" menu (`assets/javascripts/navigazione.js`, click listener with `is-da-tastiera`).
- JS is ES5 (`var`, `function`). `documenti.js` uses single quotes and 4-space
  indent inside its main function; `navigazione.js` uses double quotes and
  2-space indent. Comments are in Italian.
- Curves: only `--ami-ease-out` / `--ami-ease-in-out`. Do not use the
  "Copia" exception curve `cubic-bezier(0.2, 0, 0, 1)` here.

## Steps

1. **`assets/javascripts/documenti.js`**: immediately **before** the two comment lines
   ```js
       // ==========================================================
       // 3. TOGGLE BILINGUE
   ```
   insert this helper (same 4-space indentation):
   ```js
       // Testo che cambia sotto un clic (formato della citazione, lingua): il
       // nuovo entra sfocato in 150ms (documenti.css, .is-entrata). Solo col
       // puntatore: un clic da tastiera (Invio/Spazio) ha detail 0 e cambia
       // subito. La classe si toglie a fine animazione, cosi' non riparte
       // quando il pannello o il testo nascosto tornano visibili.
       function entraTesto(el, event) {
         el.classList.remove('is-entrata');
         if (!event || event.detail === 0) return;
         void el.offsetWidth;
         el.classList.add('is-entrata');
         el.addEventListener('animationend', function fine(e) {
           if (e.target !== el) return;
           el.classList.remove('is-entrata');
           el.removeEventListener('animationend', fine);
         });
       }

   ```

2. **`assets/javascripts/documenti.js`**: in the language-switch handler shown
   in Problem 3, change `button.addEventListener('click', function () {` to
   `button.addEventListener('click', function (event) {`, and replace
   ```js
           contents.forEach(function (content) {
             content.hidden = content.dataset.linguaContent !== lingua;
           });
   ```
   with
   ```js
           contents.forEach(function (content) {
             content.hidden = content.dataset.linguaContent !== lingua;
             if (content.hidden) content.classList.remove('is-entrata');
             else entraTesto(content, event);
           });
   ```

3. **`assets/javascripts/documenti.js`**: in the citation-tab handler shown in
   Problem 1, change `tab.addEventListener('click', function () {` to
   `tab.addEventListener('click', function (event) {`, and right after the line
   `renderFormat();` inside that handler add:
   ```js
             entraTesto(textElement, event);
   ```
   Do NOT add it to the other `renderFormat()` calls (panel opening, copy button).

4. **`assets/javascripts/navigazione.js`**: in the "IL PROGETTO" block, immediately
   **after** the line `var schede = pannello.querySelector(".citazione-tabs");`, insert:
   ```js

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
   ```
   Then replace
   ```js
         b.addEventListener("click", function () { mostra(b.dataset.formato); });
   ```
   with
   ```js
         b.addEventListener("click", function (event) {
           mostra(b.dataset.formato);
           entraTesto(event);
         });
   ```
   Note: in this block `function mostra` is declared below the inserted code;
   JS hoisting makes that fine, so do not move anything.

5. **`assets/stylesheets/documenti.css`**: immediately **after** the rule
   ```css
   @keyframes ami-etichetta-entra-ridotta {
     from { opacity: 0; }
   }
   ```
   insert:
   ```css

   /* Formato della citazione o lingua del testo cambiati col puntatore: il
      testo nuovo entra sfocato in 150ms, come l'etichetta di "Copia" (la
      classe la mette e la toglie il JS, solo per i clic del puntatore). Con
      il movimento ridotto, sola dissolvenza. */
   .citazione-testo.is-entrata,
   .lingua-content.is-entrata {
     animation: ami-etichetta-entra 150ms var(--ami-ease-out);
   }
   @media (prefers-reduced-motion: reduce) {
     .citazione-testo.is-entrata,
     .lingua-content.is-entrata {
       animation-name: ami-etichetta-entra-ridotta;
     }
   }
   ```

6. **`DESIGN.md`**, section `## Motion`: right **after** the bullet that starts
   `- **Menu «Archivio»:**`, add:
   ```markdown
   - **Testo che cambia** (formato della citazione, originale/traduzione): cambiato col puntatore, il testo nuovo entra in 150ms con dissolvenza e 2px di sfocatura (`--ami-ease-out`, stessi keyframes dell'etichetta «Copia»); da tastiera cambia subito. Con il movimento ridotto resta la sola dissolvenza.
   ```

## Boundaries

- Do NOT animate the first render, the panel opening, or the copy-button path.
- Do NOT change the keyframes `ami-etichetta-entra` / `ami-etichetta-entra-ridotta` or the "Copia" label rules.
- Do NOT touch the gallery viewer (it has no format tabs) or any other file.
- Do NOT use transitions here, and do NOT add `!important`.
- If an anchor is not found with the content described (drift), STOP and report.

## Verification

- **Mechanical**: `node --check assets/javascripts/documenti.js` and `node --check assets/javascripts/navigazione.js` print nothing (no syntax error). `python scripts/pipeline.py` finishes with no failed stage.
- **Feel check** (served site, desktop):
  - a document page: "Cita questo documento", then click MLA, Chicago and BibTeX with the mouse. Each time the new citation comes in softly. In DevTools Animations at 10%: 150ms, fast at the start, blur gone by the end;
  - Tab to a format button and press Enter or Space: the text changes instantly;
  - close the panel and reopen it: no animation replays;
  - a document with "Originale / Traduzione": clicking with the mouse brings in the other text softly; switching back and forth never replays an old animation;
  - `progetto/`, "Come citare": the same with the mouse and the keyboard;
  - Rendering → prefers-reduced-motion: reduce: a fade only, with no blur.
- **Done when**: pointer switches animate, keyboard switches and first renders don't, and nothing replays on reopen.
