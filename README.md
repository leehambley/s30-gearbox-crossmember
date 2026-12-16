# S30 gearbox crossmember (Nissan FS5W71B / FS5W71C 5-speed)

A home-buildable replacement gearbox crossmember for a **Datsun 240Z/260Z/280Z (S30) chassis**, for fitting the common **Nissan FS5W71B / FS5W71C 5-speed** (the S13-era 240SX / 200SX family box) in place of the original. Two variants of the same design, each a complete, self-contained project (CAD generated from scripts, parts, CAM for the knee tubes, a printable weld fixture, paper templates, renders):

| | [`steel/`](steel/README.md): box tube | [`aluminium/`](aluminium/README.md): C-channel |
|---|---|---|
| Section | 40×40×3 S235 **box tube**, R6 corners | 40×40×3 aluminium **C-channel**, sharp corners; top flange is the seat, web on the front, **open to the rear** |
| End cylinders | Ø40×3 round tube bored to Ø34.1 | Ø35×3 round tube, 41 mm long, bore Ø29, printed TPU mushroom bushes (4 off) around the original steel sleeves |
| Mass | about 1.03 kg | about 0.32 kg (+ 0.14 kg of splice blocks) |
| Joints | mitred, plain weld | mitred, plus **internal splice blocks** at each mitre |
| Seat hole | Ø10.9 through both faces, drain slot underneath | Ø10.9 through the top flange only (nut and bolt go in from the open rear) |
| Knee CAM | flat in a vice, **4 setups** per knee | flat in a vice, **3 setups** per knee, printed support plug |
| Weld fixture | 3 printed sections, 102×114×84 mm each end | **two free-standing end towers** (the seat tube floats), optional spacer plate, each fits a 256 mm bed |
| Knee-to-cylinder | none | knee end raised so the bottom flange meets the cylinder (441 mm² of weld contact, 241 mm of edge); wing past the cylinder trimmed |

Both variants share: the frame (origin at the central hole, +Z the hole axis), the seat height (bore axes 21 mm above the seat face), the 35 mm rearward hole shift, the R34 access relief around each bore, a sharp ~55° compound mitre turn from the seat tube to the knees, and the same scanned reference of the original part. **Status: untested design.** Nothing here has been built, fitted or stress-checked; check every dimension against your own gearbox, mount and car.

## Steel box tube

![steel flyaround](steel/render/flyaround.gif)

![steel overview](steel/render/box_bracket_overview.png)

- Cut, mitre, weld, drill: seat tube, two knee tubes, two bored cylinders.
- Paper wrap templates for the mitres, CAM for the knees (4 flat setups), printable 3-part fixture.
- Details, shopping list, CAM and fixture notes: [`steel/README.md`](steel/README.md).

## Aluminium C-channel

![aluminium flyaround](aluminium/render/flyaround.gif)

![aluminium overview](aluminium/render/box_bracket_overview.png)

![aluminium profile views](aluminium/render/profile_views.png)

- Rotated so three faces (top flange, web, bottom flange) carry load; the rear face that did nothing is gone.
- Internal splice blocks at each mitre, a weak-spot analysis, trimmed knees (no wing past the cylinder), and a knee end that wraps the cylinder on both the seat-flange and bottom-flange sides.
- CAM: 3 flat setups per knee with a printed support plug, checked for jaw clearance; fixture: two independent towers.
- Details, shopping list, CAM and fixture notes: [`aluminium/README.md`](aluminium/README.md).

![aluminium CAM setups](aluminium/cam/images/flat_sheet.png)

![aluminium fixture](aluminium/render/fixture_with_bracket.png)

## Repository layout

```
steel/        complete steel project (README, scripts/, parts/, cam/, templates/, fixture, render/, docs/)
aluminium/    complete aluminium project (same layout)
```

Each directory is self-contained: scripts resolve paths relative to their own `scripts/` folder, so rebuild with `freecadcmd scripts/build_box_bracket.py` from inside the variant you want (see its README, "Rebuild"). The scan-based reference models of the original part (`gearbox_bracket_*`) are duplicated in both directories on purpose.

History: the aluminium variant was developed on the `alu-channel` branch, which is merged into this history and left in place.
