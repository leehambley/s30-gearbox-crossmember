# Tidy the knee CAM document: sane labels, one note per Job. Labels only, nothing is moved or recomputed.
# Run: freecadcmd tidy_knee_job.py   (env IN = generated .FCStd, OUT = tidy copy to write)
import os, FreeCAD as App
IN = os.environ["IN"]; OUT = os.environ["OUT"]
doc = App.openDocument(IN)
JOBS = {1: ("Setup 1 - LEFT flange up", "Roll the part so the flange on the LEFT of the vice faces up (after the web cut). Faced end at the front."),
        2: ("Setup 2 - WEB up (cut first)", "Web (the wall joining the two flanges) faces up. Faced end at the front."),
        3: ("Setup 3 - RIGHT flange up", "Roll so the flange on the RIGHT of the vice faces up. Faced end at the front.")}
FRAME = " G54: X0 = the -X edge of the bar, Y0 = the faced end, Z0 = the top face being cut."
side = "L"
def setlabel(o, text):
    if o is not None: o.Label = text
for k, (title, note) in JOBS.items():
    job = doc.getObject("Job_%s_S%d" % (side, k)); p = "S%d " % k
    job.Label = title; job.Label2 = note + FRAME
    setlabel(job.Operations, p + "Operations"); setlabel(job.Model, p + "Model"); setlabel(job.Tools, p + "Tools")
    try: setlabel(job.Fixtures if hasattr(job.Fixtures, "Label") else None, p + "Fixtures")
    except Exception: pass
    setlabel(doc.getObject("Workplanes" + ("" if k == 1 else "%03d" % (k - 1))), p + "Workplanes")
    setlabel(job.SetupSheet, p + "Setup sheet")
    setlabel(job.Stock, p + "Stock (channel + plug)")
    setlabel(doc.getObject("Blank_%s_S%d" % (side, k)), p + "Stock source")
    setlabel(doc.getObject("Final_%s_S%d" % (side, k)), p + "Finished part source")
    model = list(job.Model.Group)
    setlabel(model[0], p + "Stock (clone)"); setlabel(model[1], p + "Finished part (clone)")
    j = 1
    while doc.getObject("Region_%s_S%d_%d" % (side, k, j)):
        setlabel(doc.getObject("Region_%s_S%d_%d" % (side, k, j)), p + "Cut region %d source" % j)
        setlabel(model[1 + j], p + "Cut region %d (clone)" % j)
        setlabel(doc.getObject("Slot_%s_S%d_%d" % (side, k, j)), p + "Profile - cut region %d" % j)
        j += 1
    for tc in job.Tools.Group:
        setlabel(tc, p + "T1 - 6 mm 3-flute endmill")
        sh = getattr(tc, "Tool", None)
        for o in tc.OutList:
            if o.TypeId == "Part::FeaturePython":
                setlabel(o, p + "Endmill (tool shape)")
                for b in o.OutList:
                    if b.TypeId == "PartDesign::Body": setlabel(b, p + "Endmill body")
doc.saveAs(OUT)
print("saved", OUT)
