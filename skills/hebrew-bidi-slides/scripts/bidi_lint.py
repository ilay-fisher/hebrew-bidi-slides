#!/usr/bin/env python3
"""bidi_lint.py — flag bidi hazards in Hebrew (RTL) slides and pages.

Usage: python3 bidi_lint.py <file-or-dir> [...]
Reads .html/.htm files and .pptx decks (directories are searched recursively).
Prints one line per finding and exits 1 if any were found, 0 if clean.

Rule numbers match SKILL.md:
  R1  dir="auto" block whose first strong character is not Hebrew; or Hebrew file with no dir="rtl" attribute
  R4  Hebrew block whose text is not wrapped in RLE…PDF (U+202B…U+202C)
  R11 Hebrew file: side-by-side layout (flex row / auto-placed grid) left in LTR order
  R2  formula / URL / email inside Hebrew text, not isolated
  R5  Hebrew prefix + hyphen + Latin/digit (splits at line end)
  R6  list of 3+ English terms inside Hebrew text, not isolated
  R7  number with sign, unit, currency or range inside Hebrew text, not isolated
  R9  .pptx paragraph with Hebrew text but no rtl="1"
Text inside dir="ltr" / <bdi> / <bdo> / <code>, or between LRI|RLI|FSI and PDI, counts as isolated.
"""
import re
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path

HEB = re.compile(r"[֐-׿]")
STRONG = re.compile(r"[A-Za-zÀ-ɏ֐-׿]")
ISOLATE = re.compile(r"[⁦⁧⁨][^⁩]*⁩")
OBJ = "￼"  # placeholder for an isolated island
LTRCH = re.compile(r"[A-Za-z0-9\uFFFC]")

CHECKS = [
    ("R2", re.compile(r"[A-Za-z][A-Za-z0-9]*\([^()֐-׿]*\)"),
     "formula: wrap in <bdi dir=\"ltr\">…</bdi> or LRI…PDI (U+2066…U+2069)"),
    ("R2", re.compile(r"\b[A-Za-z0-9]+\s*[+*/^=<>≤≥]\s*[A-Za-z0-9]+"),
     "expression: isolate it (<bdi dir=\"ltr\"> or LRI…PDI)"),
    ("R2", re.compile(r"\b(?:https?://)?[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|il|dev|edu|gov|ai|co)(?:/[^\s֐-׿]*)?"),
     "URL: wrap in <span dir=\"ltr\"> or LRI…PDI"),
    ("R2", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+"),
     "email: wrap in <span dir=\"ltr\"> or LRI…PDI"),
    ("R5", re.compile(r"(?:(?<=^)|(?<=[\s(\"'״]))[ובהלמשכ]{1,3}-(?=[A-Za-z0-9])"),
     "prefix hyphen breaks at line end: use U+2011 (‑) or maqaf ־ (U+05BE), or rephrase"),
    ("R6", re.compile(r"[A-Za-z][\w-]*(?:,\s*[A-Za-z][\w-]*){2,}"),
     "English term list: isolate the list or each term, or rephrase"),
    ("R7", re.compile(r"[-+−]\d[\d,.]*%?|\d[\d,.]*\s?[%₪$€]|[₪$€]\s?\d[\d,.]*|\b\d+\s?[–-]\s?\d+\b"),
     "signed/unit/range number: isolate it, or use a Hebrew-native form"),
]


def check_text(text, where, out, notes=False):
    """Run the inline checks on one block's non-isolated text."""
    if not HEB.search(text.replace(OBJ, "")):
        return
    tag = " [notes]" if notes else ""
    if not notes and not text.lstrip().startswith("\u202B"):
        out.append(f"{where}{tag} R4 «{text[:24]}…» → Hebrew block: wrap its whole text in "
                   "RLE…PDF (U+202B…U+202C); renderers that ignore dir (Claude Slides) lay it out LTR")
    spans = []  # report each stretch of text once (first, most specific rule wins)
    for rule, rx, fix in CHECKS:
        for m in rx.finditer(text):
            if OBJ in m.group(0) or any(m.start() < e and s < m.end() for s, e in spans):
                continue
            spans.append((m.start(), m.end()))
            snip = text[m.start():m.end() + (14 if rule == "R5" else 0)].replace(OBJ, "…").strip()
            out.append(f"{where}{tag} {rule} «{snip}» → {fix}")


BLOCKS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "td", "th", "aside", "figcaption", "blockquote", "title"}
ISO_TAGS = {"bdi", "bdo", "code", "kbd", "samp", "pre"}
VOID = {"br", "img", "hr", "meta", "link", "input", "source", "col", "area", "base", "wbr", "embed", "param", "track"}


class Lint(HTMLParser):
    """Collects text per block element, replacing isolated islands with a placeholder."""

    def __init__(self, fname, out):
        super().__init__(convert_charrefs=True)
        self.fname, self.out = fname, out
        self.stack = []  # (tag, isolated, is_block, label)
        self.blocks = []  # [label, parts, auto, notes]
        self.ids = []
        self.saw_rtl = False
        self.saw_heb = False

    def _isolated(self):
        return any(s[1] for s in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("svg", "style", "script", "x-embed"):
            self.stack.append((tag, True, False, None))
            return
        if a.get("id"):
            self.ids.append(a["id"])
        d = (a.get("dir") or "").lower()
        self.saw_rtl = self.saw_rtl or d == "rtl"
        iso = d == "ltr" or tag in ISO_TAGS
        is_block = tag in BLOCKS
        if tag in VOID:
            return
        label = None
        if is_block:
            sec = next((i for i in reversed(self.ids)), "")
            label = f"{self.fname}:{sec + ' ' if sec else ''}<{tag}>"
            notes = tag == "aside" or any(s[0] == "aside" for s in self.stack)
            self.blocks.append([label, [], d == "auto", notes, iso])
        self.stack.append((tag, iso, is_block, label))
        if iso and self.blocks and not is_block and self.blocks[-1][1][-1:] != [OBJ]:
            self.blocks[-1][1].append(OBJ)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            t, iso, is_block, label = self.stack.pop()
            if is_block:
                self._flush()
            if t == tag:
                break

    def handle_data(self, data):
        if not self.blocks or not data.strip():
            return
        if any(s[0] in ("svg", "style", "script", "x-embed") for s in self.stack):
            return
        blk = self.blocks[-1]
        if self._isolated() or blk[4]:
            if blk[1][-1:] != [OBJ]:
                blk[1].append(OBJ)
        else:
            blk[1].append(data)

    def _flush(self):
        if not self.blocks:
            return
        label, parts, auto, notes, iso = self.blocks.pop()
        if iso:
            return
        text = re.sub(r"\s+", " ", ISOLATE.sub(OBJ, "".join(parts))).strip()
        self.saw_heb = self.saw_heb or bool(HEB.search(text))
        if auto:
            first = STRONG.search(text)
            if first and not HEB.match(first.group(0)) and HEB.search(text):
                self.out.append(f"{label} R1 «{text[:40]}…» → dir=\"auto\" picks LTR here: set dir=\"rtl\" explicitly")
        check_text(text, label, self.out, notes)


def lint_html(path, out):
    p = Lint(str(path), out)
    p.feed(Path(path).read_text(encoding="utf-8", errors="replace"))
    p.close()
    while p.blocks:
        p._flush()
    if p.saw_heb:
        raw = Path(path).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'style="([^"]*display:\s*flex[^"]*)"', raw):
            st = m.group(1)
            if not re.search(r"flex-direction:\s*(column|row-reverse)", st):
                out.append(f"{path} R11 «{st[:50]}» → flex row in a Hebrew slide: add flex-direction:row-reverse "
                           "(Slides lays boxes out left-to-right whatever direction says)")
        if "grid-template-columns" in raw and "grid-column" not in raw:
            out.append(f"{path} R11 grid with auto placement → place items right-to-left with grid-column/grid-row")
    if p.saw_heb and not p.saw_rtl:
        out.append(f"{path} R1 Hebrew text but no dir=\"rtl\" attribute → put dir=\"rtl\" on the slide/section "
                   "(CSS direction alone is not carried by every renderer or export)")


A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def lint_pptx(path, out):
    try:
        from defusedxml import minidom  # safe against XXE / entity bombs
    except ImportError:  # stdlib fallback; only lint decks you trust
        from xml.dom import minidom
    with zipfile.ZipFile(path) as z:
        names = sorted((n for n in z.namelist() if re.match(r"ppt/(slides|notesSlides)/\w+\d+\.xml$", n)),
                       key=lambda n: (n.split("/")[1], int(re.search(r"(\d+)\.xml$", n).group(1))))
        for n in names:
            doc = minidom.parseString(z.read(n))
            notes = "notesSlides" in n
            for i, para in enumerate(doc.getElementsByTagNameNS(A_NS, "p"), 1):
                text = "".join(t.firstChild.data for t in para.getElementsByTagNameNS(A_NS, "t") if t.firstChild)
                if not HEB.search(text):
                    continue
                where = f"{path}:{n.split('/')[-1]} para {i}"
                ppr = para.getElementsByTagNameNS(A_NS, "pPr")
                if not notes and not (ppr and ppr[0].getAttribute("rtl") == "1"):
                    out.append(f"{where} R9 «{text[:40]}…» → set rtl=\"1\" algn=\"r\" on <a:pPr>")
                check_text(ISOLATE.sub(OBJ, text), where, out, notes)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    files = []
    for a in argv:
        p = Path(a)
        if p.is_dir():
            files += sorted(x for x in p.rglob("*") if x.suffix.lower() in (".html", ".htm", ".pptx"))
        elif p.exists():
            files.append(p)
        else:
            print(f"not found: {a}", file=sys.stderr)
            return 2
    if not files:
        print("no .html/.htm/.pptx files found", file=sys.stderr)
        return 2
    out = []
    for f in files:
        (lint_pptx if f.suffix.lower() == ".pptx" else lint_html)(f, out)
    for line in out:
        print(line)
    print(f"-- {len(files)} file(s), {len(out)} finding(s)")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
