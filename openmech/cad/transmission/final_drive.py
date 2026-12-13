"""Riduzione finale a ruote elicoidali e scatola del differenziale (semplificata).
Pignone e corona centrati sui rispettivi assi (l'assieme li mette a interasse)."""
import math

from shapely.geometry import Point

from ...core import data
from ...core.component import Component, Port
from ...core.mesh import cyl_x, concat
from ..elements.involute import ext_gear
from ..elements.helical import gear_mesh

DEFAULTS = dict(module=3.0, beta_deg=20.0, width=30.0, x=-10.0)


def build(gearset="manual-5sp-illustrative", **kw):
    p = {**DEFAULTS, **kw}
    z1, z2 = data.values("transmissions", gearset)["final"]
    mt = p["module"] / math.cos(math.radians(p["beta_deg"]))
    pin = gear_mesh(ext_gear(z1, mt).difference(Point(0, 0).buffer(20)), z1, mt, p["width"], p["beta_deg"], +1, x=p["x"], simplify=0.04, shrink=0)
    ring = gear_mesh(ext_gear(z2, mt).difference(Point(0, 0).buffer(60)), z2, mt, p["width"], p["beta_deg"], -1, x=p["x"], simplify=0.04, shrink=0)
    diff = concat([cyl_x(60, 70, -10, 0), cyl_x(30, 40, -60), cyl_x(30, 40, 40)])
    A = mt * (z1 + z2) / 2
    ports = {"pinion": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft"), "ring": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft")}
    info = dict(band="D", groups=dict(pinion="steel", ring="steel", diff="steelD"), center_distance=A, ratio=z2 / z1)
    return Component("final_drive", {"pinion": pin, "ring": ring, "diff": diff}, ports, {**p, "gearset": gearset}, info)


def preview(direction=-2.2, **kw):
    """Pignone e corona a interasse, per vederli o fotografarli."""
    import trimesh
    from ...core.component import Assembly
    fd = build(**kw)
    A = fd.info["center_distance"]
    a = Assembly("final_drive_preview")
    a.add("pinion", fd.subset("pinion", "final.pinion"))
    a.add("ring", fd.subset(["ring", "diff"], "final.ring"),
          trimesh.transformations.translation_matrix((0, A * math.cos(direction), A * math.sin(direction))))
    return a
