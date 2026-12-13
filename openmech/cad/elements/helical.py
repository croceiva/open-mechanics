"""Da profilo 2D a ingranaggio 3D (dente dritto o elicoidale) lungo X."""
import math

from ...core.mesh import extrude_x


def transverse_module(m, beta_deg=0.0, module_type="transverse"):
    """Modulo trasversale. Se m è il modulo normale (utensile), mt = mn / cos(beta)."""
    return m / math.cos(math.radians(beta_deg)) if module_type == "normal" else m


def twist_rate(z, mt, beta_deg, hand=+1):
    """Torsione per mm di larghezza: tan(beta) / r_primitivo. hand = +1 o -1 (verso dell'elica).
    Due ruote esterne che ingranano hanno hand opposto; satellite e corona lo stesso."""
    if not beta_deg:
        return 0.0
    return hand * math.tan(math.radians(beta_deg)) / (z * mt / 2)


def gear_mesh(profile, z, mt, width, beta_deg=0.0, hand=+1, x=0.0, layers=6, simplify=0.02, shrink=0.06):
    """Estrude un profilo di ingranaggio. shrink toglie un gioco radiale di 0,06 mm (evita che le
    facce di due ruote che ingranano si sovrappongano nel rendering)."""
    rate = twist_rate(z, mt, beta_deg, hand)
    if not rate:
        return extrude_x(profile, width, x=x, simplify=0.05)
    return extrude_x(profile, width, x=x, twist_per_mm=rate, layers=layers, simplify=simplify, shrink=shrink)
