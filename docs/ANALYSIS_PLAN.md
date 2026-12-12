# Study 30 Analysis Plan

**Version:** 1.0, frozen before any register-wide classification, share or comparison is computed.
**Study:** Highly hazardous pesticides in India's register against the FAO/WHO criteria, and a consumption baseline for the
Global Biodiversity Framework Target 7 indicator.
**Unit:** active ingredient. **Author:** Siddalingaiah H S, ORCID 0000-0002-4771-8285 (single author).
**Design:** `nexus_studies/docs/superpowers/specs/2026-12-13-highly-hazardous-pesticides-design.md`.

## Question and scope

Which active ingredients on India's registered list (CIB&RC section 9(3), 31 March 2026) and on its banned, withdrawn,
refused and restricted list (31 October 2026) meet each FAO/WHO highly hazardous pesticide criterion that public
classifications allow (criteria 1 to 7); how they relate to crops and residue-limit status (study 24 census, v1.0.2); what
share of national chemical-pesticide consumption they account for; and how the result compares with the PAN
International list. This is a census against fixed criteria, not a ranking and not a risk assessment. Wording uses
"meets criterion", "registered" and "consumption", never "exposure" or "risk".

## Criteria and sources

| No. | Criterion | Rule | Source |
|---|---|---|---|
| 1 | WHO Class Ia or Ib | read on the active ingredient (technical grade), not on formulations | WHO 2019 Recommended Classification |
| 2 | Carcinogenicity GHS 1A or 1B | harmonised category 1A or 1B (any token in the cell) | ECHA Annex VI to CLP, ATP23 sheet |
| 3 | Mutagenicity GHS 1A or 1B | as criterion 2 | ECHA Annex VI |
| 4 | Reproductive toxicity GHS 1A or 1B | as criterion 2 | ECHA Annex VI |
| 5 | Stockholm Convention Annex A or B | listing only; Annex D "all criteria" is not assessable from a list and is not used | Stockholm listing page, version 1 November 2026 |
| 6 | Rotterdam Convention Annex III | chemical entries meet the criterion; an active listed only through a severely hazardous pesticide formulation entry (for example fenthion ULV, thiram in the benomyl-carbofuran-thiram dust) is the separate state **met_formulation_only**, shown in a sensitivity column and not counted in the main HHP set or consumption shares | Rotterdam Convention text, revised 2025 |
| 7 | Montreal Protocol | controlled pesticide substances (methyl bromide, Annex E Group I) | Handbook for the Montreal Protocol, 14th edition (2020) |
| 8 | High incidence of severe or irreversible effects | **Criterion 8 is not assessed**: no international list exists; the count is therefore a minimum for this criterion | none |

Matching: for the 223 actives that study 25 did not cover there is no archived CAS number, so criteria 5 and 6 use the normalised name plus a curated alias table (`data/convention_aliases.csv`, each row with a reason: ISO names such as camphechlor for toxaphene, and group entries such as alkyl and aryl mercury compounds). Salts take the study 25 row of their parent active (key map by `parent_for_mrl`).

Result states, never merged: **met**; **not met on this source** (the source has no qualifying entry; for criteria 2 to 4
an active with no harmonised entry); **not classified** (criterion 1 only: no WHO 2019 class, and all criteria for biological products, which are listed and not classified); **not matched** (criteria 2 to 4 only: the name could not be identified). Neither "not classified" nor "not matched" is reported as "not an HHP". Matching is by exact CAS
number or exact name, with curated spelling matches recorded with a reason; there are no fuzzy joins. No model is used in
matching or classification (no model is used anywhere in this analysis).

Direction of bias, stated in the paper: criteria 2 to 4 (one classification system) and the omission of criterion 8 make
the count a lower bound; criterion 1 on the active ingredient makes the criterion 1 count and its consumption share an
upper bound (a diluted formulation can fall below Ia/Ib). The total is not described as a minimum.

## Status definitions

"registered" (headline definition): on the CIB&RC section 9(3) list (flag `on_registered`, 366 actives). Restricted actives on the 31 October 2026 list are labelled `restricted_registered`; one of them (captafol) is not on the section 9(3) list, so counts by label (367) and by flag (366) differ by one and both are reported. "banned or withdrawn": on the
31 October 2026 list as a substance. "refused" actives are reported as never registered. An active on both lists is shown
under both and counted once in totals (status `registered`, with its banned categories listed). A banned formulation of an
otherwise registered active gives `registered_with_banned_formulation`, not "banned". Restricted actives are
`restricted_registered`; the `on_registered` flag is kept so that both readings can be reported. Study 24's synonym table
maps printed names to ISO names; biological products are listed and not classified. The banned-list result is secondary
and a lower bound because legacy actives often lack WHO and EU entries.

## Consumption

DPPQS pesticide-wise table, product tonnage (technical grade or formulation as printed). Headline years
2021-22 to 2024-25; 2025-26 is provisional (16 States) and shown apart. Denominator: chemical pesticide rows; bio-pesticide rows are
excluded. A blank or text cell is not reported, not zero. The headline is a range: lower bound = rows naming one active that
meets a criterion; upper bound = every row naming such an active, mixtures at full weight. No active-ingredient tonnage is
estimated and no per-hectare figure is computed. Mixture rows are split on "+" only. DPPQS spelling variants are mapped by a curated table (`data/dppqs_name_overrides.csv`); names that cannot be identified are declared with a reason (`data/dppqs_declared_unresolved.csv`) and their tonnage is reported as a third band beside the lower and upper bounds. Tonnage of rows whose names cannot be
matched is reported beside the shares.

## Comparison with PAN

Mode: names, using the archived PAN International List of Highly Hazardous Pesticides, December 2024 (names are read from the PDF in Phase 2). If the names cannot be read reliably, the comparison falls back to counts. PAN India's own count publications have no single archived address (`pan_india_counts` is `unavailable`), so press-reported figures are not used in the analysis. PAN uses broader
criteria, so results are described as different definitions, not agreement.

## Outputs

Table 1: actives meeting each criterion, registered and banned lists, with overlaps. Table 2: registered actives meeting at
least one criterion, with criteria met, EU approval status (not approved in the EU is shown as a proxy for "banned
elsewhere", and as nothing more), food crops, residue-limit gaps from study 24, and consumption. Fig. 1: share of national
chemical-pesticide consumption by criterion and year, as a range. Fig. 2: count of actives meeting criteria by use group and
status. Supplementary Table S1: the full classification with source entries and locators. The PAN comparison is a table
with the three name sets.

## Source versions

ECHA Annex VI, ATP23 sheet, as archived for study 25; WHO 2019; EU Pesticides Database export of 2026-12-11; Stockholm
listing page, version 1 November 2026; Rotterdam Convention text, revised 2025 (Annex III, PDF pages 31-35); Handbook for
the Montreal Protocol, 14th edition (2020), PDF page 52; PAN International list, December 2024; DPPQS table, 2025-26
provisional; study 24 census v1.0.2; study 25 hazard files v1.0.0. All addresses, access dates and SHA-256 hashes are in
`data/source_register.csv`.

## What had been seen before registration

- Study 25's hazard file for 226 pesticides (222 of them on the 2026 lists; carbon tetrachloride, ethaboxam, ipconazole and tolpyralate are not, and the counts below include them): 2 in WHO class Ia and 4 in Ib; 1 with carcinogenicity category 1B,
  1 with mutagenicity 1B and 12 with reproductive toxicity 1B; WHO class absent for 78; EU not approved for 102.
- The composition of the universe from the study 24 lists: 443 actives (351 registered, 49 banned, 18 refused, 16 restricted,
  8 withdrawn, 1 banned formulation only), of which 20 are biological; 225 are already in study 25's file (220 directly, 5 salts through their parent) and 218 are not.
- The shape of the DPPQS table (study 29): 5 years, chemical and bio sections, mixtures as separate rows, and a chemical
  total of 23,331 t in 2021-22 (printed as 23,331.2 in the table).
- PAN India's counts as reported in the press (about 40 per cent in 2022; more than 120 of 330 in 2023), found in the
  literature check of 12 December 2026; they are context only.
- Which DPPQS row names did not match the study 24 synonym table (names, and the tonnage of unmatched rows, about 9 to
  11 per cent of chemical tonnage before curation), and which universe actives matched a convention list by name (names
  only, before aliases were added).
- The text of the Stockholm, Rotterdam and Montreal lists (the pesticide entries were transcribed and checked against the
  archived documents), including the 2025 Stockholm listing of chlorpyrifos in Annex A.
- No register-wide criteria result, share, or comparison with the PAN list had been computed.
