# writes tpu_bush/tpu_bush_half.step/.stl (one half; print 4 per bracket): freecadcmd scripts/build_tpu_bush.py
import os, struct, sys
import FreeCAD as App, Part
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tpu_bush
from tpu_bush import half, HEAD_OD, INTERF, SLEEVE_FIT, SLEEVE_L, V
env = os.environ.get
LEN = float(env("CYL_LEN", 41.0)); BB = float(env("BUSH_BORE", 30.66)); SO = float(env("SLEEVE_OD", 16.0))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tpu_bush"); os.makedirs(R, exist_ok=True)
sh, H, S = half(LEN, BB, SO)
t = App.newDocument("t"); o = t.addObject("Part::Feature", "tpu_bush_half"); o.Shape = sh; Part.export([o], os.path.join(R, "tpu_bush_half.step"))
vs, fs = sh.tessellate(0.05)
with open(os.path.join(R, "tpu_bush_half.stl"), "wb") as fh:
    fh.write(b"tpu bush half".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
    for a_, b_, c_ in fs:
        nn = (vs[b_] - vs[a_]).cross(vs[c_] - vs[a_])
        if nn.Length > 0: nn.normalize()
        fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a_], *vs[b_], *vs[c_], 0))
bb = sh.BoundBox
print("TPU bush half: head OD %.1f x %.2f, shank OD %.2f x %.2f, bore %.2f, total %.2f long, valid %s, volume %.0f mm3 (print head down, 4 off)" % (HEAD_OD, H, BB + INTERF, S, SO - SLEEVE_FIT, bb.ZLength, sh.isValid(), sh.Volume))
print("stack per end: 2 x %.2f head + 2 x %.2f shank = %.2f vs sleeve %.1f (cylinder %.1f)" % (H, S, 2 * H + 2 * S, SLEEVE_L, LEN))

# steel sleeve (kept from the original bush) and the finished stack of 2 TPU halves + sleeve, axis = Z, for looks / fit checks
SID = float(env("SLEEVE_ID", 12.9))
slv = Part.makeCylinder(SO / 2, SLEEVE_L, V(0, 0, 0), V(0, 0, 1)).cut(Part.makeCylinder(SID / 2, SLEEVE_L + 2, V(0, 0, -1), V(0, 0, 1)))
def save(shape, name):
    d = App.newDocument("t_" + name); ob = d.addObject("Part::Feature", name); ob.Shape = shape; Part.export([ob], os.path.join(R, name + ".step"))
    vs, fs = shape.tessellate(0.05)
    with open(os.path.join(R, name + ".stl"), "wb") as fh:
        fh.write(name.encode().ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a_, b_, c_ in fs:
            nn = (vs[b_] - vs[a_]).cross(vs[c_] - vs[a_])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a_], *vs[b_], *vs[c_], 0))
save(slv, "steel_sleeve")
mid = SLEEVE_L / 2                                                              # stack centred on the sleeve: halves meet at z = mid
h1 = sh.copy(); h1.Placement = App.Placement(V(0, 0, mid - H - S), App.Rotation())     # head at the bottom, shank up, ends SHANK_GAP/2 short of the middle
h2 = sh.copy(); h2.Placement = App.Placement(V(0, 0, mid + H + S), App.Rotation(V(1, 0, 0), 180))
stack = Part.makeCompound([slv, h1, h2]); save(stack, "bush_stack")
print("steel sleeve: OD %.1f, ID %.2f, length %.1f (valid %s, %.0f mm3); stack bbox z %.2f..%.2f" % (SO, SID, SLEEVE_L, slv.isValid(), slv.Volume, stack.BoundBox.ZMin, stack.BoundBox.ZMax))
