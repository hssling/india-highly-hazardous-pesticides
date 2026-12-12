# Deviations from the analysis plan

## DEV-1 (12 December 2026): curated name matches added after the first classification run

Results seen: yes (the first run listed which actives had no source match). Reason: ten actives had a clear source entry
under another spelling or as the parent of a salt or ester (ethylene dibromide is ECHA's 1,2-dibromoethane; nine
herbicide and insecticide salts or esters take the WHO class of their listed parent), and chlorbenzilate is Rotterdam's
chlorobenzilate. Each is a row in `data/curated_matches.csv` or `data/convention_aliases.csv` with its reason. The plan
already allowed curated matches (analysis plan, "Criteria and sources"); no rule changed. Effect: ethylene dibromide now
meets criterion 2 and chlorbenzilate criterion 6; the other nine move from "not classified" to a WHO class below Ib.
