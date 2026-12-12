"""Write outputs/universe.csv: every active on the registered and banned lists with its status."""
from pathlib import Path

import pandas as pd

from hhp.status import build_universe

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"


def main():
    u = build_universe(pd.read_csv(D / "study24" / "registered_pesticides.csv"),
                       pd.read_csv(D / "study24" / "banned_pesticides.csv"),
                       pd.read_csv(D / "study24" / "pesticide_synonyms.csv"), pd.read_csv(D / "status_overrides.csv"))
    (ROOT / "outputs").mkdir(exist_ok=True)
    u.to_csv(ROOT / "outputs" / "universe.csv", index=False)
    print(len(u), "actives;", u["status"].value_counts().to_dict())


if __name__ == "__main__":
    main()
