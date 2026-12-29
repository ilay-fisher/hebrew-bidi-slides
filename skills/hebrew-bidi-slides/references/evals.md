# Evaluation scenarios

1. **Positive trigger.** "In my Hebrew slides the formula O((V+E) log V) shows up scrambled and the period jumps to the wrong side — fix it." → must load hebrew-bidi-slides.
2. **Negative trigger (owner: anthropic-skills:pptx).** "Convert this English deck to PDF." → pptx skill, not this one (no Hebrew/RTL).
3. **Behavioural, with control.** Task: write one Hebrew slide sentence containing `ב-GitHub`, `O(V+E)` and a list `degree, betweenness, closeness ו-PageRank`.
   - With the skill: no `-` prefix before Latin, formula isolated (bdi/dir or LRI…PDI), list isolated or rephrased; `bidi_lint.py` exits 0.
   - Control (skill not loaded): count lint findings on the same task.

## Lint fixtures (re-run after any change to `scripts/bidi_lint.py`)

```bash
S="$HOME/.claude/skills/hebrew-bidi-slides/scripts"
python3 "$S/bidi_lint.py" "$S/fixtures/bad.html"   # expect 13 findings, exit 1 (R1×2, R2×2, R5×3, R6, R7×2, R11, R12×2)
python3 "$S/bidi_lint.py" --strip-dir "$S/fixtures/bad.html"   # expect 23 (the same plus R4×10)
python3 "$S/bidi_lint.py" "$S/fixtures/good.html"  # expect 0 findings, exit 0
python3 "$S/bidi_lint.py" "$S/fixtures/deck.pptx"  # expect 3 findings: R9, R2, R5, exit 1
```
