# Caddie Bot

This engineering snapshot covers a simulated humanoid carrying a packed golf bag. The 18 kg neutral-start trial achieved 16 alternating loaded placements, advanced 2.717 m in 26.714 s and stopped on both feet. It advanced about 2.08 m in the first 20 s against an 8 m target. The same controller failed when limited to rated joint torque and under a 10 N·s lateral shove. Physical walking, outdoor service and repeated thermal duty remain unverified.

## Run the evidence checks

1. Run `python engineering/m2b/assess.py` to reproduce the pass/fail classification for eight aggregate records with the Python standard library.
2. In a Python environment with NumPy and SciPy, run `python engineering/m2b/fit_outcome.py` to fit the scenario classifier on 28 episodes and score 12 held-out episodes.

The classifier and a majority baseline each predict 11 of 12 held-out outcomes correctly. Both miss the only failed held-out episode. The classifier predicts an eight-placement simulation outcome from scenario settings. The walking controller is a scripted feedback baseline.

[Evidence provenance and replay scope](engineering/m2b/PROVENANCE.md)

## Hardware source

Build the parametric receiver, sleeve and station, replay their quasi-static handoff, and check five cable routes from the [hardware source and tests](engineering/m2b/hardware/README.md).
