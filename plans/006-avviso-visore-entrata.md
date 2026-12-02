# 006 — Ease the Internet Archive viewer warning in, instead of a 600px jump

- **Status**: DONE (2026-12-02; verified in headless Chromium; feel check on a real screen pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02, including plans 001-005; find anchors by content, line numbers are approximate)
- **Severity**: MEDIUM (missed opportunity, rare but jarring)
- **Category**: Missed opportunities
- **Estimated scope**: 2 files (`assets/stylesheets/extra.css`, `DESIGN.md`), ~30 lines. CSS only.

## Problem

On a document page, when Internet Archive doesn't respond, `assets/javascripts/ia-status.js`
(function that builds `.ia-visore-avviso`, ~line 450) inserts a warning strip
at the top of the viewer container and adds the class `embed-container--guasto`:

```js
// assets/javascripts/ia-status.js:~464 — current (do NOT edit)
contenitore.insertBefore(avviso, contenitore.firstChild);
contenitore.classList.add('embed-container--guasto');
```

That class collapses the empty viewer frame **instantly**. The frame is 600px
tall on desktop (`assets/stylesheets/documenti.css:46`,
`.universal-embed { height: 600px; }`) and `65vh` (420–550px) on phones:

```css
/* assets/stylesheets/extra.css:~3424 — current */
/* Visore guasto: l'iframe si chiude invece di lasciare ~500px di riquadro
   grigio vuoto. */
.embed-container--guasto .universal-embed {
  height: 0;
  min-height: 0;
  visibility: hidden;
}
```

So, up to 15–30 seconds after the page loaded, while the reader may be reading
the metadata below the viewer, everything below jumps up by about 600px, and the warning
pops in from nothing. It's rare (Internet Archive failures), but it's the most
violent layout change on the site. The grey loading cover already fades
(`documenti.css`, 200ms), but this doesn't.

## Target

- **Warning**: `.ia-visore-avviso` enters with an opacity fade of **200ms**
  `var(--ami-ease-out)` via `@starting-style`. This follows `DESIGN.md` "Comparse occasionali":
  "sempre 200ms in entrata".
- **Frame collapse**: when `embed-container--guasto` is added, the frame shrinks
  from its height to 0 in **250ms** `var(--ami-ease-out)`
  (`cubic-bezier(0.23, 1, 0.32, 1)`, `assets/stylesheets/extra.css:9`). It stays
  visible (`visibility` switches to hidden only at the end), so the reader sees it
  closing instead of the content teleporting. This animates `height`, a layout
  property. It's accepted here because the event is rare and has no
  transform alternative (the content below has to move). `DESIGN.md` already
  allows 250ms height growth for the `<details>` on "Il progetto".
- **Reopening** ("Riprova" removes the class): instant, as today. The transition
  is declared only on the `--guasto` state, so it applies only when collapsing.
- **Reduced motion**: Material's `@media (prefers-reduced-motion){*,:after,:before{transition:none!important}}`
  already removes the height transition, so the frame jumps, which is correct
  for movement. Only the warning's opacity fade is brought back, with
  `!important`, as plan 002 did for the other fades.

```css
/* target — assets/stylesheets/extra.css */
.embed-container--guasto .universal-embed {
  height: 0;
  min-height: 0;
  visibility: hidden;
  transition:
    height 250ms var(--ami-ease-out),
    min-height 250ms var(--ami-ease-out),
    visibility 0s linear 250ms;
}
.ia-visore-avviso {
  transition: opacity 200ms var(--ami-ease-out);
}
@starting-style {
  .ia-visore-avviso {
    opacity: 0;
  }
}
```

## Repo conventions to follow

- Fades of occasional elements use `@starting-style` + `opacity 200ms var(--ami-ease-out)`.
  Exemplar, `assets/stylesheets/galleria.css` (`.lightbox-cite`):
  ```css
  .lightbox-cite {
    transition: opacity .2s var(--ami-ease-out), translate .2s var(--ami-ease-out);
  }
  @starting-style {
    .lightbox-cite {
      opacity: 0;
    }
  }
  ```
- Delayed `visibility` so that an element stays visible during its transition,
  exemplar `assets/stylesheets/documenti.css` (`.embed-visore--attesa::before`):
  `transition: opacity 200ms var(--ami-ease-out), visibility 0s linear 200ms;`
- Reduced-motion fade restore pattern (plan 002), in a
  `@media (prefers-reduced-motion: reduce)` block:
  `transition: opacity … !important;`
- Comments are in Italian, explain *why*, and sit above the rule.

## Steps

1. **`assets/stylesheets/extra.css`**: replace the rule shown under Problem
   (comment + `.embed-container--guasto .universal-embed { … }`) with:
   ```css
   /* Visore guasto: l'iframe si chiude invece di lasciare ~500px di riquadro
      grigio vuoto. Si richiude in 250ms (resta visibile fino alla fine), cosi'
      il testo sotto sale invece di saltare di colpo: e' un evento raro, quindi
      si accetta di animare l'altezza. La riapertura ("Riprova") e' immediata:
      la transizione sta solo sullo stato guasto. Con il movimento ridotto
      Material toglie la transizione e il riquadro scatta. */
   .embed-container--guasto .universal-embed {
     height: 0;
     min-height: 0;
     visibility: hidden;
     transition:
       height 250ms var(--ami-ease-out),
       min-height 250ms var(--ami-ease-out),
       visibility 0s linear 250ms;
   }
   ```

2. **`assets/stylesheets/extra.css`**: immediately **after** the existing rule that starts
   `.ia-visore-avviso {` (the one with `display: flex;` … `font-weight: 600;`, ~line 3377),
   insert:
   ```css
   /* L'avviso entra con una dissolvenza di 200ms (comparsa occasionale),
      anche con il movimento ridotto (!important: Material toglie ogni
      transizione). */
   .ia-visore-avviso {
     transition: opacity 200ms var(--ami-ease-out);
   }
   @starting-style {
     .ia-visore-avviso {
       opacity: 0;
     }
   }
   @media (prefers-reduced-motion: reduce) {
     .ia-visore-avviso {
       transition: opacity 200ms var(--ami-ease-out) !important;
     }
   }
   ```

3. **`DESIGN.md`**, section `## Motion`: at the **end** of the bullet that starts
   `- **Comparse occasionali**` (after its last sentence, on the same line), append:
   ` Se Internet Archive non risponde, nella scheda l'avviso del visore entra in 200ms e il riquadro vuoto si richiude in altezza in 250ms invece di sparire di colpo (con il movimento ridotto scatta; l'avviso resta una dissolvenza).`

## Boundaries

- CSS and `DESIGN.md` only. Do NOT edit `ia-status.js` or `documenti.js`.
- Do NOT animate reopening, and do NOT add transitions to `.universal-embed` outside the `--guasto` rule.
- Do NOT change heights (600px, 65vh, 420px, 550px) or any other rule.
- If an anchor is not found with the content described (drift), STOP and report.

## Verification

- **Mechanical**: `python scripts/pipeline.py` finishes with no failed stage.
  To force the state without waiting for an outage, open a document page in
  the served site (e.g. `documenti/AMI-0001/`) and run in the console:
  ```js
  const c = document.querySelector('.embed-container');
  const a = document.createElement('div'); a.className = 'ia-visore-avviso'; a.textContent = 'test';
  c.insertBefore(a, c.firstChild); c.classList.add('embed-container--guasto');
  getComputedStyle(c.querySelector('.universal-embed')).transitionProperty
  ```
  → `height, min-height, visibility`; and `getComputedStyle(a).transitionProperty` → `opacity`.
- **Feel check**, with the same console snippet and DevTools Animations at 10%:
  - the frame shrinks smoothly to the strip, fast at the start; the text below slides up instead of jumping;
  - the warning fades in over 200ms;
  - `c.classList.remove('embed-container--guasto')`: the frame reopens instantly;
  - Rendering → prefers-reduced-motion: reduce, then repeat: the frame collapses at once, and the warning still fades.
  - Judge on a real screen whether 250ms for a ~600px collapse feels right. If it feels slow, the only allowed fallback is 200ms; report it, don't improvise.
- **Done when**: the console checks match and the collapse is visibly smooth with normal motion and instant with reduced motion.
