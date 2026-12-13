"""Primitive geometriche condivise: estrusione elicoidale di profili 2D, cilindri lungo X,
conversione CadQuery -> trimesh.

Convenzione di tutta la libreria: unità in mm, assi di rotazione lungo X,
angolo 0 su +Y, angoli positivi da +Y verso +Z.
"""
from __future__ import annotations

import numpy as np
import trimesh
import mapbox_earcut as earcut

R = trimesh.transformations.rotation_matrix


def polys_of(g):
    """Lista dei poligoni di un Polygon o MultiPolygon shapely."""
    return list(g.geoms) if g.geom_type == "MultiPolygon" else [g]


def helical_mesh(g, width, twist_per_mm=0.0, layers=8):
    """Estrude un poligono shapely (anche con fori) lungo X, centrato in x=0, con torsione.

    twist_per_mm = tan(beta) / r_primitivo per un dente elicoidale; 0 per un'estrusione dritta.
    """
    V, F = [], []
    if not twist_per_mm:
        layers = 1
    xs = np.linspace(-width / 2, width / 2, layers + 1)
    for poly in polys_of(g):
        rings = [np.asarray(poly.exterior.coords)[:-1]] + [np.asarray(i.coords)[:-1] for i in poly.interiors]
        for ring in rings:
            n = len(ring)
            base = len(V)
            for x in xs:
                t = x * twist_per_mm
                c, s = np.cos(t), np.sin(t)
                u = ring[:, 0] * c - ring[:, 1] * s
                v = ring[:, 0] * s + ring[:, 1] * c
                V.extend((x, u[i], v[i]) for i in range(n))
            for L in range(layers):
                for i in range(n):
                    a = base + L * n + i
                    b = base + L * n + (i + 1) % n
                    c2 = base + (L + 1) * n + (i + 1) % n
                    d = base + (L + 1) * n + i
                    F.append((a, b, c2))
                    F.append((a, c2, d))
        verts2 = np.concatenate(rings).astype(np.float64)
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        tri = earcut.triangulate_float64(verts2, ends).reshape(-1, 3)
        for x, flip in ((xs[0], True), (xs[-1], False)):
            t = x * twist_per_mm
            c, s = np.cos(t), np.sin(t)
            base = len(V)
            V.extend((x, p[0] * c - p[1] * s, p[0] * s + p[1] * c) for p in verts2)
            for a, b, cc in tri:
                F.append((base + a, base + cc, base + b) if flip else (base + a, base + b, base + cc))
    m = trimesh.Trimesh(np.array(V), np.array(F), process=True)
    m.fix_normals()
    return m


def extrude_x(g, width, x=0.0, twist_per_mm=0.0, layers=6, simplify=None, shrink=0.0):
    """helical_mesh con semplificazione del profilo e traslazione in x.

    shrink: gioco radiale tolto al profilo (buffer negativo), utile per ingranaggi che si toccano.
    """
    if shrink:
        g = g.buffer(-shrink)
    if simplify:
        g = g.simplify(simplify, preserve_topology=True)
    m = helical_mesh(g, width, twist_per_mm, layers=layers)
    if x:
        m.apply_translation((x, 0, 0))
    return m


def cyl_x(r, length, x=0.0, r_in=0.0, sections=64, y=0.0, z=0.0):
    """Cilindro (o tubo se r_in>0) con asse X, centrato in (x, y, z)."""
    if r_in > 0:
        m = trimesh.creation.annulus(r_in, r, length, sections=sections)
    else:
        m = trimesh.creation.cylinder(r, length, sections=sections)
    m.apply_transform(R(np.pi / 2, (0, 1, 0)))
    m.apply_translation((x, y, z))
    return m


def concat(meshes):
    return trimesh.util.concatenate([m for m in meshes if m is not None])


# ---------------------------------------------------------------- CadQuery
# CadQuery si importa solo quando serve: è pesante e non tutti i componenti lo usano.
def _cq():
    import cadquery as cq
    return cq


def cq_cyl_x(r, h, x0, y=0.0, z=0.0):
    """Cilindro solido CadQuery con asse X che parte da x0 (non centrato)."""
    cq = _cq()
    return cq.Solid.makeCylinder(r, h, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def cq_cyl_y(r, h, y0, x=0.0, z=0.0):
    cq = _cq()
    return cq.Solid.makeCylinder(r, h, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def cq_box(sx, sy, sz, c):
    """Parallelepipedo CadQuery centrato in c."""
    cq = _cq()
    return cq.Solid.makeBox(sx, sy, sz, cq.Vector(c[0] - sx / 2, c[1] - sy / 2, c[2] - sz / 2))


def cq_yz_extrude(points_yz, x0, depth):
    """Estrude lungo +X, da x0 per depth mm, un contorno chiuso dato come lista di punti (y, z)."""
    cq = _cq()
    pts = [(float(a), float(b)) for a, b in points_yz]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(depth).val()


def ring_yz(poly, swap=False):
    """Contorno esterno di un poligono shapely come lista di punti (y, z).
    swap=True scambia le coordinate: il poligono è disegnato con (u=Z, v=Y)."""
    xy = np.array(poly.exterior.coords)[:-1]
    return [(p[1], p[0]) for p in xy] if swap else [tuple(p) for p in xy]


def cq_to_mesh(shape, tol=0.2, ang=0.25, process=False):
    """Tassella un solido CadQuery in un trimesh con normali coerenti."""
    s = shape.val() if hasattr(shape, "val") else shape
    v, f = s.tessellate(tol, ang)
    m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f), process=process)
    m.merge_vertices()
    m.fix_normals()
    return m
