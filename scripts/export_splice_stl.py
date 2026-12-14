# writes splice_blocks.stl (all four splice blocks) from box_bracket.FCStd for renders: freecadcmd scripts/export_splice_stl.py
import FreeCAD as App, Part, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); d = App.openDocument(os.path.join(R, "box_bracket.FCStd"))
sh = Part.makeCompound([o.Shape for o in d.Objects if o.Name.startswith("Splice_")]); Part.export([d.addObject("Part::Feature", "S")], os.path.join(R, "splice_blocks.stl")) if False else None
import Mesh; m = Mesh.Mesh(); import MeshPart; m = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.1, AngularDeflection=0.2); m.write(os.path.join(R, "splice_blocks.stl"))
