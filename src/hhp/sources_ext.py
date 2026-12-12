"""Extensions to the study 25 readers, logged as DEV-4: WHO Table 6 (obsolete, class O) and Table 8 (fumigants, FM),
alternative names in ECHA entries, and CAS numbers for new actives from the archived EU export (exact name only)."""
import dataclasses
import json
import re

import fitz
import pandas as pd

from hhp.readers import SourceRecord, cas_numbers, clean

TABLE6_PAGES = range(63, 69)   # PDF pages of "Table 6. Active ingredients believed to be obsolete or discontinued"
TABLE8_PAGES = range(71, 73)   # PDF pages of "Table 8. Gaseous or volatile fumigants"


def clean_who_name(name):
    """Remove a trailing bracket tag ("[C]") and footnote digits that follow a letter ("Aldrin1,2")."""
    name = re.sub(r"\s*\[[^]]+\]\s*$", "", clean(name))
    return re.sub(r"(?<=[A-Za-z\)])[\d,]+$", "", name).strip()


def who_extra_records(pdf_path):
    """Records for WHO Table 6 (class O) and Table 8 (class FM): name, CAS, PDF page."""
    rows = []
    with fitz.open(pdf_path) as pdf:
        for pages, code in ((TABLE6_PAGES, "O"), (TABLE8_PAGES, "FM")):
            for number in pages:
                for *_, text, _, _ in pdf[number - 1].get_text("blocks"):
                    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
                    at = next((i for i, ln in enumerate(lines) if re.fullmatch(r"\d{2,7}-\d{2}-\d\s*\x03?", ln)), None)
                    if not at:
                        continue
                    name = clean_who_name(lines[0])
                    extra = re.findall(r"\(([^)]*)\)", " ".join(lines[:at]))
                    aliases = tuple(clean_who_name(a) for e in extra for a in e.split(",") if a.strip())
                    rows.append(SourceRecord(name, cas_numbers(lines[at]), f"PDF p. {number}; Table {6 if code == 'O' else 8}",
                                             {"who_class": code}, aliases))
    return rows


def with_alternatives(records):
    """Add each ";"-separated or line-separated alternative name of an ECHA entry (numbering "[1]" removed) as an alias."""
    out = []
    for r in records:
        parts = [re.sub(r"\s*\[\d+\]\s*$", "", p).strip() for p in re.split(r"[;\n]", r.name)]
        extra = tuple(p for p in parts if p and p != r.name)
        out.append(dataclasses.replace(r, aliases=tuple(dict.fromkeys((*r.aliases, *extra)))))
    return out


def eu_cas_ids(keys, export_path):
    """DataFrame[pesticide_key, cas]: the CAS number of the EU export entry whose name equals the key exactly,
    only when the entry has exactly one valid CAS number."""
    wanted = {k.casefold(): k for k in keys}
    found = {}
    for line in open(export_path, encoding="utf-8"):
        raw = json.loads(line)
        name = " ".join(str(raw.get("substance_name") or "").split()).casefold()
        if name in wanted:
            cas = cas_numbers(raw.get("as_cas_number"))
            if len(cas) == 1:
                found[wanted[name]] = cas[0]
    return pd.DataFrame({"pesticide_key": list(found), "cas": list(found.values())})
