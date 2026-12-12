# Deviations from the analysis plan

## DEV-1 (12 December 2026): curated name matches added after the first classification run

Results seen: yes (the first run listed which actives had no source match). Reason: ten actives had a clear source entry
under another spelling or as the parent of a salt or ester (ethylene dibromide is ECHA's 1,2-dibromoethane; nine
herbicide and insecticide salts or esters take the WHO class of their listed parent), and chlorbenzilate is Rotterdam's
chlorobenzilate. Each is a row in `data/curated_matches.csv` or `data/convention_aliases.csv` with its reason. The plan
already allowed curated matches (analysis plan, "Criteria and sources"); no rule changed. Effect: ethylene dibromide now
meets criterion 2 and chlorbenzilate criterion 6; the other nine move from "not classified" to a WHO class below Ib.

## DEV-2 (12 December 2026): PAN name matching rules and aliases

Results seen: yes (the first comparison listed PAN names that matched nothing). The analysis plan fixed "exact name and
curated aliases only" for the PAN comparison. Exact matching is applied to the printed name and to each alternative in a
PAN entry separated by ";" or "/", with trailing punctuation removed, against the study 24 synonym table and the universe's
ISO keys. Five curated aliases (`data/pan_aliases.csv`, each with a reason) resolve inverted or salt-qualified names. PAN
names that still match nothing are written to `outputs/pan_comparison.csv` and reported. No fuzzy matching. The list's own
row numbering (last row 358, 349 rows read, 97.5%) is the completeness check; the Phase 2 plan's 5% rule is met. Salts of
glyphosate are not mapped to PAN's "Glyphosate" (one name, three universe keys); it meets none of criteria 1 to 7 and is
reported as unmatched.

## DEV-3 (12 December 2026): Fig. 2 shows actives by criterion and status, not by use group

Results seen: yes. The analysis plan lists "count of actives meeting criteria by use group and status". Use group is known
only for actives in the study 24 census; most banned actives are not in it, so a use-group axis would put most of the figure
in "not in census". Fig. 2 instead shows the count of actives meeting each criterion, stacked by status group; Table 2 keeps
the use group for registered actives. No rule or count changes.

## DEV-4 (12 December 2026): source-reading rules extended after the independent check of 60 cells

Results seen: yes. An independent AI re-reading (Claude Sonnet 5.5, without our results) of 60 sampled cells from the archived
documents disagreed with 8 (13%). Six had one cause: the readers copied from study 25 missed names that the sources do hold.
(1) WHO Table 6 (obsolete active ingredients, class O) and Table 8 (fumigants, not classified by WHO class) were not read; they
are now read (`src/hhp/sources_ext.py`); class O is "not met" for criterion 1 and a fumigant is "not classified" for it. (2) ECHA
entries that list alternative names after ";" or on separate numbered lines were matched only by their first name; each
alternative is now an exact-match alias. (3) Five curated matches were added (`data/curated_matches.csv`): ECHA's generic
entries for esters and salts of 2,4-D with WHO's 2,4-D for 2,4-D-ethyl and 2,4-D-sodium, and WHO's "Paris green" (class Ib,
PDF p. 29) for copper acetoarsenite. (4) For actives that study 25 did not cover, the CAS number from the archived EU export
(exact name, one valid CAS only) now counts toward "identified"; it is not used to match sources, because isomer CAS numbers
differ between sources (dicrotophos). Matching remains by exact CAS or exact name; nothing is fuzzy.
Effect on results: copper acetoarsenite now meets criterion 1 (the main set is 83, not 82); 39 "not matched" cells became "not
met on source", and 15 "not classified" became "not met on source". One residual disagreement (pyrifluquinazon, criterion 3) is
a difference in the reader's instruction, not in the rule: the active is identified by its CAS number and ECHA has no entry,
so "not met on source" stands. The reader also mislabelled Paris green as class O; WHO lists it as Ib (checked by hand).
