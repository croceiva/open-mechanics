"""Macchina elettrica a magneti permanenti interni (IPM): statore a cave, testate degli
avvolgimenti, rotore con magneti a V.

Asse X, centrata in x=0. Parti: stator, windings (fissi), rotor, magnets (rotanti).
Porte: 'axis' (asse del rotore), 'drive' e 'rear' (facce del rotore).
Valori predefiniti: MG1 del modello Prius (misure plausibili, fascia D).
"""
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from ...core.component import Component, Port
from ...core.mesh import helical_mesh

DEFAULTS = dict(stator_od=190.0, stator_id=116.0, slots=48, length=42.0, rotor_od=114.0, rotor_id=40.0, poles=8,
                slot_depth=18.0, endturn_thick=16.0, magnet=(18.0, 4.4), magnet_v=0.45, magnet_depth=16.0, magnet_spread=12.0)


def build(name="electric_machine", **kw):
    p = {**DEFAULTS, **kw}
    ro, ri, L = p["stator_od"] / 2, p["stator_id"] / 2, p["length"]
    g = Point(0, 0).buffer(ro, resolution=96).difference(Point(0, 0).buffer(ri, resolution=96))
    for k in range(p["slots"]):
        sl = Polygon([(ri - 1, -2.2), (ri + p["slot_depth"], -3.6), (ri + p["slot_depth"], 3.6), (ri - 1, 2.2)])
        g = g.difference(affinity.rotate(sl, 2 * np.pi * k / p["slots"], origin=(0, 0), use_radians=True))
    stator = helical_mesh(g, L, 0, layers=1)

    def endturn(rm, thick, side):
        prof = [(rm - thick / 2, 0), (rm + thick / 2, 0), (rm + thick / 2, 10), (rm, 18), (rm - thick / 2, 10)]
        m = trimesh.creation.revolve(np.array(prof), sections=96)
        m.apply_transform(trimesh.transformations.rotation_matrix(side * np.pi / 2, (0, 1, 0)))
        m.apply_translation((side * L / 2, 0, 0))
        return m
    windings = trimesh.util.concatenate([endturn(ri + 11, p["endturn_thick"], s) for s in (1, -1)])

    rro, rri, Lr = p["rotor_od"] / 2, p["rotor_id"] / 2, L - 2
    g = Point(0, 0).buffer(rro, resolution=96).difference(Point(0, 0).buffer(rri, resolution=48))
    mags = []
    mw, mt = p["magnet"]
    for k in range(p["poles"]):
        a = 2 * np.pi * k / p["poles"]
        for s in (1, -1):
            mg = Polygon([(-mw / 2, -mt / 2), (mw / 2, -mt / 2), (mw / 2, mt / 2), (-mw / 2, mt / 2)])
            mg = affinity.rotate(mg, s * p["magnet_v"], origin=(0, 0), use_radians=True)
            mg = affinity.translate(mg, rro - p["magnet_depth"], s * p["magnet_spread"])
            mg = affinity.rotate(mg, a, origin=(0, 0), use_radians=True)
            g = g.difference(mg.buffer(0.6))
            mags.append(mg)
    rotor = helical_mesh(g, Lr, 0, layers=1)
    magnets = helical_mesh(unary_union(mags), Lr - 2, 0, layers=1)
    parts = {"stator": stator, "windings": windings, "rotor": rotor, "magnets": magnets}
    ports = {"axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "asse del rotore"),
             "drive": Port((Lr / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face"),
             "rear": Port((-Lr / 2, 0, 0), (-1, 0, 0), (0, 1, 0), "face")}
    info = dict(band="D", groups=dict(stator="lam", windings="cu", rotor="rotor", magnets="mag"),
                moving=["rotor", "magnets"], fixed=["stator", "windings"])
    return Component(name, parts, ports, p, info)
