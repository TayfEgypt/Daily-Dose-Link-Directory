# Daily Dose Coffee Roasters — link tree

A phone-first link tree on a plain web stack: hand-written HTML, CSS and
JavaScript. No framework, no build step, no dependencies. Copy the folder to any
static host and it works.

Replaces the previous Flutter Web version.

---

## Running it


```bash
npx serve .
```

Then open <http://localhost:3000>. Any static file server works; use one rather
than opening `index.html` over `file://` so fonts and images get the right MIME
types.

---

## Files

```
index.html               the shell — everything else is loaded from here
css/styles.css           all styling; design tokens at the top
js/
  data.js                branches, links, site copy      ← edit this
  icons.js               the SVG icons used in the UI
  menu-pages.js          GENERATED — menu page list + image dimensions
  app.js                 hash router and view rendering
assets/
  fonts/                 Coolvetica (display) + Google Sans (UI)
  img/                   logo lockups, app icons
  menus/                 rendered menu pages + the original PDFs / image
tools/build-menus.py     regenerates assets/menus/ and js/menu-pages.js
tools/build-icons.py     regenerates favicon.ico and assets/img/icon-*.png
favicon.ico
manifest.webmanifest     "Add to Home Screen" metadata
```

### Routes

Hash-based, so every view is deep-linkable and safe on a QR code:

| Route | View |
|---|---|
| `#/` | Home — the link tree |
| `#/branches` | Every branch: directions + menu on one card |
| `#/menu/<branch>` | That branch's menu. Ids: `gouna`, `mivida`, `driive`, `owest`, `balad` |

`#/locations` and `#/menus` from the earlier two-tab layout both redirect to
`#/branches`, so any link already shared keeps working.

---

## Menus

**The menus are the original artwork.** Nothing is retyped or re-laid-out.
`tools/build-menus.py` renders each source page to an image at its native
aspect ratio, and the untouched original stays downloadable via the button in
the menu screen's header. Tapping a page opens a full-screen viewer that zooms
as deep as the source artwork allows.

Five sets of artwork cover the five branches:

| Artwork | Branches |
|---|---|
| `DDCR Gouna Menu [A3] (01112026).pdf` | Abu Tig Marina |
| `Mivida menu Updated.pdf` | Mivida |
| `DD Menu (The Drive and O West branches).jpeg` | The Driive |
| `O West menu (01122026).jpg` | O West |
| `Downtown A4 menu.pdf` | West El Balad |

O West shared The Driive's menu until December 2026 and now has its own.
The older artwork's filename still names both branches because it is the
file The Driive is still served from.

Gouna and Mivida were tall multi-page booklets until November 2026 and are now
two-page landscape spreads. Nothing had to change for that: `app.js` reads the
first page's proportions and gives a wide spread its own treatment, and the
build script clears the previous render so the pages a shorter menu no longer
has do not linger.

Zoom scales to the artwork rather than a fixed ceiling, so a dense page can be
opened far enough to reach its source resolution — which matters more now, since
a whole A3 spread on a phone is only legible zoomed.

### Updating a menu

1. Put the new artwork in a folder — by default `~/Downloads/DD menus`, using
   the same filenames. To change either, edit `SOURCES` at the top of
   `tools/build-menus.py` or set `DD_MENU_SRC`.
2. Run:

```bash
pip install pymupdf pillow
python tools/build-menus.py
```

That rewrites `assets/menus/` and `js/menu-pages.js`. Page counts and image
sizes are picked up automatically — no other file needs editing.

---

## Editing content

Everything routine is in **`js/data.js`**:

- `BRANCHES` — name, city, Google Maps link, and which artwork the branch
  serves. Cards are grouped under a heading per city; `REGION_ORDER` sets the
  order the headings appear in and branches follow array order within a city.
  A city missing from `REGION_ORDER` is not shown at all. Leave `maps` off a
  branch and its card shows "Location soon" instead of a directions button.
- `LINKS` — Instagram, TikTok, the review form.
- `SITE` — the headline, the support line, the sign-off.

---

## Design notes

The brand package is the design system: butter cream paper, green ink,
Coolvetica display set lowercase with a trailing period, Google Sans for
everything else.

- **Colours** come from the brand decks: paper `#FFF5D5`, green `#2B773A`,
  forest `#083000`, cream-on-dark `#FFF6CF`, maroon `#51140F`, terracotta
  `#C66442`. The identity deck also carries a sky blue `#ABCADD` and a
  keyword orange `#FE6239`; those live in the illustrations rather than in
  type, where neither clears AA on cream.
- **Illustrations** are the brand's own line art, in `assets/img/illus/`.
  They exist nowhere as standalone files, so `tools/extract-illustrations.py`
  lifts them out of the Visual Identity deck as SVGs. Each ships in two
  inks: the original near-black maroon, and a cream version, since the
  maroon is 1.0:1 against the forest field and would vanish on it.
  `artImg()` in `js/app.js` picks the ink three ways — following the page,
  inverted for a block whose field is the opposite of the page, or always
  cream for a block that is dark in both themes.
- **The top stays on the page's own ground.** The lockup, headline and
  support line sit on the cream, not on a field of their own. Giving the
  top a separate background was tried and rejected in review: it turned
  the page into two dark blocks with a cream strip between them, which is
  not what this page is.
- **Drawings are placed per corner, not by a rule.** The hero sticker sits
  top right: the lockup's own sun mark is hard against its left edge, so a
  sticker there stacks two round marks in one corner, while the space above
  "dose" is empty. Branches is right, the footer is left. Alternating down
  the column was tried and looked worse in the corner that mattered.
  Each is sized so the type beside it keeps a clear gutter — measured, not
  eyeballed: 15px in the hero, 23px on the branches row, 42px in the
  footer.
- **Coffee leads; food is the side note.** The home page runs a to-go cup,
  the hand and mug, and the espresso machine; the croissant sits on the
  branches page. An all-food set on a coffee roaster's site was the wrong
  read.
- **Not every drawing survives cropping.** A to-go cup rotated and cut
  becomes a cylinder with a band around it, and the jug is mostly a pour
  arc, which at small size reads as a squiggle. The espresso machine is
  cropped at the left edge only — the footer block's bottom is the page's
  bottom, and cutting the machine there left nothing legible.
- **The extractor cleans as it pulls.** Clusters on the deck's page pick
  up whatever sits beside them: a script label next to the jug, the same
  next to the espresso machine, and a small blue speck beside several.
  `KEEP_FILL`, `DROP_BOX` and `DROP_FILL` in the script drop each by
  colour or by position, which is why the set is all warm ink.
- **One drawing per block, cropped by the block.** This is how the bags,
  the butter paper and the posters use them: a colour field, cream type in
  a column, and a single illustration set large and running off the edge.
  Two things were tried first and rejected: a row of small drawings, which
  reads as clipart, and a drawing on the link rows, which at ~97px tall are
  not block-shaped enough to crop one without fighting the arrow and
  wrapping the label. The footer block is the only element on the home page
  with the proportions for it, so that is where it lives.
- **Hierarchy runs through the palette, not through tint.** The brand green is
  already close to the 4.5:1 floor against the cream, so a washed-out version
  of it stops being legible. Display type and labels take the deep forest,
  supporting copy stays in the green, and clay is darkened a step when it is
  used at text size. Every piece of text on the page clears WCAG AA in both
  themes; the lightest is 4.5:1.
- **Section headings are lowercase with a trailing period** — `find us.`
  `el gouna.` `branches.` It is the strongest cue in the brand's own menu
  artwork. The casing is CSS, so the data keeps its proper spelling; the
  period is in the markup, where it is read aloud and copies with the text.
- **Light is the default**, regardless of the device's system setting. Dark
  mode is opt-in and remembered; the toggle sits beside the social icons on
  home and in the topbar elsewhere, inline rather than floating, so it costs
  the layout no space. Dark is the brand's own deep forest with cream ink —
  literally their menu background — and the emphasis block inverts into the
  cream card those menus float on that field.
- **The hero uses the horizontal lockup**, not the stacked one. At column
  width it costs ~75px of height where the stacked lockup costs ~159px, and
  because it never has to be shrunk to buy that height back it renders the
  wordmark *larger* on a short phone, not smaller. The trade is that the
  moon-phase mark reads smaller; it carries the brand at full size on the app
  icon and favicon instead.
- **The lockup follows the theme.** Green ink disappears on the forest and
  cream ink on the cream, so the script repoints `.brand__mark` at
  `logo-wide-dark.webp` on a theme change. Only the ink that will be seen is
  ever downloaded.
- **Type**: Coolvetica for display, Google Sans for everything else. Two
  self-hosted WOFF2 files, ~37 KB total, and no third-party requests at all —
  which keeps first load fast on mobile data.
- **Motion** is one page-load stagger plus a cross-fade between routes, fully
  disabled under `prefers-reduced-motion`.
- **Images** always carry their intrinsic `width`/`height` alongside a global
  `height: auto`, so the browser reserves the correct box and artwork is never
  stretched or shifted.
- **Home fits one phone screen without scrolling.** It is a `100dvh` flex
  column with the footer cluster pushed down by `margin-top: auto`, the larger
  rhythm steps scale with viewport height, and four `max-height` tiers plus a
  narrow-width tier trim type on smaller screens. Verified clean across 105
  viewports, 320–540px wide by 540–932px tall, in both themes, including at
  every tier boundary, with no horizontal overflow from the full-bleed
  footer block. Nothing is ever truncated:
  below 553px tall — shorter than any phone tested — the `@handle` line goes,
  since the icons beside it lead to the same accounts.
- **The column has one rhythm.** `.home` sets a `gap` as the floor every
  gap keeps and `justify-content: space-between` shares the leftover height
  equally between the three of them, so the hero, the headline, the links
  and the footer sit an even distance apart at any height. Auto margins were
  tried first and pooled the slack into two large gaps and one tight one,
  which read as uneven. The footer is a full-bleed block rather than loose
  text, so whatever height is left reads as that block's margin.
- **Tall screens are handled fluidly, not with a tier.** Because the column is
  a fixed set of blocks in a `100dvh` box, height the content does not claim
  collects as one gap above the footer. The rhythm steps and the hero's top
  padding scale with `vh` to absorb some of it. A hard `min-height` tier was
  tried first and overflowed by up to 77px right at its own threshold, where
  the step it added exceeded the slack available — a fluid value cannot do
  that.

### A note on the brand fonts

Coolvetica ships as an `.otf` with CFF outlines, which browser font sanitisers
reject outright — the file in `assets/fonts/` was converted to TrueType
outlines, which browsers accept. Keep the `.woff2`; regenerating it from the
OTF requires that conversion. Google Sans is shipped as a variable font
subsetted to Latin, carrying the 400–700 weight axis.

### App icons

`tools/build-icons.py` regenerates `favicon.ico` and `assets/img/icon-*.png`
from the vertical lockup in `Brand Assets/`. It isolates the sun mark by its
real alpha bounding box rather than a fraction of the lockup width — guessing
the fraction is what once cut the right-hand dots off the moon-phase ring —
and centres it on the brand cream. Check the result by eye after running it;
a clipped mark still passes a numeric check.


## Deploying

Static site — Netlify, Vercel, Cloudflare Pages, GitHub Pages, S3 or nginx all
work. Upload the folder; there is no build command and no output directory.
Two server settings are worth checking:

- `.woff2` served as `font/woff2`, `.webp` as `image/webp`.
- Long `Cache-Control` on `assets/`, short on `index.html` and `js/`, so menu
  updates appear straight away.

