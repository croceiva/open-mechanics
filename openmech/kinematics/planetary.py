"""Epicicloidale semplice: vincolo di Willis tra sole, portatreno e corona.

    Zs * w_sole + Zr * w_corona = (Zs + Zr) * w_portatreno

Vale per qualunque unità di velocità (rpm, rad/s), purché la stessa per i tre alberi.
Esempio THS (Prius P410): sole = MG1 (30), portatreno = motore, corona = uscita (78):
    30·w_MG1 + 78·w_corona = 108·w_motore
"""


def willis(zs, zr, sun=None, carrier=None, ring=None):
    """Dati due alberi, restituisce (sun, carrier, ring) con il terzo calcolato."""
    if sun is None:
        sun = ((zs + zr) * carrier - zr * ring) / zs
    elif ring is None:
        ring = ((zs + zr) * carrier - zs * sun) / zr
    elif carrier is None:
        carrier = (zs * sun + zr * ring) / (zs + zr)
    return sun, carrier, ring


def sun_from(zs, zr, carrier, ring):
    return willis(zs, zr, carrier=carrier, ring=ring)[0]


def ring_from(zs, zr, sun, carrier):
    return willis(zs, zr, sun=sun, carrier=carrier)[2]


def carrier_from(zs, zr, sun, ring):
    return willis(zs, zr, sun=sun, ring=ring)[1]


def lever_positions(zs, zr, width=1.0):
    """Ascisse dei tre assi nel diagramma a leva (nomogramma): sole a 0, corona a width,
    portatreno a width·Zr/(Zs+Zr). Le tre velocità stanno sempre su una retta."""
    return 0.0, width * zr / (zs + zr), width
