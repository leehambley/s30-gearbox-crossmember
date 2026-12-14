# Gearbox bracket: rough CAD from scan

Source: `Mesh 1213_1.ply` (Revopoint, one-sided surface scan) + ScanRuler fits (2 cylinders r19.8 / r19.3 = the rolled end hooks, 3 planes, 1 circle).
The part is a pressed-sheet channel ~285 x 85 x 80 mm with a rolled hook at each end.

## Files
| File | What |
|---|---|
| `gearbox_bracket.FCStd` | FreeCAD doc. `Params` spreadsheet (`hole_shift`, `dir_x/y/z`, `central_hole_dia`) drives `Bracket_Modified`; `Bracket_Original` and `Blank_NoHoles` also in tree |
| `gearbox_bracket_original.step/.stl` | Rough model of the scanned part |
| `gearbox_bracket_modified.step/.stl` | Central hole moved 3 mm (default direction -Y), same top surface |
| `scripts/build_bracket.py` | Regenerates everything: `freecadcmd scripts/build_bracket.py` (env: `BRACKET_T`, `HOLE_SHIFT`, `HOLE_DIR="(0,-1,0)"`, `DEV=1` for scan deviation) |
| `scripts/verify.py` | Reads the STEPs back and probes the hole |

## Frame
Origin = centre of the central hole, +Z = hole axis (scanned face up), X = long axis. Scan -> part: `p = R (v - c) + t`
with R rows `-0.995824 0.063678 0.065413; 0.006851 -0.662391 0.749127; 0.091032 0.746447 0.659189`, c = [8.3723, -78.5619, -250.7721], t = [-3.7574, 1.8515, -3.1078] (also `scripts/frame.json`).

## How it was built
* 26 cross-sections (every 8 mm, x = -100..100) cut from the scan, gaps bridged (holes/damage), smoothed, lofted as closed profiles (top = scan face, material 2.6 mm behind it).
* Hooks: cylinder-shell arcs (axis ~Y, r 19.8 / 19.4, ~150 deg, 42 mm long) from the fitted cylinders, fused to the body.
* Six clean ~12 mm holes cut along their fitted axes. Small/ragged scan holes (r < 3 mm, the ragged r8.5 one near x=47) are not modelled.

## Accuracy
Scan-to-model skin distance (500 random scan points): |x| < 60 mm mean 0.09 / max 0.66 mm; |x| < 100 mm mean 0.18 / p90 0.43 mm. Worst near the ends (x beyond ~76 mm) where the scan is damaged: wrinkled, treat as +-3 mm.

## Assumptions to check
* Sheet thickness 2.6 mm is measured (owner), set via `BRACKET_T`; a one-sided scan has no thickness.
* The scanned face is treated as the functional "top" (isolator side) and kept exact; thickness goes behind it.
* "Back" = along the hook cylinder axes, which run front-to-back on the car (confirmed by owner). In the part frame that is the Y axis; confirmed -Y = rear (owner: tall wall faces front). Flip `dir_y` in `Params` (or `HOLE_DIR`) if wrong.

## Box-tube bracket (40x40x3, hole moved 35 mm rearwards)  <- current design
`scripts/build_box_bracket.py` -> `box_bracket.FCStd/.step/.stl`, render `render/box_bracket_overview.png`. (`scripts/build_channel_bracket.py` is the earlier 2.6 mm C-channel variant; rerun it if wanted.)
* 1 piece of 40x40x3 tube + 2 solid end blocks + 2 end cylinders (OD 39.2 x 42 long, bored 34.1 mm for the poly bush, axis // Y at x = +-124.5, y = 1.2, 21 mm above the seat face, owner-measured). Tube top face = seat face (z = 0); 10.9 mm hole through both faces at y = -35 (rear = -Y).
* Clearance: in the scan the skirt floor under the cylinders is z = -3.6 mm (5 mm below the cylinder bottom at 1.4, 24.6 below the axis), from |x| ~ 107 outwards. The model keeps all material above z = -3.6 beyond |x| = 104.9 (`CLEAR_Z`): the solid end blocks rise ~36 deg (plan ~45 deg) to meet the cylinders, then are cut off flat at z = -3.6.
* Hole offset: the seat hole is exactly 35.0 mm rearwards (-Y) of the cylinder mid-plane (hole y = -33.8, cylinder mid-plane y = 1.2). The scan's original hole sat ~1.2 mm behind that mid-plane, so this is ~36.2 mm from the original hole position.
* Straight seat tube centred, 170 mm between mitre centres; compound mitre joints. Full cut list (rebuilt each run): `cut_list.txt`.
* No blanking/cap plates anywhere: the only hollow tube is the seat tube, and its mitred ends butt against the solid end blocks. Not stress-checked.

## 3D-printable fixture
`scripts/build_fixture.py` (run after `build_box_bracket.py`; env `BORE=16`, `CLR=0.4`) -> `fixture_left/centre/right.step/.stl`, `fixture.FCStd`, `render/fixture_with_bracket.png`.
* 3 sections (each fits a ~220 mm bed: 102x98x95 / 100x98x64 / 102x98x95 mm) joined by 5 mm dowels (4 sockets per joint, 14 mm deep, in the section end faces). Left and right are mirror images, print in place (flat base down).
* Cradles are cut from the actual tube/cylinder shapes plus 0.4 mm clearance, so the mitred seat tube and knees drop in and locate themselves. A 10.4 mm pin + boss locates the 10.9 mm seat hole.
* Cylinders sit between two uprights (42.6 mm gap) and are located by bore stubs of (BORE - 0.5) mm, 15 mm long. BORE = 34.1 mm (poly-bush bore, owner-measured; stubs are 33.6 mm). Change `BORE` and re-run if it changes, then reprint only left/right.
* Not test-printed. Overlap with the bracket is 0 mm3.

## Poly bush (owner data)
End cylinders are bored 34.1 mm through (wall 2.55 mm, same as the original rolled hooks). Bolt hole in the bush sleeve: 12.65 mm. `bush_standins.stl` / `PolyBush_*`, `Sleeve_*` in `box_bracket.FCStd` are rendering stand-ins only (sleeve OD 16 mm and sleeve length 46 mm are ASSUMED, not measured).

## Separate parts for stock cutting / CAM
`parts/*.step` (one solid each, laid flat with min corner at origin) and `parts/parts_list.txt` (bounding boxes, suggested stock +2 mm/side). Also in `box_bracket.FCStd` as `Assy_*` (assembled position) and `CAM_*` (machining orientation). Rebuilt by `scripts/build_box_bracket.py`.
* `seat_tube` x1: 40x40x3 box tube, 211.8 long overall, both ends compound-mitred, 10.9 mm hole through both walls.
* `knee_block_R`/`_L` x1 each: SOLID block (mill from ~82 x 52 x 50 bar), mitred to the seat tube, flat underside at z=-3.6, clipped to the cylinder's front/rear faces (nothing outside the faces past the seat-tube end, so plates/bolts/tools have clearance) and trimmed at the cylinder's outer edge. ACC_R=32 sets where the clip starts relative to the bore.
* `bush_cylinder_R`/`_L`: 39.2 OD x 42 long, 34.1 bore.
Sum of part volumes equals the assembly (24 mm3 difference). Parts overlap each other by 0 mm3 (checked in the build).

## Update: rounded tube, trimmed ends, refined fixture
* Box tube now has real rounded corners: outer R6 (2 x wall), inner R3 (`ROUND_OUT`). Flat seat face is therefore 28 mm wide, not 40.
* Knee blocks end in a straight vertical face through the bore axis (x = +-124.5) and are clipped to the cylinder's 42 mm front/rear width past the seat-tube end.
* Fixture: cradle cutters are now built from the same geometry grown by 0.4 mm (`pieces_clr.brep`), uprights 12 mm thick with triangular gussets, base 134 mm deep with underside lightening pockets (4 mm floor kept). Sections are 102 x 134 x 96 / 100 x 134 x 64 mm. A sub-mm overlap sliver (0.27 cm3 per side) remains at the two mitre planes only.

## Update: floor trim removed
Owner: nothing below matters, so the flat trim at z = -3.6 (which left plate-like flat tabs under the cylinders, i.e. what looked like blanking plates) is OFF by default (`FLOOR=0`). The end blocks are now plain sloped solids ending in the straight face at x = +-124.5. `FLOOR=1` restores the old trim.

## Update: round access clearance restored
The end blocks are cut with the R32 cylindrical clearance (coaxial with each bore, 70 mm deep outside both end faces; `ACC_R`, `ACC_D`), not a flat slab: the flat slab left a vertical step face at x = 105.4. Seat face (z = 0) is 21 mm below the bore axes (z = 21), by design.

## Update: knee = hollow tube again (supersedes the solid-block and floor/slab notes above)
Each knee is a piece of 40x40x3 R6 tube, mitred to the crossmember, cut out around the cylinder (cylinder volume subtracted, cylinder fused back, then bored 34.1), then cleared with an R34 x 70 mm round cylinder coaxial with the bore outside both cylinder faces (`ACC_R`, `ACC_D`). No vertical trim face, no floor trim, no cap plates, no solid blocks. Parts: `seat_tube`, `knee_tube_R/L`, `bush_cylinder_R/L` (`parts/`). `cut_list.txt` has the seat-tube mitre cuts; the knee tubes are cut from the same stock and mitred the same way.

## Update: drainage / access pocket
Stadium slot 130 x 26 mm (full-radius ends, `POCKET_L`, `POCKET_W`) through the BOTTOM wall of the seat tube only, centred on the mounting hole (y = -33.8), opposite the nut. Top wall (seat face) untouched. Open tube ends are intentional (cavity wax). Seat tube now 67.8 cm3; bracket 1.00 kg.

## Update: aluminium C-channel variant (branch alu-channel)
Seat and knee tubes are 40x40x3 aluminium C-channel with sharp corners (web on top as the seat face, open side down); end cylinders are 35 x 3 mm round tube (bore 29, poly bushes turned down to fit). `PROFILE=channel` is the default in `build_box_bracket.py` (`PROFILE=box` gives the old closed steel tube). No drain slot (open underneath). A 650 mm3 loose flange fragment beyond each cylinder is dropped from the knee. CAM: 3 flat setups per knee (web up, flange up, flange up), the open side is never rolled up; plug fills the U cavity. Wrap templates regenerated with ROUND_OUT=0 (open BOTTOM strip). Renders in `render/` were not regenerated.

## Update: channel rotated (ORIENT=web_front)
The channel now has the web on the front (+Y), the top flange as the seat face and the open side to the rear, so three faces carry load and the rear face that did nothing on the knees is gone (knee Y span 65.8 -> 49.6 mm, no loose fragment). CAM: rolls 0 / 90 / 180 for the right knee, 0 / 270 / 180 for the left (mirrored). `ORIENT=web_top` keeps the previous layout.
