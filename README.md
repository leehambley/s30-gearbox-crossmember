# S30 gearbox crossmember (Nissan FS5W71B / FS5W71C 5-speed)

A home-buildable replacement gearbox crossmember for a **Datsun 240Z/260Z/280Z (S30) chassis**, for fitting the common **Nissan FS5W71B / FS5W71C 5-speed** (the S13-era 240SX / 200SX family box) in place of the original. Built from 40×40×3 box tube, two bored end cylinders and nothing else: cut, mitre, weld, drill.

![flyaround](render/flyaround.gif)

*Rendered with Blender (Cycles). The orange pulse is the poly-bush stand-in; it is not part of the steel.* MP4: [`render/flyaround.mp4`](render/flyaround.mp4).

![profile views](render/profile_views.png)
![overview](render/box_bracket_overview.png)

## What this is, and where it came from

The original part (a rolled-end pressed-steel channel) was 3D scanned (Revopoint, one-sided surface scan), measured, and remodelled as a rough CAD of the original. The replacement keeps the original's **top seat profile** (where the rubber isolator sits) and its **end-cylinder mounting geometry**, but moves the **central mounting hole 35 mm rearwards** (rear = −Y in the part frame) so the box lands where the S13-pattern gearbox mount needs it, and swaps the sheet channel for something you can weld up at home.

> **Status: untested design.** Dimensions come from a rough scan plus owner measurements. Nothing here has been built, fitted or stress-checked. Check every dimension against your own gearbox, mount and car before cutting steel. No warranty, no safety claims. It carries a drivetrain load.

### Gearbox notes
The gearbox family is the Nissan **FS5W71B** and **FS5W71C** 5-speed manuals. These were fitted to S13-era (200SX/240SX/180SX/Silvia) cars and are a long-standing swap into S30 Zs. Points collected from owner threads (anecdotal; verify for your own box):
- the 71B and 71C differ in internals and ratios; owners report the **71C needs bellhousing modification** to mate to an L-series engine while the 71B does not, and that the 71B/F4W71B bellhousings are identical;
- one report puts the RB20 FS5W71C about 2" shorter than the 240SX box;
- a 71B case is reported to be swappable onto a 71C.

Sources: [Classic Z Car Club: 240SX FS5W71C into 280Z](https://www.classiczcars.com/topic/49659-90-240sx-fs5w71c-swap-into-75-280z), [HybridZ: bellhousing modifications FS5W71B](https://forums.hybridz.org/topic/69554-gearbox-bellhousing-modifications-fs5w71b), [HybridZ: FS5W71B swap into a 73](https://forums.hybridz.org/topic/128964-fs5w71b-swap-into-a-73-questions), [zhome: Putting a 240SX 5-speed in a 240Z](https://www.zhome.com/ZCMnL/tech/240SX5spd/transmission.htm). The exact box fitted to your car, and its mount pattern, is yours to confirm. The part here is dimensioned to the *scanned original* crossmember, not to a gearbox drawing.

## Design (current)

- **Frame:** origin at the central hole centre, +Z is the hole axis (seat face up), X is the long axis, Y is front–rear (end-cylinder axes run along Y). Rear = −Y.
- **Seat tube:** 40×40×3 box tube, R6 outer corners (R3 inner), both ends compound-mitred. Straight seat section ≥ 170 mm so the rubber isolator sits on a flat. Seat face at z = 0, **bore axes 21 mm above it** (owner-measured).
- **Central hole:** Ø10.9, through both faces, exactly **35.0 mm rearward** of the cylinder mid-plane.
- **Knee tubes ×2:** same tube, mitred to the seat tube (~55° turn: ~44° in plan, ~36° rise), cut out around the end cylinder, then relieved with an R34 × 70 mm round clearance coaxial with each bore, outside both cylinder faces (for the plates / bolt / tool access).
- **End cylinders ×2:** Ø39.2 × 42 long at x = ±124.5, bored **Ø34.1** for the poly bush (owner-measured; sleeve ID Ø12.65). Sit between two steel plates perpendicular to the tunnel.
- **Drain / access slot:** 130 × 26 stadium slot through the **bottom** wall of the seat tube only, centred on the hole (opposite the mounting nut). Open tube ends are intentional (cavity wax).
- **Symmetric** left/right by construction (the scan was not: ~1–3 mm side to side).
- One valid solid when assembled; ≈1.0 kg of steel.

## Files

| Path | What |
|---|---|
| `box_bracket.step` / `.stl` / `.FCStd` | Assembled bracket. The `.FCStd` also holds each part twice: `Assy_*` (assembled) and `CAM_*` (laid flat for machining), plus `PolyBush_*`/`Sleeve_*` render stand-ins |
| `parts/*.step`, `parts/parts_list.txt` | One solid per part for stock cutting and CAM: `seat_tube`, `knee_tube_R/L`, `bush_cylinder_R/L`. Min corner at origin; stock sizes listed (+2 mm/side) |
| `cut_list.txt` | Seat-tube mitre angles and edge lengths. The knee-tube lines are the mitred prism lengths *before* the cylinder cutout and clearance, so treat them as stock lengths |
| `cam/` | FreeCAD CAM jobs (flat in a vice, 4 setups per knee) and sample G-code for the knee tubes, see [CAM and fixturing](#cam-and-fixturing-for-the-knee-tubes) |
| `templates/` | A4 paper wrap templates for the two knee tubes (PDF + PNG), see [Paper wrap templates](#paper-wrap-templates-knee-tubes) |
| `fixture_left/centre/right.step/.stl`, `fixture.FCStd` | 3D-printable welding/tack fixture in 3 dowelled sections, see [Welding fixture](#welding-fixture-3d-printed) |
| `gearbox_bracket_original.step/.stl`, `gearbox_bracket_modified.*`, `gearbox_bracket.FCStd` | Earlier work: rough model of the scanned *original* sheet part, and a version with the hole moved |
| `scripts/` | Everything is generated: `build_box_bracket.py` (bracket, parts, STL/STEP/FCStd), `build_fixture.py`, `build_bracket.py` (original), `build_channel_bracket.py` (earlier channel variant), `verify.py` and the scan-derived inputs (`data.json`, `frame.json`, `holes.json`, `scan_sample.npy`) |
| `render/` | Flyaround (GIF/MP4), profile views, overview, fixture render |
| `docs/DEV_NOTES.md` | Running log of the design iterations and decisions |

The raw scan is not included.

## Paper wrap templates (knee tubes)

![Knee tube R wrap template](templates/knee_wrap_r6_R.png)

Two sets, for **R6** (`templates/knee_wrap_templates_r6.pdf`) and **R8** (`knee_wrap_templates_r8.pdf`) outer corners. Each PDF is A4, **print at 100 %**: page 1 right knee, page 2 left knee (the mirror image); PNGs are `knee_wrap_r6_R/L.png` and `knee_wrap_r8_R/L.png`. Use the set that matches your tube's corner radius; the flat parts and cut positions barely differ, but the R8 strip is 146.3 mm round instead of 149.7. Each page is the outer surface of the 40 x 40 x 3 tube unrolled flat (149.7 mm round for R6, 146.3 mm for R8), plus 8 mm repeat each side for the seam.

- Start from a square-cut piece of stock at least **75 mm** long. Wrap the paper printed side out, black end edge on the square end, seam on the bottom flat, tape it.
- Mark through the paper (or scribe along the lines): **red** = mitre to the seat tube, **blue** = R19.6 cut-out around the end cylinder, **green** = R34 round clearance, hatched = waste. Dashed lines are the corner tangents, to check the wrap has not twisted.
- The mitre plane and the cylinder cuts are not perpendicular to the tube wall, so the lines are only the outer-surface edge: cut the mitre in its plane and the two circular cuts parallel to the bore (Y), then dress to the line.
- Check the lengths against `cut_list.txt`: at the sharp corners the mitre is 47.2 / 61.6 / 62.1 / 76.4 mm from the end plane, and the template reproduces those (checked in the script).
- Regenerate: `python3 scripts/build_wrap_templates.py` (R6) or `ROUND_OUT=8 python3 scripts/build_wrap_templates.py` (needs only numpy and matplotlib). The 3D model and fixture are still built for R6; only the templates change with the radius. It follows `ROUND_OUT`, `ACC_R`, `HOLE_SHIFT`, etc.

## CAM and fixturing for the knee tubes

`cam/` has FreeCAD CAM (Path) jobs for both knee tubes: a square-cut tube milled flat in a normal vice, rolled 90° between 4 setups, with vertical-wall Pocket ops through the top wall, plus sample G-code and plan views. The tool controllers are placeholders. See [cam/README.md](cam/README.md) for the setup sheet, work offsets and limits (nothing machine-proven).

![Knee tube CAM setups: four flat setups, right knee](cam/images/flat_sheet.png)

## Welding fixture (3D printed)

![Fixture with the bracket in place](render/fixture_with_bracket.png)

Holds the tubes and cylinders in position for tacking. The bracket sits seat-face up. Built from the same geometry as the bracket (rebuilt together; run `build_fixture.py` after `build_box_bracket.py`).

| | |
|---|---|
| Files | `fixture_left.stl`, `fixture_centre.stl`, `fixture_right.stl` (+ `.step`, `fixture.FCStd`) |
| Sections | 3: left (x -152..-50), centre (-50..50), right (50..152); left and right are mirror images |
| Size per section | left/right **102 x 114 x 84 mm**, centre **100 x 114 x 62 mm** (X x Y x Z) |
| Assembled | about 304 x 114 x 84 mm |
| Minimum printer | **110 x 120 mm bed, 90 mm Z height**; fits a 220 x 220 x 250 machine with plenty of room |
| Material volume | left/right 226 cm³ each, centre 97 cm³ (549 cm³ total). Solid, no internal voids; at 15-20 % infill roughly 150-200 g of PLA |
| Orientation | Print as modelled: flat 8 mm base on the bed, no rotation |
| Supports | **None.** Cylinders sit in printed half-round saddles (no bore stubs), and the cradles are swept upwards so nothing floats above a part. Checked layer by layer: no overhang beyond a 45° / 0.8 mm step, apart from 3 mm stair-step treads (7-9 mm² each) under the knee tubes |
| Cradles | Cut from the real tube and cylinder shapes grown by **0.4 mm** (`CLR`) so the parts drop in without force |
| Cylinders | Located axially by two 10 mm uprights 42.6 mm apart and radially by the saddle; the bush bore is not used (so `BORE` no longer matters) |
| Seat hole | Ø10.4 pin on a Ø22 boss locates the Ø10.9 hole through the top wall (the pin passes through the bottom slot) |
| Joints | Horizontal Ø4.2 x 14 mm sockets, two per joint face (y = -40 and +15, 4 mm above the bed). Use four 4 mm pins about 26 mm long (cut-off 4 mm rod or bolts) |

Known issue: the fixture overlaps the bracket by about 22 mm³ in total at the mitre faces (a sliver of a few tenths of a mm). Ignore it or scrape it; it does not affect fit.

## Rebuild

Needs [FreeCAD](https://www.freecad.org) (headless `freecadcmd`) and numpy.

```bash
freecadcmd scripts/build_box_bracket.py     # bracket, parts/, STEP/STL/FCStd, cut_list
freecadcmd scripts/build_fixture.py         # welding fixture (run after the bracket)
```

Useful environment variables for `build_box_bracket.py`: `HOLE_SHIFT` (35), `BOX` (40), `WALL` (3), `ROUND_OUT` (6), `ZC` (21), `BUSH_BORE` (34.1), `ACC_R` (34), `ACC_D` (70), `POCKET_L` (130), `POCKET_W` (26), `STRAIGHT` (170), `FLOOR` (0). For the fixture: `CLR`.

## Assumptions to check
- Seat-tube corner radius R6 is a typical value for 40×40×3, not measured on your stock.
- Sleeve OD (16 mm) and length in the render stand-ins are assumed.
- The 35 mm shift is measured from the cylinder mid-plane. The scan's original hole sat ≈1.2 mm behind that plane, so relative to the *original hole* the move is ≈36.2 mm; set `HOLE_SHIFT=36.2` if you want 35 mm from the original hole.
- No fatigue, weld or crash analysis has been done.

## Licence
No licence has been chosen. Until one is added, all rights are reserved by the author.
