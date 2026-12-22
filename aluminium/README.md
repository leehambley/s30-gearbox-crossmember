# S30 gearbox crossmember (Nissan FS5W71B / FS5W71C 5-speed)

A home-buildable replacement gearbox crossmember for a **Datsun 240Z/260Z/280Z (S30) chassis**, for fitting the common **Nissan FS5W71B / FS5W71C 5-speed** (the S13-era 240SX / 200SX family box) in place of the original. **This directory is the aluminium variant:** 40×40×3 mm aluminium C-channel with sharp corners (top flange is the isolator seat, web on the front (+Y) side, open to the rear) and two end cylinders made from 35 × 3 mm round tube. Cut, mitre, weld, drill. The steel box-tube design is in [`../steel/`](../steel/README.md). Back to the [overview](../README.md).

![flyaround](render/flyaround.gif)

*Rendered with Blender (Cycles). The orange pulse is the TPU-bush stand-in; it is not part of the aluminium.* MP4: [`render/flyaround.mp4`](render/flyaround.mp4).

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

## Design (current, aluminium channel)

- **Frame:** origin at the central hole centre, +Z is the hole axis (seat face up), X is the long axis, Y is front–rear (end-cylinder axes run along Y). Rear = −Y.
- **Seat tube:** 40×40×3 aluminium C-channel, **sharp corners (no radius)**, laid so the **top flange is the seat face**, the **web is on the front (+Y)** and the bottom flange closes the lower side, **open to the rear (-Y)**. That puts three faces (top flange, web, bottom flange) into the load path, and the open rear face is the one that did nothing on the knees. Both ends compound-mitred. Straight seat section ≥ 170 mm so the rubber isolator sits on a flat. Seat face (top of the top flange) at z = 0, **bore axes 21 mm above it** (owner-measured). Any radius or clearance on the top edges for the isolator is not modelled (to be added by the builder; there is a 3 mm flange, 40 mm wide, to take it from).
- **Central hole:** Ø10.9 through the **top (seat) flange only**, exactly **35.0 mm rearward** of the cylinder mid-plane. No hole in the bottom flange: the nut and bolt are placed through the open rear (`HOLE_BOTH=1` restores a through hole).
- **Isolator seat (60 mm wide mating part):** the isolator's pocket, taken from the scan, is 43.2 mm wide with a crowned roof that drops 1.1 / 1.7 / 3.3 / 4.5 mm at 14 / 17 / 19 / 20 mm from its centre, so a sharp 40 mm flange would sit 4.5 mm proud at its edges. Fix: the whole seat tube is pushed **5 mm to the rear** of the bolt hole (`SEAT_BACK`), so the web-side (front) corner sits 15 mm from the hole where the roof has dropped only 1.4 mm, and the free rear edge is **relieved**: over |x| < 75 mm the top flange behind 17 mm from the hole is cut away and the front corner is chamfered along the roof curve (`REL_L`, `REL_REAR`; `RELIEF=0` turns it off). The flange left under the isolator spans −17..+15 mm about the hole, with at least 1.4 mm of clearance to the pocket roof everywhere (`render/isolator_fit.png`). The bolt hole stays where it was. The isolator body must be at most 43.2 mm wide where it passes over the seat and the 60 mm overall width overhangs the tube.
- **Knee tubes ×2:** same channel, mitred to the seat tube (~59° turn: ~48° in plan, ~39° rise), cut out around the end cylinder, then relieved with an R34 × 70 mm round clearance coaxial with each bore, outside both cylinder faces (for the plates / bolt / tool access).
- **End cylinders ×2:** Ø35 × 3 mm round tube, **41 mm long** (env `CYL_LEN`; was 42; the knee end is 40.6 mm wide across the cylinder faces, so about 0.2 mm each side is all that is left), at x = ±124.5, **bore Ø29**. Bushing: 2 **TPU mushroom bushes** per end (see [TPU bushes](#tpu-bushes-printed)) around the original steel sleeve. Sit between two steel plates perpendicular to the tunnel.
- **No drain slot:** the channel is open to the rear.
- **Symmetric** left/right by construction (the scan was not: ~1–3 mm side to side).
- One valid solid when assembled; ≈0.31 kg of aluminium (plus 0.14 kg of splice blocks).

## Splice blocks and weak spots

**Splice:** at each mitre a pair of hollow aluminium blocks (36.7 × 33.8 mm outside, 3 mm wall, 30 mm deep each side of the mitre plane, mitred ends) slides into the U cavity of the seat tube and of the knee, so the joint is a nested lap rather than a butt weld. Tack, then weld through the flanges and web edges; the blocks are `parts/splice_*.step` (4 pieces, 0.14 kg in total). Mill from 40 × 43 mm bar or make them from offcut channel. Env: `SPLICE_L`, `SPLICE_WALL`.

![splice blocks](render/splice_blocks.png)

**Weak spots** (`scripts/analyse_problems.py`, section area along the knee, not an FE analysis):

![isolator fit: seat section against the pocket roof](render/isolator_fit.png)

![problem areas](render/problem_areas.png)

- The neck between the mitre and the end cylinder, where the R17.5 cut-out and the R34 relief meet, drops to about 150–180 mm² (about half of the 342 mm² full channel section). That is the weakest load path. Widening the R34 relief (`ACC_R`) did not change it, since the R17.5 cut-out sets it.
- Anything of the knee beyond x = 136 mm (6 mm short of the end cylinder's outer tangent, where the flanges only ran out to feather edges against the cylinder, about 1,180 mm³) is trimmed flat, so no flange sticks out past the cylinder towards the body (`KNEE_XTRIM`; purple line on the templates).
- **Knee-to-cylinder contact:** the knee end is raised so its underside sits at the cylinder's bottom tangent (`CLEAR_Z=3.5`, was -3.6 from the original's skirt floor). That lets the bottom flange reach the cylinder: weld contact is now about 473 mm² with 232 mm of weld edge (was 247 mm² / 141 mm, mostly on the seat-flange side). The knee end is then 56.8° off the seat tube (44.1° plan, 40.2° rise) and the end's top edge sits 1.3 mm below the cylinder top. Use `CLEAR_Z=-3.6` for the old shape.
- The convex-hull load-path trim is off by default (`KNEE_HULL_ZMAX`; with the raised knee end it only removed about 100 mm³ and left a saw-tooth outline).
- Spikes: true feather tips (below 12°) are clipped 6–20 mm in (`TIP_ANG`, `TIP_CUT`, `TIP_MAX`, `TIP_PASSES`; `TIP_CUT=0` disables). A second pass (`TIP2`, `TIP2_ANG`) clips the small spikes that only exist where the end cylinder is taken out of the knee (flange tips tangent to the cylinder, below 27°, short edges only) with a thin cutter in the plane of the flange, so nothing behind them is carved away. No corner below 28° is left in the final model (`render/problem_areas.png`).
- The mitre tip tapers to a feather edge over about 12 mm; the splice backs that up.

## Materials and shopping list

Sizes from `parts/parts_list.txt` and `cut_list.txt`. Stock and prices not checked: confirm each item on the shelf.

| Item | Size to buy | Needed |
|---|---|---|
| Aluminium C-channel (U-Profil), a weldable alloy (6060 / 6063) | **40 × 40 × 3 mm**, sharp corners, 1 m length | 218 mm seat tube plus 2 knee tubes at about 87 mm each (86.7 mm stock): about 392 mm plus saw kerf. One metre leaves about 600 mm for test cuts and a practice piece. |
| Aluminium round tube | **Ø35 × 3 mm**, about 100 mm piece | 2 end cylinders, each 41 mm long, bore Ø29 as supplied. Cut 2 × 45 mm (90 mm plus kerf), face to 41. |
| Round rod | **Ø4 mm**, 0.5 m | 4 welding-fixture pins, about 26 mm each |
| Filler | TIG or MIG filler for your alloy (e.g. 4043 / 5356) | Seat tube to knee tubes, knee tubes to end cylinders |

- **Section:** the model is a 40 × 40 mm channel with 3 mm web and 3 mm flanges and **no corner radius** (so the cavity is 37 mm deep from the open side and 34 mm between the flanges). Check your extrusion; an inner corner radius is ignored by the model and would foul the CAM plug.
- The two steel plates the cylinders sit between are not in this list (assumed to be the car's existing mount hardware).

## Files

| Path | What |
|---|---|
| `box_bracket.step` / `.stl` / `.FCStd` | Assembled bracket. The `.FCStd` also holds each part twice: `Assy_*` (assembled) and `CAM_*` (laid flat for machining), plus `PolyBush_*`/`Sleeve_*` render stand-ins |
| `tpu_bush/tpu_bush_half.step` / `.stl` | One TPU mushroom bush half (print 4), see [TPU bushes](#tpu-bushes-printed) |
| `tpu_bush/steel_sleeve.*`, `bush_stack.*` | The steel sleeve (kept from the original bush) and the sleeve + 2 halves stack, for looks |
| `final/knee_R_assembled.step`, `knee_L_assembled.step` | The finished knee (one solid, 16,234 mm³) in its position in the assembled bracket; `final/knee_*_flat_cam.step` is the same knee laid flat in the machining orientation (copies of `parts/knee_tube_*.step`) |
| `parts/*.step`, `parts/parts_list.txt` | One solid per part for stock cutting and CAM: `seat_tube`, `knee_tube_R/L`, `bush_cylinder_R/L`. Min corner at origin; stock sizes listed (+2 mm/side) |
| `parts/splice_*.step` | Internal splice blocks (2 per joint) |
| `cut_list.txt` | Seat-tube mitre angles and edge lengths. The knee-tube lines are the mitred prism lengths *before* the cylinder cutout and clearance, so treat them as stock lengths |
| `cam/` | FreeCAD CAM jobs (flat in a vice, one Job per setup, one program per part), sample G-code, support plug and plan views for the knee tubes, see [CAM and fixturing](#cam-and-fixturing-for-the-knee-tubes) |
| `templates/` | A4 paper wrap templates for the two knee tubes (PDF + PNG), see [Paper wrap templates](#paper-wrap-templates-knee-tubes) |
| `fixture_left/centre/right.step/.stl`, `fixture.FCStd` | 3D-printable welding/tack fixture in 3 dowelled sections, see [Welding fixture](#welding-fixture-3d-printed) |
| `gearbox_bracket_original.step/.stl`, `gearbox_bracket_modified.*`, `gearbox_bracket.FCStd` | Earlier work: rough model of the scanned *original* sheet part, and a version with the hole moved |
| `scripts/` | Everything is generated: `build_box_bracket.py` (bracket, parts, STL/STEP/FCStd), `build_fixture.py`, `build_bracket.py` (original), `build_channel_bracket.py` (earlier channel variant), `verify.py` and the scan-derived inputs (`data.json`, `frame.json`, `holes.json`, `scan_sample.npy`) |
| `render/` | Flyaround (GIF/MP4), profile views, overview, fixture render |
| `docs/DEV_NOTES.md` | Running log of the design iterations and decisions |

The raw scan is not included.

## Paper wrap templates (knee tubes)

![Knee tube R wrap template](templates/knee_wrap_r0_R.png)

`templates/knee_wrap_templates_r0.pdf` (A4, **print at 100 %**): page 1 right knee, page 2 left knee (the mirror image); PNGs are `knee_wrap_r0_R/L.png` (the `r0` is the corner radius: sharp). Each page is the outer surface of the 40 × 40 × 3 channel unrolled flat, plus 8 mm repeat each side for the seam. The REAR strip is the open side: only the 3 mm flange tips are material there, so the paper bridges the opening.

- Start from a square-cut piece of stock at least **85 mm** long (the bottom of the template page shows it). Wrap the paper printed side out, black end edge on the square end, tape it.
- Mark through the paper (or scribe along the lines): **red** = mitre to the seat tube, **blue** = R17.5 cut-out around the end cylinder, **green** = R34 round clearance, hatched = waste. Dashed lines are the corner lines (sharp corners now), to check the wrap has not twisted.
- The mitre plane and the cylinder cuts are not perpendicular to the wall, so the lines are only the outer-surface edge: cut the mitre in its plane and the two circular cuts parallel to the bore (Y), then dress to the line.
- Check the lengths against `cut_list.txt`: at the sharp corners the mitre is 53.0 / 68.3 / 69.4 / 84.7 mm from the end plane, and the template reproduces those (checked in the script).
- Regenerate: `python3 scripts/build_wrap_templates.py` (needs only numpy and matplotlib; follows `ROUND_OUT`, `TUBE_OD`, `ACC_R`, `HOLE_SHIFT`, etc.).

## CAM and fixturing for the knee tubes

FreeCAD CAM (Path) jobs for both knee tubes, in `cam/`: a square-cut channel milled flat in a normal vice and rolled between **3 setups**, with vertical-wall Pocket ops through the wall that is on top. Each part has **one document with one Job per setup** (each Job holds the channel in that setup's pose as its stock, with the earlier setups' cuts already taken out, so the FreeCAD simulation sees the right orientation) and is posted as **one program** with a stop (`M0`) before each roll. Tested with FreeCAD 26.3.

![Knee tube CAM setups: three flat setups, right knee](cam/images/flat_sheet.png)

Generated by `freecadcmd scripts/build_knee_cam.py` (plan views `python3 scripts/plot_knee_setups.py`, FreeCAD screenshots `scripts/shot_knee_setups.py`). **Not simulated on a machine.** The tool in the Job is a placeholder (**Ø6 mm 2-flute carbide**, S8000, F800 / plunge 250 mm/min = 0.05 mm per tooth, 1.75 mm step-down so the 3 mm wall is cut in two passes, 35 % step-over; env `TOOL_D`, `FLUTES`, `SPINDLE`, `FEED`, `PLUNGE`, `STEP_DOWN`, `STEPOVER`): set your real cutter in the Job's Tool Controller and re-post. The `.ngc` files are samples from the stock `linuxcnc` post (`export2`, machine file `cam/machines/VMC_3-axis.fcm`, which you can copy into your FreeCAD CAM machine library). If chips weld to the cutter in aluminium: use a polished or uncoated 2 flute (or a 1 flute) made for aluminium, keep the step-over low and the feed up (a rubbing cut, too small a chip, is what welds), blow the chips out with air rather than relying on spray, and keep the slots wider than the tool so chips are not re-cut.

### Stock and idea

Stock is a **square-cut 40 x 40 x 3 aluminium C-channel, 86.7 mm long**: the E end (the end that goes round the end cylinder) cut square at its final length, the mitre end carrying 2 mm extra beyond the furthest point of the mitre (`STOCK_EXTRA`). Nothing is pre-sawn to a mitre.

The Job's stock in each `.FCStd` is the real 40 × 40 × 3 mm C-channel section (0.5 mm radius on the four web/flange corners, inside and outside, env `STOCK_R`; the knee model itself keeps sharp corners; about 342 mm² × 86.7 mm long = 29,665 mm³), not its bounding box, so the simulation and the stock volume are authentic. The channel lies **flat along X** in a plain vice: 3-axis, vertical cutter, no wedges or tilting. The wall on top (3 mm) is cut through with vertical-wall ops (3.5 mm deep, 1.75 mm steps). Each region the wall has to lose is **slotted, not cleared**: a Profile op runs the tool round the inside of the region's outline, which cuts a 6 mm kerf along the knee edge and frees the offcut as one loose slab (Climb, CW round the offcut), instead of pocketing the whole area. For the 6 mm tool that is about 1.9 m of cutting per knee instead of 6.5 m (roughly 2.3 min against 8 min at F800, plus plunges); `CUT_MODE=pocket` clears whole regions instead, and any region too narrow for the tool to sit inside falls back to a pocket automatically. Then the channel is **rolled** so the next wall is on top. A channel has only three walls, so **3 setups per knee** (one Job per knee: `knee_R`, `knee_L`, work planes *Setup 1..3*); each covers both ends at once, the E-end cut-outs and the mitre end. The open rear side has no wall to cut, so it is never rolled up. The left knee is the right knee mirrored, so its web is on the other side of the tube frame and its rolls run the other way (0° / 270° / 180°); the setup order is the same.

| Setup | Roll (R knee) | Wall on top | Clamped across |
|---|---|---|---|
| 1 | 0° | top flange (the seat face) | the web's outer face and the open side (flange tips and plug) |
| 2 | 90° | web (front, +Y) | the top and bottom flange outer faces |
| 3 | 180° | bottom flange | the web's outer face and the open side (flange tips and plug) |

**G54** in every setup (the part is rolled and re-clamped each time, so a stored zero would be wrong): X0 = the square end face (the channel lies at X < 0), Y0 = channel centreline, Z0 = top face of the wall being cut. The program stops (`M0`, spindle off, Z50) before the 2nd and 3rd setup: roll the channel, clamp, touch off G54 again, press cycle start. FreeCAD's single-Job work planes could not be used: a Job has one stock, so its simulation cannot roll the stock between setups, hence one Job per setup (the programs are joined by the script). **Simulator stock:** each Job's stock is the channel with its cavity filled (the printed plug in place, `SIM_FILL=0` for the bare hollow channel): FreeCAD's CAM simulator only models the first material layer of a hollow stock, so with the bare channel every through-cut shows the background instead of the floor (the cutter dips 0.5 mm into the plug, as it will in real life). The seat tube would need a plug about 218 mm long for this to be true.

### Plan views of the toolpaths (from the posted G-code)

The picture above (from an earlier Ø10 mm run) is the FreeCAD view of the three right-knee setups (blank translucent grey, finished knee orange, cutting moves green, rapids red). Plan views drawn from the posted program (Ø6 mm; the setup order in the plan view is top flange, web, bottom flange):

Right knee:

![R plan](cam/images/flat_R_plan.png)

Left knee (the right knee mirrored in Y):

![L plan](cam/images/flat_L_plan.png)

### Fit to the reference knee

Applying the vertical cuts of all three setups to the stock and comparing with the reference knee from `box_bracket.step`: material left over 252 mm³, over-cut 303 mm³ (both knees), out of 13,437 mm³ removed (about 2 %). The error is the usual one of cutting an inclined surface with a vertical wall: across the 3 mm wall the bevel mismatch is about 3 mm x tan(angle between the cut surface and the cutter axis), about 1 mm at the mitre (19° off vertical) and up to about 2 mm on the end-cylinder cut-out on the flange faces. The weld and filler take that up.

### Holding it

- **Plug:** print `cam/plug_knee_tube.stl` (36.8 wide x 33.6 tall, 82.7 mm long, 0.8 mm chamfers, solid or 30 % infill, PETG) and push it into the channel's cavity before clamping (long axis along the channel; the 36.8 mm side across the open face). It supports the web and flanges against chatter, burrs and crush under the vice, and the cutter (3.5 mm deep) dips 0.5 mm into it, so it is a consumable: reprint when its faces are scarred. It sits 0.2 mm below the flange tips, so in setups 1 and 3 the jaw lands on the flange tips.
- **Jaw clearance:** put the wall being cut **12 mm proud** of the jaws (`PROUD`). Checked on all 6 posted programs: the lowest cutting Z is -3.5 mm, so the cutter stays **8.5 mm above the jaw tops**. In plan the cutter centre goes out to 20.5 mm from the centreline, so the outer 5.5 mm of the cutter edge overhangs the side, always above the jaws.
- Clamp lightly on later setups, where the walls already have cut-outs, and keep the clamping force off the thin flange tips (aluminium marks and bends easily). Re-zero Z on the new top face and Y on the centreline after each roll; X0 is the square end face against an end stop.

### CAM files

| File | What |
|---|---|
| `cam/knee_{R,L}.FCStd` | FreeCAD document: one Job per setup, each with its stock in that setup's pose (earlier cuts removed), the finished knee, a tool controller and the Profile (slot) ops, 7 per knee in all |
| `cam/knee_{R,L}.ngc` | The Jobs posted and joined into one program (G54, `M0` stops between), stock `linuxcnc` post (sample only) |
| `cam/seat_tube.FCStd`, `cam/seat_tube.ngc` | Same for the seat tube (`PART=seat`), 3 setups |
| `cam/seat_tube_long.FCStd`, `cam/seat_tube_long.ngc` | Seat tube with a long tool, 2 setups (`LONG=1 PART=seat`) |
| `cam/machines/VMC_3-axis.fcm` | Generic 3-axis machine the Job is posted for |
| `cam/plug_knee_tube.stl/.step` | Printable plug that supports the channel while milling |
| `cam/images/flat_{R,L}_plan.png` | Plan view of the toolpaths per setup |

### Seat tube (centre tube)

`PART=seat freecadcmd scripts/build_knee_cam.py` builds the same kind of job for the straight seat tube: a **square-cut 40 x 40 x 3 blank, 222.3 mm long** (2 mm beyond the furthest point of each mitre), milled flat and rolled through the same 3 setups, one program with `M0` pauses (`cam/seat_tube.FCStd`, `cam/seat_tube.ngc`). G54: X0 = tube centre, Y0 = centreline, Z0 = top of the wall being cut. It covers the two compound mitres, the isolator relief in the top flange and the Ø10.9 bolt hole (a pocket, not a slot, so no slug is left in the hole). 9 ops, about 3.1 m of cutting (~4 min at F800). Geometry check against the finished tube: 713 mm³ left over, 306 mm³ over-cut (vertical walls approximating the inclined mitre faces, as for the knees). The mitres can equally be sawn; this is the option if you want them milled.

**Long-tool variant, 2 setups** (`LONG=1 PART=seat freecadcmd scripts/build_knee_cam.py` -> `cam/seat_tube_long.FCStd`, `.ngc`): needs a cutter with about **45 mm of reach below the holder** (the bottom flange is 37 to 40 mm below the top; the program cuts to Z-40.5). Setup 1 = web up (the web mitre, nothing else). Setup 2 = top flange up: the top flange ops (mitres, relief, bolt hole), then an `M0` to **take out the loose top-flange offcuts**, then the bottom-flange mitre slots, cut from above through the space the offcuts occupied, with start depth Z-36.5 so there are no air passes. The script checks that nothing is left above each bottom-flange region after the earlier ops (clear for the seat tube). Same geometry result as the 3-setup program. A long 6 mm tool deflects: take lighter passes at depth (use `STEP_DOWN`, `FEED`) and expect a poorer finish on the bottom flange. **The knee tubes cannot use it**: 2 of their 3 bottom-flange regions have material above them (67 and 31 mm³), so `LONG=1` refuses and the 3-setup knee programs stand.

### Known limits

1. **Placeholder tool.** Regions run a tool diameter plus 0.5 mm (`GROW`) past the stock edge where they meet it, so every region (including the 8 x 16 mm sliver at the E end in setup 3) is wide enough for the Ø6 mm cutter; a different tool diameter needs a rebuild.
2. **Pocket defaults.** Offset clearing with FreeCAD CAM defaults (helix or plunge entry, no ramp dressup). Add them when you set your real tools.
3. **Vertical walls approximate the inclined cut surfaces** (errors above); no 3D finishing is done.
4. **The offcut is a loose slab after the last pass.** The slot ops free each offcut as one piece that then sits on the plug, so it can shift or get nudged by the cutter on its way out: pick it out at each `M0` stop, and add tabs if it misbehaves (not modelled). Chip welding is less likely with a slot (the kerf is one tool wide, so the cutter is fully engaged on one side only), but the chips have nowhere to go in a 6 mm kerf: use an air blast along it.
5. **Thin, open section.** The flanges are 3 mm and 37 mm tall with only the plug behind them; expect to feel for chatter on the first piece, and cut a practice length first.
6. Nothing has been proven on a machine.

## Welding fixture (3D printed)

![Fixture with the bracket in place](render/fixture_with_bracket.png)

Two free-standing **end towers**: each holds one end cylinder, the knee and the end of the seat tube; the rest of the seat tube **floats in free air** between them. The bracket sits seat-face up. The 100 mm spacer plate is optional: dowel it between the towers to set their spacing, or just set the towers 100.0 mm apart (inner face to inner face) by any other gauge. Built from the same geometry as the bracket (rebuilt together; run `build_fixture.py` after `build_box_bracket.py`).

| | |
|---|---|
| Files | `fixture_left.stl`, `fixture_right.stl` (towers), `fixture_centre.stl` (optional spacer) (+ `.step`, `fixture.FCStd`) |
| Parts | 2 towers: left (x -152..-50), right (50..152), mirror images; each stands on its own. Optional spacer plate (-50..50) |
| Size per section | left/right **102 x 114 x 81 mm**, spacer **100 x 114 x 8 mm** (X x Y x Z) |
| Assembled | about 304 x 114 x 81 mm; each tower fits a 256 x 256 bed alone, both towers fit side by side (204 x 114) |
| Minimum printer | **110 x 120 mm bed, 85 mm Z height**; two towers fit a 256 x 256 bed together |
| Material volume | left/right 238 cm³ each, spacer 90 cm³ (566 cm³ total). Solid, no internal voids; at 15-20 % infill roughly 150-200 g of PLA (not re-measured on this variant) |
| Orientation | Print as modelled: flat 8 mm base on the bed, no rotation |
| Supports | **None.** Cylinders sit in printed half-round saddles (no bore stubs), and the cradles are swept upwards so nothing floats above a part. Checked layer by layer on this variant: the only overhang is the 3 mm stair-step treads under the knee tubes (about 3 mm² per layer, 16 layers), nothing else |
| Cradles | Cut from the real tube and cylinder shapes grown by **0.4 mm** (`CLR`) so the parts drop in without force |
| Cylinders | Located axially by two 10 mm uprights 41.6 mm apart and radially by the saddle; the bush bore is not used (so `BORE` no longer matters) |
| Seat tube | Not supported in the middle (`CENTRE_BOSS=1` adds a Ø22 boss under it). Each tower cradles the tube end (x 55..70) and the knee (x 96..106), so the tube is located by the two towers and the mitre joints |
| Joints | Horizontal Ø4.2 x 14 mm sockets, two per joint face (y = -40 and +15, 4 mm above the bed). Use four 4 mm pins about 26 mm long (cut-off 4 mm rod or bolts) |

Known issue: the fixture overlaps the bracket by about 31 mm³ in total at the mitre faces (a sliver of a few tenths of a mm). Ignore it or scrape it; it does not affect fit.

## TPU bushes (printed)

![fit](render/box_bracket_overview.png)

The aftermarket poly bushes are not used; only their **steel sleeve** is kept (Ø16 OD; the model of the part in [S30-Chassis-Bushings](https://github.com/leehambley/S30-Chassis-Bushings) (`14-1601-BL`) gives Ø12.9 ID and 58.6 mm long, our earlier measure was Ø12.65 ID, the model now uses 12.9 (env `SLEEVE_ID`); check with calipers). The cylinder tube bore is taken as **Ø30.66** for the bushes (the bracket model below still draws Ø29). New bushes are printed in TPU as two **mushroom halves** per end cylinder (**4 in total**), one pushed in from each side:

| | Original (aftermarket PU) | TPU half (`tpu_bush/tpu_bush_half.stl`) |
|---|---|---|
| Head | Ø38.8 × 7.6, rounded edge | Ø38.8 × **8.8**, outer face flat only to Ø28, then a 45° taper (5.4 mm) to Ø38.8, so only the centre ring touches the car |
| Shank | Ø31.5 × about 21 (for the old Ø34.1 bore) | **Ø30.91** × 20.25 (0.25 mm over the Ø30.66 bore, snug), 1 mm lead-in chamfer |
| Bore | Ø16 | **Ø15.85** (0.15 mm under the sleeve OD, snug) |
| Stack per end | 59.2 over the heads | 2 × 8.8 + 2 × 20.25 = **58.1**, the sleeve (58.6) stands 0.25 mm proud each side |

The steel sleeve and the finished stack are modelled for looks and fit checks: `tpu_bush/steel_sleeve.step/.stl` (Ø16 × Ø12.9 × 58.6) and `tpu_bush/bush_stack.step/.stl` (sleeve plus two TPU halves, axis along Z, 0.5 mm gap in the middle).

![bush stack section](render/bush_stack.png)

Print head down, no supports, 4 off. Use something around 90A to 95A, 100 % or near-solid infill, and treat the fits as starting values: a 0.25 mm interference and a 0.15 mm bore undersize both depend on your printer's shrinkage and on the TPU. Generated by `freecadcmd scripts/build_tpu_bush.py` (parameters `TPU_INTERF`, `TPU_SLEEVE_FIT`, `TPU_SHANK_GAP`, `BUSH_BORE`, `CONTACT_OD`, `HEAD_OD`, `SLEEVE_L`); the render stand-ins in the `.FCStd` and the flyaround are older and show the Ø29 rounded-head version.

## Rebuild

Needs [FreeCAD](https://www.freecad.org) (headless `freecadcmd`) and numpy.

```bash
freecadcmd scripts/build_box_bracket.py     # bracket, parts/, STEP/STL/FCStd, cut_list
freecadcmd scripts/build_fixture.py         # welding fixture (run after the bracket)
```

Useful environment variables for `build_box_bracket.py`: `HOLE_SHIFT` (35), `BOX` (40), `WALL` (3), `ROUND_OUT` (0, sharp), `ZC` (21), `TUBE_OD` (35), `BUSH_BORE` (29), `ACC_R` (34), `ACC_D` (70), `STRAIGHT` (170), `FLOOR` (0), `PROFILE` (`channel`; `box` gives the closed steel box tube, with `ROUND_OUT=6 TUBE_OD=39.2 BUSH_BORE=34.1` and `POCKET_L`/`POCKET_W` for the drain slot). For the fixture: `CLR`.

## Assumptions to check
- The channel is modelled with sharp corners, 3 mm web and 3 mm flanges, laid with the web on the front (+Y), the top flange as the flat 3 mm seat face and the open side to the rear. `ORIENT=web_top` gives the earlier web-on-top, open-underneath layout. Check your extrusion's real section; an inner radius would reduce the cavity.
- The TPU bush dimensions assume the steel sleeve is 58.6 mm long (Ø16 OD) and that the car's plates are about 58.6 mm apart (not measured: inferred from the bush stack of the aftermarket part, 42 mm cylinder + 2 × 7.6 mm heads + about 1.4 mm). Check the plate gap and the sleeve length before printing; both are env variables (`SLEEVE_L`, `CYL_LEN`).
- Isolator relief or radius on the top edges is not modelled.
- Sleeve OD (16 mm) and length in the render stand-ins are assumed.
- The 35 mm shift is measured from the cylinder mid-plane. The scan's original hole sat ≈1.2 mm behind that plane, so relative to the *original hole* the move is ≈36.2 mm; set `HOLE_SHIFT=36.2` if you want 35 mm from the original hole.
- No fatigue, weld or crash analysis has been done.

## Licence
No licence has been chosen. Until one is added, all rights are reserved by the author.
