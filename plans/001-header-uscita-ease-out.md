# 001 — Make the header leave with ease-out instead of Material's ease-in

- **Status**: DONE (2026-12-02; computed values verified in Chromium; scroll feel check pending)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02; line numbers below refer to that working tree)
- **Severity**: HIGH
- **Category**: Easing & duration
- **Estimated scope**: 2 files (`assets/stylesheets/extra.css`, `DESIGN.md`), ~10 lines

## Problem

`mkdocs.yml:13` enables Material's `header.autohide`: when the reader scrolls
down, Material sets the `hidden` attribute on `.md-header` and the red band
slides up out of view. Material's own stylesheet (`site/assets/stylesheets/main.*.min.css`,
not in the repo source, do not edit it) animates that exit with a strong
**ease-in** curve:

```css
/* Material main.*.min.css — current, NOT editable */
.md-header[hidden]{transform:translateY(-100%);transition:transform .25s cubic-bezier(.8,0,.6,1),box-shadow .25s}
.md-header--shadow{box-shadow:0 0 .2rem #0000001a,0 .2rem .4rem #0003;transition:transform .25s cubic-bezier(.1,.7,.1,1),box-shadow .25s}
```

Measured in Chromium: when hidden, `.md-header` computes to
`transition: transform 0.25s cubic-bezier(0.8, 0, 0.6, 1), box-shadow 0.25s ease`.

`cubic-bezier(0.8, 0, 0.6, 1)` starts slowly. The band lingers over the text you
are scrolling towards, then rushes away at the end. It runs every time the reader
scrolls down, on every page, so it's one of the most frequent animations on the site.
`DESIGN.md` (section "Motion", line 219) forbids it: "Niente `ease-in` né altre
curve scritte a mano".

The header's return (`.md-header--shadow`, `cubic-bezier(.1,.7,.1,1)`, 250ms) is
already a strong ease-out. Leave it alone.

## Target

The header leaves in 200ms with the site's own ease-out token:

```css
/* target — assets/stylesheets/extra.css */
.md-header[hidden] {
  transition:
    transform 200ms var(--ami-ease-out),
    box-shadow 200ms var(--ami-ease-out);
}
```

`--ami-ease-out` is `cubic-bezier(0.23, 1, 0.32, 1)` (defined at
`assets/stylesheets/extra.css:9`). Do not type the cubic-bezier inline: use the token.

The selector `.md-header[hidden]` has the same specificity as Material's rule.
`extra.css` loads after Material's stylesheet, so this rule wins with no
`!important`.

Reduced motion: no extra rule. Material's
`@media (prefers-reduced-motion){*,:after,:before{transition:none!important}}`
already makes the header jump with no slide. That is correct for movement (see
`DESIGN.md:228`), and plan 002 deliberately does not bring it back.

## Repo conventions to follow

- Curves are only `--ami-ease-out` and `--ami-ease-in-out`, in `:root` of
  `assets/stylesheets/extra.css:5-10`. Never add new curves.
- Comments are in Italian, explain *why*, and sit right above the rule.
- Exemplar of a header override with an explanatory comment,
  `assets/stylesheets/extra.css:235-240`:

```css
/* Ombra dell'header solo a pagina scorsa: in cima la fascia resta piatta
   come una testata. La classe la mette navigazione.js; Material aggiunge
   md-header--shadow gia' al caricamento. */
.md-header.md-header--shadow:not(.ami-header--scorsa) {
  box-shadow: none;
}
```

## Steps

1. In `assets/stylesheets/extra.css`, immediately **after** the rule
   `.md-header.md-header--shadow:not(.ami-header--scorsa) { box-shadow: none; }`
   (around line 238-240), insert:

   ```css
   /* Header che si nasconde scorrendo (header.autohide di Material): Material
      lo fa uscire con un ease-in (cubic-bezier(.8,0,.6,1), 250ms), lento
      proprio all'inizio, quando la fascia copre il testo verso cui si scorre.
      Qui esce con l'ease-out del sito, in 200ms. Il ritorno resta quello di
      Material (gia' un ease-out). Con il movimento ridotto Material toglie
      comunque ogni transizione: l'header scatta. */
   .md-header[hidden] {
     transition:
       transform 200ms var(--ami-ease-out),
       box-shadow 200ms var(--ami-ease-out);
   }
   ```

2. In `DESIGN.md`, section `## Motion`, in the bullet that starts
   `- **Senza animazione:**` (line 221), change nothing. Instead, add a new bullet
   right **after** it:

   ```markdown
   - **Header che si nasconde scorrendo** (`header.autohide`): esce in 200ms con `--ami-ease-out` (Material usava un ease-in), rientra con la curva di Material, già un ease-out.
   ```

## Boundaries

- Do NOT edit anything under `site/` or Material's files. Only `assets/stylesheets/extra.css` and `DESIGN.md`.
- Do NOT change `.md-header--shadow` (the return animation) or `mkdocs.yml`.
- Do NOT add `!important`.
- Do NOT touch the reduced-motion behaviour (plan 002 covers reduced motion and deliberately leaves the header out).
- If the rule from step 1's anchor is not where described (drift), STOP and report instead of improvising.

## Verification

- **Mechanical**: `python scripts/pipeline.py`. It must finish with no failed stage.
  Then, with the built site served, run in the DevTools console on any page:
  `document.querySelector('.md-header').setAttribute('hidden',''); getComputedStyle(document.querySelector('.md-header')).transitionTimingFunction`
  → expected `cubic-bezier(0.23, 1, 0.32, 1), cubic-bezier(0.23, 1, 0.32, 1)`; `transitionDuration` → `0.2s, 0.2s`.
- **Feel check**: open a long page (e.g. a document page or `progetto/`), scroll down slowly, then up:
  - the band starts moving immediately when you scroll down. It doesn't hang over the text and then snap away;
  - it comes back as before when you scroll up;
  - in DevTools → Animations panel at 10% playback, the exit curve is fast at the start and slow at the end;
  - with Rendering → "Emulate CSS prefers-reduced-motion: reduce", the header disappears and reappears with no slide.
- **Done when**: the computed values above match, and a slow-scroll check shows no lingering at the start of the exit.
