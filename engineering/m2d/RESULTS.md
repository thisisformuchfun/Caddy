# M2D control, fit and load results

M2D evaluates a supported waist cartridge and a separately retained club. This is design and simulation evidence. No physical load, fall or human-proximity trial has taken place.

| Gate | Observed result |
|---|---|
| Static 18 kg catch | With two key levels and physically admissible contact faces, the E3 steel spar screens at 142.74 MPa for a settled 70/30 split, 183.53 MPa for one side and 245.59 MPa on the 70/30 startup fault. These numbers include a 1.5 factor. The comparison is with a 355 MPa parent-material reference. Welds, the supporting donor features and fatigue are unqualified. |
| Separate load bearing | A 35 × 95 × 15 mm crossed-roller bearing takes the primary axial and overturning loads. The computed settled static factor is 9.04 against a catalog impact guideline of 5. A separate floating coupling transmits drive torque. Bearing preload, alignment and secondary forces at the motor require an instrumented bench. |
| Installed fit | New components clear the drilled deck in the checked neutral fit. Multiple original waist components still occupy bridge and bearing material if retained. Witness rings and the donor survey identify which stock must be measured before machining. Under motion, the 3 mm assembly allowance is consumed at about 7.84° inward hip roll and first surface contact occurs at about 12.34° in the examined yaw range. |
| Coupling service | The original captive dog blocks bearing insertion. A separately tested removable hex dog clears the staged insertion at 14 sampled offsets, with a thicker 4.4 mm floor. Its measured mass change is +2.34 g. The public generator makes only that project's dog. |
| Matched gait | E3 gross mass 158.149 kg with 14 kg net, 162.149 kg with 18 kg net. From neutral, the revised 14 kg controller completed 16 steps, 2.1962 m and a stop with 1.1 mm final drift. At 18 kg both frozen controllers failed after one placement. A refined native check identified real left hip-drive contact with the bearing at 7.222 s under revised control. A 6° software limit overshot. |
| Station | 84 preceding local control cases reproduced and six new fault cases retained positive support. The successful 14 kg stopped walk missed the unchanged pin opening by 4.010 mm against 0.350 mm available. The 18 kg robot had no successful arrival. Autonomous docking remains open. |
| Arm and club | An independent two-line restraint with all modeled arm brakes released reached 1.148 m/s and 0.1424 J in the healthy case. The limits were 0.50 m/s and 0.04725 J. Losing the lower line worsened the result. Club-bearing preview actions are disabled. The synthetic empty-hand rehearsal peaks at 0.114 m/s with power and 2.797 m/s on a separate power-cut trial. |

## Prototype decision

Begin with a depowered donor-stock and travel survey before cutting metal. The current walking result needs more inward hip travel than this cartridge accommodates. An independent mechanical travel limit and revised gait would have to meet both loaded mobility and collision requirements, or the housing and bearing centers need a larger physical separation. Check the full installed weld/coupling/holder and dynamic restraint before proof loading.

The original fixture source maps the forces in twelve reversible one-axis probes back to two six-axis pad wrenches, validates measured plateaus and provides inspection gauges. See [fixture method and priced material schedule](fixture/README.md). The sourced components are about $2,790–2,847; the overall guarded static campaign is an estimated $9,394–17,607, excluding robot hardware, dynamic testing and tax. All price figures are budgetary USD. [Load cell source](https://phidgets.com/?prodid=1323) · [Acquisition source](https://labjack.com/products/labjack-t7) · [External test-rate benchmark](https://mcl.mse.utah.edu/equipment-rates/)

## Reproduction and rights

From `engineering/m2d/fixture` use `python -m unittest -v test_fixture`, `python budget.py` and `python fit_gauge.py OUTPUT_DIRECTORY`. From `engineering/m2d/waist` use `python removable_dog.py dog.step`. The public generator's solid agrees with the private bench STEP to under 0.001 mm³. CAD generators use CadQuery 2.7.0. The fixture calculation requires NumPy. The public files are original project code, project-authored dimensions, measurements and documentation. Private mixed-source assemblies, donor motion records, footage, site addresses and credentials are excluded. All original project contributions are covered by the existing repository license.
