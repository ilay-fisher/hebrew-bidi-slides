# hebrew-bidi-slides

A Claude skill for Hebrew (right-to-left) slides and documents that mix in English words, numbers, formulas, URLs or code.

It gives Claude rules to write the text correctly the first time, and a lint script that flags bidi problems in HTML slides and `.pptx` files: punctuation on the wrong side, a prefix like `ב-` split from its English word, formulas that reorder, and side-by-side layouts left in left-to-right order.

Tested in Claude Slides. That viewer ignores `dir` and CSS `direction`, so the skill wraps each Hebrew paragraph in Unicode direction marks (RLE…PDF), which survive there.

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

Exit code 1 when something is found. Fixtures in `scripts/fixtures/` (bad.html: 19 findings, good.html: 0).

Always look at the rendered slide too: the lint can't see how a specific viewer lays out the text.

## License

MIT. Sources are listed in `skills/hebrew-bidi-slides/references/examples.md`.
