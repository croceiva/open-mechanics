"""Vista frontale di un epicicloidale disegnata dai profili veri (SVG), con frecce di rotazione."""
import math

import numpy as np
from shapely import affinity

from .hologram import C
from ..kinematics.phases import planet_phase, ring_phase


def gpath(g, tx, ty, sc, rot):
    """Profilo shapely -> path SVG (y verso l'alto), ruotato di rot e scalato di sc."""
    g = affinity.rotate(g, rot, origin=(0, 0), use_radians=True)
    d = ""
    for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
        for ring in [p.exterior] + list(p.interiors):
            xy = np.asarray(ring.coords)
            d += "M" + " L".join(f"{tx + x * sc:.1f},{ty - y * sc:.1f}" for x, y in xy) + "Z "
    return d


def planetary_front(G, Z, a, cx, cy, sc, th, ps, K=None, arrows=True, planets=4, pin_r=7,
                    keys=dict(sun="mg1", carrier="eng", ring="ring"), speeds=("mg1", "ne", "ring")):
    """G: profili {'sun','planet','ring'}; Z: denti {'s','p','r'}; a: interasse.
    th: angolo del portatreno, ps: angolo del sole (rad). K: velocità per le frecce."""
    phr = ring_phase(th, ps, Z['s'], Z['p'], Z['r'])
    s = f'<path d="{gpath(G["ring"], cx, cy, sc, phr)}" fill="{C[keys["ring"]]}" fill-opacity=".10" stroke="{C[keys["ring"]]}" stroke-width="1.5" fill-rule="evenodd" filter="url(#gl)"/>'
    s += f'<path d="{gpath(G["sun"], cx, cy, sc, ps)}" fill="{C[keys["sun"]]}" fill-opacity=".16" stroke="{C[keys["sun"]]}" stroke-width="1.5" fill-rule="evenodd" filter="url(#gl)"/>'
    for i in range(planets):
        t = th + i * 2 * math.pi / planets
        ph = planet_phase(t, ps, Z['s'], Z['p'])
        px, py = cx + a * math.cos(t) * sc, cy - a * math.sin(t) * sc
        s += f'<path d="{gpath(G["planet"], px, py, sc, ph)}" fill="{C[keys["carrier"]]}" fill-opacity=".14" stroke="{C[keys["carrier"]]}" stroke-width="1.4" fill-rule="evenodd"/>'
        s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pin_r * sc:.1f}" fill="none" stroke="{C[keys["carrier"]]}" stroke-width="2"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{a * sc:.1f}" fill="none" stroke="{C[keys["carrier"]]}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 8"/>'
    if arrows and K:
        for key, rad, val in ((keys["sun"], 20, K[speeds[0]]), (keys["carrier"], a, K[speeds[1]]), (keys["ring"], 98, K[speeds[2]])):
            if abs(val) < 30:
                continue
            span = min(160, abs(val) / 12000 * 160 + 25)
            start = 60 if key != keys["carrier"] else 200
            d = 1 if val > 0 else -1
            a0, a1_ = math.radians(start), math.radians(start + d * span)
            rr = (rad + (10 if key == keys["ring"] else 0)) * sc
            x0_, y0_ = cx + rr * math.cos(a0), cy - rr * math.sin(a0)
            x1_, y1_ = cx + rr * math.cos(a1_), cy - rr * math.sin(a1_)
            s += f'<path d="M{x0_:.1f},{y0_:.1f} A{rr:.1f},{rr:.1f} 0 0 {0 if d > 0 else 1} {x1_:.1f},{y1_:.1f}" fill="none" stroke="{C[key]}" stroke-width="{4 + 3 * abs(val) / 12000:.1f}" marker-end="url(#ah)" filter="url(#gl)"/>'
    return s
