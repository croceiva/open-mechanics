"""Volano con corona dentata d'avviamento. Asse X; faccia lato motore verso -X.
Porte: 'crank' (si monta sulla flangia dell'albero), 'clutch' (faccia d'attrito)."""
import math

from shapely.geometry import Point

from ...core.component import Component, Port
from ...core.mesh import extrude_x, concat
from ..elements.involute import ext_gear

DEFAULTS = dict(outer_r=138.0, width=22.0, hub_r=30.0, ring_z=110, ring_module=2.5, ring_width=14.0, ring_x=6.0)


def build(**kw):
    p = {**DEFAULTS, **kw}
    disk = Point(0, 0).buffer(p["outer_r"], resolution=96).difference(Point(0, 0).buffer(p["hub_r"]))
    rg = ext_gear(p["ring_z"], p["ring_module"]).difference(Point(0, 0).buffer(p["outer_r"] - 6))
    m = concat([extrude_x(disk, p["width"], simplify=0.04), extrude_x(rg, p["ring_width"], x=p["ring_x"], simplify=0.04)])
    W = p["width"]
    ports = {"crank": Port((-W / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face", "sulla flangia dell'albero motore"),
             "clutch": Port((W / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face", "faccia d'attrito per il disco frizione"),
             "axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "axis")}
    return Component("flywheel", {"flywheel": m}, ports, p, dict(band="D", groups=dict(flywheel="steelD")))
