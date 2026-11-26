# Trimmed vendored copy of open-tamil: only the txt2unicode charmaps are used.
# Upstream's __init__ pulls in the whole package (numeral, tscii, txt2ipa, …);
# none of that is needed to decode the books, so this stub replaces it and the
# unused modules are not vendored.  See ../README.md for provenance.
from . import txt2unicode  # noqa: F401
