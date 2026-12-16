# Half-section drawing of the original bush assembly next to the replacement (TPU bush in the aluminium crossmember), to compare. Needs matplotlib.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, os
from matplotlib.patches import Polygon, Rectangle
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "original_bush")
fig, axs = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
def rect(ax, z0, z1, r0, r1, c, label=None): ax.add_patch(Rectangle((z0, r0), z1 - z0, r1 - r0, fc=c, ec="k", lw=0.8, label=label))
def common(ax, title):
    ax.set_title(title, fontsize=10, loc="left"); ax.set_aspect("equal"); ax.set_xlim(-34, 34); ax.set_ylim(0, 32); ax.axhline(0, color="k", lw=0.5, ls="-."); ax.grid(alpha=0.2); ax.set_xlabel("mm along the axis (half-section, radius up)")
# original
ax = axs[0]; L = 44.05; h = L / 2; WAIST = 12.0
rect(ax, -59.2 / 2, 59.2 / 2, 12.6 / 2, 15.94 / 2, "#b9bfc9", "steel sleeve 59.2 long, OD 15.94, ID 12.6")
rect(ax, -h, h, 30.23 / 2, 33.4 / 2, "#8d95a3", "steel shell OD 33.4 / ID 30.23 (length assumed)")
rect(ax, -h, h, 34 / 2, 38 / 2, "#5b6475", "cylinder 44.05 long, OD 38, ID 34")
z = np.linspace(-h, h, 60); r = 15.115 - (15.115 - WAIST) * (1 - (z / h) ** 2)
ax.add_patch(Polygon(np.r_[np.c_[z, r], [[h, 15.94 / 2], [-h, 15.94 / 2]]], fc="#d9a36a", ec="k", lw=0.8, label="hourglass rubber (waist illustrative)"))
common(ax, "Original (owner-measured)"); ax.legend(fontsize=7, loc="upper left")
# replacement
ax = axs[1]; cl = 41.0; hc = cl / 2; H = 9.1
rect(ax, -59.2 / 2, 59.2 / 2, 12.6 / 2, 15.94 / 2, "#b9bfc9", "steel sleeve (kit) 59.2 long")
rect(ax, -hc, hc, 29.0 / 2, 35.0 / 2, "#5b6475", "aluminium cylinder 41 long, OD 35, bore 29")
rect(ax, -hc, hc, 15.85 / 2, 29.0 / 2, "#e8c34a", "TPU shank (OD 29.4 pressed into the 29 bore)")
for s in (-1, 1): rect(ax, s * hc if s > 0 else -hc - H, hc + H if s > 0 else -hc, 15.85 / 2, 38.8 / 2, "#e8c34a")
common(ax, "Replacement (current model: heads 8.8 mm; 9.1 mm if rebuilt for the 59.2 sleeve)"); ax.legend(fontsize=7, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "original_vs_replacement.png"), dpi=130)
