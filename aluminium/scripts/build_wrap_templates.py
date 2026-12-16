# Paper wrap-around templates (1:1, A4) for the two knee tubes: the cut lines on the OUTER surface of the 40x40x3 C-channel (sharp corners, top and bottom flanges, web on the front, open to the rear), unrolled flat.
# Run: python3 scripts/build_wrap_templates.py     (numpy + matplotlib only; replicates the knee-end solve of build_box_bracket.py)
# env: ROUND_OUT=6 (outer corner radius; run with ROUND_OUT=8 for the R8 set) BOX=40 WALL=3 ZC=21 HOLE_SHIFT=35 STRAIGHT=170 ACC_R=34 ACC_D=70 CLEAR_Z=-3.6
import numpy as np, os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
env = os.environ.get
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates"); os.makedirs(OUT, exist_ok=True)
B = float(env("BOX", 40)); hb = B / 2; RO = float(env("ROUND_OUT", 0)); SHIFT = float(env("HOLE_SHIFT", 35)); XS = float(env("STRAIGHT", 170)) / 2
XC, YC, ZC, R_OUT, LEN = 124.5, 1.2, float(env("ZC", 21)), float(env("TUBE_OD", 35.0)) / 2, float(env("CYL_LEN", 41.0))
ACC_R, ACC_D = float(env("ACC_R", 34)), float(env("ACC_D", 70)); CLEAR_Z = float(env("CLEAR_Z", 3.5))
YH = YC - SHIFT - float(env("SEAT_BACK", 5.0))   # seat-tube centreline (bolt hole is SEAT_BACK mm in front of it)
refl = lambda v, n: v - 2 * np.dot(v, n) * n
a = np.array([1.0, 0, 0]); ey_a = np.array([0, 1.0, 0]); ez_a = np.array([0, 0, 1.0]); J = np.array([XS, YH, 0.0])
def frames_for(E):
    Lb = np.linalg.norm(E - J); b = (E - J) / Lb; n = (a + b) / np.linalg.norm(a + b); return Lb, b, n, refl(ey_a, n), refl(ez_a, n)
def end_extent(E):
    Lb, b, n, ey, ez = frames_for(E)
    P = np.array([E + u * ey + v * ez for u, v in ((-hb, 0), (hb, 0), (hb, -B), (-hb, -B))]); return P[:, 2].min(), P[:, 1].min(), P[:, 1].max()
E = np.array([XC - 8.0, YC, 30.0])
for _ in range(6):
    lo, hi = 0.0, 80.0
    for _ in range(50):
        E[2] = 0.5 * (lo + hi)
        if end_extent(E)[0] < CLEAR_Z: lo = E[2]
        else: hi = E[2]
    zmin, y0, y1 = end_extent(E); E[1] += YC - 0.5 * (y0 + y1)
Lb, b, n, ey, ez = frames_for(E); p0 = J - 60 * b; t_end = 60 + Lb
print("knee end E", E.round(2), "Lb %.2f" % Lb)
# ---- perimeter parametrisation: s=0 at the middle of the BOTTOM flat, increasing towards +u (front, +Y), then up the front side, across the top, down the rear side
fl = B - 2 * RO; arc = math.pi / 2 * RO; PER = 4 * fl + 4 * arc
def uv(s):
    s = np.mod(s, PER); u = np.zeros_like(s); v = np.zeros_like(s)
    segs = [("F", hb - RO, fl / 2), ("A", 0, arc), ("F", 1, fl), ("A", 1, arc), ("F", 2, fl), ("A", 2, arc), ("F", 3, fl), ("A", 3, arc), ("F", 4, fl / 2)]
    # explicit walk: bottom half (+u), arc BR, front side up, arc TR, top (u decreasing), arc TL, rear side down, arc BL, bottom half to u=0
    cuts = np.cumsum([0, fl / 2, arc, fl, arc, fl, arc, fl, arc, fl / 2])
    for i in range(9):
        m = (s >= cuts[i]) & (s <= cuts[i + 1]); d = s[m] - cuts[i]
        if i == 0: u[m] = d; v[m] = -B
        elif i == 1: th = d / RO; u[m] = hb - RO + RO * np.sin(th); v[m] = -B + RO - RO * np.cos(th)
        elif i == 2: u[m] = hb; v[m] = -B + RO + d
        elif i == 3: th = d / RO; u[m] = hb - RO + RO * np.cos(th); v[m] = -RO + RO * np.sin(th)
        elif i == 4: u[m] = hb - RO - d; v[m] = 0
        elif i == 5: th = d / RO; u[m] = -hb + RO - RO * np.sin(th); v[m] = -RO + RO * np.cos(th)
        elif i == 6: u[m] = -hb; v[m] = -RO - d
        elif i == 7: th = d / RO; u[m] = -hb + RO - RO * np.cos(th); v[m] = -B + RO - RO * np.sin(th)
        else: u[m] = -hb + RO + d; v[m] = -B
    return u, v
def point(s, t):
    u, v = uv(s); return p0[None, None, :] + u[None, :, None] * ey + v[None, :, None] * ez + t[:, None, None] * b
sg = np.arange(-8, PER + 8 + 1e-9, 0.2); tg = np.arange(0, t_end + 1e-9, 0.2)
Pt = point(sg, tg)                                  # [t, s, 3]
sgn = 1 if np.dot(E - J, n) > 0 else -1
dm = sgn * ((Pt - J) @ n)                           # mitre plane: >0 keep
de = t_end - tg[:, None] + 0 * sg[None, :]          # end plane
r = np.hypot(Pt[..., 0] - XC, Pt[..., 2] - ZC); ay = np.abs(Pt[..., 1] - YC)
A = np.minimum(R_OUT - r, LEN / 2 - ay)                                  # inside cylinder cut-out (>0 removed)
Bc = np.minimum.reduce([ACC_R - r, ay - LEN / 2, LEN / 2 + ACC_D - ay])  # inside R34 clearance beyond both faces
kA, kB = -A, -Bc
kX = (XC + R_OUT) - Pt[..., 0]                                         # trim: nothing beyond the cylinder's outer tangent plane
keep = np.minimum.reduce([dm, de, kA, kB, kX])
tmin = tg[np.where((keep > 0).any(axis=1))[0].min()]
print("kept region reaches t=%.1f .. %.1f (E-end)" % (tmin, t_end))
# check against cut_list.txt (sharp-corner edge lengths): mitre curve at (hb,0) etc.
for nm, uu, vv in (("top +u", hb, 0), ("top -u", -hb, 0), ("bot +u", hb, -B), ("bot -u", -hb, -B)):
    q = p0 + uu * ey + vv * ez; tm = -np.dot(q - J, n) / np.dot(b, n); print("  sharp corner %-7s length from end plane to mitre %.1f" % (nm, t_end - tm))
flats = [("BOTTOM", 0), ("FRONT (+Y)", fl / 2 + arc + fl / 2), ("TOP (seat face)", 2 * (fl / 2 + arc) + fl), ("REAR (open)", 3 * (fl / 2 + arc) + fl / 2 + fl / 2 - fl / 2 + 0)]
flats = [("BOTTOM", 0.0), ("FRONT (+Y)", fl / 2 + arc + fl / 2), ("TOP (seat face)", fl / 2 + arc + fl + arc + fl / 2), ("REAR (open)", fl / 2 + arc + fl + arc + fl + arc + fl / 2), ("BOTTOM", PER)]
folds = [fl / 2, fl / 2 + arc, fl / 2 + arc + fl, 2 * arc + fl / 2 + fl, 2 * arc + fl / 2 + 2 * fl, 3 * arc + fl / 2 + 2 * fl, 3 * arc + fl / 2 + 3 * fl, 4 * arc + fl / 2 + 3 * fl]
W, H = 210.0, 297.0
def page(pdf, side):
    mir = side == "L"
    fig = plt.figure(figsize=(W / 25.4, H / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    x0 = (W - (PER + 16)) / 2; ytop = 240.0
    X = lambda s: x0 + ((PER + 8 - s) if mir else (s + 8)); Y = lambda t: ytop - (t_end - t)
    ybot = Y(tmin) - 10
    rect = plt.Rectangle((x0, ybot), PER + 16, ytop - ybot, fill=False, lw=0.6, ec="0.35"); ax.add_patch(rect)
    XX, TT = np.meshgrid(X(sg), Y(tg))
    ax.contourf(XX, TT, keep, levels=[-1e9, 0], colors="none", hatches=["////"]); 
    for c in ax.collections: c.set_edgecolor("0.7"); c.set_linewidth(0); c.set_clip_path(rect)
    def mc(field, mask, col, lw, ls="-"):
        cs = ax.contour(XX, TT, np.ma.masked_where(~mask, field), levels=[0], colors=col, linewidths=lw, linestyles=ls)
    okA, okB = kA > 0, kB > 0; okM = dm > 0; okE = de > 0
    mc(dm, okA & okB & okE, "#d00000", 1.4)                       # mitre to the seat tube
    xs_ = X(sg); on = (okA & okB & okM)[-1]                        # square end = top edge of the strip, where material reaches it
    for k in range(len(sg) - 1):
        if on[k] and on[k + 1]: ax.plot([xs_[k], xs_[k + 1]], [ytop, ytop], "k", lw=2.2, solid_capstyle="butt")
    mc(kA, okB & okM & okE, "#0050c8", 1.4)                        # cylinder cut-out
    mc(kB, okA & okM & okE, "#008000", 1.4)                        # R34 clearance
    mc(kX, (kA > 0) & okB & okM & okE, "#8000a0", 1.4)             # flat trim at the cylinder outer tangent
    for f in folds:                                                 # fold / tangent lines of the R6 corners
        for off in (0, PER):
            xs = X(f + off - PER if f + off - PER >= -8 else f + off)
        for s0 in (f - PER, f, f + PER):
            if -8 <= s0 <= PER + 8: ax.plot([X(s0)] * 2, [ybot, ytop], color="0.45", lw=0.5, ls=(0, (4, 3)))
    for s0 in (0.0, PER):
        ax.plot([X(s0)] * 2, [ybot, ytop], color="0.2", lw=0.5, ls=(0, (1, 2)))
    for nm, s0 in flats:
        ax.text(X(s0), ytop + 2.5, nm, ha="center", va="bottom", fontsize=6.5, color="0.2")
    ax.text(x0 + (PER + 16) / 2, ytop + 9, "thick black edge = square end of the stock (E end); align it with a square-cut end", ha="center", va="bottom", fontsize=6, color="0.3")
    ax.text(x0 + (PER + 16) / 2, ybot - 3, "bottom edge of paper: stock must be at least %.0f mm long" % (t_end - tmin + 0.0), ha="center", va="top", fontsize=6, color="0.3")
    for s0, lab in ((0.0, "overlap / tape"), (PER, "overlap / tape")):
        pass
    ax.text(W / 2, 282, "Knee tube %s - wrap template, 40x40x3 C-channel" % side, ha="center", fontsize=12, weight="bold")
    ax.text(W / 2, 274, "Print at 100 % / actual size (no 'fit to page'). Check the 50 mm bar below with a rule.", ha="center", fontsize=8)
    ax.text(W / 2, 267, "Printed side OUT, E end level with a square-cut end, seam on the bottom flat, REAR is open (paper bridges it); repeats 8 mm each side.", ha="center", fontsize=6.6)
    ax.text(W / 2, 261, "Seen from outside with the E end up, the flats read %s." % ("BOTTOM, REAR, TOP, FRONT (left to right)" if mir else "BOTTOM, FRONT, TOP, REAR (left to right)"), ha="center", fontsize=6.6)
    ly = ybot - 20
    for i, (col, txt) in enumerate((("#d00000", "mitre cut to the seat tube"), ("#0050c8", "R%.1f cut-out around the end cylinder" % R_OUT), ("#008000", "R%g round clearance (coaxial with the bore)" % ACC_R), ("#8000a0", "flat trim at the cylinder outer tangent (x = %.1f)" % (XC + R_OUT)), ("k", "square end"))):
        ax.plot([20, 32], [ly - 6 * i] * 2, color=col, lw=1.6); ax.text(35, ly - 6 * i, txt, va="center", fontsize=7.5)
    ax.plot([130, 135], [ly, ly - 0.0], color="none")
    ax.add_patch(plt.Rectangle((124, ly - 8), 12, 7, fill=False, hatch="////", ec="0.6", lw=0.5)); ax.text(139, ly - 4.5, "= waste (cut away)", va="center", fontsize=7.5)
    ax.plot([124, 136], [ly - 14] * 2, color="0.45", lw=0.5, ls=(0, (4, 3))); ax.text(139, ly - 14, "= fold line (corner tangent)", va="center", fontsize=7.5)
    ax.plot([20, 70], [ly - 32] * 2, "k", lw=1.2)
    for k in range(6): ax.plot([20 + 10 * k] * 2, [ly - 32, ly - 34.5 if k % 5 else ly - 36], "k", lw=0.8)
    ax.text(45, ly - 40, "50 mm", ha="center", fontsize=8)
    ax.text(W / 2, 8, "S30 gearbox crossmember - %s knee tube, R%g corners, %.0f mm wall. REAR = open side (flange tips only). Mark, cut, dress to the line." % (side, RO, B and 3), ha="center", fontsize=6, color="0.4")
    pdf.savefig(fig); fig.savefig(os.path.join(OUT, "knee_wrap_r%g_%s.png" % (RO, side)), dpi=110); plt.close(fig)
with PdfPages(os.path.join(OUT, "knee_wrap_templates_r%g.pdf" % RO)) as pdf:
    for sd in ("R", "L"): page(pdf, sd)
print("wrote", os.listdir(OUT))
