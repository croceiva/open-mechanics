"""Cinematica contro i casi verificati a mano in data/transmissions/toyota-p410.json."""
import math

from openmech.core import data
from openmech.kinematics import piston_position, rod_angle
from openmech.kinematics.ths import speeds

D = data.load("transmissions", "toyota-p410")
V = {k: x["v"] for k, x in D["values"].items()}
CHK = D["checks"]


def test_checks():
    for name, c in CHK.items():
        if not isinstance(c, dict):
            continue
        s = speeds(c["v_kmh"], c["engine_rpm"], wheel_radius_m=CHK["wheel_radius_m"])
        s = dict(wheel_rpm=s["wheel"], ring_rpm=s["ring"], mg1_rpm=s["mg1"], mg2_rpm=s["mg2"])
        for k, ref in c.items():
            if k in s:
                assert abs(s[k] - ref) <= 1.5, (name, k, s[k], ref)


def test_ratio():
    cg, fd = V["counter_gear_teeth"], V["final_drive_teeth"]
    assert abs(cg["driven"] / cg["drive"] * fd["ring"] / fd["pinion"] - V["ring_to_wheel_ratio"]) < 1e-3


def test_crank_slider():
    r, L = 44.15, 142.0
    assert abs(piston_position(0, r, L) - (r + L)) < 1e-9          # punto morto superiore
    assert abs(piston_position(math.pi, r, L) - (L - r)) < 1e-9    # punto morto inferiore
    assert rod_angle(0, r, L) == 0
