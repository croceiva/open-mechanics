"""Diagramma a leva (nomogramma) di un epicicloidale: le velocità di sole, portatreno e corona
stanno su una retta. Assi: sole a sinistra, corona a destra, portatreno a Zr/(Zs+Zr)."""
from .hologram import T, C, fmt


def nomogram(x0, y0, w, h, K, tq=None, lim=None, labels=True, big=True, zs=30, zr=78,
             keys=("mg1", "ne", "ring"), names=("MG1", "MOTORE", "CORONA"), colors=("mg1", "eng", "ring")):
    """K: dizionario con le velocità (rpm) agli indici 'keys' (sole, portatreno, corona).
    tq: frecce di coppia {colore: +1/-1}. Valori predefiniti: ripartitore THS (30/78)."""
    vs, vc, vr = (K[k] for k in keys)
    if lim is None:
        lim = 6000 if max(abs(vs), abs(vc), abs(vr)) < 5800 else 12000
    xs, xr = x0, x0 + w
    xc = x0 + w * zr / (zs + zr)
    Y = lambda r: y0 + h / 2 - (max(-lim, min(lim, r)) / lim) * (h / 2)
    s = ''
    for k in range(-lim, lim + 1, 1000 if lim <= 6000 else 2000):
        s += f'<line x1="{xs - 30}" x2="{xr + 30}" y1="{Y(k):.1f}" y2="{Y(k):.1f}" stroke="#4FC3FF" stroke-opacity="{.22 if k == 0 else .06}" stroke-width="{1.5 if k == 0 else 1}"/>'
    for xx, key in zip((xs, xc, xr), colors):
        s += f'<line x1="{xx}" x2="{xx}" y1="{y0}" y2="{y0 + h}" stroke="{C[key]}" stroke-opacity=".55" stroke-width="2"/>'
    ys, yc, yr = Y(vs), Y(vc), Y(vr)
    s += f'<line x1="{xs}" y1="{ys:.1f}" x2="{xr}" y2="{yr:.1f}" stroke="#BDEBFF" stroke-width="{7 if big else 5}" stroke-linecap="round" filter="url(#gl2)" opacity=".9"/>'
    s += f'<line x1="{xs}" y1="{ys:.1f}" x2="{xr}" y2="{yr:.1f}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>'
    for xx, yy, key in zip((xs, xc, xr), (ys, yc, yr), colors):
        s += f'<circle cx="{xx}" cy="{yy:.1f}" r="{13 if big else 9}" fill="#050C18" stroke="{C[key]}" stroke-width="3" filter="url(#gl)"/><circle cx="{xx}" cy="{yy:.1f}" r="{5 if big else 3.5}" fill="{C[key]}"/>'
    if tq:
        for xx, yy, key in zip((xs, xc, xr), (ys, yc, yr), colors):
            t = tq.get(key, 0)
            if t:
                L = 70 * abs(t)
                d = -1 if t > 0 else 1
                off = d * 20
                s += f'<line x1="{xx + 26}" y1="{yy + off:.1f}" x2="{xx + 26}" y2="{yy + off + d * L:.1f}" stroke="{C[key]}" stroke-width="4" marker-end="url(#ah)"/>'
    if labels:
        for xx, key, n in zip((xs, xc, xr), colors, names):
            s += T(xx, y0 + h + 38, 22, n, C[key], 'middle', 'JB')
        for xx, yy, v in zip((xs, xc, xr), (ys, yc, yr), (vs, vc, vr)):
            s += T(xx - 22, yy - 18, 18, fmt(v), '#E6F2FF', 'end', 'JB', .85)
    return s
