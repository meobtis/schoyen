#!/usr/bin/env python3
"""Rewrite the Schøyen transcription as readable Markdown: python3 scripts/format_texts.py

Files still carrying page comments are converted in place; converted files are left as they are. The
manuscript's lines are joined into paragraphs, the verse of the reconstruction keeps its lines (two
trailing spaces), and line, folio and page numbers and the places of the parallels are removed.
"""

from __future__ import annotations

import re

import layout
import readable
from layout import ITALIC, STAR, plain

HEADING = re.compile(r"^(#{2,6})\s+(.*)$")
HEADING_REFERENCES = (
    r";\s*(?:fol\. \(?\d+\)? )?recto$",                       # ### 1) SC 2378/1/44; fol. (397) recto
    r"\s*MS(?: fol\.)? (?:\d*[rv][\w()?,;\- ]*?)(?=, Śikṣ|$)",  # §1: 1) MS fol. 397r1-v3
    r"(?<=\)),(?= Śikṣ)",
    r"(?<=Śikṣ)(?:\.)?(?P<x> fol\. [\w\-]+:?)",                # §7: Śikṣ. fol. 55a1-3
    r":\s*D \d+[ab]\d.*$",                                     # §8: D 275b2-276b2; Q …
)
PLACES = re.compile(r"^(?:D \d+[ab]\d|\((?:什|多|德)\) )")        # places of the Tibetan and Chinese parallels
FIGURE = re.compile(r"\*\*\d+[a-z]?\*\*")                       # bold figures: manuscript lines and sides
FOLIO_NOTE = "Reconstructed folio numbers appear in parentheses."
# words divided at a manuscript line end: (end of the line, start of the next)
JOINS = {("ādikarmi", "kānāṃ"), ("ādi", "karmikāṇāṃ"), ("saṃ", "ge"), ("kva", "cit" + STAR), ("katha", "m"),
         ("bhāṣa", "se")}


def survey(rows: list[str], log) -> str:
    """The table of fragments without its column of folio numbers."""
    result = []
    for row in rows:
        cells = row.strip().strip("|").split("|")
        folio = cells.pop(1)
        if not set(folio.strip()) <= set("-"):
            log.remove("folio numbers in the survey table", folio)
        result.append("|" + "|".join(cells) + "|")
    return "\n".join(result)


def convert(path, front, body, log) -> str:
    layout.GLUED = set(JOINS)
    body = body.strip("\n")
    for match in re.findall(r"<!--(.*?)-->", body, re.S):
        log.remove("page comments", match)
    body = re.sub(r"<!--.*?-->\n?", "", body, flags=re.S)
    for match in FIGURE.findall(body):
        log.remove("manuscript line and folio figures", match.strip("*"))
    body = FIGURE.sub("", body)
    title_line, body = body.split("\n", 1)
    body = body.replace("\\*", STAR)
    body = layout.toggles(body, "*", ITALIC, {})
    blocks, block, table = [], [], []
    section = ""

    def flush():
        nonlocal block, table
        if table:
            blocks.append(("raw", survey(table, log)))
            table = []
        if not block:
            return
        if section == "Transliteration":  # the manuscript line by line
            text = layout.join([t for t, _ in block], log)
            blocks.extend(layout.para(p) for p in layout.paragraphs(text))
        else:
            stanza = []
            for text, broken in block:
                stanza.append(text)
                if not broken:
                    blocks.append(layout.verse(stanza) if len(stanza) > 1 else layout.para(stanza[0]))
                    stanza = []
            if stanza:
                blocks.append(layout.verse(stanza))
        block = []

    for line in layout.balance(body.split("\n")):
        line = line.strip()
        if line.startswith("|"):
            table.append(line)
            continue
        head = HEADING.match(line)
        if head:
            flush()
            level, text = len(head[1]), head[2]
            if level == 2:
                section = text
            for pattern in HEADING_REFERENCES:
                text = layout.delete(text, pattern, log, "folio and parallel places in headings")
            # the siglum that remains names the source of the passage: write it out
            text = re.sub(r"Śikṣ\.?(?![^\W\d_])", "Śikṣāsamuccaya", text)
            blocks.append(layout.heading(level, text.rstrip(" :;,")))
            continue
        if not plain(line):
            flush()
            continue
        broken = line.endswith("\\")
        line = line.rstrip("\\").strip()
        if plain(line) == FOLIO_NOTE:
            log.remove("note on the folio numbers", line)
            continue
        if section == "Transliteration":
            if plain(line) in ("recto", "verso"):
                log.remove("side labels", line)
                flush()
                continue
            line = layout.delete(line, r"^\d{1,2}\.\s+", log, "manuscript line numbers")
        elif PLACES.match(plain(line)):
            log.remove("places of the Tibetan and Chinese parallels", line)
            continue
        line = layout.tidy(line)
        if line:
            block.append((line, broken))
    flush()

    def literal(text):
        return text.replace(STAR, "*")

    blocks = [(b[0], b[1], literal(b[2])) if b[0] == "h" else
              (b[0], [literal(l) for l in b[1]]) if b[0] == "v" else (b[0], literal(b[1])) for b in blocks]
    if front.get("language") is None:
        front.set("language", "sa", after="script")
    if front.get("buddhist") is None:
        front.set("buddhist", True, after="language")
    front.replace("conventions", "In the reconstruction, bold figures (2, 1v, 5r) mark the start of a manuscript "
                  "line or folio side, italic words", "In the reconstruction, italic words")
    front.replace("conventions", "each heading gives the paragraph, the manuscript folios and the locations of the "
                  "Tibetan (D, Q, S, T) and Chinese (什, 多, 德) parallels. Page numbers of the edition are in comments.",
                  "each heading gives the paragraph and the number of the leaf in the survey of the fragments.")
    front.replace("changes", "footnote references removed.",
                  "footnote references removed; manuscript lines joined into paragraphs; line, folio and page numbers "
                  "and the places of the Tibetan and Chinese parallels left out.")
    return layout.document(front, readable.escape(title_line[2:]), blocks)


if __name__ == "__main__":
    layout.run(convert, lambda front, body: "<!--" in body)
