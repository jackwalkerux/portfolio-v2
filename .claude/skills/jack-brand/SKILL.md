---
name: jack-brand
description: Jack Walker's personal brand system, TRAIL WLK.R. Use whenever making anything that should look or sound like Jack: slide decks, one-pagers, résumés, cover letters, social posts, critique or presentation slides, Figma frames, HTML pages, portfolio pieces, email signatures. Covers the logomark and wordmarks (with ready SVG files), colours, type, layout feel, motion, and voice.
---

# TRAIL WLK.R: Jack Walker's brand

Apply this to anything made for or as Jack. Jack's own words from the brand page are quoted; everything marked
**(default)** is a working rule that Jack hasn't specified. Follow it, but mention it if it shapes a visible decision.

## The identity

- **Name:** TRAIL WLK.R. Short variant: TRAIL WK.R, for tight spaces. Always written in caps with the full stop
  between K and R, exactly as shown. This is the one place caps are used (see Voice).
- **The mark:** "The mark mimics two paths colliding: one an unmarked trail, the other a clean, paved road. This
  ties back to the name of the brand, TRAIL WLK.R." Three green squares stacked on the left (the trail), one
  leaning bar on the right (the road).
- **The wordmark:** "a variation of my logo. It replaces the clean 15 degree block with the logo name."
  The three squares stay; TRAIL sits on the top row, WLK.R on the bottom.
- **Construction:** the squares are 1 unit each with half-unit gaps, 4 units tall in total. The bar is 1 unit wide
  and leans about 15°.
- **Made with:** Adobe Illustrator, Figma Motion. Brand typeface: **Neue Haas Display Bold**.
- **In use:** the mark is the favicon and the logo at the top of every page of Jack's portfolio.

## Logo files (`assets/`)

| File | Use |
|---|---|
| `logomark-on-light.svg` | Mark on Offwhite or any light ground (black bar) |
| `logomark-on-dark.svg` | Mark on Black or dark grounds (Offwhite bar) |
| `wordmark-trail-wlkr-on-light.svg` / `-on-dark.svg` | Full wordmark |
| `wordmark-trail-wkr-on-light.svg` / `-on-dark.svg` | Short wordmark |
| `favicon-adaptive.svg` | Favicon that swaps the bar colour with the system theme |

Rules:
- The squares are **always Celtic Green #007F3F**, on light and dark. Only the bar and letters swap
  (Black on light, Offwhite on dark).
- Use the files as they are: don't redraw, recolour, stretch, rotate, outline, add shadows or set the name in
  another font.
- **(default)** Clear space: at least one square's width on every side.
  **(default)** Smallest size: mark 16px tall (favicon), wordmark 120px wide.
- Put it on Offwhite, Black, or a calm photo area with enough contrast. Never on Celtic Green.

## Colour

Brand palette (Jack's):

| Name | Hex | RGB |
|---|---|---|
| Celtic Green | `#007F3F` | 0, 127, 63 |
| Black | `#000000` | 0, 0, 0 |
| Offwhite | `#FDFFF8` | 253, 255, 248 |

Digital working palette (from the portfolio site):

| Role | Light | Dark |
|---|---|---|
| Background | `#FDFFF8` (Offwhite, "paper white") | `#121212` |
| Text | `#161917` | `#ECECEC` |
| Secondary text | `#5C655F` | `#A3A3A3` |
| Lines / dividers | `#E1E5D9` | `#2B2B2B` |
| Soft fill (sparingly) | `#F2F5EC` | `#1B1B1B` |
| Links, accents | `#007F3F` | `#35C280` |

- Green is the only accent. Use it for links, active states, a key number or the mark. Not for large fills.
- Light mode is always Offwhite, never pure white.
- On dark grounds, green **text** uses `#35C280` (Celtic Green is too dark to read there: 3.7:1). Logo squares stay
  `#007F3F`.
- Contrast checked: green on Offwhite 5.1:1, text 17.6:1, secondary text 6.0:1, dark-mode green 8.2:1.
- No tinted boxes or coloured panels unless Jack asks. Separate things with space and thin lines.

## Type

- **Brand / display:** Neue Haas Display Bold, for the name, posters, print and covers where it's available.
- **Digital (site, decks, docs):** Manrope (Google Fonts, weights 200–800), fallbacks "Helvetica Neue", Arial,
  sans-serif. Headings 700–800, body 400–500, labels 600.
- **Scale:** seven sizes only: 13, 15, 18, 22, 24–28, 32–44, 46–88px (the last three scale with the screen).
  Body text is 18px, line height 1.6. Headings use line height 1.15 and balanced wrapping.
- **Sentence case** for headings, buttons and labels. **No all-caps labels** (the brand name is the exception).

## Layout and feel

- Calm and spacious: generous white space, one clear column for reading (about 680px of text), up to 1120px wide
  for images.
- Thin 1px lines in the line colour, rounded corners of 8–12px, pills (fully rounded) for chips and tags.
- Images are the work: show them large and uncropped. Photos can have a subtle tilt-and-glare hover on the web.
- **(default)** One idea per slide or section, a short heading, then the image or proof.

## Motion

- Restrained and purposeful. Ease `cubic-bezier(.2, .8, .2, 1)`, mostly 0.2–0.45s.
- The brand animations (from Jack's Figma Motion work): the green bar drops in, the stroke slides out from
  behind it, the bar splits into the three squares, and the letters wipe in.
- Always respect reduced-motion settings: show the end state instead.

## Voice

- Jack's own words first. Never invent facts, numbers, dates, clients, quotes or results. If something is missing,
  ask or leave a clear placeholder.
- First person, plain and direct, short sentences. Example of Jack's voice: "I'm Jack, a UX designer from Dallas,
  Texas, finishing my BFA in UX Design at Savannah College of Art & Design. I design mobile and web products and
  take them from first sketches to developer-ready files."
- Specific over impressive: say what was done and what changed ("9/9 found similar music from an artist's page,
  up from 44%"), not adjectives.
- Whenever you write text for Jack (labels, captions, bios, cover letters), list it in your reply so Jack can
  check it.

## Facts to reuse

- Jack Walker, UX designer. BFA in UX Design, Savannah College of Art & Design. From Dallas, Texas; based in
  Savannah, GA.
- Portfolio: walkerjack.com (live), jackwalkerux.github.io/portfolio-v2 (v2).
- For contact details, use the ones on the portfolio's About page. Don't send them to outside services.

## Before handing anything over

- [ ] Logo from `assets/`, correct light/dark version, squares green, clear space kept
- [ ] Only the brand colours above, Offwhite rather than white, green used as an accent only
- [ ] Manrope (or Neue Haas Display Bold for display), seven sizes at most, sentence case
- [ ] Contrast at least 4.5:1 for text
- [ ] Every fact is Jack's; any text you wrote is listed for Jack to check
