# Section drawing of the sleeve + 2 TPU halves (slice of the exported STLs at x = 0) -> render/bush_stack.png. Needs numpy, matplotlib.
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def section(path):
    d = np.frombuffer(open(path, "rb").read()[84:], dtype=np.dtype([("v", "<f4", (4, 3)), ("a", "<u2")]))
    for tri in d["v"][:, 1:]:
        x = tri[:, 0] - 1e-4; pts = []
        for i in range(3):
            j = (i + 1) % 3
            if x[i] * x[j] < 0: pts.append(tri[i] + (tri[j] - tri[i]) * x[i] / (x[i] - x[j]))
        if len(pts) == 2: yield [pts[0][2], pts[1][2]], [pts[0][1], pts[1][1]]
fig, ax = plt.subplots(figsize=(11, 7))
for name, c in (("bush_stack", "#e06a1c"), ("steel_sleeve", "#555d6b")):
    for z, y in section(os.path.join(A, "tpu_bush", name + ".stl")): ax.plot(z, y, color=c, lw=1.6)
ax.set_aspect("equal"); ax.grid(alpha=0.25); ax.set_xlabel("mm along the axis"); ax.set_title("Steel sleeve (grey) + 2 TPU halves (orange), section")
fig.tight_layout(); fig.savefig(os.path.join(A, "render", "bush_stack.png"), dpi=120)
