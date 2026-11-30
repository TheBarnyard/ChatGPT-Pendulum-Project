"""usage: python3 make_alu.py PythonMaster2_swingup_V2b_D_NewArms_Fine.py PythonMaster2_swingup_V2b_D_Alu.py
Make the aluminum-arm-1 double script from the Fine one (which stays unchanged). Adds two arm models:
  --model alu     Barney's 2026-11-20 values with arm 1's printed bar swapped for 6061 aluminum (tools/alu_values.py)
  --model alufit  the 2026-11-04 rig fit with the same swap added
Plans double_swingup_ALU_<name>.json / double_swingup_ALUFIT_<name>.json. Default model stays 'new', so
without --model the copy runs exactly like the Fine script."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


rep('# PythonMaster2_swingup_V2b_D_NewArms_Fine.py: COPY of', '''# PythonMaster2_swingup_V2b_D_Alu.py: COPY of PythonMaster2_swingup_V2b_D_NewArms_Fine.py with an
# ALUMINUM ARM 1 option (2026-11-30, hypothetical; the Fine file is not changed). Changes only:
#   - --model alu: arm 1's main printed part (arm_1_3dp, 34.5 g PLA) machined from 6061-T6511
#     (2.70 g/cm^3, same STL shape, solid): 138.9 g. Hub parts, bearings, shaft, electronics and arm 2
#     unchanged. Arm 1 = 269.8 g, CoM 142.2 mm, I about CoM 1.1305e-3 kg m^2 (was 165.4 g, 169.1 mm,
#     3.586e-4). Ratios P1 5.401 P2 2.691 J2r 0.613 H 0.538 (new values: 5.210 3.026 0.689 0.605).
#   - --model alufit: the 2026-11-04 rig fit with the same aluminum swap added (J1 of the new values).
#   - plans double_swingup_ALU_<name>.json / double_swingup_ALUFIT_<name>.json, re-planned for those arms.
#   - Default stays --model new (= the Fine script). Balance LQR gains are worked out from the model at
#     start, so they follow --model automatically.
# PythonMaster2_swingup_V2b_D_NewArms_Fine.py: COPY of''')

rep('''BLEND_MODELS = {f"b{p}": p / 100 for p in range(10, 60, 10)}   # b10 ... b50
''', '''BLEND_MODELS = {f"b{p}": p / 100 for p in range(10, 60, 10)}   # b10 ... b50
# ALUMINUM ARM 1 (2026-11-30, hypothetical, tools/alu_values.py): arm_1_3dp machined from 6061-T6511
# (2.70 g/cm^3) in the STL's shape (51445 mm^3, solid) = 138.9 g instead of 34.5 g printed. Everything
# else on arm 1 (shaft holder, sensor mount, XIAO, LiPo, 608s, joint-2 shaft, collars) unchanged.
# Swap: remove the uniform 34.5 g PLA rod (0..200 mm), add the aluminum part (CoM 99.74 mm, k^2 4163 mm^2).
ALU_ARM1 = (0.269794, 0.142231, 1.13054e-3)   # mass kg, pivot to CoM m, I about CoM kg m^2
# What the swap adds to link 1: first moment kg m, inertia about the main pivot kg m^2.
ALU_DP, ALU_DJ = 0.0104040, 1.50010e-3
# The 2026-11-04 fit + the swap, using J1 = 0.012049 kg m^2 (new values) as the fit's absolute scale.
ALUFIT_RATIOS = {"P1": 5.4147, "P2": 1.7917, "J2r": 0.4007, "H": 0.3581, "B1": 0.0162, "B2": 0.0123}
ALU_MODELS = ("alu", "alufit")
''')

rep('''    ap.add_argument("--model", choices=("new", "fit", *BLEND_MODELS), default=ARM_MODEL,''',
    '''    ap.add_argument("--model", choices=("new", "fit", *BLEND_MODELS, *ALU_MODELS), default=ARM_MODEL,''')
rep('''                         "b10 ... b50 = the fit moved 10 ... 50 %% of the way to the new values")''',
    '''                         "b10 ... b50 = the fit moved 10 ... 50 %% of the way to the new values, "
                         "alu = new values with an aluminum arm 1 bar, alufit = the fit with an aluminum arm 1 bar")''')
rep('''        PLAN_PREFIX = f"double_swingup_{ARM_MODEL.upper()}_"
    TRAJECTORY_FILE = HERE / f"{PLAN_PREFIX}{SWING_PATH}.json"
    _r = arm_ratios()''', '''        PLAN_PREFIX = f"double_swingup_{ARM_MODEL.upper()}_"
    if ARM_MODEL == "alu":
        ARM1_MASS_KG, ARM1_COM_M, ARM1_INERTIA_KG_M2 = ALU_ARM1
        SYSID_RATIOS = None
        PLAN_PREFIX = "double_swingup_ALU_"
    elif ARM_MODEL == "alufit":
        SYSID_RATIOS = ALUFIT_RATIOS
        PLAN_PREFIX = "double_swingup_ALUFIT_"
    TRAJECTORY_FILE = HERE / f"{PLAN_PREFIX}{SWING_PATH}.json"
    _r = arm_ratios()''')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst)
