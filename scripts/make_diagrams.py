"""Architecture and workflow diagrams for the report."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "figures"
NAVY, SAFF, LIGHT = "#1F3A5F", "#FF9933", "#EEF2F7"

def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, fs=8.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.3))

# --- Architecture
fig, ax = plt.subplots(figsize=(9, 5)); ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
box(ax, 0.2, 5.3, 3.4, 1.3, "Public sources\nDNIB, JPRS, KISA, SGNIC,\nIANA, PIB, SIDN", fc="#FFF3E3", ec=SAFF)
box(ax, 4.3, 5.3, 3.4, 1.3, "Manual curation\nsource_id, basis, as-of date,\nconfidence", fc="#FFF3E3", ec=SAFF)
box(ax, 8.4, 5.3, 3.4, 1.3, "CSV datasets (data/)\n9 files, incl. source register\nand data-gap register")
arrow(ax, 3.6, 5.95, 4.3, 5.95); arrow(ax, 7.7, 5.95, 8.4, 5.95)
box(ax, 4.3, 3.2, 3.4, 1.4, "Analysis layer (src/analysis.py)\nCAGR, per-capita density,\ncomparability flags, scenarios", bold=True)
arrow(ax, 10.1, 5.3, 6.4, 4.6)
box(ax, 0.2, 3.2, 3.4, 1.4, "Unit tests (10)\n+ UI smoke test", fc="#E8F5E9", ec="#2E7D32")
arrow(ax, 3.6, 3.9, 4.3, 3.9)
box(ax, 8.4, 3.2, 3.4, 1.4, "Live probe (src/probe.py)\nDS-record lookup via\ndnspython (optional)", fc="#FFF3E3", ec=SAFF)
arrow(ax, 8.4, 3.9, 7.7, 3.9)
box(ax, 2.0, 0.6, 8.0, 1.6, "Streamlit dashboard (app.py)\n1 Overview | 2 Growth | 3 UA & IDN | 4 DNS Security\n5 Abuse & Governance | 6 Global Comparison | 7 Roadmap | Sources & Gaps", bold=True, fc="#E3ECF7")
arrow(ax, 6.0, 3.2, 6.0, 2.2)
ax.set_title("System architecture of the .IN 2030 prototype", fontsize=11, color=NAVY)
fig.tight_layout(); fig.savefig(OUT / "fig5_architecture.png", dpi=200); plt.close(fig)

# --- Methodology flow
fig, ax = plt.subplots(figsize=(9, 3.2)); ax.set_xlim(0, 12); ax.set_ylim(0, 4); ax.axis("off")
steps = ["1 Define scope\nand questions", "2 Select 7\nccTLDs", "3 Collect and\nrecord sources", "4 Quality checks\n(dates, basis,\nconfidence)", "5 Analyse\n(growth, density,\nsecurity, governance)", "6 Gap register\nand roadmap KPIs"]
w, gap = 1.7, 0.36
for i, s in enumerate(steps):
    x = 0.15 + i * (w + gap)
    box(ax, x, 1.2, w, 1.6, s, fc="#E3ECF7" if i != 5 else "#FFF3E3", ec=NAVY if i != 5 else SAFF, fs=8.2)
    if i < len(steps) - 1: arrow(ax, x + w, 2.0, x + w + gap, 2.0)
ax.set_title("Research workflow", fontsize=11, color=NAVY)
fig.tight_layout(); fig.savefig(OUT / "fig6_workflow.png", dpi=200); plt.close(fig)
print("ok")
