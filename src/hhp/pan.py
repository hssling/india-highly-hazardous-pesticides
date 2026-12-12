"""Comparison with the PAN lists (spec 6.2): by name when a PAN list with names is archived, otherwise by counts.

PAN uses broader criteria (for example IARC, EPA, endocrine, bee and other toxicity), so the two are described as
different definitions, never as agreement.
"""
NOTE = "PAN and the FAO/WHO criteria use different definitions, so the lists are compared, not checked against each other."


def compare(ours, pan_names, pan_counts):
    """`ours`: active keys meeting at least one criterion; `pan_names`: set of names or None."""
    out = {"definition_note": NOTE, "pan_counts": pan_counts.to_dict("records")}
    if pan_names is None:
        return {**out, "mode": "counts"}
    return {**out, "mode": "names", "both": ours & pan_names, "ours_only": ours - pan_names,
            "pan_only": pan_names - ours}
