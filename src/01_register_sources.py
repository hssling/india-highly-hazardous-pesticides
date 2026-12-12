"""Copy study 24 and 25 inputs from their tags, write data/source_register.csv and the two MANIFEST.csv files.

Run: python src/01_register_sources.py. Raw documents stay in data_raw/ (git-ignored). The study 24 files come from
tag v1.0.2 and the study 25 files from tag v1.0.0 of the sibling repositories (git show), never edited.
"""
import csv
import subprocess
from pathlib import Path

from hhp.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT.parent
FIELDS = ["source_id", "title", "url", "file", "sha256", "accessed", "status", "note"]
TODAY = "2026-12-12"
COPIES = {
    "study24": (CODE / "india-pesticide-label-mrl-census", "v1.0.2",
                ["registered_pesticides.csv", "banned_pesticides.csv", "pesticide_synonyms.csv", "census_pairs.csv"]),
    "study25": (CODE / "india-pesticide-mrl-priority", "v1.0.0",
                ["pesticide_hazard.csv", "pesticide_source_matches.csv", "pesticide_ids.csv"]),
}
PPQS = "https://ppqs.gov.in/sites/default/files/"
DOCUMENTS = [
    ("echa_annex_vi", "ECHA Annex VI to CLP: table of harmonised entries (latest ATP; as archived for study 25)",
     "https://echa.europa.eu/information-on-chemicals/annex-vi-to-clp", "data_raw/echa_annex_vi.xlsx", "archived", ""),
    ("who_hazard_2019", "WHO Recommended Classification of Pesticides by Hazard 2019",
     "https://iris.who.int/server/api/core/bitstreams/36c193cd-2362-46d1-be00-fef570d80037/content",
     "data_raw/who_hazard_2019.pdf", "archived", ""),
    ("eu_active_substances", "EU Pesticides Database: active substances export (public DataLake API v3.0)",
     "https://api.datalake.sante.service.ec.europa.eu/sante/pesticides/active-substances-download?format=json&api-version=v3.0",
     "data_raw/eu_active_substances.jsonl", "archived", "export of 2026-12-11"),
    ("who_hhp_guidelines", "FAO and WHO. International Code of Conduct on Pesticide Management: Guidelines on Highly Hazardous Pesticides (2016), section 2.2 Criteria (PDF p. 13)",
     "https://iris.who.int/server/api/core/bitstreams/81d343e6-4832-4f1c-be45-ecae22d7b1d6/content",
     "data_raw/who_hhp_guidelines_2016.pdf", "archived", "read 12 December 2026; the eight criteria agree with the FAO toolkit page"),
    ("dppqs_use", "DPPQS pesticide-wise consumption of indigenous pesticides, 2021-22 to 2025-26",
     PPQS + "10_pesticide-wise_consumption_of_indigenuous_pesticides_0.xlsx",
     "data_raw/dppqs_pesticidewise_consumption_2021-26.xlsx", "archived", "2025-26 provisional"),
    ("stockholm_annexes", "Stockholm Convention: listing of POPs, Annexes A and B (page version 1 November 2026)",
     "https://chm.pops.int/TheConvention/ThePOPs/AllPOPs/tabid/2509/Default.aspx", "data_raw/stockholm_pops.html",
     "archived", "web page; Annex D criteria not assessed"),
    ("rotterdam_annex3", "Rotterdam Convention text and annexes, revised 2025, Annex III (PDF pages 31-34)",
     "https://www.pic.int/Portals/5/Download.aspx?d=UNEP-FAO-RC-CONVTEXT-2025.English.pdf",
     "data_raw/rotterdam_convention_text_2025.pdf", "archived", "the Annex III web page loads its list dynamically"),
    ("montreal_controlled", "Handbook for the Montreal Protocol, 14th edition (2020), Annex E controlled substances "
     "(PDF page 52)", "https://ozone.unep.org/sites/default/files/Handbooks/MP-Handbook-2020-English.pdf",
     "data_raw/montreal_handbook_2020.pdf", "archived", "Annex E Group I: methyl bromide"),
    ("pan_hhp_list", "PAN International List of Highly Hazardous Pesticides, December 2024",
     "https://pan-international.org/wp-content/uploads/PAN_HHP_List.pdf", "data_raw/pan_hhp_list_2024.pdf",
     "archived", ""),
    ("pan_india_counts", "PAN India published counts of hazardous pesticides in India's register",
     "https://www.panindia.in/", "", "unavailable", "address of the count publications to be fixed before the plan is frozen"),
]


def main():
    rows = []
    for source_id, title, url, file, status, note in DOCUMENTS:
        sha = sha256_file(ROOT / file) if status == "archived" else ""
        rows.append(dict(zip(FIELDS, [source_id, title, url, file, sha, TODAY, status, note])))
    with open(ROOT / "data" / "source_register.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    for folder, (repo, tag, names) in COPIES.items():
        out = ROOT / "data" / folder
        out.mkdir(exist_ok=True)
        for name in names:
            blob = subprocess.run(["git", "-C", str(repo), "show", f"{tag}:{'outputs' if name == 'census_pairs.csv' else 'data'}/{name}"], capture_output=True,
                                  check=True).stdout.replace(b"\r\n", b"\n")
            (out / name).write_bytes(blob)
        with open(out / "MANIFEST.csv", "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["file", "sha256", "tag"])
            for name in names:
                writer.writerow([name, sha256_file(out / name), tag])
    print(len(rows), "sources")


if __name__ == "__main__":
    main()
