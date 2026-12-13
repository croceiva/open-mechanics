"""Pagina 1920x1080 in stile ologramma per disegni SVG (poi fotografata con Playwright).

    from openmech.draw2d import page, T
    html = page(svg_string)          # fondo, alone, glow (#gl, #gl2), frecce (#ah), scanline
"""
from ..style.palette import BG, BG_GLOW, INK, MUTE, OK, GROUP, FONT_FILES

# nomi brevi usati nei disegni, stessi colori di style.palette.GROUP
C = dict(eng=GROUP["engine"], mg1=GROUP["mg1"], ring=GROUP["ring"], mg2=GROUP["mg2"], gnd=GROUP["fixed"],
         fin=GROUP["final"], mute=MUTE, ok=OK)


def css(w=1920, h=1080):
    return f"""@font-face{{font-family:'SG';font-weight:500;src:url('{FONT_FILES["SG"].as_uri()}')}}
@font-face{{font-family:'JB';font-weight:400;src:url('{FONT_FILES["JB"].as_uri()}')}}
body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{BG};background-image:radial-gradient(ellipse at 50% 45%,{BG_GLOW} 0%,{BG} 72%)}}
.scan{{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(92,180,255,.03) 0 1px,transparent 1px 3px)}}
svg{{position:absolute;left:0;top:0}}"""


def defs(w=1920, h=1080):
    return f'''<defs><filter id="gl" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="gl2" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>'''


def page(svg, w=1920, h=1080):
    return (f'<html><head><meta charset="utf-8"><style>{css(w, h)}</style></head><body>'
            f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{defs(w, h)}{svg}</svg><div class="scan"></div></body></html>')


def T(x, y, s, t, col=INK, a="start", f="SG", op=1):
    """Testo SVG. f='SG' Space Grotesk, 'JB' JetBrains Mono."""
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" fill-opacity="{op}" font-family="{f}" font-size="{s}" text-anchor="{a}">{t}</text>'


def fmt(x):
    """Numero all'italiana senza decimali: 12.345"""
    return f"{x:,.0f}".replace(",", ".")
