# Comic Collection

A visual, searchable browser for a 295-title comic book collection (353 holdings,
~1,294 individual issues across 5 long boxes, mostly mid-1980s Marvel and DC,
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
- `assets/data.js` — the 295 grouped titles (`window.GROUPS`)
- `assets/covers-*.js` — cover art for every entry as base64 data URIs
  (`window.COVERS[id]`), chunked so no single file is huge; this keeps the
  site fully static with no image hosting. Cover shown is the representative
  first issue of each run.
- `data/groups.json` — grouped titles as plain JSON; `data/entries.json` — the original 353 holdings
- `data/comic-collection.csv` — the original spreadsheet as CSV
- `scripts/` — the Python used to scrape the spreadsheet and hunt down,
  validate, and fix the cover images (`fetch_covers.py`, `download_covers.py`,
  `fix_covers.py`, `group_entries.py`)

## Data notes

- One card per comic title: spreadsheet rows for the same title split across
  boxes are grouped (295 titles from 353 holdings), and the detail page calls
  out each holding separately — issues, box, copies, notes — with a colour-coded
  issue map showing which box each issue lives in.
- Publisher is shown as listed in the spreadsheet — including its two known
  quirks: Punisher (1985) under DC and Crisis on Infinite Earths under Marvel.
- The Secret Wars run was normalized to 1–12 (the spreadsheet cell had been
  mangled into an Excel date serial, 44573).
