# Reference model of the ORIGINAL transmission-mount bush assembly (owner-measured), for comparison with the replacement. Not used by the build.
#   cylinder (crossmember end, steel)   44.05 long, OD 38.0, ID 34.0
#   press-in steel shell                OD 33.4, ID 30.23   (length ASSUMED = cylinder length)
#   hourglass rubber                    bonded between shell ID and sleeve OD; the waist is ILLUSTRATIVE (WAIST env), the real profile is not measured
#   steel sleeve                        59.2 long, OD 15.94, ID 12.6
# Axis = Z, everything centred on z = 0.   Run: freecadcmd scripts/build_original_bush.py
import os, FreeCAD as App, Part
V = App.Vector; env = os.environ.get
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "original_bush"); os.makedirs(OUT, exist_ok=True)
CYL_L, CYL_OD, CYL_ID = 44.05, 38.0, 34.0
SH_L = float(env("SHELL_L", CYL_L)); SH_OD, SH_ID = 33.4, 30.23
SL_L, SL_OD, SL_ID = 59.2, 15.94, 12.6
WAIST = float(env("WAIST", 12.0))                                                      # outer radius of the rubber at mid-length (illustrative hourglass)
def tube(L, od, idd): return Part.makeCylinder(od / 2, L, V(0, 0, -L / 2), V(0, 0, 1)).cut(Part.makeCylinder(idd / 2, L + 2, V(0, 0, -L / 2 - 1), V(0, 0, 1)))
cyl, shell, sleeve = tube(CYL_L, CYL_OD, CYL_ID), tube(SH_L, SH_OD, SH_ID), tube(SL_L, SL_OD, SL_ID)
r0, r1, h = SL_OD / 2, SH_ID / 2, SH_L / 2                                              # rubber: inner = sleeve OD, outer = shell ID at both ends, narrowing to WAIST at mid-length
w = Part.Wire([Part.makeLine(V(r0, 0, -h), V(r1, 0, -h)), Part.Arc(V(r1, 0, -h), V(WAIST, 0, 0), V(r1, 0, h)).toShape(), Part.makeLine(V(r1, 0, h), V(r0, 0, h)), Part.makeLine(V(r0, 0, h), V(r0, 0, -h))])
rubber = Part.Face(w).revolve(V(0, 0, 0), V(0, 0, 1), 360)
parts = {"cylinder_steel": cyl, "shell_steel": shell, "rubber_hourglass": rubber, "sleeve_steel": sleeve}
for n, s in parts.items():
    print("%-17s volume %8.0f mm3 valid %s" % (n, s.Volume, s.isValid()))
    d = App.newDocument(n); o = d.addObject("Part::Feature", n); o.Shape = s; Part.export([o], os.path.join(OUT, n + ".step"))
    vs, fs = s.tessellate(0.05); import struct
    with open(os.path.join(OUT, n + ".stl"), "wb") as fh:
        fh.write(b"ref".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a_, b_, c_ in fs:
            nn = (vs[b_] - vs[a_]).cross(vs[c_] - vs[a_]); nn.normalize() if nn.Length > 0 else None
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a_], *vs[b_], *vs[c_], 0))
    App.closeDocument(d.Name)
d = App.newDocument("original_bush")
for n, s in parts.items(): d.addObject("Part::Feature", n).Shape = s
d.recompute(); d.saveAs(os.path.join(OUT, "original_bush.FCStd"))
Part.export(list(d.Objects), os.path.join(OUT, "original_bush_assembly.step"))
print("clearances: cylinder ID %.2f vs shell OD %.2f = %.2f mm radial gap/ %.2f mm diametral; rubber inner %.2f = sleeve OD %.2f; sleeve sticks out %.2f mm each side of the cylinder" % (CYL_ID, SH_OD, (CYL_ID - SH_OD) / 2, CYL_ID - SH_OD, 2 * r0, SL_OD, (SL_L - CYL_L) / 2))
