"""Fasi angolari perché i denti ingranino senza compenetrarsi.

Convenzioni (le stesse dei profili in openmech.cad.elements.involute): angoli da +Y verso +Z, dente 0 ad
angolo 0. Verificate con il controllo di compenetrazione (0,000 mm² su 24 posizioni).
"""
import math


def planet_phase(theta, phi_sun, zs, zp):
    """Rotazione propria di un satellite che sta all'angolo theta attorno all'asse,
    con il sole ruotato di phi_sun."""
    return theta + math.pi - math.pi / zp + (zs / zp) * (theta - phi_sun)


def ring_phase(theta, phi_sun, zs, zp, zr):
    """Rotazione della corona dato il portatreno a theta e il sole a phi_sun."""
    return theta + math.pi * zp / zr + (zs / zr) * (theta - phi_sun)


def fixed_carrier_sun_phase(phi_ring, zp, zr, zs):
    """Riduttore a portatreno fisso (es. MG2 Prius): fase del sole data la corona."""
    return -(zr / zs) * (phi_ring - math.pi * zp / zr)


def external_pair_phase(gamma, phi_a, za, zb):
    """Coppia esterna: ruota B, con l'asse all'angolo gamma attorno ad A, data A a phi_a."""
    return gamma + math.pi - math.pi / zb + (za / zb) * (gamma - phi_a)
