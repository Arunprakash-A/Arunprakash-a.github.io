# Vendored third-party code

## open-tamil 1.1 — `tamil/txt2unicode/`

* Upstream: <https://github.com/Ezhil-Language-Foundation/open-tamil>
* Authors: M. Annamalai, T. Arulalan, and other contributors
* Obtained with `pip install --target <dir> open-tamil` (version 1.1)

Vendored so that decoding the books needs no `pip install`, and so the exact
charmap that produced the committed glossary stays pinned — a different charmap
version would silently change the extracted text.

Only `tamil/txt2unicode/` is kept; upstream's other modules (numeral, tscii,
txt2ipa, …) are unused and were removed. `tamil/__init__.py` is replaced with a
stub for the same reason — upstream's version imports the whole package. The
four files under `txt2unicode/` are unmodified.

### Licensing — please check before relying on this

The package metadata declares **MIT**, but six of the twenty-five source files
in the upstream distribution carry **GPL-3.0** headers, including
`txt2unicode/encode2unicode.py`, which this project depends on. Four of the
files kept here are in that group.

That discrepancy is upstream's, not something introduced here, and the headers
have been left exactly as they were found. If the GPL headers are the operative
terms rather than the declared MIT, distributing them alongside this repository
carries GPL obligations. Two ways out, if that matters:

* drop `vendor/` and install the dependency instead — `pip install open-tamil==1.1`
  — so the code is not redistributed here; or
* ask upstream to clarify, since the project's own README states MIT.
