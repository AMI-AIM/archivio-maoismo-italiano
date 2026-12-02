# Animation plans

Written by the `improve-animations` audit on 2026-12-02, against commit
`afdc452d` plus that day's uncommitted working-tree changes. Each plan is
self-contained: hand it to any agent as is.

| # | Plan | Severity | Status |
| --- | --- | --- | --- |
| 001 | [Make the header leave with ease-out instead of Material's ease-in](001-header-uscita-ease-out.md) | HIGH | DONE (2026-12-02, not committed; feel check by scrolling still to do) |
| 002 | [Bring back the fades that Material removes under reduced motion](002-movimento-ridotto-dissolvenze.md) | MEDIUM | DONE (2026-12-02, not committed; feel check still to do) |
| 003 | [Animate the "Archivio" header menu opening (pointer only)](003-menu-archivio-apertura.md) | LOW | DONE (2026-12-02, not committed; feel check still to do) |
| 004 | [Merge the two reduced-motion comments in galleria.css](004-commento-galleria-movimento-ridotto.md) | LOW | DONE (2026-12-02, not committed) |
| 005 | [Make swapped text enter visibly (citation format, original/translation)](005-cambio-testo-entrata.md) | LOW | DONE (2026-12-02, not committed; feel check still to do) |
| 006 | [Ease the Internet Archive viewer warning in, instead of a 600px jump](006-avviso-visore-entrata.md) | MEDIUM | DONE (2026-12-02, not committed; feel check still to do) |
| 007 | [Fade in the Internet Archive banner in the gallery](007-banner-ia-entrata.md) | LOW | DONE (2026-12-02, not committed; feel check still to do) |

## Order and dependencies

Executed in order 001 → 002 → 003. All three edit `DESIGN.md` § Motion and
`extra.css`, in different rules, so they had to run one after another, not in
parallel. Plan 003 reuses the reduced-motion `!important` pattern from 002.

Second round (missed opportunities): recommended order **006 → 005 → 007**.
006 has the biggest effect (the 600px jump), 005 is seen most often, and 007 is
the smallest. Run them one at a time: 006 and 007 both edit `extra.css` and
append to the same `DESIGN.md` bullet ("Comparse occasionali"), and 005 adds a
`DESIGN.md` bullet next to "Menu «Archivio»". No plan needs another's result.

## Decisions

- 2026-12-02: the maintainer chose to animate the "Archivio" menu (plan 003),
  overriding the earlier `DESIGN.md` entry that listed it under "Senza
  animazione".
- 2026-12-02: after the filmstrip, the maintainer kept the 200ms header exit
  of plan 001 (no softening to 250ms).

## Findings not turned into plans (settled in DESIGN.md)

- **Hand-typed `cubic-bezier(0.2, 0, 0, 1)` on the "Copia" button**
  (`documenti.css:419-421, 456`): `DESIGN.md:219` declares it as the one
  allowed exception. Not a defect.

## Frame-by-frame filmstrips (headless Chromium, animations paused and sampled)

- [filmstrip-header.png](filmstrip-header.png): header exit, Material's old
  ease-in compared with plan 001. Measured offset after plan 001: 38px at 25ms, 62px at
  50ms, 77px at 100ms (of ~80px). It is very front-loaded: by eye it is gone
  in about 60ms. The maintainer reviewed it and kept 200ms (2026-12-02).
- [filmstrip-menu.png](filmstrip-menu.png): "Archivio" menu opened with the
  mouse, normal and reduced motion (plan 003).
