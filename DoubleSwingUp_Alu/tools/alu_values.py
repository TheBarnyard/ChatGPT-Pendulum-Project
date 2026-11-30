"""Aluminum arm 1 (2026-11-30, hypothetical): arm_1_3dp machined from 6061-T6511 instead of printed PLA.
Same shape as the team STL (200 mm hinge-to-hub, 30 x 8 mm bar, Ø40 hub); all other arm 1 parts unchanged.
STL (NewArmModel_v2/mass_properties.json, row 'Arm 1 printed arm'): volume 51445 mm^3, CoM 99.74 mm from
the small hole, Izz about CoM = 143634 g mm^2 at 34.5 g (shape only: k^2 = 4163 mm^2).
Printed bar 34.5 g = 54 % of solid PLA (1.24 g/cm^3), so the infill does not matter here: the aluminum
part is solid. Barney's 2026-11-20 model has the bar as a uniform 34.5 g rod 0..200 mm; swap it for the
solid aluminum STL shape. usage: python3 alu_values.py"""
import math
RHO_AL = 2.70e-3            # g/mm^3, 6061
V_STL = 51445.1             # mm^3
C_STL = 0.09974             # m
K2_STL = 143633.8 / 34.5 * 1e-6   # m^2, Izz about CoM per unit mass
M_PLA = 0.0345; L1 = 0.200
m_al = RHO_AL * V_STL / 1000          # kg
# Barney's 2026-11-20 arm 1 (PLA): mass, CoM, I about CoM
m0, c0, Ic0 = 0.165400, 0.169095, 3.58603e-4
Ip0 = Ic0 + m0 * c0 ** 2
# remove the uniform PLA rod, add the aluminum STL body
rod_p, rod_Ip = M_PLA * L1 / 2, M_PLA * L1 ** 2 / 3
al_p, al_Ip = m_al * C_STL, m_al * (K2_STL + C_STL ** 2)
m1 = m0 - M_PLA + m_al
p1 = m0 * c0 - rod_p + al_p
Ip1 = Ip0 - rod_Ip + al_Ip
c1 = p1 / m1
Ic1 = Ip1 - m1 * c1 ** 2
dM, dP, dJ = m_al - M_PLA, al_p - rod_p, al_Ip - rod_Ip   # what the swap adds (mass, first moment, Izz pivot)
def T(Ip, m, c): return 2 * math.pi * math.sqrt(Ip / (m * 9.81 * c))
# double ratios (arm 2 = Barney's 2026-11-20 arm 2), normalised by J1 like arm_ratios()
m2, c2, I2 = 0.174025, 0.209476, 6.69226e-4
B1abs, B2abs = 1.62994e-4, 1.23589e-4
def ratios(m1, c1, I1):
    J1 = I1 + m1 * c1 ** 2 + m2 * L1 ** 2
    return {"P1": (m1 * c1 + m2 * L1) / J1, "P2": m2 * c2 / J1, "J2r": (I2 + m2 * c2 ** 2) / J1,
            "H": m2 * L1 * c2 / J1, "B1": B1abs / J1, "B2": B2abs / J1, "J1": J1}
# 11-04 fit with the same swap: needs the fit's absolute J1. Take arm 1 = Barney's (matches the rig
# period) and arm 2 from the fit ratios: J1 = J1 of the new values scaled so P1 matches is ill-posed,
# so use the twin's J1 for the fit (8.956e-3, STL arm 1) and, as a check, the new values' J1 (12.05e-3).
FIT = {"P1": 5.2253, "P2": 2.0148, "J2r": 0.4506, "H": 0.4027, "B1": 0.0182, "B2": 0.0138}
def fit_alu(J1):
    s = J1 / (J1 + dJ)
    out = {k: v * s for k, v in FIT.items()}
    out["P1"] = (FIT["P1"] * J1 + dP) / (J1 + dJ)
    return out
if __name__ == "__main__":
    print(f"aluminum bar: {m_al*1000:.1f} g (PLA {M_PLA*1000:.1f} g, +{dM*1000:.1f} g)")
    print(f"swap adds: first moment {dP*1000:.3f} g m... {dP:.5f} kg m, Izz pivot {dJ:.4e} kg m^2")
    print(f"arm 1 PLA  : {m0*1000:.1f} g, CoM {c0*1000:.1f} mm, Icm {Ic0:.4e}, Ipiv {Ip0:.4e}, T {T(Ip0,m0,c0):.3f} s")
    print(f"arm 1 ALU  : {m1*1000:.1f} g, CoM {c1*1000:.1f} mm, Icm {Ic1:.4e}, Ipiv {Ip1:.4e}, T {T(Ip1,m1,c1):.3f} s")
    for n, r in (("new (PLA)", ratios(m0, c0, Ic0)), ("alu", ratios(m1, c1, Ic1))):
        print(f"{n:10s}", " ".join(f"{k} {v:.4f}" for k, v in r.items()))
    for J1 in (8.956e-3, 12.049e-3):
        print(f"alufit J1={J1:.4e}:", " ".join(f"{k} {v:.4f}" for k, v in fit_alu(J1).items()))
    # hard-anodized? thinner stock? scale: mass of the bar alone scales with thickness (8 mm in the STL)
