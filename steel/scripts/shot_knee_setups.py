# FreeCAD GUI screenshots of the right-knee setups (blank translucent grey, finished knee orange, toolpaths green/red): run with the FreeCAD GUI binary
#   /Applications/FreeCAD.app/Contents/MacOS/FreeCAD scripts/shot_knee_setups.py
import FreeCAD as App, FreeCADGui as Gui, os
HERE = os.path.dirname(os.path.abspath(__file__)); CAM = os.path.join(HERE, "..", "cam"); OUT = os.path.join(CAM, "images", "")
for s in (1, 2, 3, 4):
    d = App.openDocument(os.path.join(CAM, "knee_R_flat%d.FCStd" % s)); Gui.ActiveDocument = Gui.getDocument(d.Name)
    for o in d.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None: continue
        n = o.Name
        try:
            if n.startswith("Blank"): vo.Visibility = True; vo.ShapeColor = (0.75, 0.75, 0.8); vo.Transparency = 40
            elif n.startswith("Knee_"): vo.Visibility = True; vo.ShapeColor = (0.95, 0.55, 0.3); vo.Transparency = 0
            elif n.startswith(("Stock", "Region", "Clone", "Model")): vo.Visibility = False
        except Exception as e: print("vo", n, e)
    v = Gui.activeView()
    for nm, fn in (("iso", v.viewIsometric), ("top", v.viewTop)):
        fn(); v.fitAll(); v.saveImage(OUT + "_tmp_flat%d_%s.png" % (s, nm), 1600, 1100, "White")
    App.closeDocument(d.Name)
os._exit(0)
