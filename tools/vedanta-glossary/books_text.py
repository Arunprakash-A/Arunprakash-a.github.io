#!/usr/bin/env python3
"""Read Swami Sankarananda's Tamil books (books/*.pdf) as Unicode text.

The PDFs are typeset with a legacy 8-bit Tamil font, embedded with a ToUnicode
map that points back at the font's own byte codes.  `pdftotext` therefore hands
back the legacy bytes, not Tamil:

    Bz©õ GßÖ Gøu¨ ö£õxÁõP ©UPÒ {øÚUQÓÚº?

open-tamil's `shreelipi2unicode` charmap decodes almost all of it.  What it
leaves behind is handled here:

  * glyphs missing from the charmap          Œ ‹ õ û ý
  * pre-base vowel signs left stranded       ö @ ÷ ø
    (legacy fonts store ெ ே ை *before* the consonant they attach to, and
    write ொ ோ as ெ/ே … ா — both are reordered into Unicode order)

Usage:
    import books_text
    for book in books_text.load():        # cached, one dict per book
        print(book["title"], len(book["text"]))

Run directly to (re)build the cache and print a per-book report:
    python3 books_text.py
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# The PDFs are not in this repository and should not be: they are Swami
# Sankarananda's published books.  Only the glossary drawn from them lives
# here.  Point VEDANTA_BOOKS_DIR at the folder holding the PDFs.
BOOKS_DIR = os.environ.get(
    "VEDANTA_BOOKS_DIR", os.path.expanduser("~/Ved_Sara/books")
)
# The decoded text is cached beside the books, so it stays out of the
# repository as well.  It is derived data — delete it freely.
CACHE_DIR = os.path.join(os.path.dirname(os.path.normpath(BOOKS_DIR)), ".books-cache")

# The shreelipi charmap comes from open-tamil, vendored under vendor/ so a
# rebuild does not depend on a pip install.  Point OPEN_TAMIL_PATH at another
# copy to override (pip install --target <dir> open-tamil).
OPEN_TAMIL_PATH = os.environ.get("OPEN_TAMIL_PATH", os.path.join(HERE, "vendor"))

# --- legacy glyphs the shreelipi charmap does not cover -------------------
# Applied after shreelipi2unicode, longest key first.
EXTRA = [
    ("‹", "சூ"),
    ("Œ", "ச"),
    ("õ", "ா"),
    ("û", "ு"),
    ("ý", "ூ"),
    ("#", "ய்"),  # மெ# → மெய், பொ# → பொய்
    ("&", "-"),  # used as the hyphen in addresses and compound titles
    ("”", '"'),
    ("“", '"'),
    ("\x0c", "\n"),  # pdftotext page break
    ("š", ""),
    ("ƒ", ""),
]

# Pre-base vowel signs: stored before their consonant in the legacy font.
# The shreelipi charmap already pairs ö/÷/ø with every consonant it knows, so
# only the stragglers (and @, which the charmap lacks entirely) reach us.  They
# go in as private-use sentinels first, so that the reordering pass below
# touches exactly the signs we placed and leaves correct text alone.
PRE_BASE = {"ö": "ெ", "@": "ே", "÷": "ே", "ø": "ை"}
SENTINEL = {"ö": "", "@": "", "÷": "", "ø": ""}
UNSENTINEL = {"": "ெ", "": "ே", "": "ை"}

# ெ + ா → ொ,  ே + ா → ோ,  ெ + ௗ → ௌ (split two-part signs, as the font stores them)
SPLIT_SIGN = {
    ("ெ", "ா"): "ொ",
    ("ே", "ா"): "ோ",
    ("ெ", "ௗ"): "ௌ",
}

CONSONANT = r"[க-ஹஞட]"
PULLI = "்"

# A consonant cluster a pre-base sign can attach to: the sign always lands on
# the *last* consonant, so swallow any leading "consonant + pulli" pairs.
CLUSTER = r"(?:%s%s)*%s" % (CONSONANT, PULLI, CONSONANT)


_REORDER = re.compile(r"([-])(%s)([ாௗ])?" % CLUSTER)


def _reorder(text):
    """Move the sentinel pre-base vowel signs after their consonant cluster."""

    def fix(m):
        sign = UNSENTINEL[m.group(1)]
        cluster, tail = m.group(2), m.group(3)
        if tail and (sign, tail) in SPLIT_SIGN:
            return cluster + SPLIT_SIGN[(sign, tail)]
        return cluster + sign + (tail or "")

    text = _REORDER.sub(fix, text)
    # A sentinel with no consonant after it (stray glyph, line break) still has
    # to become a real character rather than stay in the private-use area.
    for key, val in UNSENTINEL.items():
        text = text.replace(key, val)
    return text


def convert(raw):
    """Legacy-font text from pdftotext → Unicode Tamil."""
    if OPEN_TAMIL_PATH not in sys.path:
        sys.path.insert(0, OPEN_TAMIL_PATH)
    from tamil.txt2unicode import shreelipi2unicode

    text = shreelipi2unicode(raw)
    for key, val in SENTINEL.items():
        text = text.replace(key, val)
    for key, val in EXTRA:
        text = text.replace(key, val)
    return _reorder(text)


def book_paths():
    if not os.path.isdir(BOOKS_DIR):
        raise SystemExit(
            "No books at %s.\n"
            "The PDFs are not kept in this repository; set VEDANTA_BOOKS_DIR to "
            "the folder that holds them." % BOOKS_DIR
        )
    return sorted(
        os.path.join(BOOKS_DIR, n)
        for n in os.listdir(BOOKS_DIR)
        if n.lower().endswith(".pdf")
    )


def title_of(path):
    name = os.path.splitext(os.path.basename(path))[0]
    # Strip the author, with or without a "by" in front of it, and any trailing
    # catalogue code: "மதம்-2 சுவாமி சங்கரானந்தா", "அவித்யா By … AVEB052026".
    name = re.sub(r"\s*((by|By|BY)\s*)?சுவாமி\s*சங்கரானந்தா.*$", "", name)
    name = re.sub(r"\s+", " ", name).strip(" .-")
    # Filenames space the volume number inconsistently ("இறைவன் -1", "இறைவன்-2").
    return re.sub(r"\s*-\s*(\d)", r"-\1", name)


def load(rebuild=False):
    """[{path, title, text}, …] — cached as plain text under .books-cache/."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    out = []
    for path in book_paths():
        cache = os.path.join(CACHE_DIR, os.path.basename(path) + ".txt")
        if rebuild or not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(path):
            raw = subprocess.run(
                ["pdftotext", path, "-"], capture_output=True
            ).stdout.decode("utf-8", "replace")
            text = convert(raw)
            with open(cache, "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            with open(cache, encoding="utf-8") as fh:
                text = fh.read()
        out.append({"path": path, "title": title_of(path), "text": text})
    return out


if __name__ == "__main__":
    books = load(rebuild="--rebuild" in sys.argv)
    tamil = re.compile(r"[஀-௿]")
    for b in books:
        t = b["text"]
        bad = sum(
            1
            for c in t
            if c not in " \n\t\r"
            and not tamil.match(c)
            and (ord(c) > 127 or c.isalpha())
        )
        print(
            "%-34s %7d chars  %5.2f%% unconverted"
            % (b["title"][:34], len(t), 100.0 * bad / max(1, len(t)))
        )
