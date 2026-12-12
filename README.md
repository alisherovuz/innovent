# innovent.space

Static site for Innovent (INNO Technopark). No framework, no build step on the server.

- `content_uz.py`, `content_ru.py`, `content_en.py` — all page text. Uzbek is written with a plain `'`;
  the build turns `o'`/`g'` into `oʻ`/`gʻ` (U+02BB) and other apostrophes into `ʼ` (U+02BC).
- `build.py` — generates `dist/` (48 pages, sitemap, robots).
- `dist/assets/site.css`, `dist/assets/site.js` — the single stylesheet and script for every page.

Edit content, run `python3 build.py`, commit `dist/`, push. Livops serves `dist/`.
