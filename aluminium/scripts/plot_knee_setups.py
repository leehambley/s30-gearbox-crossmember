# plan views of each flat setup from the single posted program per knee (sections separated by M0): tube outline (G54: X0 = square end face, Y0 = centreline, Z0 = top), cutting moves (G1) and rapids (G0)
import re, sys, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__)); CAM = os.path.join(HERE, "..", "cam"); IMG = os.path.join(CAM, "images"); os.makedirs(IMG, exist_ok=True)
def read(fn, k):                                                                  # setup k (1-based) = the operations labelled Setup k
    x = y = z = 0.0; segs = []; rapid = []; cur = 0
    for l in open(fn):
        m_ = re.match(r"\s*\(Setup (\d+) ", l)                                         # the operation comments name their setup
        if m_: cur = int(m_.group(1))
        if cur != k: continue
        m = re.match(r"\s*(G0|G1|G2|G3|G00|G01|G02|G03)\b(.*)", l)
        if not m: continue
        g = int(m.group(1)[1:]); d = dict((k, float(v)) for k, v in re.findall(r"([XYZ])(-?\d+\.?\d*)", m.group(2)))
        nx, ny, nz = d.get("X", x), d.get("Y", y), d.get("Z", z)
        if g == 0: rapid.append(((x, y), (nx, ny)))
        elif nz < 0 or z < 0: segs.append(((x, y), (nx, ny), nz))
        x, y, z = nx, ny, nz
    return segs, rapid
for side in ("R", "L"):
    fig, axs = plt.subplots(3, 1, figsize=(11, 9.5))
    for k, ax in enumerate(axs, 1):
        segs, rapid = read(os.path.join(CAM, "knee_%s.ngc" % side), k)
        xs = [p[0] for s in segs for p in s[:2]]; L = 78.4
        ax.add_patch(FancyBboxPatch((-L, -20), L, 40, boxstyle="round,pad=0,rounding_size=1", fc="#dfe3ea", ec="k", lw=1.2))
        ax.plot([-L + 0, -L], [-20, 20], "k", lw=1.2)
        for (a, b) in rapid: ax.plot([a[0], b[0]], [a[1], b[1]], color="#d33", lw=0.5, alpha=0.35)
        for (a, b, z) in segs: ax.plot([a[0], b[0]], [a[1], b[1]], color="#0a8a2a", lw=0.9)
        ax.set_aspect("equal"); ax.set_xlim(-L - 12, 12); ax.set_ylim(-26, 26); ax.grid(alpha=0.2)
        ax.set_title("%s knee, setup %d (%s). X0 = square end face, Y0 = centreline, Z0 = top. Green: cutting, red: rapids" % (side, k, ("top flange (seat face) up", "web (front) up", "bottom flange up")[k - 1]), fontsize=8, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "flat_%s_plan.png" % side), dpi=110); plt.close(fig)
