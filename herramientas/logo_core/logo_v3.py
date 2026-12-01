"""
AMBA Core — logo v3 (más fino: dorado metálico, laurel denso, guante detallado)
Genera ./v3/*.svg. Ajusta números y corre `py logo_v3.py`.
"""
import base64
import math
from pathlib import Path

BASE = Path(__file__).parent
SALIDA = BASE / 'v3'

FONDOS = {'oscuro': '#232426', 'verde': '#0F1E17', 'claro': '#F4EFE9'}
# Degradado del oro (claro → medio → oscuro)
ORO = ['#F6DD9A', '#D7B062', '#A87C32', '#E9CB81']
ORO_SOBRE_CLARO = ['#D9B864', '#B08A3E', '#7E5A1F', '#C29A4C']


def _defs(oro):
    b64 = base64.b64encode((BASE / 'Cinzel.ttf').read_bytes()).decode()
    return f'''<defs>
  <style>@font-face{{font-family:'Cinzel';font-weight:400 900;src:url(data:font/ttf;base64,{b64}) format('truetype');}}</style>
  <linearGradient id="oro" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="{oro[0]}"/><stop offset="0.45" stop-color="{oro[1]}"/>
    <stop offset="0.8" stop-color="{oro[2]}"/><stop offset="1" stop-color="{oro[3]}"/>
  </linearGradient>
  <linearGradient id="oroH" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{oro[2]}"/><stop offset="0.5" stop-color="{oro[0]}"/><stop offset="1" stop-color="{oro[2]}"/>
  </linearGradient>
</defs>'''


def hoja(x, y, ang, largo, ancho, fondo, nervio=True):
    l, w = largo, ancho
    d = f'M0 0 C{l*.25:.1f} {-w:.1f} {l*.7:.1f} {-w*.9:.1f} {l:.1f} 0 C{l*.7:.1f} {w*.9:.1f} {l*.25:.1f} {w:.1f} 0 0 Z'
    n = (f'<path d="M{l*.12:.1f} 0 L{l*.82:.1f} 0" stroke="{fondo}" stroke-width="1.1" opacity="0.55"/>' if nervio else '')
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"><path d="{d}" fill="url(#oro)"/>{n}</g>'


def rama(cx, cy, r, lado, fondo, desde=262, hasta=118, n=13):
    """Rama de laurel sobre un arco; hojas alternadas, más grandes abajo."""
    pts = [(cx + lado * r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
           for a in [desde + (hasta - desde) * k / 80 for k in range(81)]]
    tallo = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    out = [f'<path d="{tallo}" fill="none" stroke="url(#oro)" stroke-width="3.2" stroke-linecap="round"/>']
    for k in range(n):
        t = (k + 0.5) / n
        a = math.radians(desde + (hasta - desde) * t)
        x, y = cx + lado * r * math.cos(a), cy - r * math.sin(a)
        tx, ty = lado * math.sin(a), math.cos(a)          # hacia la punta de la rama
        base = math.degrees(math.atan2(ty, tx))
        largo = 34 - 14 * t
        for afuera in (1, -1):                            # hoja exterior e interior, desfasadas
            tt = t + (0.018 if afuera < 0 else 0)
            aa = math.radians(desde + (hasta - desde) * tt)
            xx, yy = cx + lado * r * math.cos(aa), cy - r * math.sin(aa)
            giro = 34 * afuera * lado
            out.append(hoja(xx, yy, base - giro, largo * (1 if afuera > 0 else 0.86), largo * 0.3, fondo))
    a = math.radians(hasta)
    out.append(hoja(cx + lado * r * math.cos(a), cy - r * math.sin(a),
                    math.degrees(math.atan2(math.cos(a), lado * math.sin(a))), 22, 7, fondo))
    return '\n'.join(out)


def estrella(cx, cy, r):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.radians(-90 + i * 36)
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="url(#oro)"/>'


def antorcha_guante(cx, top, fondo):
    L = 'fill="none" stroke="url(#oro)" stroke-linejoin="round" stroke-linecap="round"'
    return f'''<g transform="translate({cx},{top})">
  <!-- flama: tres lenguas -->
  <path d="M0 0 C6 14 18 22 22 36 C26 50 22 66 10 76 C14 64 12 54 6 48 C6 58 2 68 -4 74 C-2 64 -6 56 -12 50
           C-14 58 -14 66 -10 76 C-22 68 -28 54 -24 40 C-21 30 -14 26 -12 14 C-8 22 -4 26 -2 28 C-4 18 -4 8 0 0 Z" fill="url(#oro)"/>
  <path d="M2 44 C8 52 10 60 6 68 C4 62 1 58 -2 56 C-1 52 0 48 2 44 Z" fill="{fondo}"/>
  <!-- copa con molduras -->
  <path d="M-38 82 L38 82 L35 90 L-35 90 Z" fill="url(#oroH)"/>
  <path d="M-33 93 L33 93 L24 112 L-24 112 Z" fill="url(#oro)"/>
  <path d="M-14 96 L-10 109 M0 96 L0 109 M14 96 L10 109" stroke="{fondo}" stroke-width="2" opacity="0.6"/>
  <path d="M-20 115 L20 115 L18 122 L-18 122 Z" fill="url(#oroH)"/>
  <!-- guante: contorno doble -->
  <path d="M-46 160 C-50 132 -32 122 -10 124 L12 124 C42 122 56 140 54 168 L51 214 C50 228 41 236 29 236 L-29 236
           C-41 236 -49 228 -49 214 Z" {L} stroke-width="6.5"/>
  <path d="M-37 162 C-40 140 -26 133 -9 134 L12 134 C34 133 45 147 44 168 L41 212 C40 221 35 226 27 226 L-27 226
           C-35 226 -39 221 -39 212 Z" {L} stroke-width="1.6" opacity="0.75"/>
  <!-- nudillos -->
  <path d="M-28 168 C-10 158 20 158 40 168" {L} stroke-width="3.2"/>
  <!-- pulgar -->
  <path d="M-49 176 C-68 176 -72 198 -60 208 C-50 216 -30 214 -18 204 C-11 197 -15 186 -27 184"
        fill="{fondo}" stroke="url(#oro)" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>
  <path d="M-56 192 C-50 202 -38 204 -28 200" {L} stroke-width="1.5" opacity="0.75"/>
  <!-- puño con agujetas -->
  <path d="M-36 236 L-36 282 C-36 289 -31 294 -24 294 L24 294 C31 294 36 289 36 282 L36 236" {L} stroke-width="6"/>
  <path d="M-36 248 L36 248" {L} stroke-width="3"/>
  <path d="M-10 254 L10 266 M10 254 L-10 266 M-10 266 L10 278 M10 266 L-10 278" {L} stroke-width="2.6"/>
  <path d="M0 278 L-6 290 M0 278 L6 290" {L} stroke-width="2.2"/>
</g>'''


def remate(cx, y):
    return (f'<path d="M{cx - 52} {y - 18} Q{cx - 20} {y - 2} {cx} {y + 4} Q{cx + 20} {y - 2} {cx + 52} {y - 18}" '
            f'fill="none" stroke="url(#oro)" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M{cx} {y - 12} L{cx + 12} {y + 2} L{cx} {y + 16} L{cx - 12} {y + 2} Z" fill="url(#oro)"/>'
            f'<path d="M{cx - 6} {y + 16} L{cx} {y + 26} L{cx + 6} {y + 16}" fill="none" stroke="url(#oro)" stroke-width="2.6"/>')


def filete(cx, y, ancho):
    a = ancho / 2
    return (f'<path d="M{cx - a} {y} L{cx - 26} {y} M{cx + 26} {y} L{cx + a} {y} '
            f'M{cx - a + 24} {y + 8} L{cx - 30} {y + 8} M{cx + 30} {y + 8} L{cx + a - 24} {y + 8} '
            f'M{cx - 26} {y} L{cx - 14} {y + 4} M{cx + 26} {y} L{cx + 14} {y + 4} '
            f'M{cx - 30} {y + 8} L{cx - 14} {y + 4} M{cx + 30} {y + 8} L{cx + 14} {y + 4}" '
            f'stroke="url(#oroH)" stroke-width="2.2" fill="none"/>'
            f'<path d="M{cx} {y - 8} L{cx + 12} {y + 4} L{cx} {y + 16} L{cx - 12} {y + 4} Z" fill="url(#oro)"/>'
            f'<path d="M{cx} {y - 2} L{cx + 6} {y + 4} L{cx} {y + 10} L{cx - 6} {y + 4} Z" fill="none" stroke="#00000055" stroke-width="1"/>')


def emblema(cx, cy, fondo):
    return '\n'.join([
        rama(cx, cy + 206, 150, -1, fondo), rama(cx, cy + 206, 150, 1, fondo),
        estrella(cx - 72, cy + 30, 11), estrella(cx + 72, cy + 30, 11),
        estrella(cx - 72, cy + 126, 9), estrella(cx + 72, cy + 126, 9),
        antorcha_guante(cx, cy + 6, fondo),
        remate(cx, cy + 352),
    ])


def svg(cuerpo, w, h, fondo, oro):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{_defs(oro)}'
            f'<rect width="{w}" height="{h}" fill="{fondo}"/>{cuerpo}</svg>')


def completo(fondo, oro):
    cx = 260
    cuerpo = emblema(cx, 30, fondo) + (
        f'<text x="{cx}" y="478" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="64" '
        f'letter-spacing="3" fill="url(#oro)">AMBA CORE</text>' + filete(cx, 506, 330))
    return svg(cuerpo, 520, 540, fondo, oro)


def solo_emblema(fondo, oro):
    return svg(emblema(220, 20, fondo), 440, 410, fondo, oro)


if __name__ == '__main__':
    SALIDA.mkdir(exist_ok=True)
    for nombre, fondo in FONDOS.items():
        oro = ORO_SOBRE_CLARO if nombre == 'claro' else ORO
        (SALIDA / f'completo_{nombre}.svg').write_text(completo(fondo, oro), encoding='utf-8')
        (SALIDA / f'emblema_{nombre}.svg').write_text(solo_emblema(fondo, oro), encoding='utf-8')
    print('Listo en', SALIDA)
