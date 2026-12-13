"""Biella a doppio T con cappello (linea di divisione), piede e testa.

Sistema locale: origine al centro della testa (perno di manovella), asse dei perni lungo X,
piede (spinotto) a (0, L, 0). Porte: 'big_end' va sul perno di manovella dell'albero,
'small_end' riceve la porta 'pin' del pistone.

Valori predefiniti: interasse 142 mm, plausibile per il 2ZR-FXE (fascia D).
"""
import numpy as np
from shapely.geometry import Point, Polygon

from ...core.component import Component, Port
from ...core.mesh import cq_cyl_x, cq_cyl_y, cq_box, cq_to_mesh, cq_yz_extrude, ring_yz

DEFAULTS = dict(
    length=142.0,          # interasse testa-piede
    width=22.0,            # larghezza (lungo X)
    big_end_bore=46.0,     # foro testa (perno di manovella 44 + bronzine)
    big_end_od=72.0,
    small_end_bore=21.2, small_end_od=31.0,
    beam=(30.0, 18.0),     # larghezza del fusto alla testa e al piede
    bolt_bosses=(30.0, 18.0), bolt_d=7.0,
    web_pocket_depth=5.0,
)


def build(**kw):
    p = {**DEFAULTS, **kw}
    L, W = p["length"], p["width"]
    b0, b1 = p["beam"]
    sh = Polygon([(-b0 / 2, 0), (b0 / 2, 0), (b1 / 2, L), (-b1 / 2, L)])
    sh = sh.union(Point(0, 0).buffer(p["big_end_od"] / 2, resolution=48)).union(Point(0, L).buffer(p["small_end_od"] / 2, resolution=32))
    bx, br = p["bolt_bosses"][0], p["bolt_bosses"][1] / 2
    for s in (1, -1):
        sh = sh.union(Point(s * bx, -4).buffer(br, resolution=16))
    rod = cq_yz_extrude(ring_yz(sh, swap=True), -W / 2, W)
    rod = rod.cut(cq_cyl_x(p["big_end_bore"] / 2, 40, -20)).cut(cq_cyl_x(p["small_end_bore"] / 2, 40, -20, y=L))
    # tasche del doppio T sulle due facce
    pk = Polygon([(-8, 44), (8, 44), (4, L - 26), (-4, L - 26)])
    d = p["web_pocket_depth"]
    rod = rod.cut(cq_yz_extrude(ring_yz(pk, swap=True), W / 2 - d, d)).cut(cq_yz_extrude(ring_yz(pk, swap=True), -W / 2, d))
    rod = rod.cut(cq_box(30, 0.8, 90, (0, -1, 0)))              # linea di divisione del cappello
    for s in (1, -1):
        rod = rod.cut(cq_cyl_y(p["bolt_d"] / 2, 40, -20, z=s * bx))  # fori delle viti
    ports = {
        "big_end": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "bore", "va sul perno di manovella (porta crankpin_i)"),
        "small_end": Port((0, L, 0), (1, 0, 0), (0, 1, 0), "bore", "riceve lo spinotto del pistone (porta pin)"),
    }
    info = dict(band="D", groups=dict(rod="steelD"), note="Biella a doppio T, misure plausibili.")
    return Component("connecting_rod", {"rod": cq_to_mesh(rod)}, ports, p, info)
