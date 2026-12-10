# Site map (src/site.html)

Search for these names; line numbers drift.

## Content

| What | Where |
|---|---|
| Contact links | `EMAIL`, `LINKEDIN`, `INSTAGRAM`, `RESUME_VIEW` (opens the Google Doc), `RESUME_PDF` (downloads) |
| Home featured case studies | `FEATURED = [ … ]` — each has `id`, `title`, `summary`, `meta`, `hero`, `thumb`, `facts`, `sections` |
| More work case studies | `MORE = [ … ]` (same shape; `hidden: true` keeps one off the site) |
| Beyond UX sections | `OTHER = [ … ]` — `graphic-design`, `fridge-research` (the Research tab), `print-work`, `industrial-design`; each has `blocks` |
| A case study shown inside Beyond UX | `asProject(…)` (Bandcamp is one) |
| About page résumé | `CV = { experience, education, projects, skills, service }`, rendered by `viewAbout()` |
| Where I'm Headed | `PEAKS = [ … ]` and `peakPics()` |
| Home intro text | `HERO_SUB`, `HERO_BIO`, `heroLinks()` |
| Images | `ASSETS` (key → path) and `ASSET_DIMS` (key → [w, h]); files in `assets/` |

In Beyond UX, a `{ h: "Title", p: "…" }` block starts a new collapsible project; everything after it until the
next `{ h: … }` belongs to that project.

## Block types (rendered by `block(b)`)

| Block | Use |
|---|---|
| `{ h, p, cls }` | start a project (Beyond UX) / a sub-head; `cls: "study"` gives the readable centred column |
| `{ t, p }` | chapter heading with optional intro paragraph |
| `{ p }` | paragraph (`cls` optional) |
| `{ quote, by }` | pull quote |
| `{ list }`, `{ list, cap }` | bullet list / numbered list with a caption |
| `{ cols: [{ h, list }, …] }` | two side-by-side lists |
| `{ figs: [[key, caption], …], n, kind }` | images; `n` = columns; `kind` picks a layout (below) |
| `{ rows: [[key, key], [key]], cap, alt }` | rows of images that share a height, nothing cropped |
| `{ mag: { label, pages, src } }` | flipbook (Arc'teryx) |
| `{ swatches: [[name, hex], …], cap }` | colour chips |
| `{ facts: { Label: value } }` | the facts row under a case-study title |
| `{ nums }`, `{ impact }`, `{ recs }`, `{ steps }`, `{ finding }`, `{ role }` | research write-up parts (see Bandcamp) |
| `{ ba }`, `{ penny }`, `{ parts }`, `{ insights }`, `{ decision }`, `{ qcols }` | Quarters / Nest case-study parts |
| `{ todo }` | a "To add" note (only shown in draft mode) |

## `figs` layouts (`kind`)

`posters2` (two portrait posters, 880px), `posters3` (three across), `landscape` (one wide poster, 880px),
`spread` (one wide image), `pair` (two, 760px), `mark` (a logo, small), `steps` (four-up process),
`strip`, `row3`, `sbs`, `team`, `lead`, `cut`, `evo`. No `kind` → a plain grid of `n` columns.

## Behaviour

| What | Where |
|---|---|
| Tilt-and-glare hover | `class TiltCard`, `initTilts()`, `NO_TILT`, `CUTOUTS`, `TILT_MAX`; glare CSS `.tiltcard .glare` |
| Lightbox | click handler on `figure .img.fit img`, dialog `#lb` |
| Home header (Relief stage) | `reliefHTML()`, `stageFx()`, `heroReliefGL()` (GPU) and `heroRelief()` (fallback); toggle Original / Relief bottom-left |
| Scroll reveals on home | `stageFx()` (`.st-in`, `.st-h`, `.st-sec`) |
| Routing / rendering | `render()`; routes also need listing in `build.sh` |
