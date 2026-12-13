"""Frizione monodisco a secco: disco con molle parastrappi, spingidisco con molla a
diaframma, cuscinetto reggispinta. Asse X.

Parti tutte centrate sull'asse; le quote in x sono quelle del modello del progetto ibrido-toyota (disco in
x=0). Porte: 'disc' (asse del disco, va sull'albero primario), 'flywheel' (faccia del volano).
"""
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon

from ...core.component import Component, Port
from ...core.mesh import extrude_x, cyl_x, concat

R = trimesh.transformations.rotation_matrix
DEFAULTS = dict(disc_r=(70.0, 105.0), disc_t=8.0, cover_r=120.0, fingers=18, damper_springs=6)


def build(**kw):
    p = {**DEFAULTS, **kw}
    ri, ro = p["disc_r"]
    disc = Point(0, 0).buffer(ro, resolution=96).difference(Point(0, 0).buffer(ri))
    springs = []
    for k in range(p["damper_springs"]):
        t = k * 2 * np.pi / p["damper_springs"]
        c = trimesh.creation.cylinder(8, 26, sections=16)
        c.apply_transform(R(t + np.pi / 2, (1, 0, 0)))
        c.apply_translation((0, 50 * np.cos(t), 50 * np.sin(t)))
        springs.append(c)
    disc_m = concat([extrude_x(disc, p["disc_t"], simplify=0.04), cyl_x(68, 3, 0, 22), cyl_x(22, 26, 0, 16)] + springs)
    cover = concat([cyl_x(118, 4, 22, 40), cyl_x(120, 30, 9, 114),
                    extrude_x(Point(0, 0).buffer(106).difference(Point(0, 0).buffer(72)), 12, x=2, simplify=0.04)])
    fingers = []
    n = p["fingers"]
    for k in range(n):
        t = k * 2 * np.pi / n
        pts = [(np.cos(t - 0.07) * 100, np.sin(t - 0.07) * 100), (np.cos(t + 0.07) * 100, np.sin(t + 0.07) * 100),
               (np.cos(t + 0.09) * 36, np.sin(t + 0.09) * 36), (np.cos(t - 0.09) * 36, np.sin(t - 0.09) * 36)]
        f = extrude_x(Polygon(pts), 2.5, simplify=0.04)
        v = f.vertices.copy()
        r = np.hypot(v[:, 1], v[:, 2])
        v[:, 0] += 18 + (100 - r) * 0.18
        f.vertices = v
        fingers.append(f)
    parts = {"disc": disc_m, "cover": concat([cover] + fingers), "bearing": cyl_x(34, 16, 0, 22)}
    ports = {"disc": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "bore", "mozzo scanalato sull'albero primario"),
             "flywheel": Port((-p["disc_t"] / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face")}
    info = dict(band="D", groups=dict(disc="steel", cover="steelD", bearing="shaft"),
                note="Il reggispinta è a x=0 come nel modello originale: va traslato in pagina.")
    return Component("clutch", parts, ports, p, info)
