---
name: portfolio-v2
description: Jack Walker's portfolio v2 (jackwalkerux.github.io/portfolio-v2). Use for any change to this site — adding or moving work, posters, photos or case-study sections, layout and readability passes, hover effects, the Relief header, copy edits, and before committing. Covers the house rules, how to add images, the build, and the check to run before pushing.
---

# Portfolio v2

Jack's second portfolio, a single-page site. Every edit goes to **v2 by default**.

The live, public site, **walkerjack.com (v1)**, is a separate repo (`/home/user/portfolio`, GitHub
`BiscuitMonkey/portfolio`, built the same way). Change and push v1 **only when Jack explicitly says so** in that
request ("push this to v1", "put it on the live site"). An earlier "yes" doesn't carry over to later changes.
When Jack does ask, port the change by hand (v1 and v2 have drifted apart: v2 has the Relief stage, tilt hover,
study columns and more), build and check v1 the same way, and say exactly what went live.

## Dev mode

`?dev` on any page turns on Jack's tools and remembers it in that browser (`?dev=off` ends it): the
Original/Relief header switch, the Experiments page at `#lab`, and hidden projects (`hidden: true`, e.g.
Savannah Parking). Visitors never see these. `?draft` separately shows the yellow "To add" notes.

## The work loop

1. Edit `src/site.html` (CSS in `<style>`, all JS in one `<script>`). `src/head.html` holds `<head>` and
   `<base href="/portfolio-v2/">`. Never edit `index.html` or the route folders by hand: they are build output.
2. `./build.sh` → regenerates `index.html`, `404.html` and a copy per route, then syntax-checks the script.
   It must print `BUILD OK`.
3. `bash .claude/skills/portfolio-v2/scripts/serve.sh` (preview at http://localhost:8766/portfolio-v2/,
   routes as hashes: `#about`, `#beyond-ux/graphic-design`).
4. `node .claude/skills/portfolio-v2/scripts/check.mjs <route> …` → errors, failed loads, sideways scroll,
   type sizes, desktop + phone screenshots. **Look at the screenshots** before saying anything is done.
5. Commit to `main` with a plain-English message (what changed for the visitor, not the code), then push.
   GitHub Pages deploys in about a minute.

For patches to `src/site.html`, prefer small Python scripts with exact, asserted string replacements
(`assert s.count(old) == 1`) over sed: the file is ~4,500 lines and many snippets repeat.

## House rules (Jack has asked for each of these)

**Words**
- Use Jack's own text. Never invent facts, numbers, dates, names or quotes. If a caption, label or year is
  unknown, ask or leave it out, and say so.
- Any text you write yourself (labels, alt text, captions, rewrites), list it in your reply so Jack can check it.
- Cutting text to improve readability is fine when Jack asks; say exactly what was cut. Git history keeps the rest.
- No all-caps labels.

**Look**
- Type: only the seven size tokens `--t1`…`--t7` (13, 15, 18, 22, 24–28, 32–44, 46–88px). Never a raw
  `font-size` in px for text. `check.mjs` reports the distinct sizes per page; there must be seven or fewer.
- Colours come from the tokens (`--bg`, `--ink`, `--muted`, `--line`, `--wash`, `--link`). Light mode is the
  brand paper white `#FDFFF8`. No tinted boxes unless asked.
- Every page works in light and dark, and at phone width (390px) with no sideways scroll.

**Images**
- Every still image gets the tilt-and-glare hover, **except images on cards and buttons** (home project cards,
  Beyond UX tabs, the Where I'm Headed photo stack, the flipbook, lab cards). Videos stay still. This happens
  automatically in `initTilts()`; to exclude something, extend `NO_TILT`.
- Transparent cut-outs (artwork with no background) are listed in `CUTOUTS`: they tilt as a shape, with no
  frame, no glare and a drop shadow that follows the artwork.
- Nothing may be cut off: not by a frame, not while tilting. Prefer `object-fit: contain` or a layout that
  keeps each image's own shape (`rows` blocks). Every figure image opens full size in the lightbox on click.
- Hover strength is tuned: images lean ≤ 8°, grow 5%; home cards zoom 103.5%, Beyond UX tabs 109%.

**Layout**
- Long write-ups in Beyond UX (Arc'teryx book, Bandcamp study) use the `study` column: one centred column,
  each chapter (`{ t: "…" }`) opens with a rule and a larger heading, running text capped at a readable width.
  New long projects should use it too (`cls: "study"` on the project's `{ h: … }` block).
- Generous spacing reads better than dense; Jack has called sections "cramped" and "squished" more than once.

## Adding work

- **An image or poster:** `python3 .claude/skills/portfolio-v2/scripts/add_image.py <file> <key>` converts it
  (PNG, JPG, WebP or a one-page PDF) to `assets/<key>.webp` at most 1800px and registers it in `ASSETS` and
  `ASSET_DIMS`. Then reference the key in a block. Keys are short kebab-case with a section prefix
  (`gd-` graphic design, `pw-` print work, `id-` industrial design, `arc-` Arc'teryx, `fr-` fridge research).
- **Poster captions** follow `'Title', Year, Digital Illustration` (curly quotes ‘ ’).
- **Where things live** and every block type: see [reference.md](reference.md).

## Before saying it's done

- `BUILD OK`, then `check.mjs` on every route you touched: no errors, no failed loads, no sideways scroll,
  seven or fewer type sizes.
- Look at the desktop and phone screenshots, and for hover work, hover the image near an edge and look again.
- Commit and push, and tell Jack in plain words what changed and what text you wrote.
