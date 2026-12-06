"""Generate static figures for the report, paper and slides from /data."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src import analysis as an

OUT = ROOT / "figures"; OUT.mkdir(exist_ok=True)
SAFFRON, NAVY = "#FF9933", "#1F3A5F"
d = an.load_data()
size = an.add_per_capita(d["size"])
size["tld"] = size["tld"].str.replace(r"\s*\+.*$", "*", regex=True)  # ".kr + .한국" -> ".kr*" (font lacks Hangul)

# Fig 1: top-10 ccTLDs
top = size[size.tld.isin([".cn",".de",".uk",".ru",".nl",".br",".fr",".au",".in",".eu"])].sort_values("registrations", ascending=False)
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(top.tld, top.registrations / 1e6, color=[SAFFRON if t == ".in" else NAVY for t in top.tld])
ax.set_ylabel("Registrations (millions)"); ax.set_title("Top-10 ccTLDs by registrations, 30 Sep 2026")
for i, v in enumerate(top.registrations / 1e6): ax.text(i, v + 0.3, f"{v:.1f}", ha="center", fontsize=8)
fig.text(0.01, 0.01, "Source: DNIB Q3 2026 (S01)", fontsize=7); fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "fig1_top10_cctld.png", dpi=200); plt.close(fig)

# Fig 2: per-capita density
sel = size[size.selected == "Y"].sort_values("per_1000_people")
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.barh(sel.tld, sel.per_1000_people, color=[SAFFRON if t == ".in" else NAVY for t in sel.tld])
ax.set_xscale("log"); ax.set_xlim(right=sel.per_1000_people.max()*3); ax.set_xlabel("Registrations per 1,000 people (log scale)")
ax.set_title("Namespace density: .IN is lowest of seven comparators")
for i, v in enumerate(sel.per_1000_people): ax.text(v * 1.05, i, f"{v:.1f}", va="center", fontsize=8)
fig.text(0.01, 0.01, "* .kr row also counts the Korean-script IDN ccTLD. Sources: S01, S07, S10, S11; population approximate (verify vs UN WPP)", fontsize=7)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / "fig2_density.png", dpi=200); plt.close(fig)

# Fig 3: .IN trajectory with reported sources
s = d["series"][d["series"].tld == ".in"].sort_values("date")
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(s.date, s.registrations / 1e6, marker="o", color=SAFFRON)
for _, r in s.iterrows(): ax.annotate(r.source_id, (r.date, r.registrations / 1e6), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7)
ax.set_ylim(2.4, 4.5); ax.set_ylabel("Registrations (millions)")
ax.set_title(".IN registrations: rapid rise to 2024, flat since")
fig.text(0.01, 0.01, "Labels are source IDs (see data/sources.csv); NIXI publishes rounded figures only", fontsize=7)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / "fig3_in_trajectory.png", dpi=200); plt.close(fig)

# Fig 4: scenarios
fig, ax = plt.subplots(figsize=(8, 3.8))
h = s
ax.plot(h.date, h.registrations / 1e6, marker="o", color=SAFFRON, label="Reported")
for g, ls in [(0.0, ":"), (0.05, "--"), (0.10, "-")]:
    p = an.scenario_projection(4_000_000, "2026-09-30", g, 2030)
    ax.plot(p.date, p.registrations / 1e6, ls, color=NAVY, label=f"Scenario {g*100:.0f}%/yr")
ax.set_ylabel("Registrations (millions)"); ax.legend(fontsize=8)
ax.set_title("Illustrative .IN scenarios to 2030 (not forecasts)")
fig.tight_layout(); fig.savefig(OUT / "fig4_scenarios.png", dpi=200); plt.close(fig)
print("figures written:", sorted(p.name for p in OUT.glob("*.png")))
