"""
AMBA Core — logo v2 (guante-antorcha con laurel)
================================================
Redibujo vectorial de la idea de referencia: guante de box que sostiene una
antorcha encendida, enmarcado por laurel, con "AMBA CORE".

Genera, en ./v2/:
    completo_*.svg   emblema + nombre + filete
    emblema_*.svg    solo el emblema
    icono_*.svg      versión mínima para tamaños chicos (web, esquinas)
en dos combinaciones: 'dorado' (todo dorado) y 'verde' (dorado + verde AMBA),
cada una sobre fondo oscuro y sobre fondo claro.

Para ajustar: cambia PALETAS o los números de cada pieza y corre
`py logo_v2.py`.
"""
import base64
import math
from pathlib import Path

BASE = Path(__file__).parent
SALIDA = BASE / 'v2'

PALETAS = {
    # nombre: (oro, segundo color para laurel/guante, fondo oscuro, fondo claro, oro sobre claro)
    'dorado': {'oro': '#D4AF5F', 'dos': '#D4AF5F', 'oscuro': '#242527', 'claro': '#F4EFE9', 'oro_claro': '#A9843A', 'dos_claro': '#A9843A'},
    'verde':  {'oro': '#D4AF5F', 'dos': '#1FB45E', 'oscuro': '#0E1F17', 'claro': '#F4EFE9', 'oro_claro': '#A9843A', 'dos_claro': '#0B5A33'},
}
GROSOR = 7          # grosor del trazo principal (súbelo si se ve delgado en chico)


def _fuente():
    b64 = base64.b64encode((BASE / 'Cinzel.ttf').read_bytes()).decode()
    return (f"<style>@font-face{{font-family:'Cinzel';font-weight:400 900;"
            f"src:url(data:font/ttf;base64,{b64}) format('truetype');}}</style>")


def estrella(cx, cy, r, color):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.radians(-90 + i * 36)
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


def laurel(cx, cy, r, color, lado, hojas=11, desde=258, hasta=108, tam=1.0):
    """Rama sobre un arco de círculo (cx, cy, r), de 'desde' a 'hasta' grados.
    lado = -1 izquierda, 1 derecha (se refleja)."""
    partes = []
    pasos = 60
    pts = []
    for k in range(pasos + 1):
        a = math.radians(desde + (hasta - desde) * k / pasos)
        pts.append((cx + lado * r * math.cos(a), cy - r * math.sin(a)))
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    partes.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{GROSOR * 0.55}" stroke-linecap="round"/>')
    for k in range(hojas):
        t = (k + 0.6) / (hojas + 0.2)
        a = math.radians(desde + (hasta - desde) * t)
        x, y = cx + lado * r * math.cos(a), cy - r * math.sin(a)
        # tangente del tallo (dirección en que crece la rama)
        tx, ty = lado * -math.sin(a) * (hasta - desde) / abs(hasta - desde), -math.cos(a) * (hasta - desde) / abs(hasta - desde)
        ang = math.degrees(math.atan2(ty, tx))
        largo = (30 - 9 * t) * tam
        ancho = largo * 0.42
        for lado_hoja in (-1, 1):
            rot = ang + lado_hoja * 30
            hoja = (f'M0 0 C{largo * 0.35:.1f} {-ancho:.1f} {largo * 0.8:.1f} {-ancho * 0.6:.1f} {largo:.1f} 0 '
                    f'C{largo * 0.8:.1f} {ancho * 0.6:.1f} {largo * 0.35:.1f} {ancho:.1f} 0 0 Z')
            partes.append(f'<path d="{hoja}" fill="{color}" transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"/>')
    # hoja de la punta
    a = math.radians(hasta)
    x, y = cx + lado * r * math.cos(a), cy - r * math.sin(a)
    tx, ty = lado * -math.sin(a) * -1, -math.cos(a) * -1
    ang = math.degrees(math.atan2(ty, tx))
    l = 15 * tam; w = l * 0.42
    partes.append(f'<path d="M0 0 C{l*.35:.1f} {-w:.1f} {l*.8:.1f} {-w*.6:.1f} {l:.1f} 0 C{l*.8:.1f} {w*.6:.1f} {l*.35:.1f} {w:.1f} 0 0 Z" '
                  f'fill="{color}" transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"/>')
    return '\n'.join(partes)


def guante_antorcha(cx, top, color_guante, color_flama, fondo, escala=1.0, detalle=True):
    """Guante de frente (puño cerrado, pulgar a la izquierda) sosteniendo una antorcha.
    (cx, top) = centro horizontal y parte alta de la flama."""
    s = escala
    g = GROSOR
    return f'''<g transform="translate({cx},{top}) scale({s})" stroke-linejoin="round" stroke-linecap="round">
  <!-- flama -->
  <path d="M0 0 C10 18 26 26 24 48 C23 62 13 72 0 74 C-13 72 -23 62 -24 48 C-25 34 -16 26 -12 14
           C-9 24 -5 30 -1 31 C-4 20 -4 9 0 0 Z" fill="{color_flama}"/>
  <path d="M1 36 C7 44 12 50 11 58 C10 66 5 70 0 70 C-6 70 -11 65 -11 58 C-11 51 -6 47 -3 42 C-2 48 0 50 2 50 C1 45 0 40 1 36 Z"
        fill="{fondo}"/>
  <!-- copa de la antorcha -->
  <path d="M-34 80 L34 80 L26 98 L-26 98 Z" fill="{color_flama}"/>
  <rect x="-16" y="98" width="32" height="12" fill="{color_flama}"/>
  <!-- guante: dorso -->
  <path d="M-46 150 C-50 118 -30 104 -8 106 L12 106 C40 104 54 122 52 150 L49 196 C48 210 39 218 27 218 L-27 218
           C-39 218 -47 210 -47 196 Z" fill="none" stroke="{color_guante}" stroke-width="{g}"/>
  <!-- nudillos -->
  {f'<path d="M-30 146 C-14 136 18 136 36 146" fill="none" stroke="{color_guante}" stroke-width="{g * 0.6}"/>' if detalle else ''}
  <!-- pulgar -->
  <path d="M-46 160 C-62 160 -66 178 -56 188 C-48 196 -30 196 -18 186 C-12 180 -16 170 -26 168"
        fill="{fondo}" stroke="{color_guante}" stroke-width="{g}"/>
  <!-- puño (muñeca) -->
  <path d="M-34 218 L-34 252 C-34 258 -30 262 -24 262 L24 262 C30 262 34 258 34 252 L34 218"
        fill="none" stroke="{color_guante}" stroke-width="{g}"/>
  <path d="M-34 232 L34 232" fill="none" stroke="{color_guante}" stroke-width="{g * 0.6}"/>
  {f'<path d="M-9 238 L9 256 M9 238 L-9 256" fill="none" stroke="{color_guante}" stroke-width="{g * 0.55}"/>' if detalle else ''}
</g>'''


def emblema(p, sobre_claro, cx=200, cy=0, icono=False):
    oro = p['oro_claro'] if sobre_claro else p['oro']
    dos = p['dos_claro'] if sobre_claro else p['dos']
    fondo = p['claro'] if sobre_claro else p['oscuro']
    partes = [
        laurel(cx, cy + 196, 142, dos, -1, hojas=8 if icono else 11, tam=1.2 if icono else 1.0),
        laurel(cx, cy + 196, 142, dos, 1, hojas=8 if icono else 11, tam=1.2 if icono else 1.0),
        guante_antorcha(cx, cy + 48, dos if dos != oro else oro, oro, fondo, escala=1.0, detalle=not icono),
    ]
    if not icono:
        partes += [estrella(cx - 62, cy + 92, 10, oro), estrella(cx + 62, cy + 92, 10, oro),
                   estrella(cx - 84, cy + 132, 6, oro), estrella(cx + 84, cy + 132, 6, oro)]
    # nudo donde se juntan las ramas
    partes.append(f'<path d="M{cx} {cy + 324} L{cx + 11} {cy + 336} L{cx} {cy + 348} L{cx - 11} {cy + 336} Z" fill="{oro}"/>')
    return '\n'.join(partes), oro, fondo


def svg(contenido, w, h, fondo=None):
    f = f'<rect width="{w}" height="{h}" fill="{fondo}"/>' if fondo else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{_fuente()}{f}{contenido}</svg>'


def completo(p, sobre_claro):
    e, oro, fondo = emblema(p, sobre_claro, cx=240, cy=10)
    texto = (f'<text x="240" y="430" text-anchor="middle" font-family="Cinzel" font-weight="800" font-size="56" '
             f'letter-spacing="4" fill="{oro}">AMBA CORE</text>'
             f'<path d="M110 456 L215 456 M265 456 L370 456 M120 464 L222 464 M258 464 L360 464" stroke="{oro}" stroke-width="2.2"/>'
             f'<path d="M240 448 L250 460 L240 472 L230 460 Z" fill="{oro}"/>')
    return svg(e + texto, 480, 490, fondo)


def solo_emblema(p, sobre_claro):
    e, _, fondo = emblema(p, sobre_claro, cx=200, cy=0)
    return svg(e, 400, 370, fondo)


def icono(p, sobre_claro):
    e, _, fondo = emblema(p, sobre_claro, cx=200, cy=0, icono=True)
    return svg(e, 400, 370, fondo)


if __name__ == '__main__':
    SALIDA.mkdir(exist_ok=True)
    for nombre, p in PALETAS.items():
        for claro in (False, True):
            sufijo = f'{nombre}_{"claro" if claro else "oscuro"}'
            (SALIDA / f'completo_{sufijo}.svg').write_text(completo(p, claro), encoding='utf-8')
            (SALIDA / f'emblema_{sufijo}.svg').write_text(solo_emblema(p, claro), encoding='utf-8')
            (SALIDA / f'icono_{sufijo}.svg').write_text(icono(p, claro), encoding='utf-8')
    print('Listo en', SALIDA)
