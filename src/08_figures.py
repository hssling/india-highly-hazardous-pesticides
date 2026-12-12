"""Fig. 1 consumption share of the main set (and by criterion); Fig. 2 actives meeting each criterion by status.

Run: PYTHONPATH=src python src/08_figures.py. Palette validated with the dataviz validator (4 categorical slots).
"""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FIG = OUT / "figures"
BLUE, ORANGE, TEAL, PURPLE, GREY = "#2a78d6", "#c8641e", "#1b8a6b", "#8a5db0", "#6b6b6b"
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796947200")
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "ps.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False})
LABEL = {"c1": "1 WHO Ia/Ib", "c2": "2 Carcinogenic", "c3": "3 Mutagenic", "c4": "4 Reprotoxic",
         "c5": "5 Stockholm A/B", "c6": "6 Rotterdam", "c7": "7 Montreal"}


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=600, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.tif", dpi=1200, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(FIG / f"{name}.eps", bbox_inches="tight")
    plt.close(fig)


def fig1():
    s = pd.read_csv(OUT / "consumption_share.csv")
    main = s[s["set"] == "main_set"].reset_index(drop=True)
    years = list(main["year"])
    x = list(range(len(years)))
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 3.0), gridspec_kw={"width_ratios": [1, 1.15]})
    n = len(x) - 1  # the last year is provisional
    a.fill_between(x[:n], main["lower_pct"][:n], main["upper_pct"][:n], color=BLUE, alpha=0.25, lw=0)
    a.plot(x[:n], main["lower_pct"][:n], color=BLUE, lw=1.8, marker="o", ms=3.5, label="Single-active rows")
    a.plot(x[:n], main["upper_pct"][:n], color=BLUE, lw=1.0, marker="o", ms=3.5, mfc="white",
           label="All rows naming the active")
    for col, ls in (("lower_pct", "-"), ("upper_pct", "-")):
        a.plot(x[n - 1:], main[col][n - 1:], color=BLUE, lw=0.8, ls=(0, (3, 2)))
    a.plot([x[n]], main["upper_pct"][n:], marker="o", ms=3.5, color=BLUE, mfc="white", ls="none")
    a.plot(x[:n], 100 * main["unmatched_t"][:n] / main["total_chemical_t"][:n], color=GREY, lw=1, marker="s", ms=3,
           label="Rows with an unidentified name")
    a.set_xticks(x, [y[2:] for y in years], rotation=45)
    a.set_ylim(0, 27)
    a.set_ylabel("% of chemical-pesticide tonnage")
    a.set_title("(a) Main set (any criterion met)", fontsize=8, loc="left")
    a.grid(axis="y", color="#e6e6e6", lw=0.6)
    a.legend(frameon=False, fontsize=6.5, loc="center right", bbox_to_anchor=(1.0, 0.38))
    a.set_axisbelow(True)
    a.annotate("2025-26 provisional", (x[n], main["upper_pct"].iloc[n]), xytext=(-2, -14), textcoords="offset points",
               fontsize=6.5, ha="right", color=GREY)
    y24 = s[s["year"] == "2024-25"].set_index("set")
    order = ["c4", "c5", "c1", "c3", "c6", "c7", "c2"]
    pos = list(range(len(order)))
    b.barh(pos, [y24.loc[c, "upper_pct"] for c in order], color=BLUE, alpha=0.35, height=0.6, label="All rows naming the active")
    b.barh(pos, [y24.loc[c, "lower_pct"] for c in order], color=BLUE, height=0.6, label="Single-active rows")
    for p, c in zip(pos, order):
        b.text(y24.loc[c, "upper_pct"] + 0.15, p, f"{y24.loc[c, 'upper_pct']:.1f}", va="center", fontsize=6.5)
    b.set_yticks(pos, [LABEL[c] for c in order])
    b.invert_yaxis()
    b.set_xlim(0, 9)
    b.set_xlabel("% of chemical-pesticide tonnage, 2024-25")
    b.set_title("(b) By criterion (a pesticide can meet several)", fontsize=8, loc="left")
    b.grid(axis="x", color="#e6e6e6", lw=0.6)
    b.set_axisbelow(True)
    b.legend(frameon=False, fontsize=6.5, loc="lower right")
    fig.tight_layout()
    save(fig, "Fig1_consumption")


def fig2():
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    groups = {"Registered": ["registered", "registered_with_banned_formulation"],
              "Restricted (registered)": ["restricted_registered"],
              "Banned or withdrawn": ["banned", "withdrawn", "banned_formulation_only"], "Refused": ["refused"]}
    colours = [BLUE, TEAL, ORANGE, PURPLE]
    order = ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    bottom = [0] * len(order)
    for (name, statuses), colour in zip(groups.items(), colours):
        vals = [int(((cls[c] == "met") & cls["status"].isin(statuses)).sum()) for c in order]
        ax.bar(range(len(order)), vals, bottom=bottom, color=colour, edgecolor="white", linewidth=0.8, label=name)
        for i, (v, b0) in enumerate(zip(vals, bottom)):
            if v >= 3:
                ax.text(i, b0 + v / 2, str(v), ha="center", va="center", fontsize=6.5, color="white")
        bottom = [b0 + v for b0, v in zip(bottom, vals)]
    for i, t in enumerate(bottom):
        ax.text(i, t + 0.6, str(t), ha="center", fontsize=7)
    ax.set_xticks(range(len(order)), [LABEL[c].replace(" ", "\n", 1) for c in order])
    ax.set_ylabel("Active ingredients meeting the criterion")
    ax.set_ylim(0, max(bottom) * 1.15)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    save(fig, "Fig2_criteria_status")


if __name__ == "__main__":
    fig1()
    fig2()
