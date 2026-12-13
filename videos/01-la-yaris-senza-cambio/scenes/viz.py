"""Primitive 2D del video 01. Le funzioni generiche ora stanno nella libreria
(openmech.draw2d); qui restano la cinematica della P410 e gli alias usati dalle altre scene
(modes.py, extra*.py, clip_gas.py)."""
import math
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from openmech.draw2d import page, T, fmt, C, nomogram, gauge, planetary_front, gpath  # noqa: E402,F401
from openmech import data  # noqa: E402

# ---------------- cinematica P410 (dati in data/transmissions/toyota-p410.json)
_v = data.values("transmissions", "toyota-p410")
RW = data.values("vehicles", "prius-gen3")["wheel_radius_m"]
FDR = (_v["counter_gear_teeth"]["driven"] / _v["counter_gear_teeth"]["drive"]) * (_v["final_drive_teeth"]["ring"] / _v["final_drive_teeth"]["pinion"])
_ps, _rd = _v["psd_teeth"], _v["mg2_reducer_teeth"]


def kin(v, ne):
    wheel = v / 3.6 / RW / (2 * math.pi) * 60
    ring = wheel * FDR
    mg1 = ((_ps["sun"] + _ps["ring"]) * ne - _ps["ring"] * ring) / _ps["sun"]
    mg2 = ring * _rd["ring"] / _rd["sun"]
    return dict(mg1=mg1, ne=ne, ring=ring, mg2=mg2, wheel=wheel)


# ---------------- profili degli ingranaggi (generati da models/build_models.py)
_D = pickle.loads((HERE.parent / "models" / "gears.pkl").read_bytes())
G, Z, a1 = _D["G"], _D["Z"], _D["a1"]


def psd(cx, cy, sc, th, ps, K=None, arrows=True):
    """Ripartitore visto di fronte, con frecce di rotazione."""
    return planetary_front(dict(sun=G["sun"], planet=G["pin"], ring=G["ringP"]), Z, a1, cx, cy, sc, th, ps, K, arrows)
