"""
AMBA — Plantilla estándar de reconocimientos y constancias de curso
===================================================================

Un solo diseño para todos los cursos. Cambian los datos (curso, horas,
fecha, sede, ponente, folio) y, si se quiere, el color de acento.

  · "RECONOCIMIENTO"  → cursos de asistencia
  · "CONSTANCIA"      → cursos con examen ("acreditado", sin calificación)

Cada documento lleva folio y QR a la página de verificación de AMBA 2.0.

Para ajustar el diseño: cambia los números de DISEÑO (abajo) y vuelve a
correr  `python reconocimiento.py`  — genera dos ejemplos en ./muestras/.
Coordenadas en puntos (1 pt = 1/72 pulgada), origen ABAJO a la izquierda.
Hoja: carta horizontal, 792 × 612 pt.
"""

from pathlib import Path

import qrcode
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE = Path(__file__).parent
ASSETS = BASE / 'assets'
FUENTES = BASE / 'fuentes'
W, H = landscape(letter)          # 792 × 612

for nombre, archivo in [('Titulo', 'BreeSerif-Regular.ttf'), ('Encabezado', 'AlegreyaSans-Regular.ttf'),
                        ('Nombre', 'GreatVibes-Regular.ttf'), ('Texto', 'Poppins-Regular.ttf'),
                        ('Firmante', 'Poppins-Black.ttf'), ('Chico', 'Poppins-Regular.ttf'),
                        ('ChicoB', 'Poppins-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(nombre, str(FUENTES / archivo)))

# ══════════════════════════════════════════════════════════════════
#  DISEÑO — todo lo que se ajusta está aquí
# ══════════════════════════════════════════════════════════════════
COLORES = {
    'fondo':       '#F4EFE9',
    'verde_osc':   '#0B3B24',   # ondas oscuras y marco
    'verde_acento': '#12B85A',  # banda brillante (se puede cambiar por curso)
    'texto':       '#1F3D33',
    'dorado':      '#B9A06B',
}

ACENTO_POR_OMISION = COLORES['verde_acento']

DISEÑO = {
    # Encabezado del curso (1 o 2 renglones, centrado)
    'curso_y':        512, 'curso_tam': 22, 'curso_interlineado': 25, 'curso_ancho_max': 470,
    # Palabra grande
    'titulo_y':       420, 'titulo_tam': 54,
    # "La Asociación … otorga el presente a:"
    'acredita_y':     376, 'acredita_tam': 20,
    # Nombre en manuscrita y su línea dorada
    'nombre_y':       300, 'nombre_tam': 44, 'nombre_ancho_max': 560,
    'linea_y':        284, 'linea_ancho': 420,
    # Texto del motivo (centrado, se acomoda en renglones)
    'motivo_y':       262, 'motivo_tam': 11, 'motivo_interlineado': 15.5, 'motivo_ancho': 440,
    # Lugar y fecha
    'lugar_y':        192, 'lugar_tam': 10,
    # Firmas
    'firma_y':        112,      # base de la imagen de la firma
    'firma_alto':     42,
    'firma_linea_y':  118,
    'firma_linea_ancho': 140,
    'firmante_y':     102,      # nombre; cargo y "AMBA NACIONAL" van debajo
    'firmante_tam':   11, 'cargo_tam': 9.5, 'firmante_interlineado': 13,
    # Posiciones horizontales de las firmas (fracción del ancho)
    'x_2_firmas':     [0.31, 0.69],
    'x_3_firmas':     [0.34, 0.54, 0.74],
    # Logo AMBA: con 2 firmas va al centro abajo; con 3, a la derecha a la altura del encabezado
    'logo_2': (W / 2 - 42, 52, 84),          # x, y, tamaño
    'logo_3': (650, 374, 64),
    # Logo AMBA Core (siempre arriba a la izquierda): centro x, y (base), alto
    'logo_core': (112, 436, 116),
    # QR y folio (abajo a la derecha, dentro del marco)
    'qr': (622, 168, 58),                    # x, y, tamaño (arriba de la esquina dorada)
    'folio_tam': 7,
}


def _onda_izquierda(c):
    """Ondas verdes de la esquina inferior izquierda."""
    c.setFillColor(HexColor(COLORES['verde_osc']))
    p = c.beginPath()
    p.moveTo(0, H * 0.60)
    p.curveTo(40, H * 0.40, 120, 90, 300, 0)
    p.lineTo(0, 0); p.close()
    c.drawPath(p, fill=1, stroke=0)

    c.setFillColor(HexColor(COLORES['verde_acento']))
    p = c.beginPath()
    p.moveTo(0, H * 0.66)
    p.curveTo(30, H * 0.42, 110, 120, 200, 40)
    p.curveTo(110, 100, 22, H * 0.35, 0, H * 0.52)
    p.close()
    c.drawPath(p, fill=1, stroke=0)

    c.setFillColor(HexColor(COLORES['verde_osc']))
    p = c.beginPath()
    p.moveTo(0, H * 0.50)
    p.curveTo(26, H * 0.32, 90, 70, 250, 0)
    p.lineTo(0, 0); p.close()
    c.drawPath(p, fill=1, stroke=0)


def _onda_derecha(c):
    """Ondas verdes de la esquina superior derecha."""
    c.setFillColor(HexColor(COLORES['verde_osc']))
    p = c.beginPath()
    p.moveTo(W * 0.62, H)
    p.curveTo(W * 0.80, H - 10, W - 10, H * 0.70, W, H * 0.48)
    p.lineTo(W, H); p.close()
    c.drawPath(p, fill=1, stroke=0)

    c.setFillColor(HexColor(COLORES['verde_acento']))
    p = c.beginPath()
    p.moveTo(W * 0.78, H - 48)
    p.curveTo(W * 0.90, H * 0.80, W - 20, H * 0.60, W, H * 0.38)
    p.lineTo(W, H * 0.46)
    p.curveTo(W - 16, H * 0.66, W * 0.90, H * 0.84, W * 0.78, H - 48)
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def _marco(c):
    c.setStrokeColor(HexColor(COLORES['verde_osc'])); c.setLineWidth(2.2)
    c.line(38, H - 34, 470, H - 34)            # arriba
    c.line(38, H - 34, 38, H * 0.53)           # izquierda
    c.line(W - 92, H * 0.56, W - 92, 42)       # derecha
    c.line(W * 0.30, 42, W - 92, 42)           # abajo
    c.setStrokeColor(HexColor(COLORES['dorado'])); c.setLineWidth(2.6)
    c.line(48, H - 42, 140, H - 42); c.line(48, H - 50, 140, H - 50)
    c.line(48, H - 42, 48, H - 140); c.line(56, H - 50, 56, H - 130)
    c.line(W - 100, 50, W - 100, 168); c.line(W - 108, 58, W - 108, 160)
    c.line(W - 236, 58, W - 108, 58); c.line(W - 246, 50, W - 100, 50)


def _centrado_en_renglones(c, texto, fuente, tam, ancho):
    palabras, renglones, actual = texto.split(), [], ''
    for p in palabras:
        prueba = (actual + ' ' + p).strip()
        if c.stringWidth(prueba, fuente, tam) <= ancho:
            actual = prueba
        else:
            renglones.append(actual); actual = p
    if actual:
        renglones.append(actual)
    return renglones


def _imagen(c, ruta, x_centro, y, alto):
    if not ruta or not Path(ruta).exists():
        return
    img = Image.open(ruta)
    ancho = alto * img.width / img.height
    c.drawImage(ImageReader(img), x_centro - ancho / 2, y, width=ancho, height=alto, mask='auto')


def _qr(url):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=1)
    q.add_data(url); q.make(fit=True)
    return ImageReader(q.make_image(fill_color='#0B3B24', back_color='white').convert('RGB'))


def generar(reg: dict, ruta_pdf):
    """
    reg = {
      'tipo': 'reconocimiento' | 'constancia',
      'curso': 'Urgencias y Emergencias Médicas en el Boxeo',
      'curso_encabezado': 'CURSO EN URGENCIAS Y EMERGENCIAS MÉDICAS EN COMPETENCIA DE BOXEO',  (opcional)
      'horas': 8,
      'practico': False,      (True: "conocimientos teóricos y prácticos")
      'nombre': 'Nombre Completo',
      'lugar': 'Coyotepec, Estado de México', 'fecha': '14 de diciembre de 2026',
      'firmantes': [ {'nombre','cargo','institucion','firma': ruta_png}, ... ]   (2 o 3)
      'folio': 'AMBA-27NAL-RC001', 'qr_url': 'https://…/verificar/<token>',
      'color_acento': '#12B85A'   (opcional)
    }
    """
    d = DISEÑO
    COLORES['verde_acento'] = reg.get('color_acento') or ACENTO_POR_OMISION
    c = canvas.Canvas(str(ruta_pdf), pagesize=(W, H))
    c.setTitle(f"{reg.get('tipo', 'reconocimiento').capitalize()} — {reg['nombre']}")

    c.setFillColor(HexColor(COLORES['fondo'])); c.rect(0, 0, W, H, fill=1, stroke=0)
    _onda_izquierda(c); _onda_derecha(c); _marco(c)
    tinta = HexColor(COLORES['texto'])

    # Encabezado del curso
    enc = (reg.get('curso_encabezado') or 'CURSO DE ' + reg['curso']).upper()
    c.setFillColor(tinta)
    rs = _centrado_en_renglones(c, enc, 'Encabezado', d['curso_tam'], d['curso_ancho_max'])
    y = d['curso_y'] + (len(rs) - 1) * d['curso_interlineado'] / 2
    for r in rs:
        c.setFont('Encabezado', d['curso_tam']); c.drawCentredString(W / 2, y, r); y -= d['curso_interlineado']

    # Título
    es_constancia = reg.get('tipo') == 'constancia'
    c.setFont('Titulo', d['titulo_tam'])
    c.drawCentredString(W / 2, d['titulo_y'], 'CONSTANCIA' if es_constancia else 'RECONOCIMIENTO')

    c.setFont('Encabezado', d['acredita_tam'])
    c.drawCentredString(W / 2, d['acredita_y'],
                        'La Asociación Mexiquense de Boxeo Amateur hace constar que' if es_constancia
                        else 'La Asociación Mexiquense de Boxeo Amateur otorga el presente a')

    # Nombre (se achica si es muy largo)
    tam = d['nombre_tam']
    while c.stringWidth(reg['nombre'], 'Nombre', tam) > d['nombre_ancho_max'] and tam > 26:
        tam -= 1
    c.setFont('Nombre', tam); c.drawCentredString(W / 2, d['nombre_y'], reg['nombre'])
    c.setStrokeColor(HexColor(COLORES['dorado'])); c.setLineWidth(1.4)
    c.line(W / 2 - d['linea_ancho'] / 2, d['linea_y'], W / 2 + d['linea_ancho'] / 2, d['linea_y'])

    # Motivo
    horas = reg.get('horas')
    dur = f', con una duración de {horas} horas' if horas else ''
    saberes = 'teóricos y prácticos' if reg.get('practico') else 'teóricos'   # por omisión, cursos teóricos
    motivo = (f"concluyó satisfactoriamente el curso de {reg['curso']}{dur}, habiendo aprobado la evaluación "
              f"correspondiente que avala los conocimientos {saberes} adquiridos." if es_constancia
              else f"Por completar satisfactoriamente el curso de {reg['curso']}{dur}.")
    c.setFillColor(tinta)
    y = d['motivo_y']
    for r in _centrado_en_renglones(c, motivo, 'Texto', d['motivo_tam'], d['motivo_ancho']):
        c.setFont('Texto', d['motivo_tam']); c.drawCentredString(W / 2, y, r); y -= d['motivo_interlineado']

    lugar = ', '.join(x for x in [reg.get('lugar'), reg.get('fecha')] if x)
    if lugar:
        c.setFont('Chico', d['lugar_tam']); c.drawCentredString(W / 2, d['lugar_y'], lugar)

    # Firmas
    firmantes = reg['firmantes'][:3]
    xs = d['x_3_firmas'] if len(firmantes) == 3 else d['x_2_firmas']
    for f, xf in zip(firmantes, xs):
        x = W * xf
        c.setStrokeColor(HexColor('#3A3F58')); c.setLineWidth(0.9)
        c.line(x - d['firma_linea_ancho'] / 2, d['firma_linea_y'], x + d['firma_linea_ancho'] / 2, d['firma_linea_y'])
        _imagen(c, f.get('firma'), x, d['firma_y'], d['firma_alto'])
        c.setFillColor(HexColor(COLORES['verde_osc']))
        yy = d['firmante_y']
        c.setFont('Firmante', d['firmante_tam']); c.drawCentredString(x, yy, f['nombre']); yy -= d['firmante_interlineado']
        # institucion: 'AMBA NACIONAL' por omisión; a un ponente externo se le pone la suya o ''
        inst = f.get('institucion')
        for linea in [(f.get('cargo') or '').upper(), ('AMBA NACIONAL' if inst is None else inst).upper()]:
            if linea:
                c.setFont('ChicoB', d['cargo_tam']); c.drawCentredString(x, yy, linea); yy -= d['firmante_interlineado'] - 1

    lx, ly, lt = d['logo_3'] if len(firmantes) == 3 else d['logo_2']
    core = ASSETS / 'logo_core.png'
    if core.exists():
        cx_, cy_, ch_ = d['logo_core']
        _imagen(c, core, cx_, cy_, ch_)
    logo = next((p for p in [ASSETS / 'logo_amba.png', ASSETS / 'logo_amba_limpio.png'] if p.exists()), None)
    if logo:
        c.drawImage(str(logo), lx, ly, width=lt, height=lt, mask='auto')

    # QR y folio
    qx, qy, qt = d['qr']
    if reg.get('qr_url'):
        c.drawImage(_qr(reg['qr_url']), qx, qy, width=qt, height=qt)
    c.setFillColor(tinta); c.setFont('ChicoB', d['folio_tam'])
    c.drawCentredString(qx + qt / 2, qy + qt + 5, reg.get('folio', ''))
    c.setFont('Chico', d['folio_tam'] - 1)
    c.drawCentredString(qx + qt / 2, qy + qt + 13, 'Escanea para verificar')

    c.showPage(); c.save()
    return ruta_pdf


if __name__ == '__main__':
    salida = BASE / 'muestras'; salida.mkdir(exist_ok=True)
    pres = {'nombre': 'José Luis Díaz', 'cargo': 'Presidente', 'firma': ASSETS / 'firma_presidente_muestra.png'}
    kai = {'nombre': 'Karen Velazco', 'cargo': 'Jefa de Logística y Sistemas', 'firma': ASSETS / 'firma_kai.png'}
    url = 'https://ambanacional.org/verificar/0123456789abcdef0123456789abcdef'
    generar({'tipo': 'reconocimiento', 'curso': 'Urgencias y Emergencias Médicas en el Boxeo',
             'curso_encabezado': 'Curso en Urgencias y Emergencias Médicas en Competencia de Boxeo',
             'horas': 8, 'nombre': 'Alan Fabrizio Chávez Buenrostro',
             'lugar': 'Coyotepec, Estado de México', 'fecha': '14 de diciembre de 2026',
             'firmantes': [pres, kai], 'folio': 'AMBA-27NAL-RC001', 'qr_url': url},
            salida / 'ejemplo_2_firmas.pdf')
    generar({'tipo': 'constancia', 'curso': 'Psicología del Deporte', 'horas': 12,
             'nombre': 'María Fernanda Hernández de la Rosa',
             'lugar': 'Tecámac, Estado de México', 'fecha': '20 de diciembre de 2026',
             'firmantes': [pres, {'nombre': 'Ponente Invitado', 'cargo': 'Ponente', 'institucion': '', 'firma': None}, kai],
             'folio': 'AMBA-27NAL-RC002', 'qr_url': url},
            salida / 'ejemplo_3_firmas.pdf')
    print('Listo:', *sorted(p.name for p in salida.glob('*.pdf')))
