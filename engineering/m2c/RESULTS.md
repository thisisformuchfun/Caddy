# M2C retention and walking regressions

This checkpoint uses a floating-base MuJoCo model, geometry interference queries, rigid-contact models and elementary section calculations. The 18 kg net payload excludes its sleeve. No physical prototype or human-proximity test was used for these results.

| Condition | Measured outcome |
|---|---|
| M2B frozen mission at 18 kg | 16 alternating placements, 2.717 m, terminal stop |
| M2C D with identical motion control | 159.810 kg gross, fall at 8.552 s, two placements, 0.423 m |
| D with separately selected 145 mm step and 0.75 s swing | 16 placements, 2.200 m, terminal stop. Reached 1.856 m in the first 20 s against the 8 m goal |
| D with 14 kg net and revised control | 16 placements, 2.192 m, terminal stop |
| D2 battery and 18 kg net | 160.405 kg gross. Original control fell at 8.548 s. Revised control completed 16 placements over 2.199 m |
| Perturbation, 18 kg revised | 22/36 completed, including all twelve 2 N·s pulses. Both the 3° sidehill and full power-cut runs failed |
| Frozen local docking cases | Four nominal cycles, two recoveries, fourteen correct fault inhibitions and forty power-loss holds |
| Battery | Both independent circuits modeled around the pack. All 24 matched inversion/side-load cases retained the pack. Each test that removed the corresponding stops escaped. Full chest attachment remains unqualified |
| Asymmetric body catch | New keyed station supports six-axis static equilibrium. With physically admissible contact faces, the settled 70/30 split puts 143.2 MPa in the spar and a one-sided catch puts 179.9 MPa in it, against a 105 MPa weld-zone screen. The startup 70/30 fault reaches 253.1 MPa. The earlier relaxed contact-force solution gave 255.1 MPa for the settled case. Required yaw-axis reaction of 2.49 kN exceeds the 1.4 kN catalog axial limit. Raised yaw motor also intersects retained pitch and roll hardware |
| Wrist and emergency stop | 55 mm distal hand shift and 6 mm flange address the original casing clash. All 22 independent-stop cases failed the speed or arrest screen. Even healthy brakes reached 0.799 m/s against the 0.50 m/s limit |

The revised motion parameters were selected on a separate pilot run. Final 18 kg/D and 14 kg/D tests, reported faults and alternative D2 battery mass were run afterward. In the final 18 kg run, all twelve leg channels and finite-sole contacts shared the same drive and ground assumptions as the reference. Hardware thermal limits, structural flexibility, station entry under feedback and ground-transfer safety remain open.

The D2 roof tube and deeper side brackets improve the component stress screen. The roof reaches 165.5 MPa at the nominal contact setting and 224.4 MPa with a stiffer pad model. Side support needs at least 31.34 mm effective spread at the higher load even with the proposed S650 grade. Material, casing pressure, attachment and rebound need a bench measurement. A matched free-base standing or walking run adds no evidence about impact performance.

The local club pickup and return occurred in an isolated simulated arm bay. The carriage and station tests used prescribed relative motion. The modeled spring brakes also interfere with real drive housing geometry. Keep the hardware and people-facing demonstration on hold pending the separate bearing load path, brake packaging and guarded load tests.

## Original files in this revision

The public tree contains the project's isolated retention solids, spring-compression and tolerance checks, a closed-section calculation and this report. CAD generators use dimensions and primitives authored for Caddie Bot. The repository license applies to the original contributions. Upstream robot models, OEM part geometry, motion traces containing donor state, mixed assemblies, videos and private preview links are excluded.

Use Python 3.12 and CadQuery 2.7.0 for the original battery CAD. From `engineering/m2c/battery` run `python -m unittest -v test_original` and `python retention.py retention-D.step`. The 46 new retention components total 4.833681 kg at the assigned densities. That component total precedes the credit for removed older parts. The optional D2 geometry module contains delta operations, including changes to the existing tray and side liners. The standalone retention export is D.
