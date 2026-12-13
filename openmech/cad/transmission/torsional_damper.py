"""Smorzatore torsionale con molle ad arco (tra motore e trasmissione ibrida).

Asse X, centrato in x=0. Porte 'input' (lato motore, -X) e 'output' (lato cambio, +X).
"""
import numpy as np
import trimesh

from ...core.component import Component, Port
from ...core.mesh import cq_cyl_x, cq_box, cq_to_mesh

DEFAULTS = dict(outer_d=270.0, width=28.0, hub_d=60.0, springs=6, spring_radius=100.0,
                coil_d=15.0, wire_d=3.4, coils=8, window=(40.0, 20.0, 52.0))


def build(**kw):
    import cadquery as cq
    p = {**DEFAULTS, **kw}
    W = p["width"]
    dm = cq_cyl_x(p["outer_d"] / 2, W, -W / 2).cut(cq_cyl_x(p["hub_d"] / 2, W + 12, -W / 2 - 6))
    n, rs = p["springs"], p["spring_radius"]
    for k in range(n):
        a = k * 2 * np.pi / n + np.pi / n
        win = cq.Workplane().add(cq_box(*p["window"], (0, rs, 0))).rotate((0, 0, 0), (1, 0, 0), np.degrees(a)).val()
        dm = dm.cut(win)
    springs = []
    for k in range(n):
        a = k * 2 * np.pi / n + np.pi / n
        for j in range(p["coils"]):
            b = a - 0.21 + j * 0.06
            t = trimesh.creation.torus(major_radius=p["coil_d"] / 2, minor_radius=p["wire_d"] / 2, major_sections=16, minor_sections=6)
            t.apply_transform(trimesh.transformations.rotation_matrix(b, (1, 0, 0)))
            t.apply_translation((0, rs * np.cos(b), rs * np.sin(b)))
            springs.append(t)
    ports = {"input": Port((-W / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face", "lato motore"),
             "output": Port((W / 2, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "lato trasmissione"),
             "axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "axis")}
    info = dict(band="D", groups=dict(damper="steelD", springs="steel"))
    return Component("torsional_damper", {"damper": cq_to_mesh(dm, 0.4), "springs": trimesh.util.concatenate(springs)}, ports, p, info)
