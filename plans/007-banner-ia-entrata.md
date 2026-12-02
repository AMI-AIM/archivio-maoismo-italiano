# 007 — Fade in the Internet Archive banner in the gallery

- **Status**: DONE (2026-12-02; verified in headless Chromium; feel check on a real screen pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02, including plans 001-006; find anchors by content, line numbers are approximate)
- **Severity**: LOW (missed opportunity)
- **Category**: Missed opportunities
- **Estimated scope**: 2 files (`assets/stylesheets/extra.css`, `DESIGN.md`), ~20 lines. CSS only.

## Problem

In the gallery, when Internet Archive is down, `assets/javascripts/ia-status.js`
(function `mostraAvviso`, ~line 202) creates `#ia-status-banner` up to 15
seconds after load and inserts it at the top of `<body>`, right after Material's
"Vai al contenuto" link:

```js
// assets/javascripts/ia-status.js:~234 — current (do NOT edit)
var salto = document.querySelector('body > .md-skip');
if (salto && salto.nextSibling) {
  document.body.insertBefore(banner, salto.nextSibling);
} else {
  document.body.insertBefore(banner, document.body.firstChild);
}
```

The banner appears instantly, out of nowhere:

```css
/* assets/stylesheets/extra.css:~3318 — current */
#ia-status-banner {
  position: relative;
  background: var(--ami-inchiostro);
  color: var(--ami-su-colore);
  border-bottom: 2px solid var(--md-primary-fg-color);
  font-family: var(--ami-font-label);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
}
```

The closing (× button, or the network coming back) is `banner.remove()`, which is
instant. That's correct: exits snap.

## Target

The banner fades in over **200ms** with `var(--ami-ease-out)`
(`cubic-bezier(0.23, 1, 0.32, 1)`, `assets/stylesheets/extra.css:9`), via
`@starting-style`. This matches `DESIGN.md` "Comparse occasionali" ("sempre 200ms in entrata").
There is no movement: the banner sits at the very top of the page, and a slide would
fight with the header. Under reduced motion the fade stays, with `!important`
to beat Material's `transition: none !important`, as in plan 002.

This does **not** remove the push-down of the page when the reader is at the
top. That's layout, and it's out of scope. It only softens the pop.

## Repo conventions to follow

- Occasional fades: `@starting-style` + `opacity 200ms var(--ami-ease-out)`.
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
- Reduced-motion fade restore (plan 002): `transition: opacity … !important;` inside `@media (prefers-reduced-motion: reduce)`.
- Comments are in Italian, explain *why*, and sit above the rule.

## Steps

1. **`assets/stylesheets/extra.css`**: immediately **after** the rule
   `#ia-status-banner { … }` shown above (it ends with
   `box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);` and `}`), insert:
   ```css
   /* Il banner arriva anche 15 s dopo il caricamento: entra con una
      dissolvenza di 200ms invece di apparire di colpo (comparsa occasionale),
      anche con il movimento ridotto (!important: Material toglie ogni
      transizione). La chiusura resta immediata. */
   #ia-status-banner {
     transition: opacity 200ms var(--ami-ease-out);
   }
   @starting-style {
     #ia-status-banner {
       opacity: 0;
     }
   }
   @media (prefers-reduced-motion: reduce) {
     #ia-status-banner {
       transition: opacity 200ms var(--ami-ease-out) !important;
     }
   }
   ```

2. **`DESIGN.md`**, section `## Motion`: at the **end** of the bullet that starts
   `- **Comparse occasionali**` (after its last sentence, on the same line), append:
   ` Il banner su Internet Archive in galleria entra con una dissolvenza di 200ms e si chiude di scatto.`

## Boundaries

- CSS and `DESIGN.md` only. Do NOT edit `ia-status.js`.
- Do NOT add movement (translate or height), and do NOT animate closing.
- Do NOT change the phone rules for `#ia-status-banner` (`@media (max-width: 600px)`).
- If an anchor is not found with the content described (drift), STOP and report.

## Verification

- **Mechanical**: `python scripts/pipeline.py` finishes with no failed stage.
  To force the banner, open `galleria/` in the served site and run in the console:
  ```js
  const b = document.createElement('div'); b.id = 'ia-status-banner'; b.textContent = 'test';
  document.body.insertBefore(b, document.body.firstChild);
  getComputedStyle(b).transitionProperty
  ```
  → `opacity` (also with Rendering → prefers-reduced-motion: reduce).
- **Feel check**: with DevTools Animations at 10%, the banner fades in over
  200ms with no movement, and removing it (`b.remove()`) is instant.
- **Done when**: the console check gives `opacity` in both motion modes and the banner no longer pops.
