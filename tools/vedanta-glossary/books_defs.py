#!/usr/bin/env python3
"""Pull the sentences in which a book actually *defines* a term.

The books are catechetical — a question, then an answer that names the term and
says what it means.  Rather than read a whole book to write one gloss, this
collects just the sentences that carry a definition:

    <term> என்பது …        <term> என்றால் …       <term> எனப்படும்
    <term> என்று பெயர்      <term> ஆகும்           <term>-வின் பொருள் …

Usage:
    python3 books_defs.py <book-number>            one book's definitions
    python3 books_defs.py --list                   numbered list of the books
    python3 books_defs.py <book-number> <term>     every hit for one term
"""

import re
import sys

import books_glossary as G
import books_text

# Cues that the sentence is saying what the term *is*, not merely using it.
CUES = [
    "என்பது",
    "என்பதன்",
    "என்றால்",
    "எனப்படும்",
    "எனப்படுகிறது",
    "என்று பெயர்",
    "என்றே பெயர்",
    "என்கிறோம்",
    "என்கிறது",
    "என்கிற சொல்",
    "என்பதற்கு",
    "அழைக்கப்படுகிறது",
    "ஆகும்",
    "பொருள்:",
    "லக்ஷணம்",
]

SENT = re.compile(r"[^.?!]*[.?!]")


def sentences(text):
    """Sentences with the PDF's hard line wrapping undone."""
    text = re.sub(r"\n(?=[^\n])", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    for m in SENT.finditer(text):
        s = m.group(0).strip()
        if s:
            yield s


# Sanskrit verses are transliterated with digits marking the aspirates
# (க3ர்ப4, ப்3ரஹ்ம).  They quote the term rather than explain it, so a sentence
# thick with them is dropped — as is the publisher's block on every page.
NOISE = re.compile(r"[஀-௿]\d")
BOILERPLATE = ("ஆத்மவித்யாலய", "மலுமிச்சம்பட்டி", "கோயம்புத்தூர்", "அறிக ஆன்மிக")


def _is_noise(sent):
    if any(b in sent for b in BOILERPLATE):
        return True
    return len(NOISE.findall(sent)) >= 3


def definitions(book, terms=None, per_term=1, window=180):
    """{term: [sentence, …]} — up to per_term defining sentences per term."""
    pats = {c: p for c, p in G._compiled()}
    if terms:
        pats = {t: pats[t] for t in terms if t in pats}
    out = {}
    for sent in sentences(book["text"]):
        if len(sent) > 600 or _is_noise(sent):
            continue
        for canon, plist in pats.items():
            hits = [m for p in plist for m in p.finditer(sent)]
            if not hits:
                continue
            at = min(h.start() for h in hits)
            tail = sent[at : at + 40]
            if not any(c in tail for c in CUES) and not any(c in sent for c in CUES[:9]):
                continue
            got = out.setdefault(canon, [])
            if len(got) >= per_term:
                continue
            snippet = sent if len(sent) <= window * 2 else sent[: window * 2] + "…"
            if snippet not in got:
                got.append(snippet)
    return out


if __name__ == "__main__":
    books = [b for b in books_text.load() if len(b["text"]) > 1000]
    args = [a for a in sys.argv[1:]]
    if not args or args[0] == "--list":
        for i, b in enumerate(books, 1):
            print("%2d  %-32s %7d chars" % (i, b["title"], len(b["text"])))
        sys.exit()

    book = books[int(args[0]) - 1]
    print("### %s  (%d chars)\n" % (book["title"], len(book["text"])))
    if len(args) > 1:
        for s in definitions(book, terms=args[1:], per_term=8).get(args[1], []):
            print("-", s)
        sys.exit()
    defs = definitions(book)
    order = {c: i for i, (c, _) in enumerate(G.CANDIDATES)}
    for canon in sorted(defs, key=lambda c: order.get(c, 999)):
        print("## %s" % canon)
        for s in defs[canon]:
            print("  -", s)
