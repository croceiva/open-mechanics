"""Contagiri a lancetta in stile ologramma (zero in alto, avanti a destra)."""
import math

from .hologram import T, C, fmt


def gauge(cx, cy, r, val, key, lim=14000, label=None):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#081428" fill-opacity=".7" stroke="{C[key]}" stroke-opacity=".35" stroke-width="2"/>'
    for k in range(-14, 15):
        a = math.radians(-90 + k / 14 * 135)
        rr = r - (14 if k % 2 == 0 else 8)
        s += f'<line x1="{cx + r * math.cos(a):.1f}" y1="{cy + r * math.sin(a):.1f}" x2="{cx + rr * math.cos(a):.1f}" y2="{cy + rr * math.sin(a):.1f}" stroke="{C[key]}" stroke-opacity="{.6 if k == 0 else .3}" stroke-width="{2 if k == 0 else 1}"/>'
    f = max(-1, min(1, val / lim))
    a0, a1 = math.radians(-90), math.radians(-90 + f * 135)
    large = 1 if abs(f * 135) > 180 else 0
    sw = 1 if f > 0 else 0
    rr = r - 24
    if abs(f) > 0.005:
        s += f'<path d="M{cx + rr * math.cos(a0):.1f},{cy + rr * math.sin(a0):.1f} A{rr},{rr} 0 {large} {sw} {cx + rr * math.cos(a1):.1f},{cy + rr * math.sin(a1):.1f}" fill="none" stroke="{C[key]}" stroke-width="8" stroke-linecap="round" filter="url(#gl)"/>'
    s += f'<line x1="{cx}" y1="{cy}" x2="{cx + (r - 30) * math.cos(a1):.1f}" y2="{cy + (r - 30) * math.sin(a1):.1f}" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="7" fill="{C[key]}"/>'
    s += T(cx, cy + r * 0.52, 26, fmt(val), '#E6F2FF', 'middle', 'JB')
    if label:
        s += T(cx, cy + r + 38, 22, label, C[key], 'middle', 'JB')
    return s
