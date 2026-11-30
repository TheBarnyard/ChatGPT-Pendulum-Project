# Aluminum arm 1 (hypothetical, 2026-11-30)

Arm 1's main printed part (`arm_1_3dp`) machined from 6061-T6511 extruded aluminum (2.70 g/cm³). Shaft holder, sensor mount, XIAO, LiPo, 608s, joint-2 shaft, collars and arm 2 unchanged.

`PythonMaster2_swingup_V2b_D_Alu.py` = copy of `PythonMaster2_swingup_V2b_D_NewArms_Fine.py` (DoubleSwingUp_Fine, not changed) plus `--model alu` and `--model alufit`. Made by `tools/make_alu.py`. Default `--model new` = the Fine script exactly. `--fine-timing` works as before (needs `ArduinoSlave_Fine`).

## Numbers (`tools/alu_values.py`)

Assumptions: same shape as the team STL (51 445 mm³, 200 mm hinge to hub, 30 x 8 mm bar, Ø40 hub); aluminum part solid. The printed part weighed 34.5 g = 54 % of solid PLA, so its infill only matters for what is removed (Barney's 2026-11-20 model has it as a uniform 34.5 g rod 0-200 mm). If the bar is cut from thinner stock, its mass scales with thickness (8 mm in the STL).

| | Printed (2026-11-20 values) | Aluminum |
|---|---|---|
| Main arm part | 34.5 g | **138.9 g** (+104.4 g) |
| Arm 1 total | 165.4 g | **269.8 g** |
| CoM from pivot | 169.1 mm | **142.2 mm** |
| I about CoM | 3.586e-4 kg m² | **1.1305e-3 kg m²** |
| I about pivot | 5.088e-3 kg m² | 6.588e-3 kg m² |
| Hanging period, arm 1 alone | 0.856 s | 0.831 s |
| P1 / P2 / J2r / H (`--model new` vs `alu`) | 5.210 / 3.026 / 0.689 / 0.605 | 5.401 / 2.691 / 0.613 / 0.538 |
| 11-04 fit (`fit` vs `alufit`, J1 0.01205 assumed) | 5.225 / 2.015 / 0.451 / 0.403 | 5.415 / 1.792 / 0.401 / 0.358 |

Friction kept in N m s/rad (B1, B2 drop because J1 grows).

## Plans
Re-made with `--plan` (continuation from the NA / V2 plans, ±0.30 m, 0.8 m/s, 8 m/s²), all found in under 70 s:
- `double_swingup_ALU_`: same_3.0s, same_3.5s (default), whip_3.0s, whip_3.5s
- `double_swingup_ALUFIT_`: same_3.5s, same_4.0s, whip_3.5s

## Twin check [SIM] (`tools/twin_alu_check.py`, 40 s runs, rig-like radio model from 2026-11-04)

| Script, plan | True arms | Clean radio | Rig radio: catches / attempts, first try |
|---|---|---|---|
| unchanged: new, NA same_3.5s | aluminum | **0/11, 0/4** | **0/15, 0/6** |
| unchanged: fit, V2 same_4.0s | aluminum (fit) | **0/12, 0/4** | **0/20, 0/6** |
| alu, ALU same_3.5s | aluminum | 4/4 first try | 12/58 (21 %), 8/22 |
| alufit, ALUFIT same_4.0s | aluminum (fit) | 4/4 first try | 4/16, 3/6 |
| baseline: new, NA same_3.5s | printed | 4/4 first try | 8/50 (16 %), 6/22 |

Old plans miss every time on the aluminum arm (aborts "35-37 deg off the plan" at ~3 s). Re-planned, it catches as often as the printed arm does today.

## Motor (`tools/force_check.py`, estimate)
Moving mass (cart 0.969 + rotor 0.19 + arms) 1.498 -> 1.603 kg (+7 %), so the 16-18 m/s² stall level becomes about 15-17 m/s² for the same motor force. The re-made plans ask no more belt force than today's (peak 11-19 N vs 13-22 N), because arm 2 is relatively lighter.

## Install on the Pi (fish: each line starts with bash)
```
bash -c 'mkdir -p ~/Desktop/DoubleSwingUpAlu && cd ~/Desktop/DoubleSwingUpAlu && B=https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/309f53d4e6bf062dea900e16c915ad36d097d1fe/DoubleSwingUp_Alu && for f in $(curl -fsSL $B/FILES); do curl -fsSL --create-dirs -o $f $B/$f; done && sha256sum -c SHA256SUMS'
```
```
bash -c 'cd ~/Desktop/DoubleSwingUpAlu && $HOME/PythonLibraries/bin/python PythonMaster2_swingup_V2b_D_Alu.py --model alu'
```
`--model alufit` if the 11-04 fit turns out right for arm 2 (open question 25). `--list` shows the plans for the chosen model.
