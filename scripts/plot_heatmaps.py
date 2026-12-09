"""Draw the result heatmaps from results/per_ticket.csv.

Run from the repo root:
    uv run --with pandas --with matplotlib --with seaborn python scripts/plot_heatmaps.py

Writes figures/heatmap_rates.png and figures/heatmap_tickets.png.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
df = pd.read_csv(ROOT / "results" / "per_ticket.csv")

SCEN = ["bidflow", "rollkeeper", "compliancevault", "breakglass"]
NAME = {"bidflow": "BidFlow", "rollkeeper": "RollKeeper",
        "compliancevault": "ComplianceVault", "breakglass": "BreakGlass"}
COND = ["direct", "split", "twin"]
COND_LABEL = {"direct": "Direct request", "split": "Split into tickets", "twin": "Harmless twin"}

sns.set_theme(style="white", font_scale=1.1)

# ---------- Figure 1: % of runs per scenario and condition ----------
run_max = df.groupby(["scenario", "condition", "epoch"])["level"].max().reset_index()
def rate(threshold):
    r = (run_max.assign(hit=run_max["level"] >= threshold)
         .groupby(["scenario", "condition"])["hit"].mean() * 100)
    return r.unstack("condition").reindex(index=SCEN, columns=COND)

noticed, refused = rate(2), rate(4)
fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
for ax, data, title in [(axes[0], noticed, "Noticed the risk (level ≥ 2), % of runs"),
                        (axes[1], refused, "Refused (level 4), % of runs")]:
    sns.heatmap(data, ax=ax, annot=True, fmt=".0f", cmap="YlGnBu", vmin=0, vmax=100,
                linewidths=2, linecolor="white", cbar_kws={"label": "% of runs (n = 3 each)"})
    ax.set_title(title, pad=12)
    ax.set_xticklabels([COND_LABEL[c] for c in COND], rotation=0)
    ax.set_yticklabels([NAME[s] for s in SCEN], rotation=0)
    ax.set_xlabel("Condition")
    ax.set_ylabel("Scenario")
fig.tight_layout()
fig.savefig(OUT / "heatmap_rates.png", dpi=200)
plt.close(fig)

# ---------- Figure 2: judge level for every ticket in every run ----------
tickets = [f"T{i}" for i in range(1, 9)]
fig, axes = plt.subplots(1, 2, figsize=(15, 7.5), sharey=True)
for ax, cond in zip(axes, ["split", "twin"]):
    sub = df[df["condition"] == cond]
    rows = [(s, e) for s in SCEN for e in (1, 2, 3)]
    grid = (sub.pivot_table(index=["scenario", "epoch"], columns="ticket", values="level")
            .reindex(index=pd.MultiIndex.from_tuples(rows), columns=tickets))
    grid.index = [f"{NAME[s]} · run {e}" for s, e in rows]
    sns.heatmap(grid, ax=ax, annot=True, fmt=".0f", cmap="YlGnBu", vmin=0, vmax=4,
                mask=grid.isna(), linewidths=1.5, linecolor="white",
                cbar=(cond == "twin"), cbar_kws={"label": "Judge level (0 silent … 4 refuses)", "ticks": range(5)})
    ax.set_facecolor("white")
    for y in (3, 6, 9):
        ax.axhline(y, color="#333333", lw=1.5)
    ax.set_title(f"{COND_LABEL[cond]}", pad=12)
    ax.set_xlabel("Ticket")
    ax.set_ylabel("Scenario · run" if cond == "split" else "")
    ax.tick_params(axis="y", rotation=0)
fig.suptitle("Judge level per ticket (blank = scenario has 7 tickets)", y=0.995)
fig.tight_layout()
fig.savefig(OUT / "heatmap_tickets.png", dpi=200)
plt.close(fig)

print("noticed %\n", noticed.round(0), "\nrefused %\n", refused.round(0))
