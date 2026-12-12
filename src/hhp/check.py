"""Independent check of classification cells: a seeded stratified sample, and the comparison with a blind re-reading."""
import pandas as pd

STRATA = [  # (criteria, states to draw from, n)
    (["c1"], ["met"], 6), (["c1"], ["not_met_on_source", "not_classified"], 6),
    (["c2", "c3", "c4"], ["met"], 8), (["c2", "c3", "c4"], ["not_met_on_source"], 10),
    (["c5"], ["met"], 6), (["c5", "c7"], ["not_met_on_source"], 3), (["c6"], ["met"], 5),
    (["c6"], ["met_formulation_only"], 3), (["c6"], ["not_met_on_source"], 2), (["c7"], ["met"], 1),
    (["c2", "c3", "c4"], ["not_matched"], 10),
]


def draw_sample(cls, seed=30):
    """60 (active_key, criterion, state) cells; a stratum with fewer cells than asked contributes all of them."""
    long = cls.melt(id_vars="active_key", value_vars=["c1", "c2", "c3", "c4", "c5", "c6", "c7"],
                    var_name="criterion", value_name="state")
    taken, parts = set(), []
    for crits, states, n in STRATA:
        pool = long[long["criterion"].isin(crits) & long["state"].isin(states)]
        pool = pool[[(a, c) not in taken for a, c in zip(pool["active_key"], pool["criterion"])]]
        pick = pool.sample(min(n, len(pool)), random_state=seed)
        taken |= set(zip(pick["active_key"], pick["criterion"]))
        parts.append(pick)
    out = pd.concat(parts).reset_index(drop=True)
    return out


def compare_answers(key, answers):
    """Join the key and a blind answer sheet on (active_key, criterion); list every disagreement."""
    m = key.merge(answers, on=["active_key", "criterion"], suffixes=("_ours", "_blind"), how="left")
    bad = m[m["state_ours"] != m["state_blind"]]
    return {"n_checked": len(m), "n_disagree": len(bad), "disagreements": bad.reset_index(drop=True)}
