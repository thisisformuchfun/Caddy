# First compression of a station catch

The chassis load case uses a support reaction of three times total weight. That number is an input to a structural calculation. A catch with finite stroke must be capable of producing the corresponding force history. This screen takes the original 2 mm initial gap, 50 mm/s initial downward speed and 8 mm available travel as explicit inputs. It assumes vertical guided translation. Rotation, unit-to-unit tolerances in station height, side-bearing capacity, guide friction, impact compliance and brake engagement require separate tests.

## Two mechanical arrangements

In the independent-pad comparison each side has a single Berger G40-064. If only one shoe captures the chassis, only that side's spring works. A second study considers three G32-064 springs behind a shared guided crosshead. The third uses four R32-064 springs behind a shared guided crosshead. Losing one shoe and losing one spring are different events. A shared crosshead can engage its other springs after losing one shoe **only if its guides react the full one-sided moment without binding**. None of these spring arrangements is credited in the installed CAD, carried mass or gait. Published rates used here have ±10% tolerance. The example does not rely on a shaft brake or a driving motor.

[Berger G40-064 data](https://www.berger-tools.co.uk/Die_Springs/G_Yellow_Die_Spring_Iso10243_Extra_Heavy_Load/PartPage/G40-064/) · [Berger G range](https://www.berger-tools.co.uk/Die_Springs/G_Yellow_Die_Spring_Iso10243_Extra_Heavy_Load/) · [Berger R32-064 data](https://www.berger-tools.co.uk/Die_Springs/R_-_Red_Die_Spring_Iso10243_-_Heavy_Load/PartPage/R32-064/)

## Equations

At downward displacement x from first contact, available energy is m g (gap + x) + m v₀² / 2. Elastic energy is half the sum of kᵢ max(0,x−δᵢ)². Each δᵢ represents measured or assumed extra seat clearance after first contact. The solver finds the first turning point and sums the actual spring forces there. If the energy crosses the 8 mm stop with positive velocity, it reports the remaining joules and speed. The corresponding impulsive peak depends on stop stiffness and duration. An ideal spring returns its stored energy on rebound.

For simultaneous engagement, the allowable total spring rate obeys two independent bounds. The lower bound comes from storing the incident energy by the end of the available stroke. The upper bound comes from a 3 m g peak reaction. Five unit tests cover both bounds, a bottomed case, symmetric spring equivalence, initial gravity alone and a time-integrated cross-check with staggered seats.

## Reproduce

Run with Python 3.10 or newer and the standard library.

```sh
python -m unittest -v test_capture
python capture.py --mass 146.1821454034128 --out reference
```

Each mass generates 162 test rows and one explicit velocity-Verlet trace with a 20 μs time step. The tested variables are spring count, rate tolerance, seat spread, gap and approach speed. Inspect the generated CSV to distinguish a pass inside the stated reference envelope from a stress case. Any added moving carriage or fixture mass needs its own energy accounting. A captured shoe seated off-center also imposes a guide moment; this scalar solver supplies no lateral constraint.

## First fixture acceptance

Use an unoccupied guarded fixture, a certified surrogate mass, independent overhead restraint and remote release. Put a calibrated load cell below each support, independently measure crosshead stroke and shoe seating, and record roll and vertical accelerations. Before adding drop energy, verify which mechanical faces and bolts carry opposite lateral forces at upper and lower elevations with one shoe removed. Verify both asymmetric sides and one failed spring. Increase input energy in steps; calibrate the tolerances and damping against actual measured forces and displacement. Stop if a guide binds, a latch releases on rebound, force exceeds the structural load case, or the crosshead touches its hard stop. A measured first-compression pass also needs a retained post-capture state and inspection after repeated loads before the fixture qualifies as an arrest device.

The equations, numerical implementation and test scenarios in this directory were authored for the project. Catalog part names, operating dimensions and rates describe their respective manufacturers’ products.
