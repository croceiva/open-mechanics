"""Pezzi 3D parametrici, a strati: ogni strato usa solo quelli sotto.

    elements/      organi di macchina: ruote dentate (profili a evolvente), alberi
    engine/        motore: pistone, biella, albero a gomiti, basamento, volano + assieme 4 cilindri
    transmission/  trasmissione: epicicloidale, smorzatore, frizione, cambio, riduzione finale
    electric/      macchine elettriche
    powertrain/    gruppi completi, montati dai pezzi qui sopra

Ogni modulo ha build(**parametri) -> Component (o Assembly). PARTS elenca quelli da costruire
con openmech.tools.build; la descrizione completa è in CATALOG.md.
"""
PARTS = [
    "elements/gear", "elements/shaft",
    "engine/piston", "engine/connecting_rod", "engine/crankshaft", "engine/block", "engine/flywheel",
    "engine/inline4",
    "transmission/planetary", "transmission/torsional_damper", "transmission/clutch",
    "transmission/manual_gearbox", "transmission/final_drive",
    "electric/motor_generator",
    "powertrain/ths2_p410", "powertrain/manual_5sp",
]
