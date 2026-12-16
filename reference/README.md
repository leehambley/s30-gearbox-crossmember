# Reference: original transmission-mount bush

Owner-measured dimensions of the original gearbox mount, modelled for comparison with the replacement (TPU bushes + kit sleeve in the crossmember cylinders). Not used by the builds.

| Part | Dimensions (mm) |
|---|---|
| Cylinder (crossmember end) | 44.05 long, OD 38.0, ID 34.0 |
| Press-in steel shell | OD 33.4, ID 30.23 (length assumed = cylinder) |
| Rubber | hourglass, bonded shell ID to sleeve OD; waist profile illustrative (`WAIST`), not measured |
| Sleeve | 59.2 long, OD 15.94, ID 12.6 (sticks out 7.58 each side) |

Replacement (current model): 41 long cylinder, OD 35, bore 29, TPU heads OD 38.8, sleeve assumed 58.6 x OD 16 x ID 12.9. Compatible with the measured sleeve (0.09 mm press fit instead of 0.15, 0.3 mm shorter stack); rebuild with `SLEEVE_L=59.2 SLEEVE_OD=15.94 SLEEVE_ID=12.6` to match exactly.

```
freecadcmd scripts/build_original_bush.py   # original_bush/*.step, .stl, original_bush.FCStd, original_bush_assembly.step
python3 scripts/plot_original_bush.py       # original_bush/original_vs_replacement.png
```
