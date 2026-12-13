"""Manovellismo di spinta: pistone, biella, manovella (asse cilindro = +Y, albero lungo X).

Angolo di manovella a: 0 = perno in alto (+Y), positivo da +Y verso +Z.
"""
import math


def piston_position(a, r, L, offset=0.0):
    """Quota dello spinotto sull'asse del cilindro: y = r·cos a + sqrt(L² − (r·sin a)²) + offset."""
    return r * math.cos(a) + math.sqrt(L * L - (r * math.sin(a)) ** 2) + offset


def rod_angle(a, r, L):
    """Angolo della biella attorno a X (0 = verticale), nella convenzione da +Y verso +Z."""
    pz = r * math.sin(a)
    return math.atan2(-pz, math.sqrt(L * L - pz * pz))


def crank_slider_pose(a, r, L):
    """Posizioni nel piano (y, z): perno di manovella, spinotto, angolo di biella."""
    py, pz = r * math.cos(a), r * math.sin(a)
    yp = piston_position(a, r, L)
    return dict(crankpin=(py, pz), wristpin=(yp, 0.0), rod=rod_angle(a, r, L))
