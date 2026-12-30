# Comic Collection

A visual, searchable browser for a 353-entry comic book collection
(~1,294 individual issues across 5 long boxes, mostly mid-1980s Marvel and DC,
plus Star / Eclipse / Epic and other indies).

## Use it

Open `index.html` in a browser, or deploy the folder as a static site
(Vercel / GitHub Pages / Netlify — no build step, framework preset "Other").

- Dashboard with totals and a spotlight strip
- Tap a collection (publisher, box, runs, singles, has-notes, duplicates) to flip through its covers
- Search series, publisher, issue numbers, notes, or box — from the dashboard or inside a collection
- Tap any cover for the full run, box, copies, notes, and cover source; prev/next to browse
- 🎲 Random pull, `/` focuses search, `Esc` goes back

## Layout

- `index.html` — the whole app (vanilla HTML/CSS/JS, no dependencies)
- `assets/data.js` — the 353 entries (`window.ENTRIES`)
- `assets/covers-*.js` — cover art for every entry as base64 data URIs
  (`window.COVERS[id]`), chunked so no single file is huge; this keeps the
  site fully static with no image hosting. Cover shown is the representative
  first issue of each run.
- `data/entries.json` — same entries as plain JSON
- `data/comic-collection.csv` — the original spreadsheet as CSV
- `scripts/` — the Python used to scrape the spreadsheet and hunt down,
  validate, and fix the cover images (`fetch_covers.py`, `download_covers.py`,
  `fix_covers.py`)

## Data notes

- One entry per spreadsheet row; issue ranges (e.g. ROM 1–75) stay as one card
  with an estimated individual-issue count.
- Publisher is shown as listed in the spreadsheet — including its two known
  quirks: Punisher (1985) under DC and Crisis on Infinite Earths under Marvel.
- The Secret Wars run was normalized to 1–12 (the spreadsheet cell had been
  mangled into an Excel date serial, 44573).
