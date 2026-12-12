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
