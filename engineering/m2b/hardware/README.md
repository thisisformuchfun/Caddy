# Bag receiver, ground station and cable routing

The carried receiver and sleeve use machined seats, locating blades and independent keepers. The ground station has a separate fork, roller guides and passive body saddles. All four source modules can be exercised using their project-defined dimensions. This release contains design and simulation source. Dimensions are in millimeters for geometry and cable paths. The contact study uses meters, seconds and newtons.

## Reproduce the checks

Use Python 3.12 and start in this directory.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python smoke.py
```

The checks construct 67 receiver and sleeve parts and 40 station solids. Reserved mass with the design's 10% allowance is 5.270239 kg on the robot and 1.400174 kg on the bag. The five swept cable routes have valid B-reps. The high-voltage route measures 1,069.22 mm with a sampled minimum centerline radius of 59.52 mm. The route must still be checked against the chosen cable's bend allowance, connectors and moving body.

The contact checks complete four modeled handoffs with 14 or 18 kg net bag mass on level and 5° ground. They also exercise a missing return latch and a power cut during transfer. The model assumes stationary, registered feet, a leveled station, an alignment servo and spring retainers. It solves unilateral compliant vertical supports and cross-station roll. A power cut uses a bounded ratchet travel and assumed hard stop. Physical catch dynamics, measured latch reliability, slopes with unlevelled hardware and full-route service clearance remain unverified.

To export locally generated STEP solids and the detailed part ledger, run `python cad.py` and `python station.py`. To reproduce nominal station transfer traces and the full modeled fault matrix, run `python contact.py`. These commands create files beside the scripts. For an individual cable, call `cables.smooth(cables.HV, 11)` to obtain a solid, sampled centerline, minimum sampled centerline radius and length.

## Provenance and boundaries

| File | Origin and inputs |
|---|---|
| cad.py | Project-created parametric receiver and sleeve. Extrusions, cylindrical holes, ribs, pins and fastener approximations are constructed from explicit dimensions. The waist frame names an interface. No external solid is read. |
| station.py | Project-created mating station geometry. It imports primitive constructors and three interface values from the local cad.py module. |
| contact.py | Project-authored evolution of the earlier Caddie station cycle model. The published import reads a single sleeve-mass parameter in place of the full local CAD ledger. Its kinematic and contact equations and fault gates match the engineering study. |
| parameters.json | Reserved sleeve mass extracted from the project's CAD mass calculation. The smoke test checks it against the regenerated solid assembly. |
| cables.py | Project-created control points, masses and spline sweep for the high-voltage and common harness routes. Its centerlines and sweeps use library APIs directly. |
| smoke.py, requirements.txt | Project-authored checks and the three tested direct dependency versions. |

The CAD, station and cable modules match SHA-256 source digests 123334cb79afaea033e8860f84cad21685de17f68a54568f852f660266ce52f1, 98dfc2ce4213d339dcfb90dc8551bbf5f34c9297948cad07ef4148a4b162df05 and f5fde7a991b0b122cc8fbe5b89367b146f505570b8acbd21707191259cc4a1f1, respectively. The contact source before the one-line parameter-path change has digest 9993c23977b1a0019a26d5ae22e2265a4d338c3dc15a42946de079a6412d5e6a.

The standalone import excludes native robot geometry, supplier B-reps, PDFs, third-party source, generated solids, mixed-source plants and trajectories, private previews and media. Whole-robot clearance, structural and pack-build scripts rely on other project records or external geometry and are outside this snapshot. The direct dependencies are installed separately under their respective terms. [CadQuery 2.7.0](https://pypi.org/project/cadquery/2.7.0/) · [NumPy 2.3.5](https://pypi.org/project/numpy/2.3.5/) · [SciPy 1.17.0](https://pypi.org/project/scipy/1.17.0/)
