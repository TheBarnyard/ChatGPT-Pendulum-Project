# Triple balance with an aluminum arm 1 (hypothetical, 2026-11-30)

`PythonMaster3_triple_Alu.py` = copy of `PythonMaster3_triple_NewArms.py` (TripleBalance_NewArms, not changed) plus `--arms alu`: arm 1 = 269.8 g, CoM 142.2 mm, I about CoM 1.1305e-3 kg m² (printed: 165.4 g, 169.1 mm, 3.586e-4). Numbers: `../DoubleSwingUp_Alu/tools/alu_values.py`. Made by `tools/make_triple_alu.py`. LQR gains are worked out at start from the arm values, so nothing else changes.

## Fake rig check [SIM] (`tools/batch_alu.py`, plant Math/shared/nlink_cart.py from PUC)

| Script | True arms | Held |
|---|---|---|
| `--arms alu` | aluminum, clean (2) + rig radio (4) | 6/6, cart within 59-70 mm |
| unchanged (`--arms new`) | aluminum, clean (2) + rig radio (4) | **0/6**, angle-limit fault ~0.4 s after release |
| unchanged | printed, rig radio (4) | 4/4 (baseline) |

## Install and run on the Pi (fish: each line starts with bash)
```
bash -c 'mkdir -p ~/Desktop/TripleBalanceAlu && cd ~/Desktop/TripleBalanceAlu && B=https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/309f53d4e6bf062dea900e16c915ad36d097d1fe/TripleBalance_Alu && for f in $(curl -fsSL $B/FILES); do curl -fsSL -o $f $B/$f; done && sha256sum -c SHA256SUMS'
```
```
bash -c 'cd ~/Desktop/TripleBalanceAlu && $HOME/PythonLibraries/bin/python PythonMaster3_triple_Alu.py --arms alu --countdown 3'
```
