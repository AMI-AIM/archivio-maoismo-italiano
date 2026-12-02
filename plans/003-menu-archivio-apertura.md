# 003 — Animate the "Archivio" header menu opening (pointer only)

- **Status**: DONE (2026-12-02; computed values verified in Chromium; feel check pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02, including plans 001 and 002; find anchors by their content, line numbers are approximate)
- **Severity**: LOW
- **Category**: Missed opportunities
- **Estimated scope**: 3 files (`assets/stylesheets/extra.css`, `assets/javascripts/navigazione.js`, `DESIGN.md`), ~35 lines
- **Decision**: the maintainer chose on 2026-12-02 to animate this menu, overriding the earlier `DESIGN.md` entry that listed it under "Senza animazione". Step 4 updates `DESIGN.md` accordingly.

## Problem

The "Archivio" menu in the red header appears instantly. It goes from
`display: none` to `display: block` with no transition, so it seems to come out
of nowhere, although visually it is an extension of the red band hanging from
the band's lower edge.

```css
/* assets/stylesheets/extra.css:293 — current (excerpt) */
.md-header__dropdown-menu {
  display: none;
  position: absolute;
  top: calc(50% + var(--ami-header-height) / 2);
  left: 0;
  /* … */
  box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18);
  z-index: 1000;
}
```

```css
/* assets/stylesheets/extra.css:321-328 — current */
/* Apertura: la governa javascripts/navigazione.js (classe .is-open e
   aria-expanded sincronizzati; hover, clic, tastiera, Esc). Senza JS
   (html.no-js di Material) resta il comportamento CSS hover/focus. */
.md-header__nav-item--dropdown.is-open .md-header__dropdown-menu,
.no-js .md-header__nav-item--dropdown:hover .md-header__dropdown-menu,
.no-js .md-header__nav-item--dropdown:focus-within .md-header__dropdown-menu {
  display: block;
}
```

With JavaScript, `assets/javascripts/navigazione.js` opens the menu. The
`impostaVoce` function toggles the class `is-open` on the item
`.md-header__nav-item--dropdown`. There are two ways it opens:

```js
// assets/javascripts/navigazione.js:211-215 — current (pointer click, OR Enter/Space on the button)
trigger.addEventListener("click", function () {
  var aperta = !voce.classList.contains("is-open");
  chiudiTutte(voce);
  impostaVoce(voce, aperta);
});

// assets/javascripts/navigazione.js:217-225 — current (keyboard: ArrowDown)
trigger.addEventListener("keydown", function (event) {
  if (event.key === "ArrowDown") {
    event.preventDefault();
    chiudiTutte(voce);
    impostaVoce(voce, true);
    var primo = link()[0];
    if (primo) primo.focus();
  }
});
```

Keyboard-initiated actions must **not** animate: someone navigating by keyboard
wants the menu immediately. So the animation applies only when the menu was
opened with a pointer. A `click` event fired by Enter or Space has
`event.detail === 0`; a real mouse or touch click has `event.detail >= 1`.

## Target

- **Opening with a pointer**: the menu fades in and slides down 4px out of the
  red band in **150ms** with `var(--ami-ease-out)`
  (`cubic-bezier(0.23, 1, 0.32, 1)`, defined at `assets/stylesheets/extra.css:9`).
  The entry uses `@starting-style`, so no JS timing is needed. The menu is
  anchored at its top edge, so the movement is a `translate` downwards, with no
  scale.
- **Opening with the keyboard** (Enter, Space or ArrowDown on the button): appears instantly, as today.
- **Closing** (any way): instant, as today. This matches the citation panel
  ("chiusura del pannello di citazione" stays unanimated in `DESIGN.md`) and
  keeps the exit faster than the entry.
- **Reduced motion**: a 150ms opacity fade only, with no slide. Material's stylesheet has
  `@media (prefers-reduced-motion){*,:after,:before{transition:none!important}}`,
  so the reduced-motion opacity transition needs `!important`. The site uses
  the same pattern since plan 002.
- **Without JS** (`html.no-js`, hover/focus-within): unchanged, no animation.

```css
/* target — assets/stylesheets/extra.css */
.md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
  transition: opacity 150ms var(--ami-ease-out), translate 150ms var(--ami-ease-out);
}
@starting-style {
  .md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
    opacity: 0;
    translate: 0 -4px;
  }
}
```

## Repo conventions to follow

- Curves: only `--ami-ease-out` / `--ami-ease-in-out`. Never type a cubic-bezier.
- Entrances use `@starting-style` with immediate closing. Exemplar, the citation panel,
  `assets/stylesheets/documenti.css` (rule `.citazione-pannello[id^="citazione-pannello-"]`):

```css
.citazione-pannello[id^="citazione-pannello-"] {
  transition: opacity .2s var(--ami-ease-out), translate .2s var(--ami-ease-out);
}
@starting-style {
  .citazione-pannello[id^="citazione-pannello-"] {
    opacity: 0;
  }
}
@media (prefers-reduced-motion: no-preference) {
  @starting-style {
    .citazione-pannello[id^="citazione-pannello-"] {
      translate: 0 -4px;
    }
  }
}
```

- Comments are in Italian, explain *why*, and sit above the rule. JS is ES5 (`var`, `function`), with Italian comments.

## Steps

1. **`assets/javascripts/navigazione.js`**: replace the click listener (the block shown above, starting `trigger.addEventListener("click", function () {`) with:

   ```js
       trigger.addEventListener("click", function (event) {
         var aperta = !voce.classList.contains("is-open");
         chiudiTutte(voce);
         // Aperto da tastiera (Invio/Spazio danno un click con detail 0):
         // niente animazione, il menu compare subito (extra.css).
         voce.classList.toggle("is-da-tastiera", event.detail === 0);
         impostaVoce(voce, aperta);
       });
   ```

2. **`assets/javascripts/navigazione.js`**: in the ArrowDown keydown listener shown above, insert one line right after `chiudiTutte(voce);` and before `impostaVoce(voce, true);`:

   ```js
           voce.classList.add("is-da-tastiera");
   ```

3. **`assets/stylesheets/extra.css`**: immediately **after** the rule that ends
   `.no-js .md-header__nav-item--dropdown:focus-within .md-header__dropdown-menu { display: block; }`
   (around line 328) and **before** the caret rule
   `.md-header__nav-item--dropdown.is-open .md-header__dropdown-caret, …`, insert:

   ```css
   /* Apertura col puntatore: il menu scende di 4px dalla fascia e appare in
      150ms. Aperto da tastiera (.is-da-tastiera, navigazione.js) compare
      subito; la chiusura e' sempre immediata. Con il movimento ridotto resta
      la sola dissolvenza (!important: Material toglie ogni transizione). */
   .md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
     transition: opacity 150ms var(--ami-ease-out), translate 150ms var(--ami-ease-out);
   }
   @starting-style {
     .md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
       opacity: 0;
       translate: 0 -4px;
     }
   }
   @media (prefers-reduced-motion: reduce) {
     .md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
       transition: opacity 150ms var(--ami-ease-out) !important;
     }
     @starting-style {
       .md-header__nav-item--dropdown.is-open:not(.is-da-tastiera) .md-header__dropdown-menu {
         translate: none;
       }
     }
   }
   ```

4. **`DESIGN.md`**, section `## Motion`:
   a. In the bullet starting `- **Senza animazione:**`, delete exactly the text `menu «Archivio» (si apre al passaggio del mouse), ` (including the trailing comma and space), so the bullet reads: `- **Senza animazione:** risultati dei filtri, paginazione (anche il ritorno in cima ai risultati è un salto, non uno scorrimento), apertura dei gruppi di filtri (ruota solo la freccia), chiusura del pannello di citazione.`
   b. Right after that bullet, add a new bullet:
   ```markdown
   - **Menu «Archivio»:** si apre al clic; aperto col puntatore scende di 4px dalla fascia e appare in 150ms (`--ami-ease-out`, con `@starting-style`), aperto da tastiera compare subito; la chiusura è immediata. Con il movimento ridotto resta la sola dissolvenza.
   ```

## Boundaries

- Do NOT change any other rule of the menu (position, colours, shadow, `::before` bridge), the caret rotation, or any `.no-js` rule.
- Do NOT animate the closing, and do NOT add `display`/`overlay` `allow-discrete` transitions.
- Do NOT add `transform-origin`, `scale` or `filter`.
- Do NOT change other JS behaviour (Escape, focusout, outside click, arrow navigation inside the menu).
- Do NOT edit `site/`, `plans/` or any other file.
- If an anchor is not found with the content described (drift), STOP and report instead of improvising.

## Verification

- **Mechanical**: `python scripts/pipeline.py` must finish with no failed stage.
  Serve the built `site/`, open any page at desktop width (≥ 1024px), and in the console:
  - click "Archivio" with the mouse, then run `getComputedStyle(document.querySelector('.md-header__dropdown-menu')).transitionProperty` → `opacity, translate`
  - close the menu, focus the "Archivio" button with Tab and press Enter, then run `document.querySelector('.md-header__nav-item--dropdown').classList.contains('is-da-tastiera')` → `true`, and the same `transitionProperty` check → `all` (meaning no transition is declared; the browser's default value).
- **Feel check**:
  - mouse click: the menu visibly drops out of the red band and fades in. It must not look like it slides in from above the header. The 4px are partly hidden by the band, which is the intended effect;
  - DevTools Animations panel at 10%: opacity and translate run together for 150ms, fast at the start;
  - click again, or click outside: it closes instantly, with no fade-out;
  - Tab to "Archivio" and press Enter, Space or ArrowDown: the menu is there at once, with no fade;
  - open with the mouse, then use the keyboard inside: nothing re-animates;
  - Rendering → prefers-reduced-motion: reduce, then mouse click: a fade with no movement.
- **Done when**: the console checks match, a pointer open animates, keyboard opens don't, and closing is instant.
