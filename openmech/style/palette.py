"""Stile ologramma di open-mechanics (deciso dall'editore, dicembre 2026).

Fondo blu notte con alone radiale, linee azzurre, leggero glow e scanline, niente arancione.
Niente testo sulle tavole tecniche: titoli e numeri vanno in montaggio o a voce.
"""
from pathlib import Path

BG = "#050C18"
BG_GLOW = "#0C2140"
PANEL = "#081428"
INK = "#E6F2FF"
MUTE = "#8FA5BE"
AZURE = "#4FC3FF"
OK = "#7CF2B8"

# colori per gruppo funzionale (stessi in 2D e 3D)
GROUP = dict(
    engine="#8AA6C6",   # motore termico, portatreno
    steel="#A9C2DA",
    mg1="#4FC3FF",      # MG1, sole
    ring="#E6F2FF",     # uscita, corona
    mg2="#8F9BFF",      # MG2
    fixed="#5C7390",    # parti fisse
    final="#B8C7D6",    # riduzione finale
    battery="#7CF2B8",
)
# tre colori dei collegamenti del ripartitore nel progetto ibrido-toyota
LINK = dict(engine_carrier="#7CF2B8", mg1_sun="#4FC3FF", ring_mg2_wheels="#B48CFF")

FONTS = Path(__file__).resolve().parent / "fonts"
FONT_FILES = dict(SG=FONTS / "SpaceGrotesk-Medium.woff2", JB=FONTS / "JetBrainsMono-Regular.woff2")
