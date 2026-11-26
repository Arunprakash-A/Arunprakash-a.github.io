# Vedanta glossary from the books

These scripts build the glossary that two posts draw on:

* the last card of `_posts/2026-07-18-Vedanta-Glossary.md` — 200 terms, ranked by
  how often each is used across the books
* the `நூல்கள்` collection of the term globe, via `build_term_globe.py`

## The books are not here

The source PDFs are Swami Sankarananda's published titles and are deliberately
kept out of this repository. Only the extracted glossary lives here. Point
`VEDANTA_BOOKS_DIR` at the folder that holds them:

```sh
export VEDANTA_BOOKS_DIR=~/Ved_Sara/books      # the default, if unset
```

The decoded text is cached in `.books-cache/` *beside* that folder, not in the
repository. It is derived data — delete it whenever.

## Why the PDFs need decoding

They are typeset with a legacy 8-bit Tamil font, and embedded with a ToUnicode
map that points back at the font's own byte codes. `pdffonts` reports `uni yes`,
which is misleading: `pdftotext` hands back the legacy bytes, so a page reads

```
Bz©õ GßÖ Gøu¨ ö£õxÁõP ©UPÒ {øÚUQÓÚº?
```

rather than `ஆத்மா என்று எதை பொதுவாக மக்கள் நினைக்கிறனர்?`.

`books_text.py` decodes it with open-tamil's **shreelipi** charmap — the right
one of the fifteen on offer — and patches what that leaves behind: the glyphs
missing from the map (`Œ ‹ õ û ý`), `#`→ய், `&`→hyphen, and the pre-base vowel
signs (`ö @ ÷ ø` = ெ ே ை), which a legacy font stores *before* the consonant
they attach to. Over ~800K characters the result is clean.

One caution if you touch the reordering pass: reorder only signs the script
itself inserted. A blanket pass also scrambles what shreelipi already got
right — `ெதரி` → `தெரி` came out as `தரெி`.

open-tamil is vendored under `vendor/` so a rebuild needs no `pip install`.

## The files

| File | Role |
|---|---|
| `books_text.py` | PDF → Unicode Tamil, cached. `python3 books_text.py --rebuild` prints a per-book conversion report. |
| `books_defs.py` | Pulls the sentences in which a book *defines* a term, so a gloss can be written without reading the whole book. `python3 books_defs.py --list`, then `… <book-number>`. |
| `books_glossary.py` | The data: `CANDIDATES` (the vocabulary to look for) and `BOOK_TERMS` (a gloss per term, recorded under the book that explains it). `--missing` lists terms still without one. |
| `build_glossary_card.py` | Writes the generated card into the glossary post. |

## Rerunning

After adding a book, or editing a gloss:

```sh
python3 books_glossary.py            # the ranked table, and any warnings
python3 build_glossary_card.py       # update the glossary post
python3 ~/Ved_Sara/build_term_globe.py   # update the term globe
```

`build_glossary_card.py` rewrites only the region between its two HTML markers,
so the twelve hand-written cards above it are never touched, and running it
twice changes nothing.

## Known gap

`புறமனவெளியும்-அகமனவெளியும்.pdf` is four pages of scanned images with no text
layer, so it contributes nothing. It would need OCR. Every run says so.
