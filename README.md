# hebrew-bidi-slides

A Claude skill for Hebrew (right-to-left) slides and documents that mix in English words, numbers, formulas, URLs or code.

It gives Claude rules to write the text correctly the first time, and a lint script that flags bidi problems in HTML slides and `.pptx` files: punctuation on the wrong side, a prefix like `ב-` split from its English word, formulas that reorder, and leftover layout workarounds that put step 1 on the wrong side.

Tested in Claude Slides. On 2026-12-07 that viewer ignored `dir` and CSS `direction`; on 2026-12-16 it followed `dir="rtl"`. Since 1.4.0 the skill therefore uses `dir="rtl"` and normal source order, and wraps text in Unicode direction marks (RLE…PDF) only for a renderer that ignores `dir`. If you built slides with 1.3.1, remove `row-reverse` and `direction:ltr` from them: those now reverse the order.

## Install

Claude Code:

```bash
git clone https://github.com/ilay-fisher/hebrew-bidi-slides.git
cp -R hebrew-bidi-slides/skills/hebrew-bidi-slides ~/.claude/skills/
```

Claude.ai: zip the `skills/hebrew-bidi-slides` folder and upload it under Settings → Capabilities → Skills.

## Lint

```bash
python3 skills/hebrew-bidi-slides/scripts/bidi_lint.py <file-or-folder>
```

Add `--strip-dir` when the target renderer ignores `dir`; it also checks the RLE…PDF wrap.

Exit code 1 when something is found. Fixtures in `scripts/fixtures/` (bad.html: 13 findings, 23 with `--strip-dir`; good.html: 0).

Always look at the rendered slide too: the lint can't see how a specific viewer lays out the text.

## License

MIT. Sources are listed in `skills/hebrew-bidi-slides/references/examples.md`.
