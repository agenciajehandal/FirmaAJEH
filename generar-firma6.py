# -*- coding: utf-8 -*-
"""
Genera los assets de la Firma 6 (la 5 con la tira de empresas en movimiento): firma en texto vivo (como la de Focus Garment
Tech que propuso lferrera) con el logo animado de Agencia J. E. Handal.

    python generar-firma6.py

Salidas (todas a 2x para pantallas retina; el HTML las muestra a la mitad):
    firma6-logo.gif        logo de la agencia: un destello lo recorre y luego
                           «respira» (crece un 3 % y vuelve). Enlaza a la web.
    firma6-atria.png       logo de Grupo ATRIA, estatico, a la izquierda de la tira
    firma6-grupo.gif       las empresas del grupo corriendo en bucle a la derecha
                           de ATRIA (que queda quieto); enlaza al sitio del grupo
    firma6-facebook.png    \
    firma6-instagram.png    |  iconos de redes, 64x64 -> se muestran a 28x28
    firma6-linkedin.png    /
    firma6-c-telefono.png  \
    firma6-c-whatsapp.png   |  iconos junto a cada dato, 36x36 -> 18x18
    firma6-c-web.png        |
    firma6-c-ubicacion.png /
    Todos los iconos salen de _fuentes/Iconos AGJEH.ai (los oficiales).
    firma6-linea.png       franja roja y azul de cierre

El primer frame del GIF es el logo completo y se sostiene 2,2 s: Outlook
clasico de escritorio solo pinta el primer frame, asi que ahi se ve el logo
quieto y entero, nunca vacio.
"""
import hashlib
import html
import math
import os

from PIL import Image, ImageChops, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
WORDMARK = os.path.join(AQUI, '_fuentes', 'jehandal-2400.png')

AZUL = (0x24, 0x63, 0xA0)
ROJO = (0xE3, 0x1E, 0x25)
BLANCO = (255, 255, 255)
SS = 4  # supermuestreo para bordes suaves




# --- Logo animado: Agencia J. E. Handal con destello ---------------------------
# Solo el logo de la agencia: un destello diagonal lo recorre y, al terminar,
# el logo «respira» (crece un 3 % y vuelve, con aceleracion suave) y descansa.
# El logo de Grupo ATRIA va aparte, estatico, bajo la franja junto a sus empresas.
ALTO_WM = 100            # alto del logo en el GIF (2x)
RESPIRO = 0.03          # cuanto crece al respirar
# el margen deja sitio para que el logo crezca sin salirse del lienzo
MARGEN_X, MARGEN_Y = 10, 6
FPS_MS = 40              # 25 fps
PAUSA_INICIO = 2200      # como el ejemplo: el logo quieto antes de moverse
PAUSA_FINAL = 2400
N_BRILLO = 22
N_RESPIRO = 16           # 16 x 80 ms = 1,3 s: una inspiracion y una espiracion
MS_RESPIRO = 80          # el cambio por cuadro es de ~1 px: 12,5 fps basta


def wordmark(alto):
    w = Image.open(WORDMARK).convert('RGBA')
    w = w.crop(w.getbbox())
    return w.resize((round(w.width * alto / w.height), alto), Image.LANCZOS)


def cuadro(wm_hi, brillo, escala=1.0):
    """brillo: posicion del destello de 0 a 1, o None sin destello.
    escala: tamano del logo (1 = reposo). Se escala desde un original a 3x
    para que cada cuadro de la respiracion salga nitido."""
    ancho = round(wm_hi.width * ALTO_WM / wm_hi.height) + 2 * MARGEN_X
    ancho += ancho % 2
    alto = ALTO_WM + 2 * MARGEN_Y
    alto += alto % 2
    h = ALTO_WM * escala
    wm = wm_hi.resize((round(wm_hi.width * h / wm_hi.height), round(h)), Image.LANCZOS)
    c = Image.new('RGBA', (ancho, alto), BLANCO + (255,))
    texto = wm.copy()
    if brillo is not None:
        banda = Image.new('L', wm.size, 0)
        d = ImageDraw.Draw(banda)
        cx = brillo * (wm.width + 160) - 80
        for i in range(-40, 41):
            v = int(235 * (1 - abs(i) / 40.0) ** 1.6)
            x = cx + i
            d.line([(x + 30, 0), (x - 30, wm.height)], fill=v, width=1)
        banda = ImageChops.multiply(banda, wm.getchannel('A'))
        claro = Image.new('RGBA', wm.size, BLANCO + (0,))
        claro.putalpha(banda)
        texto.alpha_composite(claro)
    c.alpha_composite(texto, ((ancho - wm.width) // 2, (alto - wm.height) // 2))
    return c.convert('RGB')


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


def logo_gif(ruta):
    wm = wordmark(ALTO_WM * 3)
    cuadros, tiempos = [cuadro(wm, None)], [PAUSA_INICIO]
    for i in range(N_BRILLO + 1):
        cuadros.append(cuadro(wm, ease(i / N_BRILLO))); tiempos.append(FPS_MS)
    for i in range(1, N_RESPIRO):
        k = 0.5 - 0.5 * math.cos(2 * math.pi * i / N_RESPIRO)   # 0 -> 1 -> 0
        cuadros.append(cuadro(wm, None, 1 + RESPIRO * k)); tiempos.append(MS_RESPIRO)
    cuadros.append(cuadro(wm, None)); tiempos.append(PAUSA_FINAL)

    # una sola paleta para todo el GIF: colores planos + antialiasing
    muestra = Image.new('RGB', (cuadros[0].width, cuadros[0].height * 3))
    muestra.paste(cuadros[0], (0, 0))
    muestra.paste(cuadros[1 + N_BRILLO // 2], (0, cuadros[0].height))
    muestra.paste(cuadros[N_BRILLO + 1 + N_RESPIRO // 2], (0, cuadros[0].height * 2))
    pal = muestra.quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [f.quantize(palette=pal, dither=Image.NONE) for f in cuadros]
    # quantize() con paleta busca el color con precision reducida y manda el
    # blanco del fondo a un casi-blanco (252): se veia un recuadro gris claro
    # detras del logo. La entrada que ocupa el fondo pasa a blanco puro.
    paleta = q[0].getpalette()
    i = q[0].getpixel((0, 0))
    paleta[i * 3:i * 3 + 3] = [255, 255, 255]
    for f in q:
        f.putpalette(paleta)
    q[0].save(ruta, save_all=True, append_images=q[1:], duration=tiempos,
              loop=0, optimize=True, disposal=1)
    return cuadros[0].size, len(q)


# --- Logo de Grupo ATRIA (estatico, junto a sus empresas) ---------------------
# Sin texto de «miembro de»: puesto en la misma fila que las redes de la
# agencia, deja implicito que pertenece al grupo.
ATRIA = os.path.join(AQUI, '_fuentes', 'grupo-atria.webp')
ALTO_ATRIA = 60          # 2x -> 30 px, casi el alto de los iconos de redes


def atria_png(ruta):
    im = Image.open(ATRIA).convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    im = im.resize((round(im.width * ALTO_ATRIA / im.height), ALTO_ATRIA), Image.LANCZOS)
    # margen transparente: Outlook, al escalar la imagen (pantallas al 125 %,
    # 150 %...), se come la ultima fila de pixeles, y el logo apoya en el
    # borde inferior; sin aire se veia cortado por abajo
    c = Image.new('RGBA', (ATRIA_W * 2, ATRIA_H * 2), (0, 0, 0, 0))
    c.alpha_composite(im, ((c.width - im.width) // 2, (c.height - im.height) // 2))
    c.save(ruta, optimize=True)
    return c.size


# --- Tira de empresas de Grupo ATRIA -------------------------------------------
# Debajo de la franja de cierre: las empresas hermanas, como miembros del grupo.
# Los originales (_fuentes/grupo/*.jpg) son JPG con fondo blanco; se recorta el
# blanco sobrante. Las proporciones van de 1,95 (Montecarlo) a 4,8 (NovaLace),
# asi que se igualan por AREA y no por alto: a igual alto, NovaLace saldria
# enorme y Montecarlo diminuto.
# 'jehandal' es el logo de la propia agencia (el PNG transparente de _fuentes);
# el resto, los JPG de _fuentes/grupo/.
EMPRESAS = ['jehandal', 'quimicas-handal', 'montecarlo', 'novalace', 'dicentro', 'indemosa']
AREA_LOGO = 3600         # px2 a 2x por logo: deja ~16 px en pantalla entre logos
ALTO_MAX_LOGO = 60
ALTO_TIRA = 64           # 2x -> 32 px


NOMBRES_EMPRESAS = {
    'jehandal': 'Agencia J. E. Handal', 'quimicas-handal': 'Quimicas Handal',
    'montecarlo': 'Montecarlo', 'novalace': 'NovaLace', 'dicentro': 'Dicentro',
    'indemosa': 'Indemosa',
}
# La tira corre de derecha a izquierda en bucle, como una cinta continua y sin
# pausas (CONTINUO). Un solo GIF, enlazado entero al sitio de Grupo ATRIA (un
# GIF no admite un enlace por logo). Grupo ATRIA queda quieto.
# Peso: en una cinta que no para cambian todos los pixeles en cada cuadro.
# Medido a 2x y 32 colores: 1 px de pantalla cada 40 ms = 2,8 MB; 2 px cada
# 40 ms (50 px/s, 25 fps) = 1,4 MB, que es lo elegido. Con CONTINUO = False
# vuelve el carrusel que avanza un logo y descansa (~600 KB).
# El ciclo mide lo mismo que la ventana visible (+2 px), asi que el PRIMER
# cuadro muestra los seis logos enteros, en fila, como la Firma 5: es el que
# pinta Outlook clasico de escritorio, que no anima los GIF.
N_DESLIZA = 14           # cuadros de cada avance (14 x 30 ms = 0,42 s, ~33 fps)
MS_DESLIZA = 30
MS_PAUSA = 1800          # descanso entre avances
CONTINUO = True          # cinta sin pausas: avanza PASO px cada MS_PASO ms
PASO = 4                 # px a 2x por cuadro (2 px en pantalla)
MS_PASO = 40             # 25 fps -> 50 px/s en pantalla, ciclo de 8,6 s
COLORES_TIRA = 32       # con 48 se ve igual y pesa un 10 % mas
FUNDIDO = 14             # px a 2x en cada borde: los logos entran y salen suaves


def logos_grupo():
    logos = []
    for n in EMPRESAS:
        if n == 'jehandal':
            png = Image.open(WORDMARK).convert('RGBA')
            im = Image.new('RGB', png.size, BLANCO)
            im.paste(png, (0, 0), png)
        else:
            im = Image.open(os.path.join(AQUI, '_fuentes', 'grupo', n + '.jpg')).convert('RGB')
        oscuro = ImageChops.invert(im.convert('L')).point(lambda v: 255 if v > 20 else 0)
        im = im.crop(oscuro.getbbox())
        r = im.width / im.height
        h = min(ALTO_MAX_LOGO, (AREA_LOGO / r) ** 0.5)
        logos.append(im.resize((round(h * r), round(h)), Image.LANCZOS))
    return logos


def tira_grupo_gif(ruta, ancho):
    logos = logos_grupo()
    ciclo = ancho + 2
    hueco = (ciclo - sum(l.width for l in logos)) / len(logos)
    # cinta de dos ciclos: la ventana se desliza sobre ella
    cinta = Image.new('RGB', (ciclo * 2, ALTO_TIRA), BLANCO)
    x = hueco / 2
    paradas = []
    for vuelta in range(2):
        for l in logos:
            if vuelta == 0:
                paradas.append(round(x - hueco / 2))
            cinta.paste(l, (round(x), (ALTO_TIRA - l.height) // 2))
            x += l.width + hueco
    paradas.append(ciclo)
    casi = ImageChops.darker(ImageChops.darker(*cinta.split()[:2]), cinta.split()[2])
    cinta.paste(BLANCO, mask=casi.point(lambda v: 255 if v >= 246 else 0))

    # fundido a blanco en los bordes de la ventana
    mascara = Image.new('L', (ancho, ALTO_TIRA), 0)
    d = ImageDraw.Draw(mascara)
    for i in range(FUNDIDO):
        v = int(255 * (1 - (i + 0.5) / FUNDIDO) ** 1.5)
        d.line([(i, 0), (i, ALTO_TIRA)], fill=v)
        d.line([(ancho - 1 - i, 0), (ancho - 1 - i, ALTO_TIRA)], fill=v)
    blanco = Image.new('RGB', (ancho, ALTO_TIRA), BLANCO)

    def ventana(off):
        f = cinta.crop((off, 0, off + ancho, ALTO_TIRA))
        f.paste(blanco, mask=mascara)
        return f

    cuadros, tiempos = [], []
    if CONTINUO:
        for off in range(0, ciclo, PASO):
            cuadros.append(ventana(off)); tiempos.append(MS_PASO)
        paradas = []
    for a, b in zip(paradas, paradas[1:]):
        cuadros.append(ventana(a)); tiempos.append(MS_PAUSA)
        for k in range(1, N_DESLIZA):
            cuadros.append(ventana(round(a + (b - a) * ease(k / N_DESLIZA))))
            tiempos.append(MS_DESLIZA)

    pal = cinta.quantize(colors=COLORES_TIRA, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [f.quantize(palette=pal, dither=Image.NONE) for f in cuadros]
    paleta = q[0].getpalette()
    i = q[0].getpixel((ancho // 2, 0))     # fila de arriba: fondo
    paleta[i * 3:i * 3 + 3] = [255, 255, 255]
    for f in q:
        f.putpalette(paleta)
    q[0].save(ruta, save_all=True, append_images=q[1:], duration=tiempos,
              loop=0, optimize=True, disposal=1)
    return (ancho, ALTO_TIRA), len(q), sum(tiempos)



# --- Iconos (los oficiales de la agencia) ------------------------------------
# Salen del Illustrator «Iconos AGJEH.ai» (Dropbox de la agencia > Iconos),
# copiado en _fuentes/. Un .ai moderno es un PDF por dentro: se recorta cada
# icono con PyMuPDF, a alta resolucion y con fondo transparente. Asi los
# huecos (la «f», la camara, el «in») dejan ver el fondo del correo.
ICONOS_AI = os.path.join(AQUI, '_fuentes', 'Iconos AGJEH.ai')

# Cajas en puntos del artboard de 1080x1080, con margen; el recorte fino lo
# hace el canal alfa.
CAJAS_AI = {
    'telefono': (140, 288, 261, 421),
    'correo': (279, 288, 419, 421),
    'web': (469, 288, 583, 421),
    'whatsapp': (608, 288, 737, 421),
    'ubicacion': (758, 288, 859, 421),
    'facebook': (313, 531, 441, 661),
    'instagram': (452, 531, 580, 661),
    'linkedin': (585, 531, 714, 661),
}
REDES = ['facebook', 'instagram', 'linkedin']                 # fila de redes
CONTACTO = ['telefono', 'whatsapp', 'web', 'correo', 'ubicacion']   # junto a cada dato
LADO_RED = 64        # 2x -> 28 px en el HTML
LADO_CONTACTO = 36   # 2x -> 18 px en el HTML


def icono_ai(nombre):
    import pymupdf
    doc = pymupdf.open(ICONOS_AI)
    pm = doc[0].get_pixmap(clip=pymupdf.Rect(*CAJAS_AI[nombre]),
                           matrix=pymupdf.Matrix(12, 12), alpha=True)
    im = Image.frombytes('RGBA', (pm.width, pm.height), pm.samples)
    return im.crop(im.getchannel('A').getbbox())


def cuadrado(im, lado, aire=0.0):
    """Encaja el icono centrado en un cuadrado transparente de `lado` px."""
    util = lado * (1 - 2 * aire)
    f = util / max(im.size)
    im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))),
                   Image.LANCZOS)
    c = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    c.alpha_composite(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    return c



# --- Linea de cierre ---------------------------------------------------------
def linea(ruta):
    # Sin texto: el lema ya va dentro del logo. Solo la franja roja + azul de
    # la marca, que cierra la firma como la barra del ejemplo.
    ancho, alto = 960, 8  # 2x -> 480 x 4
    n = SS
    im = Image.new('RGB', (ancho * n, alto * n), BLANCO)
    d = ImageDraw.Draw(im)
    y0, y1 = 2 * n, 6 * n
    d.rectangle([0, y0, 150 * n, y1], fill=ROJO)
    d.rectangle([156 * n, y0, ancho * n, y1], fill=AZUL)
    im = im.resize((ancho, alto), Image.LANCZOS)
    im.quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE).save(ruta, optimize=True)
    return im.size


# --- HTML de la firma --------------------------------------------------------
# Una sola plantilla para la firma de Outlook (imagenes remotas en Netlify) y
# para la vista previa local (imagenes relativas). El texto va VIVO, como en el
# ejemplo de Focus: se puede seleccionar, los telefonos se marcan desde el
# movil y no depende de que el cliente descargue imagenes.
SITIO = 'https://firmacorreoageh.netlify.app/'   # sitio Netlify conectado al repo FirmaAJEH
WEB = 'https://agenciajehandal.com/'

PERSONA = {
    'nombre': 'Jarvis Zúniga',
    'cargo': 'Diseñador Gráfico',
    'tel': ('+(504) 2617-8899', 'tel:+50426178899'),
    'whatsapp': ('+(504) 9904-9114', 'https://wa.me/50499049114'),
}
DIRECCION = ('Km. 2.6 Autopista a Puerto Cortés, Honduras',
             'https://www.google.com/maps/search/?api=1&query='
             'Agencia+J.+E.+Handal+Km+2.6+Autopista+a+Puerto+Cortes+Honduras')
ENLACES_REDES = [
    ('facebook', 'https://www.facebook.com/agenciajehandal', 'Facebook'),
    ('instagram', 'https://www.instagram.com/agenciajehandal', 'Instagram'),
    ('linkedin', 'https://www.linkedin.com/in/agencia-j-e-handal-21a96327b', 'LinkedIn'),
]
LOGO_W, LOGO_H = 0, 0      # los fija el principal con el tamano real del GIF
ATRIA_W, ATRIA_H = 98, 33   # 189x60 del logo + margen, a 2x
# Sitio de Grupo ATRIA: destino del logo del grupo y de sus empresas.
GRUPO_ATRIA_URL = 'https://grupoatria.netlify.app/'

ANCHO_TOTAL = 562
# ATRIA + 14 + separador de 1 + 14, y 8 px de holgura: con la suma exacta
# Outlook (motor de Word) recortaba el final del ultimo logo.
ANCHO_TIRA = ANCHO_TOTAL - ATRIA_W - 29 - 8
AZ, RJ = '#2463A0', '#E31E25'
# Todo el texto va en el azul marino de los iconos oficiales (Iconos AGJEH.ai,
# medido: RGB 34,74,116), para que texto e iconos sean un solo color.
TEXTO = '#224A74'
FUENTE = "Arial,Helvetica,sans-serif"


def firma_html(base, p=None):
    p = p or PERSONA

    def fila(icono, alt, texto, href):
        # icono oficial en su celda (Outlook no alinea bien una imagen dentro
        # de una linea de texto) y el dato con su enlace en la de al lado
        return ('<tr><td width="18" valign="middle" style="padding:2px 8px 2px 0;'
                '"><a href="%s" target="_blank" '
                'style="text-decoration:none;border:0;"><img src="%sfirma6-c-%s.png" '
                'width="18" height="18" border="0" alt="%s" style="display:block;'
                'width:18px;height:18px;border:0;"></a></td>'
                '<td valign="middle" style="padding:2px 0;font-family:%s;font-size:12px;'
                'line-height:18px;mso-line-height-rule:exactly;color:%s;white-space:nowrap;"><a href="%s" target="_blank" '
                'style="color:%s;text-decoration:none;">%s</a></td></tr>'
                % (href, base, icono, alt, FUENTE, TEXTO, href, TEXTO, texto))

    # cada icono en su celda: el espacio entre iconos con padding, que Outlook
    # respeta (los margin y los &nbsp; en celdas font-size:0 no).
    redes = ('<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
             'style="border-collapse:collapse;"><tr>' + ''.join(
        '<td style="padding:0 7px 0 0;"><a href="%s" target="_blank" title="%s" '
        'style="text-decoration:none;border:0;">'
        '<img src="%sfirma6-%s.png" width="28" height="28" border="0" alt="%s" '
        'style="display:block;width:28px;height:28px;border:0;"></a></td>'
        % (url, alt, base, n, alt) for n, url, alt in ENLACES_REDES) + '</tr></table>')

    # Grupo ATRIA a la izquierda de sus empresas, sin rotulo: deja implicito que la
    # agencia es miembro del grupo.
    atria = ('<img src="%sfirma6-atria.png" width="%d" height="%d" border="0" '
             'alt="Grupo ATRIA" style="display:block;width:%dpx;height:%dpx;border:0;">'
             % (base, ATRIA_W, ATRIA_H, ATRIA_W, ATRIA_H))
    if GRUPO_ATRIA_URL:
        atria = ('<a href="%s" target="_blank" title="Grupo ATRIA" '
                 'style="text-decoration:none;border:0;">%s</a>' % (GRUPO_ATRIA_URL, atria))

    # Empresas del grupo: un GIF que corre en bucle, enlazado al sitio del grupo
    empresas = ('<a href="%s" target="_blank" title="Empresas de Grupo ATRIA" '
                'style="text-decoration:none;border:0;"><img src="%sfirma6-grupo.gif" '
                'width="%d" height="%d" border="0" alt="Empresas de Grupo ATRIA" '
                'style="display:block;width:%dpx;height:%dpx;border:0;"></a>'
                % (GRUPO_ATRIA_URL, base, ANCHO_TIRA, ALTO_TIRA // 2, ANCHO_TIRA, ALTO_TIRA // 2))

    return f'''<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;mso-table-lspace:0pt;mso-table-rspace:0pt;">
 <tr>
  <td valign="middle" style="padding:0 16px 0 0;">
   <a href="{WEB}" target="_blank" title="Visite Agencia J. E. Handal" style="text-decoration:none;border:0;">
    <img src="{base}firma6-logo.gif" width="{LOGO_W}" height="{LOGO_H}" border="0" alt="Agencia J. E. Handal - Industrial Sewing Equipment and Supplies" style="display:block;width:{LOGO_W}px;height:{LOGO_H}px;border:0;outline:none;text-decoration:none;">
   </a>
  </td>
  <td valign="middle" style="padding:0 0 0 16px;border-left:3px solid {RJ};">
   <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;">
    <tr><td colspan="2" style="font-family:{FUENTE};font-size:17px;line-height:21px;font-weight:bold;color:{TEXTO};white-space:nowrap;">{p['nombre']}</td></tr>
    <tr><td colspan="2" style="padding:0 0 5px;font-family:{FUENTE};font-size:12px;line-height:16px;color:{TEXTO};white-space:nowrap;">{p['cargo']}</td></tr>
    {fila('telefono', 'Tel.', p['tel'][0], p['tel'][1]) if p.get('tel') else ''}
    {fila('whatsapp', 'WhatsApp', p['whatsapp'][0], p['whatsapp'][1]) if p.get('whatsapp') else ''}
    {fila('web', 'Web', 'www.agenciajehandal.com', WEB)}
    {fila('correo', 'Correo', p['correo'], 'mailto:' + p['correo']) if p.get('correo') else ''}
    {fila('ubicacion', 'Dir.', *(p.get('direccion') or DIRECCION))}
   </table>
  </td>
 </tr>
 <tr><td colspan="2" style="padding:12px 0 8px;">
  <table role="presentation" width="{ANCHO_TOTAL}" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;width:{ANCHO_TOTAL}px;">
   <tr>
    <td align="left" valign="middle" style="padding:0;">{redes}</td>
   </tr>
  </table>
 </td></tr>
 <tr><td colspan="2" style="padding:0;font-size:0;line-height:0;"><img src="{base}firma6-linea.png" width="{ANCHO_TOTAL}" height="4" border="0" alt="" style="display:block;width:{ANCHO_TOTAL}px;height:4px;border:0;"></td></tr>
 <tr><td colspan="2" style="padding:10px 0 0;">
  <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;">
   <tr>
    <td valign="middle" style="padding:0 14px 0 0;">{atria}</td>
    <td valign="middle" style="padding:0 0 0 14px;border-left:1px solid #C9D3DF;">{empresas}</td>
   </tr>
  </table>
 </td></tr>
</table>'''


def outlook(base, nombre='Firma6.htm'):
    # Dos variantes:
    #   Firma6.htm        imagenes remotas en Netlify (la definitiva, cuando el
    #                     sitio este publicado: el correo pesa menos)
    #   Firma6-local.htm  imagenes en Firma6_archivos/, junto a la firma en la
    #                     carpeta de Outlook; Outlook las incrusta en cada
    #                     correo. Funciona sin publicar nada. La instala
    #                     instalar-outlook.ps1.
    os.makedirs(os.path.join(AQUI, 'outlook'), exist_ok=True)
    with open(os.path.join(AQUI, 'outlook', nombre), 'w', encoding='utf-8') as fh:
        fh.write(outlook_htm(base))
    _txt_outlook()


def outlook_htm(base, p=None):
    """Documento .htm de firma de Outlook clasico para la persona p."""
    return f'''<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<meta name="Generator" content="Microsoft Word 15 (filtered medium)">
<style><!--
 p.MsoNormal, li.MsoNormal, div.MsoNormal {{margin:0cm; font-size:11.0pt; font-family:"Calibri",sans-serif;}}
 a:link, span.MsoHyperlink {{color:{TEXTO}; text-decoration:none;}}
--></style>
</head>
<body lang="ES" link="{TEXTO}" vlink="{TEXTO}" style="margin:0;padding:0;">
<div class="MsoNormal">
{firma_html(base, p)}
</div>
</body>
</html>
'''


def _txt_outlook():
    p = PERSONA
    txt = (f"{p['nombre']}\n{p['cargo']}\n\n"
           f"Tel.:     {p['tel'][0]}\nWhatsApp: {p['whatsapp'][0]}\n"
           f"Web:      {WEB}\nDir.:     {DIRECCION[0]}\n\n"
           "Agencia J. E. Handal S.A. de C.V.\nIndustrial Sewing Equipment and Supplies\n")
    with open(os.path.join(AQUI, 'outlook', 'Firma6.txt'), 'w', encoding='utf-8-sig') as fh:
        fh.write(txt)


def vista_previa():
    pag = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Firma 6 — Agencia J. E. Handal</title>
<style>
  body {{ font-family: system-ui, Segoe UI, Arial, sans-serif; background:#eef1f5; margin:0; padding:40px 20px; color:#222; }}
  .hoja {{ max-width:680px; margin:0 auto; background:#fff; border-radius:10px; padding:28px 32px; box-shadow:0 2px 12px rgba(0,0,0,.08); }}
  .cab {{ font-size:13px; color:#666; border-bottom:1px solid #eee; padding-bottom:12px; margin-bottom:18px; }}
  .cuerpo {{ font-family:Calibri,Arial,sans-serif; font-size:15px; margin:0 0 26px; }}
  p.nota {{ max-width:680px; margin:18px auto 0; font-size:13px; color:#666; }}
</style>
</head>
<body>
<div class="hoja">
  <div class="cab"><b>Para:</b> cliente@ejemplo.com &nbsp;·&nbsp; <b>Asunto:</b> Vista previa de la firma</div>
  <div class="cuerpo">Buen día,<br><br>Así se verá la firma al final de cada correo.<br><br>Saludos,</div>
{firma_html('')}
</div>
<p class="nota">Firma 6 · igual que la 5, pero las empresas del grupo corren en carrusel junto a Grupo ATRIA, que queda fijo. El logo y los iconos enlazan a la web y a las redes. Las imágenes
de esta página son las mismas que usa la firma de Outlook desde {SITIO}</p>
</body>
</html>
'''
    with open(os.path.join(AQUI, 'vista-previa.html'), 'w', encoding='utf-8') as fh:
        fh.write(pag)


# --- Pagina con las firmas de todos los empleados ----------------------------
# El correo de la agencia (iPage) no admite firma central: cada empleado la
# pone en su programa. index.html lista una firma por persona, sacada de
# empleados.csv, con botones para copiarla (Outlook nuevo, web, Gmail, iPhone),
# copiar solo el texto (Android) o descargar el .htm para Outlook clasico.
# Las imagenes son las de SITIO: iguales para todos, solo cambia el texto.
EMPLEADOS_CSV = os.path.join(AQUI, 'empleados.csv')


def _telefono(valor):
    """'+(504) 2617-8899', '504 26178899' o '2617-8899' -> (texto, digitos)."""
    d = ''.join(c for c in valor if c.isdigit())
    if not d:
        return None
    if len(d) == 8:
        d = '504' + d
    if d.startswith('504') and len(d) == 11:
        texto = '+(504) %s-%s' % (d[3:7], d[7:])
    else:
        texto = valor.strip()
    return texto, d


def leer_empleados():
    import csv
    gente = []
    with open(EMPLEADOS_CSV, encoding='utf-8-sig', newline='') as fh:
        for f in csv.DictReader(fh):
            f = {k.strip().lower(): (v or '').strip() for k, v in f.items() if k}
            if not f.get('nombre'):
                continue
            p = {'nombre': html.escape(f['nombre']), 'cargo': html.escape(f.get('cargo', '')),
                 'nombre_plano': f['nombre']}
            t = _telefono(f.get('telefono', ''))
            p['tel'] = (t[0], 'tel:+' + t[1]) if t else None
            w = _telefono(f.get('whatsapp', ''))
            p['whatsapp'] = (w[0], 'https://wa.me/' + w[1]) if w else None
            # opcionales: correo (fila con icono) y direccion propia
            p['correo'] = html.escape(f.get('correo', ''))
            if f.get('direccion'):
                from urllib.parse import quote_plus
                p['direccion'] = (html.escape(f['direccion']),
                                  'https://www.google.com/maps/search/?api=1&query='
                                  + quote_plus(f['direccion']))
            gente.append(p)
    return gente


def texto_plano(p):
    lineas = [p['nombre_plano'] if 'nombre_plano' in p else p['nombre'], html.unescape(p['cargo']), '']
    if p.get('tel'):
        lineas.append('Tel.: ' + p['tel'][0])
    if p.get('whatsapp'):
        lineas.append('WhatsApp: ' + p['whatsapp'][0])
    lineas.append('www.agenciajehandal.com')
    if p.get('correo'):
        lineas.append(html.unescape(p['correo']))
    lineas += [html.unescape((p.get('direccion') or DIRECCION)[0]), '',
               'Agencia J. E. Handal S.A. de C.V. · Grupo ATRIA']
    return '\n'.join(lineas)


def _sin_acentos(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c) and (c.isalnum() or c in ' -.'))


def pagina_firmas():
    import json
    gente = leer_empleados()
    tarjetas, datos = [], []
    for i, p in enumerate(gente):
        firma = firma_html(SITIO, p)
        datos.append({
            'html': firma,
            'texto': texto_plano(p),
            'outlook': outlook_htm(SITIO, p),
            'archivo': 'Firma AJEH - %s.htm' % _sin_acentos(p['nombre_plano']).strip(),
        })
        tarjetas.append(f'''<section class="tarjeta" data-buscar="{html.escape((p['nombre_plano'] + ' ' + html.unescape(p['cargo'])).lower())}">
  <header><h2>{p['nombre']}</h2><p>{p['cargo']}</p></header>
  <div class="marco"><div class="firma" id="firma-{i}">{firma}</div></div>
  <div class="botones">
    <button type="button" class="principal" data-accion="copiar" data-i="{i}">Copiar firma</button>
    <button type="button" data-accion="texto" data-i="{i}">Copiar solo texto</button>
    <button type="button" data-accion="outlook" data-i="{i}">Descargar para Outlook</button>
  </div>
</section>''')
    datos_json = json.dumps(datos, ensure_ascii=False).replace('</', '<\\/')
    pag = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Firmas de correo — Agencia J. E. Handal</title>
<style>
  :root {{ --azul:{AZ}; --marino:{TEXTO}; --rojo:{RJ}; --fondo:#eef1f5; --linea:#d9e0e8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,"Segoe UI",Arial,sans-serif; background:var(--fondo); color:#1f2a37; }}
  .cabecera {{ background:#fff; border-bottom:4px solid var(--azul); }}
  .cabecera .dentro {{ max-width:760px; margin:0 auto; padding:22px 20px 18px; display:flex; align-items:center; gap:20px; flex-wrap:wrap; }}
  .cabecera img {{ width:180px; height:auto; }}
  .cabecera h1 {{ margin:0; font-size:22px; color:var(--marino); }}
  .cabecera p {{ margin:4px 0 0; font-size:14px; color:#5b6878; }}
  main {{ max-width:760px; margin:0 auto; padding:24px 20px 60px; }}
  .buscar {{ width:100%; padding:12px 14px; font-size:16px; border:1px solid var(--linea); border-radius:8px; background:#fff; margin-bottom:20px; }}
  .tarjeta {{ background:#fff; border-radius:10px; box-shadow:0 1px 6px rgba(0,0,0,.07); padding:20px 22px; margin-bottom:18px; }}
  .tarjeta header h2 {{ margin:0; font-size:18px; color:var(--marino); }}
  .tarjeta header p {{ margin:2px 0 14px; font-size:14px; color:#5b6878; }}
  .marco {{ border:1px solid var(--linea); border-radius:8px; padding:18px; overflow-x:auto; background:#fff; }}
  .botones {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:14px; }}
  button {{ font:inherit; font-size:14px; padding:9px 16px; border-radius:7px; border:1px solid var(--azul); background:#fff; color:var(--azul); cursor:pointer; }}
  button.principal {{ background:var(--azul); color:#fff; }}
  button:hover {{ filter:brightness(.95); }}
  button:focus-visible {{ outline:3px solid #9cc3ea; outline-offset:2px; }}
  details {{ background:#fff; border-radius:10px; padding:16px 22px; margin-bottom:22px; box-shadow:0 1px 6px rgba(0,0,0,.07); }}
  summary {{ cursor:pointer; font-weight:600; color:var(--marino); }}
  details h3 {{ font-size:15px; margin:18px 0 6px; color:var(--marino); }}
  details ol {{ margin:0; padding-left:20px; font-size:14px; line-height:1.55; }}
  code {{ background:#eef1f5; padding:1px 5px; border-radius:4px; }}
  .aviso {{ position:fixed; left:50%; bottom:24px; transform:translateX(-50%); background:#1f2a37; color:#fff; padding:10px 18px; border-radius:8px; font-size:14px; opacity:0; transition:opacity .2s; pointer-events:none; }}
  .aviso.ver {{ opacity:1; }}
  .vacio {{ display:none; color:#5b6878; }}
</style>
</head>
<body>
<div class="cabecera"><div class="dentro">
  <img src="{SITIO}firma6-logo.gif" alt="Agencia J. E. Handal">
  <div><h1>Firmas de correo</h1><p>Busca tu nombre, copia tu firma y pégala en tu programa de correo.</p></div>
</div></div>
<main>
<details>
  <summary>Cómo poner la firma en cada programa</summary>
  <h3>Outlook clásico (Windows)</h3>
  <ol>
    <li>Pulsa <b>Descargar para Outlook</b> en tu firma.</li>
    <li>Pulsa <code>Windows + R</code>, escribe <code>%APPDATA%\\Microsoft\\Signatures</code> y pulsa Enter.</li>
    <li>Mueve ahí el archivo descargado y reinicia Outlook.</li>
    <li>En <b>Archivo › Opciones › Correo › Firmas</b>, elige tu firma para mensajes nuevos y para respuestas.</li>
  </ol>
  <h3>Outlook nuevo y Outlook en la web</h3>
  <ol>
    <li>Pulsa <b>Copiar firma</b>.</li>
    <li>Ve a <b>Configuración › Cuentas › Firmas</b>, crea una nueva y pega con <code>Ctrl + V</code>.</li>
    <li>Guárdala y elígela para mensajes nuevos y respuestas.</li>
  </ol>
  <h3>Gmail (en la computadora)</h3>
  <ol>
    <li>Pulsa <b>Copiar firma</b>.</li>
    <li>En Gmail: <b>Configuración › Ver todos los ajustes › General › Firma › Crear</b> y pega.</li>
    <li>Baja hasta el final y pulsa <b>Guardar cambios</b>.</li>
  </ol>
  <h3>Correo web de iPage</h3>
  <ol>
    <li>Pulsa <b>Copiar firma</b>.</li>
    <li>En la configuración de tu cuenta, busca <b>Firma</b>, activa el editor con formato (HTML) y pega.</li>
  </ol>
  <h3>iPhone (app Mail)</h3>
  <ol>
    <li>Abre esta página en el iPhone y pulsa <b>Copiar firma</b>.</li>
    <li>Ve a <b>Ajustes › Apps › Mail › Firma</b> y pega.</li>
  </ol>
  <h3>Android (Gmail u Outlook)</h3>
  <ol>
    <li>Estas apps solo aceptan texto: pulsa <b>Copiar solo texto</b>.</li>
    <li>En la app: <b>Configuración › tu cuenta › Firma</b> y pega.</li>
  </ol>
</details>
<input class="buscar" type="search" placeholder="Buscar por nombre o cargo…" aria-label="Buscar por nombre o cargo">
{''.join(tarjetas)}
<p class="vacio">No hay ninguna firma con ese nombre.</p>
</main>
<div class="aviso" role="status" aria-live="polite"></div>
<script type="application/json" id="datos">{datos_json}</script>
<script>
const datos = JSON.parse(document.getElementById('datos').textContent);
const aviso = document.querySelector('.aviso');
function avisar(t) {{ aviso.textContent = t; aviso.classList.add('ver'); clearTimeout(avisar.t); avisar.t = setTimeout(() => aviso.classList.remove('ver'), 2600); }}
function copiarSeleccion(nodo) {{
  const r = document.createRange(); r.selectNodeContents(nodo);
  const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  const ok = document.execCommand('copy'); s.removeAllRanges(); return ok;
}}
async function copiarFirma(i) {{
  const d = datos[i];
  try {{
    if (window.ClipboardItem && navigator.clipboard && navigator.clipboard.write) {{
      await navigator.clipboard.write([new ClipboardItem({{
        'text/html': new Blob([d.html], {{type: 'text/html'}}),
        'text/plain': new Blob([d.texto], {{type: 'text/plain'}}) }})]);
      return true;
    }}
  }} catch (e) {{}}
  return copiarSeleccion(document.getElementById('firma-' + i));
}}
async function copiarTexto(i) {{
  try {{ await navigator.clipboard.writeText(datos[i].texto); return true; }}
  catch (e) {{ const t = document.createElement('textarea'); t.value = datos[i].texto; document.body.appendChild(t); t.select();
    const ok = document.execCommand('copy'); t.remove(); return ok; }}
}}
function descargar(i) {{
  const d = datos[i];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([d.outlook], {{type: 'text/html;charset=utf-8'}}));
  a.download = d.archivo; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}}
document.addEventListener('click', async e => {{
  const b = e.target.closest('button[data-accion]'); if (!b) return;
  const i = +b.dataset.i;
  if (b.dataset.accion === 'copiar') avisar(await copiarFirma(i) ? 'Firma copiada: pégala en tu programa de correo' : 'No se pudo copiar: selecciónala y usa Ctrl + C');
  if (b.dataset.accion === 'texto') avisar(await copiarTexto(i) ? 'Texto de la firma copiado' : 'No se pudo copiar el texto');
  if (b.dataset.accion === 'outlook') {{ descargar(i); avisar('Descargado: sigue los pasos de «Outlook clásico»'); }}
}});
const buscar = document.querySelector('.buscar');
buscar.addEventListener('input', () => {{
  const q = buscar.value.trim().toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
  let n = 0;
  document.querySelectorAll('.tarjeta').forEach(t => {{
    const ok = t.dataset.buscar.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').includes(q);
    t.hidden = !ok; n += ok;
  }});
  document.querySelector('.vacio').style.display = n ? 'none' : 'block';
}});
</script>
</body>
</html>
'''
    with open(os.path.join(AQUI, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(pag)
    return len(gente)


# --- Principal ---------------------------------------------------------------
if __name__ == '__main__':
    ruta = os.path.join(AQUI, 'firma6-grupo.gif')
    tam, frames, ciclo = tira_grupo_gif(ruta, ANCHO_TIRA * 2)
    salidas = [(ruta, '%dx%d, %d frames, ciclo %.1f s -> se muestra a %dx%d'
                % (tam[0], tam[1], frames, ciclo / 1000, tam[0] // 2, tam[1] // 2))]
    ruta = os.path.join(AQUI, 'firma6-logo.gif')
    tam, frames = logo_gif(ruta)           # antes del HTML: fija LOGO_W/H
    LOGO_W, LOGO_H = tam[0] // 2, tam[1] // 2
    salidas.append((ruta, '%dx%d, %d frames -> se muestra a %dx%d'
                    % (tam[0], tam[1], frames, LOGO_W, LOGO_H)))
    outlook(SITIO)
    outlook('Firma6_archivos/', 'Firma6-local.htm')
    vista_previa()
    print('index.html: %d firmas (empleados.csv)' % pagina_firmas())
    for nombre in REDES:
        ruta = os.path.join(AQUI, 'firma6-%s.png' % nombre)
        # aire en el borde: los circulos tocaban el limite de la imagen y
        # Outlook los recortaba al escalar
        cuadrado(icono_ai(nombre), LADO_RED, aire=0.04).save(ruta, optimize=True)
        salidas.append((ruta, '%dx%d -> 28x28' % (LADO_RED, LADO_RED)))
    for nombre in CONTACTO:
        ruta = os.path.join(AQUI, 'firma6-c-%s.png' % nombre)
        cuadrado(icono_ai(nombre), LADO_CONTACTO, aire=0.06).save(ruta, optimize=True)
        salidas.append((ruta, '%dx%d -> 18x18' % (LADO_CONTACTO, LADO_CONTACTO)))
    ruta = os.path.join(AQUI, 'firma6-atria.png')
    tam = atria_png(ruta)
    salidas.append((ruta, '%dx%d -> %dx%d' % (tam[0], tam[1], ATRIA_W, ATRIA_H)))
    ruta = os.path.join(AQUI, 'firma6-linea.png')
    tam = linea(ruta)
    salidas.append((ruta, '%dx%d -> %dx%d' % (tam[0], tam[1], tam[0] // 2, tam[1] // 2)))

    for ruta, extra in salidas:
        datos = open(ruta, 'rb').read()
        print('%-22s %7d bytes  %s' % (os.path.basename(ruta), len(datos), extra))
        print('  sha256  %s' % hashlib.sha256(datos).hexdigest())
