"""Cinematica contro i casi verificati a mano in data/transmissions/toyota-p410.json."""
import math

from openmech import data
from openmech.kinematics import willis, piston_position, rod_angle

D = data.load("transmissions", "toyota-p410")
V = {k: x["v"] for k, x in D["values"].items()}
CHK = D["checks"]


def speeds(v_kmh, ne):
    ps, rd = V["psd_teeth"], V["mg2_reducer_teeth"]
    wheel = v_kmh / 3.6 / CHK["wheel_radius_m"] / (2 * math.pi) * 60
    cg, fd = V["counter_gear_teeth"], V["final_drive_teeth"]
    ring = wheel * cg["driven"] / cg["drive"] * fd["ring"] / fd["pinion"]   # rapporto esatto, non 3,267 arrotondato
    mg1, _, _ = willis(ps["sun"], ps["ring"], carrier=ne, ring=ring)
    return dict(wheel_rpm=wheel, ring_rpm=ring, mg1_rpm=mg1, mg2_rpm=ring * rd["ring"] / rd["sun"])


def test_checks():
    for name, c in CHK.items():
        if not isinstance(c, dict):
            continue
        s = speeds(c["v_kmh"], c["engine_rpm"])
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
