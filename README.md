# schoyen

Sanskrit texts transcribed to Markdown from *Buddhist Manuscripts in the Schøyen Collection* (ed. Jens Braarvig,
Hermes Publishing, Oslo), for the [MEOBTIS](https://meobtis.github.io) index of Buddhist texts in Sanskrit.

The volumes are editions of manuscript fragments. They are free to download from the publisher
(<https://www.hermesbooks.no/downloads>) and remain in copyright. This repository does not reproduce the books:
it holds the Sanskrit text of one edition only, without its introduction, footnotes, parallel texts or translation.

| Text | File | Edition |
|---|---|---|
| Sarvadharmāpravṛttinirdeśa | [texts/romanized/sarvadharmapravrttinirdesa.md](texts/romanized/sarvadharmapravrttinirdesa.md) | J. Braarvig, vol. i (2000), pp. 81–166 |

Each file names its edition, editor and manuscript in its front matter, and says what was omitted. The
transcription was typed from page images of the printed edition and proofread against them. Please cite the
printed edition, and report errors by opening an issue.

See [LICENSE.md](LICENSE.md) for the terms.

## Markdown layout

The files are written to be read as they stand, in the same way in every MEOBTIS source repository:

- A title, headings for chapters and sections, one paragraph per line, and one verse line per line with a blank line
  between stanzas.
- Section and verse numbers are kept. Line numbers, printed page numbers and manuscript folio numbers are left out;
  cite from the printed edition or the source.
- Words divided at a line end are joined.
- Ordinary Markdown: signs in the text that Markdown would read as markup are escaped with a backslash.

## Conversion

    python3 scripts/format_texts.py

It needs Python 3 and no other package; `scripts/readable.py` holds the rules shared by the MEOBTIS source
repositories and `scripts/layout.py` the steps shared by this script and its siblings. The script converts a file that still carries page comments and leaves a converted one as it is, so a
second run changes nothing. It joins the manuscript's lines in the transliteration into paragraphs, keeps the verse
of the reconstruction in lines, removes line, folio and page numbers and the places of the Tibetan and Chinese
parallels, and leaves the folio column out of the survey of fragments. To run it again after changing a rule, restore
the earlier file first (`git checkout 9204585 -- texts`).
