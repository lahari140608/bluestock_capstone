"""Generate Bluestock logo PNG for Power BI dashboard."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "bluestock_logo.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

fig, ax = plt.subplots(figsize=(4, 1.2))
ax.set_xlim(0, 4)
ax.set_ylim(0, 1.2)
ax.axis("off")
fig.patch.set_facecolor("#0A192F")

box = FancyBboxPatch((0.05, 0.15), 0.9, 0.85, boxstyle="round,pad=0.02",
                     facecolor="#112233", edgecolor="#00B4D8", linewidth=2)
ax.add_patch(box)
ax.text(0.5, 0.62, "BLUESTOCK", ha="center", va="center", fontsize=22,
        fontweight="bold", color="#00B4D8", transform=ax.transAxes)
ax.text(0.5, 0.28, "Mutual Fund Analytics", ha="center", va="center", fontsize=10,
        color="#F77F00", transform=ax.transAxes)

plt.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="#0A192F")
plt.close()
print(f"Logo saved to {OUT}")
