"""usage: python3 make_triple_alu.py PythonMaster3_triple_NewArms.py PythonMaster3_triple_Alu.py
Triple balance copy with --arms alu: arm 1's printed bar swapped for 6061 aluminum (see DoubleSwingUp_Alu/tools/alu_values.py).
The NewArms file is not changed; default --arms new runs exactly like it."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


rep('"""PythonMaster3_triple_NewArms.py - COPY of', '''"""PythonMaster3_triple_Alu.py - COPY of PythonMaster3_triple_NewArms.py with --arms alu (2026-11-30,
hypothetical aluminum arm 1: arm_1_3dp machined from 6061-T6511, same STL shape, 138.9 g instead of 34.5 g
PLA; arm 1 = 269.8 g, CoM 142.2 mm, I about CoM 1.1305e-3 kg m^2). Arms 2, 3 unchanged. Default --arms new
= the NewArms file. LQR gains are worked out from the arm values at start, so they follow --arms.

PythonMaster3_triple_NewArms.py - COPY of''')
rep('''# Viscous friction at the main pivot, joint 2 and joint 3, N m s/rad (relative rates).''',
    '''# Aluminum arm 1 (2026-11-30, hypothetical): (mass kg, CoM m, I about CoM kg m^2). --arms alu
ALU_ARM1 = (0.269794, 0.142231, 1.13054e-3)
# Viscous friction at the main pivot, joint 2 and joint 3, N m s/rad (relative rates).''')
rep('''        ARM3_PRESETS.update(OLD_ARMS[3])
''', '''        ARM3_PRESETS.update(OLD_ARMS[3])
    if args.arms == "alu":
        ARM_MASS_KG[0], ARM_COM_M[0], ARM_INERTIA_KG_M2[0] = ALU_ARM1
''')
rep('''    ap.add_argument("--arms", choices=("new", "old"), default="new",
                    help="arm values: new = 2026-11-20 estimates (default), old = PythonMaster3_triple.py's 2026-11-18 values")''',
    '''    ap.add_argument("--arms", choices=("new", "old", "alu"), default="new",
                    help="arm values: new = 2026-11-20 estimates (default), old = PythonMaster3_triple.py's 2026-11-18 values, "
                         "alu = new with an aluminum arm 1 bar")''')
rep('log("START", f"PythonMaster3_triple_NewArms.py ({args.arms}', 'log("START", f"PythonMaster3_triple_Alu.py ({args.arms}')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst)
