"""Create the charts and numbers used in README.md."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

BLUE, ORANGE, SURFACE = "#2a78d6", "#eb6834", "#fcfcfb"
INK, MUTED, GRID = "#0b0b0b", "#898781", "#e1e0d9"
CRISES = {
    "systemic_crisis": "Systemic crisis",
    "banking": "Banking crisis",
    "currency": "Currency crisis",
    "inflation_crises": "Inflation crisis",
    "sovereign_external_debt_default": "External debt default",
    "domestic_debt_in_default": "Domestic debt default",
}

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "font.size": 10,
})

df = pd.read_csv("african_crises.csv")
df["banking"] = (df["banking_crisis"] == "crisis").astype(int)
df["currency"] = (df["currency_crises"] > 0).astype(int)  # a few rows hold 2
df = df.sort_values(["country", "year"])
countries = df["country"].unique()


def save(fig, name):
    fig.savefig(f"images/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# 1: share of country-years in crisis per decade
recent = df[df["year"] >= 1950]
share = recent.groupby(recent["year"] // 10 * 10)[list(CRISES)].mean() * 100
fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharey=True, sharex=True)
for ax, (col, label) in zip(axes.flat, CRISES.items()):
    ax.bar(share.index.astype(str), share[col], color=BLUE, width=0.7)
    ax.set_title(label, loc="left")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="x", visible=False)
fig.supylabel("% of country-years")
fig.suptitle("How often each crisis occurred, by decade (2010s: up to 2014)")
fig.tight_layout()
save(fig, "crises_by_decade")

# 2: share of years in crisis per country
heat = df.groupby("country")[list(CRISES)].mean() * 100
heat = heat.loc[heat.sum(axis=1).sort_values(ascending=False).index]
cmap = LinearSegmentedColormap.from_list("blue", [SURFACE, "#86b6ef", BLUE, "#0d366b"])
fig, ax = plt.subplots(figsize=(11, 6.5))
ax.imshow(heat.values, cmap=cmap, aspect="auto", vmin=0)
ax.set_xticks(range(len(CRISES)), [c.replace(" ", "\n", 1) for c in CRISES.values()])
ax.set_yticks(range(len(heat)), heat.index)
ax.grid(False)
for (i, j), v in np.ndenumerate(heat.values):
    ax.text(j, i, f"{v:.0f}", ha="center", va="center",
            color="white" if v > heat.values.max() * 0.4 else INK)
ax.set_title("% of recorded years spent in each crisis", loc="left")
save(fig, "crises_by_country")

# 3: median inflation with and without each crisis
cols = [c for c in CRISES if c != "inflation_crises"]
med = pd.DataFrame(
    [df.groupby(c)["inflation_annual_cpi"].median().to_dict() for c in cols],
    index=[CRISES[c] for c in cols],
).sort_values(1)
y = np.arange(len(med))
fig, ax = plt.subplots(figsize=(10, 4.5))
for offset, key, color, label in [(0.2, 1, ORANGE, "Years with the crisis"),
                                  (-0.2, 0, BLUE, "Years without")]:
    bars = ax.barh(y + offset, med[key], height=0.36, color=color, label=label)
    ax.bar_label(bars, fmt="%.1f%%", padding=3, color=INK)
ax.set_yticks(y, med.index)
ax.grid(axis="y", visible=False)
ax.set_xlabel("Median annual CPI inflation (%)")
ax.set_title("Median inflation is higher in crisis years", loc="left")
ax.legend(frameon=False, loc="lower right")
save(fig, "inflation_vs_crises")


def with_gaps(d, col):
    """Series indexed by every year, so missing years break the line."""
    s = d.set_index("year")[col]
    return s.reindex(range(s.index.min(), s.index.max() + 1))


def country_grid(title, sharey=True):
    fig, axes = plt.subplots(5, 3, figsize=(13, 14), sharex=True, sharey=sharey)
    for ax in axes.flat[len(countries):]:
        ax.set_visible(False)
    for ax, country in zip(axes.flat, countries):
        ax.set_title(country, loc="left")
        ax.tick_params(labelbottom=True)
    fig.suptitle(title, y=1.0)
    return fig, zip(axes.flat, countries)


# 4: inflation per country (symlog because of hyperinflation)
fig, panels = country_grid("Annual CPI inflation (%, symmetric log scale)")
for ax, country in panels:
    d = df[df["country"] == country]
    line = with_gaps(d, "inflation_annual_cpi")
    ax.plot(line.index, line, color=BLUE, lw=1.5, label="Inflation")
    hit = d[d["systemic_crisis"] == 1]
    ax.scatter(hit["year"], hit["inflation_annual_cpi"], color=ORANGE, s=22,
               zorder=3, label="Systemic crisis")
    ax.set_yscale("symlog", linthresh=10)
    ax.set_yticks([-10, 0, 10, 100, 1000, 100000, 10000000],
                  ["-10", "0", "10", "100", "1k", "100k", "10M"])
fig.legend(*fig.axes[1].get_legend_handles_labels(), loc="upper center",
           bbox_to_anchor=(0.5, 0.985), ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.975))
save(fig, "inflation_by_country")

# 5: exchange rate per country (zeros cannot be drawn on a log scale)
fig, panels = country_grid("Exchange rate per USD (log scale, y-axis differs per panel)",
                           sharey=False)
for ax, country in panels:
    d = df[(df["country"] == country) & (df["exch_usd"] > 0)]
    line = with_gaps(d, "exch_usd")
    ax.plot(line.index, line, color=BLUE, lw=1.5, label="Exchange rate")
    hit = d[d["currency"] == 1]
    ax.scatter(hit["year"], hit["exch_usd"], color=ORANGE, s=22, zorder=3,
               label="Currency crisis")
    ax.set_yscale("log")
fig.legend(*fig.axes[0].get_legend_handles_labels(), loc="upper center",
           bbox_to_anchor=(0.5, 0.985), ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.975))
save(fig, "exchange_rate_by_country")

# numbers quoted in the README
df["fx_change"] = df.groupby("country")["exch_usd"].pct_change() * 100
df["fx_change"] = df["fx_change"].replace(np.inf, np.nan)
print(share.round(1))
print(heat.round(1))
print(med.round(1))
for c in CRISES:
    print(c, df.groupby(c)["fx_change"].median().round(1).to_dict(),
          (df.groupby(c)["inflation_crises"].mean() * 100).round(1).to_dict(),
          int(df[c].sum()))
