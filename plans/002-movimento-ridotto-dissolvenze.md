# 002 — Bring back the fades that Material removes under reduced motion

- **Status**: DONE (2026-12-02; computed values verified in Chromium; feel check pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02; line numbers below refer to that working tree)
- **Severity**: MEDIUM
- **Category**: Accessibility
- **Estimated scope**: 4 stylesheets in `assets/stylesheets/` (`extra.css`, `galleria.css`, `documenti.css`, `archivio.css`) + `DESIGN.md`, ~45 lines added

## Problem

Material's stylesheet (`site/assets/stylesheets/main.*.min.css`, not in the repo
source, do not edit it) contains:

```css
/* Material main.*.min.css — current, NOT editable */
@media (prefers-reduced-motion){*,:after,:before{transition:none!important}}
```

With "reduce motion" switched on in the operating system, **every transition on
the site** therefore computes to `none`. This was measured in Chromium on
`.md-drawer-overlay`, `.lightbox-img`, `.galleria-lightbox` and
`.md-header__nav-link`, which all give `transition-property: none`.

That contradicts the site's own documented rule, `DESIGN.md:228`:
"**Movimento ridotto** (`prefers-reduced-motion: reduce`): spariscono
spostamenti, scale e sfocature; restano le dissolvenze e i cambi di colore."
The CSS comments say the same in several places, for example:

```css
/* assets/stylesheets/extra.css:686-687 — current */
/* Movimento ridotto: il menu compare senza scivolare; il velo scuro
   resta una dissolvenza (aiuta a capire cosa succede, non si muove). */
```

```css
/* assets/stylesheets/documenti.css:885-891 — current */
/* Il riquadro resta sempre presente e, quando l'iframe e' pronto, sfuma
   via in 200ms (prima spariva all'istante e il documento "saltava" dentro).
   Anche con il movimento ridotto: e' una dissolvenza, non un movimento. */
.embed-visore--attesa::before,
.embed-visore--attesa::after {
  transition: opacity 200ms var(--ami-ease-out), visibility 0s linear 200ms;
}
```

Reduced motion should mean gentler, not zero. Fades show what is happening
without moving anything. Right now, readers who asked for less motion get
everything popping in and out instead.

### Why `!important` is required here

An `!important` declaration can only be beaten by another `!important`
declaration. Material's selector (`*`, `:after`, `:before`) has specificity 0,
so any class selector with `!important` wins. The new rules apply **only inside
`@media (prefers-reduced-motion: reduce)`**, so normal motion is unaffected.
Re-declare **only opacity** (plus the `display`/`overlay`/`visibility` helpers
that let an element fade out before it disappears). Never re-declare
`transform`, `translate`, `scale` or `filter` here: those are movement and must
stay off.

## Target

Under `prefers-reduced-motion: reduce`, these fades work again with exactly the
same durations and curves they have with normal motion:

| Component | Selector | Reduced-motion transition |
| --- | --- | --- |
| Mobile menu backdrop | `.md-drawer-overlay` | `opacity 0.2s var(--ami-ease-out)` |
| Lazy images fading in | `.ami-js .lazy-img` | `opacity 200ms var(--ami-ease-out)` |
| Gallery card caption | `.img-overlay` | `opacity .2s var(--ami-ease-out)` |
| Gallery viewer image + blurred preview | `.lightbox-img`, `.lightbox-anteprima` | `opacity .2s var(--ami-ease-out)` |
| Gallery viewer (dialog) | `.galleria-lightbox` | `opacity .15s var(--ami-ease-out), overlay .15s allow-discrete, display .15s allow-discrete`; when `[open]`: duration `.2s` |
| Gallery citation panel | `.lightbox-cite` | `opacity .2s var(--ami-ease-out)` |
| Copy-button icon swap | `.citazione-copia > .ami-icona`, `.citazione-copia:has(> .ami-icona)::before` | `opacity .15s cubic-bezier(0.2, 0, 0, 1)` (the declared exception curve in `DESIGN.md:219`; keep it literal) |
| Document citation panel | `.citazione-pannello[id^="citazione-pannello-"]` | `opacity .2s var(--ami-ease-out)` |
| Document viewer loading cover | `.embed-visore--attesa::before`, `.embed-visore--attesa::after` | `opacity 200ms var(--ami-ease-out), visibility 0s linear 200ms` |
| Floating "Filtri" button (phone) | `.filtri-flottante` | `opacity 0.2s var(--ami-ease-out), display 0.2s allow-discrete`; when `[hidden]`: duration `0.15s` |
| Filters panel opening (phone) | `.ami-js .filtri-sidebar.filtri--aperti .filtri-corpo` inside `@media (max-width: 768px)` | `opacity 0.2s var(--ami-ease-out)` |

`--ami-ease-out` is `cubic-bezier(0.23, 1, 0.32, 1)`, defined at `assets/stylesheets/extra.css:9`.

**Deliberately out of scope:**
- **Colour-only hover transitions** (links, buttons, nav items: about 30 rules
  at 150ms). Under reduced motion they keep snapping. The visual difference is
  negligible, so step 5 updates `DESIGN.md` to say so instead.
- **The header slide** (`header.autohide`). It's movement, so it correctly stays off.
- **`::backdrop`**. Material's `*` doesn't match it, so its fade already works.

## Repo conventions to follow

- Each component's reduced-motion rules live in that component's stylesheet,
  inside the file's existing `@media (prefers-reduced-motion: reduce)` block
  when there is one near the component.
- Comments are in Italian, explain *why*, and sit above the rule.
- Exemplar (an existing reduced-motion block that keeps the fade and drops the
  movement), `assets/stylesheets/archivio.css:1043-1052`:

```css
@media (prefers-reduced-motion: reduce) {
    .filtri-flottante[hidden] {
        translate: none;
    }
    @starting-style {
        .filtri-flottante:not([hidden]) {
            translate: none;
        }
    }
}
```

## Steps

Write the same Italian comment once per file, at the top of the first block you
edit in that file:

```css
/* Material toglie ogni transizione con il movimento ridotto
   (transition: none !important su tutto): qui tornano, con !important, le
   sole dissolvenze. Spostamenti, scale e sfocature restano fermi. */
```

1. **`assets/stylesheets/extra.css`**
   a. In the existing block at line 688 (`@media (prefers-reduced-motion: reduce) { .md-drawer, #__drawer:checked ~ .md-drawer { transition: none; } }`), add after the `.md-drawer` rule, inside the same block:
   ```css
     .md-drawer-overlay {
       transition: opacity 0.2s var(--ami-ease-out) !important;
     }
   ```
   b. In the existing block at line 1623 (the one containing `.lazy-skeleton { background: var(--ami-skeleton-fermo); }`), add inside the same block:
   ```css
       .ami-js .lazy-img {
           transition: opacity 200ms var(--ami-ease-out) !important;
       }
   ```

2. **`assets/stylesheets/galleria.css`**: in the existing block at line 776 (starting `@media (prefers-reduced-motion: reduce) {` with the comment "Movimento ridotto = meno movimento, non zero"), add at the end of the block, before its closing `}`:
   ```css
     .img-overlay,
     .lightbox-img,
     .lightbox-anteprima,
     .lightbox-cite {
       transition: opacity .2s var(--ami-ease-out) !important;
     }
     .galleria-lightbox {
       transition:
         opacity .15s var(--ami-ease-out),
         overlay .15s allow-discrete,
         display .15s allow-discrete !important;
     }
     .galleria-lightbox[open] {
       transition-duration: .2s !important;
     }
   ```

3. **`assets/stylesheets/documenti.css`**
   a. In the existing block at line 461 (the one containing `.citazione-copia > .ami-icona, .citazione-copia:has(> .ami-icona)::before { scale: 1; filter: none; }`), add inside the same block:
   ```css
     .citazione-copia > .ami-icona,
     .citazione-copia:has(> .ami-icona)::before {
       transition: opacity .15s cubic-bezier(0.2, 0, 0, 1) !important;
     }
     .citazione-pannello[id^="citazione-pannello-"] {
       transition: opacity .2s var(--ami-ease-out) !important;
     }
   ```
   b. In the existing block at line 942 (`@media (prefers-reduced-motion: reduce) { .embed-visore--attesa::after { animation: none; } }`), add inside the same block:
   ```css
     .embed-visore--attesa::before,
     .embed-visore--attesa::after {
       transition: opacity 200ms var(--ami-ease-out), visibility 0s linear 200ms !important;
     }
   ```

4. **`assets/stylesheets/archivio.css`**: in the existing block at line 1043 (shown in the exemplar above), add at the end of the block, before its closing `}`:
   ```css
       .filtri-flottante {
           transition:
               opacity 0.2s var(--ami-ease-out),
               display 0.2s allow-discrete !important;
       }
       .filtri-flottante[hidden] {
           transition-duration: 0.15s !important;
       }
       @media (max-width: 768px) {
           .ami-js .filtri-sidebar.filtri--aperti .filtri-corpo {
               transition: opacity 0.2s var(--ami-ease-out) !important;
           }
       }
   ```

5. **`DESIGN.md`**, line 228: replace the bullet
   `- **Movimento ridotto** (`prefers-reduced-motion: reduce`): spariscono spostamenti, scale e sfocature; restano le dissolvenze e i cambi di colore.`
   with
   `- **Movimento ridotto** (`prefers-reduced-motion: reduce`): spariscono spostamenti, scale e sfocature; restano le dissolvenze. Material toglie ogni transizione con il movimento ridotto: le dissolvenze le rimette il sito (regole con `!important` nei blocchi `prefers-reduced-motion: reduce`), i cambi di colore al passaggio del mouse invece scattano.`

## Boundaries

- Do NOT edit anything under `site/` or Material's files.
- Do NOT re-enable `transform`, `translate`, `scale`, `filter`, `height` or `background` transitions under reduced motion.
- Do NOT add `!important` anywhere outside `@media (prefers-reduced-motion: reduce)` blocks.
- Do NOT change any rule outside those blocks, and do NOT change durations or curves.
- Do NOT touch colour hover transitions (out of scope, see Target).
- If an anchor block is not where described or its content differs (drift), STOP and report instead of improvising.

## Verification

- **Mechanical**: `python scripts/pipeline.py` must finish with no failed stage.
  Serve the built `site/`. In Chromium DevTools → Rendering, set "Emulate CSS
  prefers-reduced-motion" to `reduce`, then run in the console:
  - on the home page: `getComputedStyle(document.querySelector('.md-drawer-overlay')).transitionProperty` → `opacity`
  - on `galleria/`: `getComputedStyle(document.querySelector('.lightbox-img')).transitionProperty` → `opacity`; `getComputedStyle(document.querySelector('.galleria-lightbox')).transitionProperty` → `opacity, overlay, display`
  - on any page: `getComputedStyle(document.querySelector('.md-header__nav-link')).transitionProperty` → still `none` (colour stays out of scope)
  - with emulation set back to `no-preference`, the same three selectors give exactly the values they had before this change (`.galleria-lightbox` → `opacity, scale, overlay, display`).
- **Feel check**, with reduced motion emulated:
  - phone width (375px): open the menu (hamburger). The panel appears with no slide, and the dark backdrop **fades** in and out;
  - `galleria/`: open a photo. The viewer fades in with no zoom. Press → for the next photo: the image fades in. Close: it fades out;
  - a document page: "Cita" opens the panel with a fade and no 4px slide. "Copia" swaps icon and check mark by fading, with no scale and no blur;
  - a document page with the Internet Archive viewer: when it loads, the grey cover fades away (no spinner rotation);
  - `archivio/` at phone width: scroll until the floating "Filtri" button appears. It fades in with no rise from below;
  - DevTools Animations panel at 10%: nothing translates or scales, only opacity changes.
- **Done when**: all console checks above match, and none of the listed components pops in instantly under reduced motion.
