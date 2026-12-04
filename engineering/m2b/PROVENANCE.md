# Evidence provenance

The Python source was authored for Caddie Bot. The two JSON files contain project-generated scenario settings and aggregate numerical outcomes. Both scripts read only these files and write their results to the terminal. NumPy and SciPy are separate runtime dependencies for the classifier. The repository license applies according to its stated scope.

The mechanical trials used MuJoCo 3.3.7, a free floating base, 29 joint motors, a 500 Hz contact solver and 125 Hz feedback. The 18 kg net bag is additional to the detachable sleeve. Reported motor capability includes a conditional near-stall overload assumption. Contacts between the carrying equipment and lower limbs were active. The aggregate checks can be reproduced from this snapshot; a new physics rollout additionally requires the exact registered mechanical inputs and solver plant.

## Trial definitions

The primary walk-and-stop test commands 16 alternating placements. A qualifying placement requires prior unloading below 5% of total weight for more than 60 ms, at least 10 mm of clearance at the lowest sole corner during that interval, more than 40 mm forward advance, and measured reloading. The published aggregate records give the measured event count, alternation, stop drift, terminal support forces and undesired contacts used by the final gate.

The synthetic corpus uses independent eight-placement episodes. Training seeds span 17001–17028 and held-out seeds span 43101–43112. Each episode has one payload, friction coefficient, sidehill angle and lateral push. A 100 ms push begins at 6.30 s. A positive label requires all eight alternating placements and the same support, contact and stopping gates. The feature scaler and binary model are fit on the training episodes only. The classifier uses absolute slope and push magnitudes, L2 penalty 1 on non-intercept weights, and a 0.5 decision threshold.

This import contains analysis source and numerical summaries. Robot model files, vendor geometry and documentation, third-party source, sampled motion traces, photographs, audio and video require separate provenance review before distribution.
