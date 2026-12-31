# Milling the knee parts on the FlexiHAL / grblHAL mill

Notes from the first real cuts (2026-12-30). The mill is a DIY machine on an Expatria Flexi-HAL
(grblHAL 1.1f) driven from ncSender. Tool: 6 mm 3-flute carbide, S5500, F500, plunge F150,
mist coolant (M7/M9), no tool changer (manual single tool).

## Making a program

`scripts/build_knee_cam.py` writes one FreeCAD CAM Job per setup and posts them with the
`linuxcnc` post (FreeCAD 26.x: needs the Machine module; 1.1.x lacks it). Options, as env vars:

| var | meaning |
|---|---|
| `OUT_DIR` | write jobs and programs here instead of `cam/` |
| `ROT=90` | turn the part 90 deg CW about Z: channel along +Y (vice jaws along X) |
| `XSHIFT=20` | with ROT=90, slide +X by 20 so X0 is the bar edge (bar spans X 0..40) instead of the centreline |
| `MIST=1` | `M7` after each `M3`, `M9` before each `M5` |
| `NO_TC=1` | drop `M6 T1` / `G43 H1` (manual single tool) |
| `FLUTES`, `SPINDLE`, `FEED`, `PLUNGE` | cutting data |

Used for the first parts: `ROT=90 XSHIFT=20 MIST=1 NO_TC=1 FLUTES=3 SPINDLE=5500 FEED=500 PLUNGE=150`.
The one-setup programs in `cam/knee_y/` (`knee_L_web_only.ngc`, `knee_L_left_up.ngc`) are the
setup-2, setup-1 and setup-3 sections of that output with the `M0` stops between setups cut out.
`scripts/build_knee_face.py` makes the facing program (`cam/knee_face_end*.ngc`).

Frame: G54 X0 = the -X edge of the bar, Y0 = the faced end face, Z0 = the top of the wall being
cut. The vice jaws run along X, the channel hangs out the front along +Y.

## What the FreeCAD linuxcnc post gets wrong for grblHAL (all fixed in the generator)

- `G64` in the preamble -> `error:20` (unsupported). Stripped.
- Comment lines over about 80 characters (it writes a long "Project File" comment) -> `error:11`,
  and Cycle in ncSender then appears to do nothing. Comments are cut to under 70.
- `M6 T1` / `G43 H1` are meaningless on a manual single-tool machine (`NO_TC=1`).

## ncSender gotchas

- After a failed job ncSender keeps an "error state": the next start fails on line 1 with
  `error:20` even for a plain comment, until you jog any axis.
- Edited a file on disk? Upload it again, ncSender keeps the old copy.
- The seal plugin adds `M64 P1` + `G4 P0.5` before spindle start and `G4 P5` + `M65 P1` after stop.

## Generator pitfall

`build_knee_cam.py` already has a local helper called `rot` (roll about the channel axis). The
90-degree turn helper is `turn90`; do not reuse the name.

## Which setup is which flange (learned the hard way)

The generator's setups are: 1 = top flange up, 2 = web up, 3 = bottom flange up. For the left knee
with the web cut first, the flange that ends up on the LEFT of the mill (as you stand at the front)
after rolling the part 90 deg is setup 1, NOT setup 3. Setup 3 is the flange on the right.
I got this wrong by reasoning about the mirrored roll in the code and cut setup 3 on the left
flange; the part was scrapped. Programs in `cam/knee_y/`:

- `knee_L_web_only.ngc` - setup 2, web up (cut first)
- `knee_L_setup1_left_up.ngc` - setup 1, the flange on the left after rolling the part
- `knee_L_setup3_right_up.ngc` - setup 3, the flange on the right

Before cutting a new part, verify the pose with an air run: Z0 +10 mm, spindle off, watch the tool
over the part. Do not trust the setup number alone.

## Machine limits to respect

X travel is machine -440..0, Y -160..0, Z -400..0 (zero at back-right-top). The physical Y stop
at the front is only about 10-12 mm beyond the soft limit, and X must stay at machine X -30 or
lower on the + side. Check the extents of a program against the current G54 before running it.

## The FreeCAD file

`cam/knee_y/knee_L_clean.FCStd` is the generated left-knee job with readable names, made by
`scripts/tidy_knee_job.py` (labels only; nothing is recomputed). One Job per setup:
"Setup 1 - LEFT flange up", "Setup 2 - WEB up (cut first)", "Setup 3 - RIGHT flange up". Each Job
holds its own stock, finished part, "cut region" solids, a Profile op per region, and the tool.
Each Job's description (Label2) says how the part sits and where G54 is. Mark the face with a marker
before each setup so what is on the part matches the Job name.
