# ModelCheck_A18: how well the 2026-12-02 three-arm model predicts the real arms

Data: rig run `hot_20261202_181835` (PendulumExcite3_hot, 401 s, branch `rig-logs`, folder `excite_triple_hot/`).
Model: the a18 three-arm model behind TripleRig_A18's triple swing-up plan and gains.

Method (`model_check.py`): from the measured arm state at a window start, simulate the model driven by the cart
speeds that were actually sent (stepper lag 8 ms), and compare it with the measured angles. Angle times are
corrected by the receiver ages. `fitstart.py` and `validate.py` first fit the start state over 0.2 s, so that
noise in the rates doesn't count as model error. `fit_model.py` fits the dynamics ratios (P = p/J1, J2r, J3r and
the friction B/J1) on 140 windows and validates them on 140 other windows.

## Results [HW data, model replay]
Replay from the measured state, swings under 90 deg, median error per arm (1/2/3):
0.25 s ahead 4/4/5 deg, 0.5 s 6/9/9 deg (the arms moved 16-27 deg), 1 s 5/11/10 deg. Over 90 deg the error is
20-40 deg, about the size of the motion itself.
- Flipping the cart sign, adding 20-50 ms of cart delay, more viscous or Coulomb friction, arm 1 mass x1.5 and
  arm 1 inertia x2 were all no better (`grid.py`).
- Slowest mode: 0.688 Hz measured (arm 1 free swings, amplitude-dependent) vs 0.680 Hz in the model.

Fitted ratios (`triple_fit_hot_20261202_181835.json`; scale vs the model): P1 0.83, P2 0.58, P3 0.60, J2r 0.53,
J3r 0.37 (at the fit's bound), friction joint 1 ~0, joint 2 x3.7, joint 3 x166. Modes: 0.72 / 1.46 / 3.74 Hz
(model: 0.68 / 1.42 / 2.51).
On held-out windows (swings under 90 deg) the error 0.5 s ahead went from 4.5/10.2/6.2 deg to 3.6/7.2/6.8 deg.
Arm 1 and arm 2 improved; arm 3 did not.
- Arm 3's inertia at the bound plus a huge joint-3 friction mean a rigid three-arm model can't explain arm 3.
  Candidates: play, rubbing or flex at joint 3; the arm 2/3 masses were never weighed; motor stalls (the run ended
  on a limit switch with ~0.34 m of lost steps) corrupt the cart input in moving windows.
- So don't use the fitted values as physical masses. Next: weigh arms 2 and 3, check joint 3 by hand (does it
  coast? any play?), then re-fit from a run with `--accel 8` (no stalls).

The scripts expect `nlink_cart.py` on the path (`sys.path` in model_check.py points at the PendulumExcite3 tools folder).
