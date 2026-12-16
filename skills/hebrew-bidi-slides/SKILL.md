---
name: hebrew-bidi-slides
description: "Rules and a lint script for Hebrew right-to-left slides and documents whose lines mix Hebrew with English words, numbers, formulas, complexities, URLs or code. Use when writing or reviewing a Hebrew deck (Claude Slides artifact, HTML slides, .pptx) or any RTL page where English/number runs reorder, punctuation jumps to the wrong side, a prefix like ב-GitHub splits across lines, or a formula such as O((V+E) log V) renders scrambled."
metadata:
  version: "1.3.1"
  requires: "binary:python3"
  core_max_lines: "120"
---

# Hebrew bidi in slides

A Hebrew line is right-to-left; every English word, number run, formula,
URL or code inside it is a left-to-right island. The Unicode bidi
algorithm guesses where islands start and end from the characters around
them, and neutral characters (spaces, commas, parentheses, `+`, `-`, `/`,
`·`, final `.`) get attached to the wrong side. Fix by **declaring** the
islands, never by reordering text by hand.

## Rules — apply while writing, not after

1. **Base direction is explicit.** The slide, paragraph or cell that is
   Hebrew gets the `dir="rtl"` attribute on the slide/section itself, not
   only CSS `direction:rtl` (not every renderer/export carries CSS). Never rely on
   `dir="auto"` for a line that starts with a digit or an English word —
   auto picks the first strong character and the whole line flips.
2. **Isolate each LTR island.** Formula, complexity, URL, email, file
   name, code, English title or citation inside Hebrew text:
   `<bdi dir="ltr">O((V+E) log V)</bdi>` or `<span dir="ltr">…</span>`.
   Use an explicit `ltr`, not auto, when you know the direction.
3. **A cell or paragraph that IS a formula** gets the direction itself:
   `<td dir="ltr">O(V+E)</td>`, `<p class="en" dir="ltr">…</p>`.
4. **Where markup can be stripped, use invisible marks in the text.**
   Exports, editors and copy-paste drop inline `dir` (the Claude Slides
   format keeps only colour/bold/italic/underline on a phrase inside a
   line). Wrap the island in the text itself:
   - `U+2066 LRI` … `U+2069 PDI` around an LTR island (survives HTML,
     Slides, copy-paste).
   - **Every Hebrew paragraph, heading, cell or item: wrap its whole text
     in `U+202B RLE` … `U+202C PDF`.** Claude Slides (and other engines
     that drop `dir`) lay text out left-to-right: a sentence-final `hubs.`
     jumps to the start and a final `?` lands on the wrong side.
     `dir="rtl"`, CSS `direction` and a trailing RLM do NOT fix it there
     (tested in the Slides viewer, 2026-12-07); the RLE…PDF wrap does, and
     keeps the wording. Lint rule R4 enforces it. Never reword to dodge a
     bidi bug.
   - For .pptx check isolates in real PowerPoint; if they misbehave fall
     back to `LRM` (U+200E) / `RLM` (U+200F) at island edges.
5. **Prefix + English never splits.** `ב-hubs`, `ו-PageRank`, `ה-Colab`
   break at the hyphen at line end and the prefix strands. Use a
   non-breaking hyphen (`U+2011`) or the maqaf `־` (`U+05BE`), or rephrase
   ("במוקדים (hubs)", "ב־GitHub").
6. **Lists of English terms** inside a Hebrew sentence reorder as one
   blob. Isolate each term, or rephrase: "לפי ארבעה מדדים: degree,
   betweenness, closeness, PageRank" with the list as its own island, or
   one chip/pill per term.
7. **Numbers with signs, units, ranges or currency** (`-5%`, `2026/7`,
   `₪1,234`, `3–5 ק״מ`) are islands too. Standalone integers are fine.
   Prefer Hebrew-native forms where they exist (`שנת הלימודים תשפ״ז`).
8. **Parentheses around English** inside Hebrew: put them inside the
   island only if they belong to the formula (`O(V+E)`); a Hebrew gloss
   `(scale-free)` keeps its parens outside the island.
9. **PPTX:** set `rtl="1"` and `algn="r"` on every Hebrew paragraph's
   `<a:pPr>` (python-pptx does not expose it; set the XML attribute; in
   pptxgenjs pass `rtlMode: true` and `align: "right"` per text). Apply
   rules 4–7 to the run text — PowerPoint's bidi engine needs the marks.
   LibreOffice renders RTL pptx unreliably: do the final check in
   PowerPoint or Keynote.
10. **SVG labels**: never `<text>` in an SVG for Hebrew; put real `<p>`
    labels over it (fonts and bidi both break inside the image).
11. **Layout order is right-to-left too.** Item 1 of any side-by-side
    group (cards, stats, steps, pills, a route diagram) sits on the RIGHT.
    Claude Slides ignores `direction` for layout, so set the section's
    CSS `direction:ltr` (text direction comes from rule 4) and write:
    flex rows `flex-direction:row-reverse`; grids with explicit
    `grid-column`/`grid-row` per item (col 3,2,1 then next row); tables
    with each row's cells in reverse order; arrows pointing left
    (`head-start`). Slides still packs a `row-reverse` row from the LEFT:
    when its items don't fill the width (badge + title, pills), give the
    text item `flex:1` or end the row with `<div style="flex:1"></div>`.
    Lint R11 flags flex rows and auto-placed grids; check tables and
    packing by eye in the viewer.

## Workflow

1. Write with rules 1–11.
2. Run the lint on the files (HTML slides, a folder, or a .pptx):
   ```bash
   python3 "$HOME/.claude/skills/hebrew-bidi-slides/scripts/bidi_lint.py" <file-or-dir> [...]
   ```
   Each finding: file, element, rule number, the offending text, a fix.
   Exit code 1 when anything is found.
3. Fix, re-run until clean, then render and look: line wraps can still
   strand a word the lint cannot predict. Test a line with
   `שלום John 050-1234567 ₪1,234 O(V+E).` in the same style first when
   unsure.
4. Copy quality is separate: a native-reading review of the Hebrew
   wording (terms, register) is still needed; this skill is only layout.

Worked examples and the reasons behind each rule:
`references/examples.md`. Evaluation prompts: `references/evals.md`.
