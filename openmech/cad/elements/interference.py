"""Controllo di compenetrazione tra profili 2D che ingranano (area di sovrapposizione, mm²)."""
import numpy as np
from shapely import affinity


def _place(g, ph, cx=0.0, cy=0.0):
    return affinity.translate(affinity.rotate(g, ph, origin=(0, 0), use_radians=True), cx, cy)


def external_pair(A, za, B, zb, a, n=24, th=0.3):
    w = 0.0
    for k in range(n):
        pa = k / n * 2 * np.pi / za
        pb = th + np.pi - np.pi / zb + (za / zb) * (th - pa)
        w = max(w, _place(A, pa).intersection(_place(B, pb, a * np.cos(th), a * np.sin(th))).area)
    return w


def internal_pair(P, zp, Rg, zr, a, n=24, th=0.3):
    w = 0.0
    for k in range(n):
        pp = k / n * 2 * np.pi / zp
        pr = th + (zp / zr) * (pp - th + np.pi / zp)
        w = max(w, _place(P, pp, a * np.cos(th), a * np.sin(th)).intersection(_place(Rg, pr)).area)
    return w
