"""
AMBA Core — propuestas de logo (rama educativa de AMBA)
=======================================================
Genera tres propuestas en SVG (vectorial, sirve para web e imprenta) y
sus vistas previas en PNG:

    A  Escudo        — guante sobre libro abierto, dentro de un escudo
    B  Sello         — sello circular de la misma familia que el logo AMBA
    C  Horizontal    — emblema hexagonal + nombre, para encabezados de web

Para ajustar: cambia COLORES o los números de cada función y vuelve a
correr  `py logo_core.py`.  Los SVG llevan la letra incrustada.
"""
import base64
from pathlib import Path

BASE = Path(__file__).parent
SALIDA = BASE / 'propuestas'

COLORES = {
    'verde':   '#0B3B24',   # verde oscuro AMBA
    'acento':  '#12B85A',   # verde brillante
    'dorado':  '#C9A54C',
    'negro':   '#121212',
    'crema':   '#F4EFE9',
}


def _fuentes():
    css = ''
    for fam, archivo in [('Bree', 'BreeSerif-Regular.ttf'), ('PoppinsB', 'Poppins-Bold.ttf'),
                         ('PoppinsK', 'Poppins-Black.ttf'), ('Poppins', 'Poppins-Regular.ttf')]:
        b64 = base64.b64encode((BASE / archivo).read_bytes()).decode()
        css += f"@font-face{{font-family:'{fam}';src:url(data:font/ttf;base64,{b64}) format('truetype');}}"
    return f'<style>{css}</style>'


# ── Piezas ────────────────────────────────────────────────────────
def guante(x, y, s, relleno, trazo):
    """Guante de box de frente (≈100×120 a escala 1), esquina sup. izq. en (x, y)."""
    return f'''<g transform="translate({x},{y}) scale({s})" stroke="{trazo}" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round">
  <path d="M22 44 C18 14 46 0 68 4 C92 8 102 32 98 58 C95 76 86 86 70 88 L38 88 C26 88 20 80 20 70 Z" fill="{relleno}"/>
  <path d="M38 26 C54 16 78 18 90 32" fill="none" opacity="0.5"/>
  <path d="M20 70 C10 68 6 54 12 46 C18 38 32 40 40 48 C46 54 44 62 38 64" fill="{relleno}"/>
  <path d="M30 88 L30 108 C30 114 34 118 40 118 L74 118 C80 118 84 114 84 108 L84 88 Z" fill="{relleno}"/>
  <path d="M30 97 L84 97" fill="none"/>
  <path d="M50 101 L64 113 M64 101 L50 113" fill="none" stroke-width="2.4"/>
</g>'''


def libro(x, y, s, relleno, trazo):
    """Libro abierto (≈120×46 a escala 1)."""
    return f'''<g transform="translate({x},{y}) scale({s})" stroke="{trazo}" stroke-width="3" stroke-linejoin="round" fill="{relleno}">
  <path d="M60 10 C44 0 20 0 4 6 L4 40 C20 34 44 34 60 44 Z"/>
  <path d="M60 10 C76 0 100 0 116 6 L116 40 C100 34 76 34 60 44 Z"/>
  <path d="M14 14 C26 11 40 11 50 16 M14 22 C26 19 40 19 50 24 M70 16 C80 11 94 11 106 14 M70 24 C80 19 94 19 106 22"
        fill="none" stroke-width="1.6" opacity="0.6"/>
</g>'''


def birrete(x, y, s, relleno, borla):
    """Birrete de graduación (≈110×60 a escala 1)."""
    return f'''<g transform="translate({x},{y}) scale({s})">
  <path d="M22 26 L22 44 C38 56 72 56 88 44 L88 26 Z" fill="{relleno}"/>
  <path d="M55 0 L110 20 L55 40 L0 20 Z" fill="{relleno}" stroke="{borla}" stroke-width="2"/>
  <path d="M55 20 L96 30 L96 50" fill="none" stroke="{borla}" stroke-width="3"/>
  <circle cx="96" cy="54" r="5" fill="{borla}"/>
</g>'''


def laurel(cx, cy, r, color, lado):
    """Media rama de laurel alrededor de (cx, cy); lado = -1 izquierda, 1 derecha."""
    hojas = []
    import math
    for i in range(7):
        ang = math.radians(200 + i * 22) if lado < 0 else math.radians(-20 - i * 22)
        hx, hy = cx + r * math.cos(ang), cy - r * math.sin(ang)
        rot = math.degrees(-ang) + (90 if lado < 0 else -90)
        hojas.append(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="5" ry="11" transform="rotate({rot:.1f} {hx:.1f} {hy:.1f})" fill="{color}"/>')
    return '\n'.join(hojas)


def estrella(cx, cy, r, color):
    import math
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(-90 + i * 36)
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


# ── Propuestas ────────────────────────────────────────────────────
def propuesta_a():
    c = COLORES
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 380" width="320" height="380">{_fuentes()}
  <path d="M160 14 L284 50 L284 170 C284 250 228 300 160 330 C92 300 36 250 36 170 L36 50 Z"
        fill="{c['verde']}" stroke="{c['dorado']}" stroke-width="7"/>
  <path d="M160 32 L268 63 L268 170 C268 238 220 282 160 309 C100 282 52 238 52 170 L52 63 Z"
        fill="none" stroke="{c['acento']}" stroke-width="2.5"/>
  <text x="160" y="80" text-anchor="middle" font-family="PoppinsB" font-size="22" letter-spacing="6" fill="{c['dorado']}">AMBA</text>
  {guante(103, 90, 1.05, c['acento'], c['negro'])}
  {libro(82, 222, 1.3, c['crema'], c['negro'])}
  <text x="160" y="368" text-anchor="middle" font-family="Bree" font-size="44" letter-spacing="3" fill="{c['verde']}">CORE</text>
</svg>'''


def propuesta_b():
    c = COLORES
    texto = 'AMBA CORE  ★  FORMACIÓN Y CERTIFICACIÓN  ★'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 340" width="340" height="340">{_fuentes()}
  <defs><path id="aro" d="M170 170 m-128 0 a128 128 0 1 1 256 0 a128 128 0 1 1 -256 0"/></defs>
  <circle cx="170" cy="170" r="164" fill="{c['dorado']}"/>
  <circle cx="170" cy="170" r="158" fill="{c['negro']}"/>
  <circle cx="170" cy="170" r="108" fill="{c['verde']}" stroke="{c['acento']}" stroke-width="5"/>
  <text font-family="PoppinsB" font-size="19.5" letter-spacing="2.6" fill="#FFFFFF" textLength="790" lengthAdjust="spacing">
    <textPath href="#aro" startOffset="0">{texto}</textPath></text>
  {guante(122, 96, 0.92, c['acento'], c['negro'])}
  {birrete(112, 70, 0.96, c['negro'], c['dorado'])}
  <text x="170" y="250" text-anchor="middle" font-family="PoppinsK" font-size="24" letter-spacing="6" fill="{c['dorado']}">CORE</text>
</svg>'''


def propuesta_c():
    c = COLORES
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 200" width="560" height="200">{_fuentes()}
  <polygon points="100,14 176,58 176,142 100,186 24,142 24,58" fill="{c['verde']}" stroke="{c['dorado']}" stroke-width="6"/>
  <polygon points="100,34 158,68 158,132 100,166 42,132 42,68" fill="none" stroke="{c['acento']}" stroke-width="2.5"/>
  {guante(62, 40, 0.72, c['acento'], c['negro'])}
  {libro(56, 120, 0.74, c['crema'], c['negro'])}
  <text x="204" y="84" font-family="PoppinsB" font-size="30" letter-spacing="10" fill="{c['dorado']}">AMBA</text>
  <text x="200" y="146" font-family="Bree" font-size="72" fill="{c['verde']}">CORE</text>
  <text x="204" y="176" font-family="Poppins" font-size="15" letter-spacing="2.5" fill="{c['verde']}">FORMACIÓN · AMBA NACIONAL</text>
</svg>'''


# ── Fusión sello + hexágono (ronda 2) ─────────────────────────────
def _hexagono(cx, cy, r, **attrs):
    import math
    pts = ' '.join(f'{cx + r * math.cos(math.radians(90 + 60 * i)):.1f},{cy + r * math.sin(math.radians(90 + 60 * i)):.1f}'
                   for i in range(6))
    a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<polygon points="{pts}" {a}/>'


def _aro_texto(cx, cy, r_arriba, r_abajo, arriba, abajo, tam, color, espaciado=3):
    """Texto arriba (sobre el arco) y abajo (derecho, bajo el arco)."""
    return f'''<defs>
    <path id="arr" d="M{cx - r_arriba} {cy} A{r_arriba} {r_arriba} 0 0 1 {cx + r_arriba} {cy}"/>
    <path id="aba" d="M{cx - r_abajo} {cy} A{r_abajo} {r_abajo} 0 0 0 {cx + r_abajo} {cy}"/>
  </defs>
  <text font-family="PoppinsK" font-size="{tam}" letter-spacing="{espaciado}" fill="{color}" text-anchor="middle">
    <textPath href="#arr" startOffset="50%">{arriba}</textPath></text>
  <text font-family="PoppinsB" font-size="{tam * 0.62:.1f}" letter-spacing="{espaciado}" fill="{color}" text-anchor="middle">
    <textPath href="#aba" startOffset="50%">{abajo}</textPath></text>'''


def fusion_1():
    """Sello con hexágono dentro; CORE en el hexágono."""
    c = COLORES; cx = cy = 170
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 340" width="340" height="340">{_fuentes()}
  <circle cx="{cx}" cy="{cy}" r="164" fill="{c['dorado']}"/>
  <circle cx="{cx}" cy="{cy}" r="158" fill="{c['negro']}"/>
  {_aro_texto(cx, cy, 124, 142, 'AMBA', 'FORMACIÓN  ·  CERTIFICACIÓN', 30, '#FFFFFF', 6)}
  {estrella(cx - 136, cy + 4, 8, c['dorado'])}{estrella(cx + 136, cy + 4, 8, c['dorado'])}
  {_hexagono(cx, cy, 108, fill=c['verde'], stroke=c['acento'], stroke_width=5)}
  {guante(cx - 52, cy - 82, 1.0, c['acento'], c['negro'])}
  <text x="{cx}" y="{cy + 74}" text-anchor="middle" font-family="PoppinsK" font-size="26" letter-spacing="6" fill="{c['dorado']}">CORE</text>
</svg>'''


def fusion_2():
    """El hexágono rompe el aro: más dinámico."""
    c = COLORES; cx = cy = 180
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360" width="360" height="360">{_fuentes()}
  <circle cx="{cx}" cy="{cy}" r="150" fill="{c['dorado']}"/>
  <circle cx="{cx}" cy="{cy}" r="144" fill="{c['negro']}"/>
  {_aro_texto(cx, cy, 116, 130, 'AMBA', 'FORMACIÓN  ·  CERTIFICACIÓN', 26, '#FFFFFF', 5)}
  {_hexagono(cx, cy, 176, fill='none', stroke=c['dorado'], stroke_width=6)}
  {_hexagono(cx, cy, 96, fill=c['verde'], stroke=c['acento'], stroke_width=5)}
  {guante(cx - 48, cy - 76, 0.92, c['acento'], c['negro'])}
  <text x="{cx}" y="{cy + 66}" text-anchor="middle" font-family="PoppinsK" font-size="22" letter-spacing="6" fill="{c['dorado']}">CORE</text>
</svg>'''


def fusion_3():
    """Clásico: AMBA arriba y CORE abajo en el aro; solo el guante en el hexágono."""
    c = COLORES; cx = cy = 170
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 340" width="340" height="340">{_fuentes()}
  <circle cx="{cx}" cy="{cy}" r="164" fill="{c['dorado']}"/>
  <circle cx="{cx}" cy="{cy}" r="158" fill="{c['negro']}"/>
  <defs>
    <path id="arr3" d="M{cx - 124} {cy} A124 124 0 0 1 {cx + 124} {cy}"/>
    <path id="aba3" d="M{cx - 146} {cy} A146 146 0 0 0 {cx + 146} {cy}"/>
  </defs>
  <text font-family="PoppinsK" font-size="32" letter-spacing="10" fill="#FFFFFF" text-anchor="middle">
    <textPath href="#arr3" startOffset="50%">AMBA</textPath></text>
  <text font-family="PoppinsK" font-size="32" letter-spacing="10" fill="{c['dorado']}" text-anchor="middle">
    <textPath href="#aba3" startOffset="50%">CORE</textPath></text>
  {estrella(cx - 138, cy + 2, 9, c['dorado'])}{estrella(cx + 138, cy + 2, 9, c['dorado'])}
  {_hexagono(cx, cy, 100, fill=c['verde'], stroke=c['acento'], stroke_width=5)}
  {guante(cx - 56, cy - 66, 1.12, c['acento'], c['negro'])}
</svg>'''


if __name__ == '__main__':
    SALIDA.mkdir(exist_ok=True)
    for nombre, f in [('A_escudo', propuesta_a), ('B_sello', propuesta_b), ('C_horizontal', propuesta_c),
                      ('F1_sello_hexagono', fusion_1), ('F2_hexagono_rompe_aro', fusion_2), ('F3_clasico', fusion_3)]:
        (SALIDA / f'{nombre}.svg').write_text(f(), encoding='utf-8')
    print('SVG listos en', SALIDA)
