# Closed-section receiver-arm example

Run `python closed_section.py` with the Python standard library. The two worked cases apply an assumed arrest wrench to a 52 × 90 × 4 mm rectangular tube. Moving the reference point preserves the signed force couple. The cross section is 29 mm forward of the pad.

The calculation combines elastic rectangular-section normal stress, single-cell Bredt torsional shear and a transverse shear estimate. It conservatively sums shear magnitudes before applying the von Mises expression and a 1.5 load multiplier. The original right-only and 70%-right numerical examples return 77.31 and 34.77 MPa, respectively. The result does not model seams, penetrations, local buckling, prying, fatigue or plastic deformation. A fixture must also be capable of transmitting the required wrench.

The Python source, geometric section dimensions and worked numeric examples were authored for this project. They contain no vendor geometry, part drawings, external CAD dependencies or imported source code. Copyright © 2026 Stephen Shaffer. All rights reserved. The repository LICENSE governs use of the original material.
