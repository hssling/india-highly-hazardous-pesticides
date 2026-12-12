"""Read the pesticide names from the PAN International HHP list (December 2024), table of active ingredients.

A table row is printed as three lines: a row number, a CAS number (or a dash) and the name. The list's own row
numbers are the completeness check. Names are matched to the universe by exact normalised name through the study 24
synonym table plus curated aliases; a PAN name that does not match is returned, never dropped.
"""
import re

import fitz

from hhp.status import active_key

_CAS = re.compile(r"\d{2,7}-\d{2}-\d")
_ROW = re.compile(r"\d{1,4}")


def read_pan_names(pdf_path):
    """Rows as dicts: row (the list's number), cas, name, page (1-based). Pages without the table title are skipped."""
    rows = []
    with fitz.open(pdf_path) as pdf:
        for number, page in enumerate(pdf, 1):
            text = page.get_text()
            if "table of active ingredients" not in text:
                continue
            lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
            i = 0
            while i < len(lines) - 2:
                if _ROW.fullmatch(lines[i]) and (_CAS.fullmatch(lines[i + 1]) or lines[i + 1] in ("-", "–")):
                    cas = lines[i + 1] if _CAS.fullmatch(lines[i + 1]) else ""
                    rows.append({"row": int(lines[i]), "cas": cas, "name": lines[i + 2], "page": number})
                    i += 3
                else:
                    i += 1
    return rows


def pan_keys(names, universe, synonyms, aliases):
    """(set of universe keys met by PAN names, list of PAN names that matched nothing in the universe)."""
    import pandas as pd
    universe_keys = set(universe["active_key"])
    alias_table = pd.DataFrame({"name_raw": aliases["pan_name"], "active_key": aliases["active_key"],
                                "reason": aliases["reason"]})
    keys, unmatched = set(), []
    for name in names:
        found = {k for k in (_lookup(c, synonyms, alias_table) for c in _candidates(name)) if k in universe_keys}
        if found:
            keys |= found
        else:
            unmatched.append(name)
    return keys, unmatched


def _candidates(name):
    """The printed name, then each alternative separated by ";" or "/", with trailing punctuation and asterisks removed."""
    parts = [name] + re.split(r"\s*[;/]\s*", name)
    return [c for c in dict.fromkeys(re.sub(r"[\s,;/*]+$", "", p).strip() for p in parts) if c]


def _lookup(candidate, synonyms, alias_table):
    """Curated alias or study 24 synonym first; else the exact (case-insensitive) name as an ISO key."""
    return active_key(candidate, synonyms, alias_table) or candidate.casefold()
