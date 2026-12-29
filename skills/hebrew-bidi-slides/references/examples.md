# Worked examples — before / after

Load when a lint finding or a rendered slide needs a concrete fix pattern.

| Problem seen | Before | After | Rule |
|---|---|---|---|
| Prefix stranded at line end ("ב-" on one line, "hubs" on next) | `פגיעה ב-hubs` | `פגיעה במוקדים המרכזיים (hubs)` or `ב‑hubs` (U+2011) | 5 |
| Term list reorders | `לפי degree, betweenness, closeness ו-PageRank` | `לפי ארבעה מדדים: <bdi dir="ltr">degree, betweenness, closeness, PageRank</bdi>` | 6 |
| Formula in a table cell aligns/reorders oddly | `<td>O((V+E) log V)</td>` | `<td dir="ltr">O((V+E) log V)</td>` | 3 |
| Formula inside a sentence | `הסיבוכיות היא O(VE + V² log V) לגרף ממושקל` | `הסיבוכיות היא <bdi dir="ltr">O(VE + V² log V)</bdi> לגרף ממושקל` | 2 |
| Same, where markup will be stripped (Slides export, pptx) | as above | `הסיבוכיות היא ⁦O(VE + V² log V)⁩ לגרף ממושקל` | 4 |
| Final period jumps to the left of an English word | `נטען ישירות מ-GitHub.` | `נטען ישירות מ־GitHub‏.` | 4, 5 |
| URL in a Hebrew footer | `מקור: openflights.org/data · נכון ל-2014` | `מקור: <span dir="ltr">openflights.org/data</span> · נכון ל־2014` | 2 |
| Year range flips | `סמסטר א׳ · 2026/7` | `שנת הלימודים תשפ״ז` (or isolate `2026/7`) | 7 |
| English citation in an RTL card | `<p>Albert et al. (2000). … <i>Nature</i> 406.</p>` | `<p dir="ltr" style="text-align:right">…</p>` | 3 |
| Relation between pieces reads backwards | `<code>A</code> <span dir="ltr">≤p</span> <code>B</code>` | `<span dir="ltr"><code>A</code> ≤p <code>B</code></span>` | 12 |
| Step 1 sits on the left | `direction:ltr` + `flex-direction:row-reverse` | `dir="rtl"` on the container, plain flex row | 11 |
| Flag garbled in a GitHub README | `` `-SkipDocker` `` | `<code dir="ltr">-SkipDocker</code>` | GitHub section |
| Heading that starts with English | `<h2>OpenFlights — מאגר נתיבים</h2>` | `<h2>מאגר OpenFlights</h2>` (start with Hebrew) | 1 |

## Why markup alone is not enough in decks

HTML honours `dir` and `<bdi>`. But a deck travels: the Claude Slides
editor rewrites inline phrases (keeping only colour, bold, italic,
underline), PPTX export maps runs to `<a:r>` with no direction, and
copy-paste into Google Slides drops attributes. Characters inside the
text survive every hop, so for anything exported use the Unicode marks
(rule 4) in addition to — or instead of — markup.

## Mark cheat-sheet

| Mark | Code point | Use |
|---|---|---|
| LRI | U+2066 | start an LTR island (formula, URL, code) |
| RLI | U+2067 | start an RTL island inside LTR text |
| FSI | U+2068 | start an island of unknown direction (user data) |
| PDI | U+2069 | end any isolate |
| LRM | U+200E | invisible LTR letter; pptx fallback at island edges |
| RLM | U+200F | invisible RTL letter; keep punctuation on the Hebrew side |
| NB hyphen | U+2011 | prefix hyphen that never breaks (`ב‑GitHub`) |
| Maqaf | U+05BE | Hebrew hyphen `־`, also used for prefixes |

Always close every LRI/RLI/FSI with PDI in the same paragraph.

## Sources

- W3C, Inline markup and bidirectional text in HTML: https://www.w3.org/International/articles/inline-bidi-markup/
- W3C, How to use Unicode controls for bidi text: https://www.w3.org/International/questions/qa-bidi-unicode-controls
- MDN, `<bdi>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/bdi
- skills-il hebrew-rtl-best-practices (web RTL, MIT): https://github.com/skills-il/localization/tree/HEAD/hebrew-rtl-best-practices
