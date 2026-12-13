"""Ciò che le scene 2D di questo progetto hanno in comune.

- OUT: cartella delle uscite (build/ibrido-toyota/2d, fuori da git)
- kin(v_kmh, giri_motore): velocità degli alberi della P410, dalla libreria
- gears(): profili 2D degli ingranaggi, scritti da models.py
- psd(...): ripartitore visto di fronte
- le primitive di openmech.draw2d (page, T, C, nomogram, gauge, ...)
"""
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from openmech.draw2d import page, T, fmt, C, nomogram, gauge, planetary_front, gpath  # noqa: E402,F401
from openmech.kinematics.ths import speeds as kin  # noqa: E402,F401

BUILD = ROOT / "build" / "ibrido-toyota"
OUT = BUILD / "2d"
OUT.mkdir(parents=True, exist_ok=True)

_G = None


def gears():
    """Profili 2D (shapely) di ripartitore, riduttore di MG2, rinvio e finale: dict(G, Z, m, a1, a2)."""
    global _G
    if _G is None:
        f = BUILD / "gears.pkl"
        if not f.exists():
            raise SystemExit(f"manca {f}: lancia prima  python3 projects/ibrido-toyota/models.py")
        _G = pickle.loads(f.read_bytes())
    return _G


def psd(cx, cy, sc, th, ps, K=None, arrows=True):
    """Ripartitore visto di fronte, con frecce di rotazione."""
    D = gears()
    G = D["G"]
    return planetary_front(dict(sun=G["sun"], planet=G["pin"], ring=G["ringP"]), D["Z"], D["a1"], cx, cy, sc, th, ps, K, arrows)
