# 004 — Merge the two reduced-motion comments in galleria.css

- **Status**: DONE (2026-12-02; comment-only, checked)
- **Commit**: afdc452d (plus uncommitted working-tree changes of 2026-12-02, including plans 001-003)
- **Severity**: LOW
- **Category**: Cohesion & tokens (documentation)
- **Estimated scope**: 1 file (`assets/stylesheets/galleria.css`), comment-only, 5 lines

## Problem

After plan 002, the reduced-motion block in `assets/stylesheets/galleria.css`
starts with two stacked comments, and the second one is no longer true. Colour
hovers do **not** stay under reduced motion: Material removes every transition,
and the site only brings back fades (`DESIGN.md:229`).

```css
/* assets/stylesheets/galleria.css:776-781 — current */
@media (prefers-reduced-motion: reduce) {
  /* Material toglie ogni transizione con il movimento ridotto
     (transition: none !important su tutto): qui tornano, con !important, le
     sole dissolvenze. Spostamenti, scale e sfocature restano fermi. */
  /* Movimento ridotto = meno movimento, non zero: restano dissolvenze e
     cambi di colore; spariscono zoom, spostamenti e scorrimenti morbidi. */
```

## Target

One comment, which is accurate:

```css
/* target */
@media (prefers-reduced-motion: reduce) {
  /* Movimento ridotto = meno movimento, non zero: restano le dissolvenze;
     spariscono zoom, spostamenti e scorrimenti morbidi. Material toglie ogni
     transizione (transition: none !important su tutto): le dissolvenze qui
     sotto tornano con !important. */
```

## Repo conventions to follow

Comments are in Italian, explain *why*, and use `'` rather than accented
apostrophes only where the file already does. This comment contains no
apostrophes.

## Steps

1. In `assets/stylesheets/galleria.css`, replace exactly the five comment lines
   shown under "current" (the two comments right after
   `@media (prefers-reduced-motion: reduce) {` at line 776) with the four
   comment lines shown under "target". Keep the two-space indentation. Do not
   change the `@media` line or any rule after the comments.

## Boundaries

- Comment-only change: do NOT change any CSS rule, selector or value.
- Do NOT edit any other file.
- If the current comments are not found exactly as shown (drift), STOP and report.

## Verification

- **Mechanical**: `git diff -- assets/stylesheets/galleria.css` shows only comment lines changed in that block; `python scripts/pipeline.py` finishes with no failed stage.
- **Feel check**: none (no behaviour change).
- **Done when**: the block starts with the single target comment.
