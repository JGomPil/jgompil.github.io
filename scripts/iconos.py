#!/usr/bin/env python3
"""El favicon y los iconos de aplicacion, de una sola fuente.

    python3 scripts/iconos.py          (necesita fontTools y Pillow)

Escribe:
  assets/img/favicon.svg             disco azul con la J, para la pestana
  assets/img/icon.svg                disco azul con JGP, vectorial
  assets/img/apple-touch-icon.png    180, lo que pide iOS
  assets/img/icon-192.png  icon-512.png  icon-1024.png
  assets/img/icon-512-maskable.png   el que recorta el lanzador de Android

Por que como esta:

- Las letras son Manrope de verdad, instanciada al peso 800, que es el
  del nombre en la portada, con el interletrado negativo que pide
  DESIGN.md. La version anterior las dibujaba a mano con trazos de
  ancho constante y puntas redondeadas: la G salia como una C partida y
  la P no cerraba contra su asta. Un monograma son letras, no un dibujo
  de letras.

- Fondo plano. El icono anterior llevaba un degradado azul, que es lo
  unico que DESIGN.md prohibe expresamente ("No meter gradientes de
  fondo").

- La pestana no lleva lo mismo que la aplicacion. A 16 px, que es el
  tamano real de una pestana, tres letras son una mancha: medido, las
  mayusculas de JGP quedan en cuatro pixeles de alto. La pestana lleva
  solo la J, que a 16 px se lee entera.

- La G va en naranja #f0902f y no en el #d2650f del tema claro: sobre
  el azul del disco, el primero da 4,74 de contraste y el segundo 3,04,
  y al lado de dos letras blancas que dan 11,39 la G se apagaba.

- El disco. En la pestana y en el SVG de la aplicacion el fondo es
  transparente y el icono es un circulo de verdad. En los PNG de
  aplicacion no puede serlo: iOS no admite transparencia en el icono de
  inicio —la rellena de negro— y ademas impone su propia mascara de
  cuadrado redondeado, que no se puede desactivar. Asi que el circulo
  azul va sobre un campo claro, el mismo gris de la web, y lo que se ve
  en la pantalla de inicio es un distintivo redondo dentro del
  redondeado de iOS. El de Android marcado "maskable" si va a sangre,
  porque ahi la mascara del lanzador suele ser un circulo y el recorte
  devuelve el disco limpio.
"""
import pathlib

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.misc.transform import Transform
from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "assets/fonts/manrope-latin.woff2"
DESTINO = RAIZ / "assets/img"

PESO = 800
TRACKING = -0.03          # em, el mismo de los titulos de la web

AZUL    = "#123778"       # --accent-ink
NARANJA = "#f0902f"
BLANCO  = "#ffffff"
CAMPO   = "#e9edf0"       # --surface del tema claro

AZUL_OSC = "#1b4ea8"      # --accent: el disco, sobre barra oscura

LIENZO = 64               # el viewBox de los SVG
DISCO  = 0.5              # radio del disco en el SVG, inscrito en el lienzo
DISCO_APP = 0.44          # en el PNG de aplicacion, con su campo alrededor
OCUPA  = {"JGP": 0.60, "J": 0.46}   # lado mayor de la tinta, dentro del disco

_f = TTFont(FUENTE)
_inst = instancer.instantiateVariableFont(_f, {"wght": PESO})
_gs = _inst.getGlyphSet()
_cmap = _inst.getBestCmap()
UPEM = _inst["head"].unitsPerEm


def _piezas(texto):
    """Cada letra como (caracter, path d) y la caja de tinta del conjunto,
    en unidades de fuente, con la linea base en y=0."""
    piezas, cajas, x = [], [], 0.0
    tr = TRACKING * UPEM
    for i, ch in enumerate(texto):
        n = _cmap[ord(ch)]
        pen = SVGPathPen(_gs)
        _gs[n].draw(TransformPen(pen, Transform().translate(x, 0)))
        piezas.append((ch, pen.getCommands()))
        bp = BoundsPen(_gs); _gs[n].draw(bp)
        if bp.bounds:
            b = bp.bounds
            cajas.append((b[0] + x, b[1], b[2] + x, b[3]))
        x += _inst["hmtx"][n][0] + (tr if i < len(texto) - 1 else 0)
    caja = (min(c[0] for c in cajas), min(c[1] for c in cajas),
            max(c[2] for c in cajas), max(c[3] for c in cajas))
    return piezas, caja


def _encaje(texto, lienzo):
    """Escala y traslacion para centrar la tinta en el lienzo."""
    piezas, (x0, y0, x1, y1) = _piezas(texto)
    w, h = x1 - x0, y1 - y0
    s = (lienzo * OCUPA[texto]) / max(w, h)
    tx = lienzo / 2 - ((x0 + x1) / 2) * s
    ty = lienzo / 2 + ((y0 + y1) / 2) * s
    return piezas, s, tx, ty


def svg(texto, fondo=None):
    piezas, s, tx, ty = _encaje(texto, LIENZO)
    letras = "".join(
        f'<path d="{d}" fill="{NARANJA if ch == "G" else BLANCO}"/>'
        for ch, d in piezas)
    campo = (f'<rect width="{LIENZO}" height="{LIENZO}" fill="{fondo}"/>'
             if fondo else "")
    r = LIENZO * DISCO
    # Sobre una barra de pestanas oscura, el azul del tema claro se
    # hunde en el fondo. El disco sube al acento, que es el mismo
    # cambio que hace la hoja de estilos con los enlaces.
    estilo = ('<style>.disco{fill:' + AZUL + '}'
              '@media(prefers-color-scheme:dark){.disco{fill:' + AZUL_OSC + '}}'
              '</style>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {LIENZO} {LIENZO}" role="img" aria-label="{texto}">'
            f'{estilo}{campo}'
            f'<circle class="disco" cx="{LIENZO/2}" cy="{LIENZO/2}" r="{r}"/>'
            f'<g transform="translate({tx:.3f},{ty:.3f}) scale({s:.5f},{-s:.5f})">'
            f'{letras}</g></svg>\n')


def png(texto, lado, ruta, campo=None, disco=DISCO, ocupa=None):
    """Mismo dibujo, rasterizado. Se pinta a 4x y se reduce, que es la
    unica antialiasing decente que da Pillow en un circulo."""
    k = 4
    L = lado * k
    im = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if campo:
        d.rectangle([0, 0, L, L], fill=campo)
    r = L * disco
    d.ellipse([L/2 - r, L/2 - r, L/2 + r, L/2 + r], fill=AZUL)

    frac = ocupa if ocupa else OCUPA[texto]
    # tamano de fuente tal que la tinta ocupe la fraccion pedida
    piezas, (x0, y0, x1, y1) = _piezas(texto)
    s = (L * frac) / max(x1 - x0, y1 - y0)
    tam = max(1, round(UPEM * s))
    fnt = ImageFont.truetype(str(FUENTE), tam)
    fnt.set_variation_by_axes([PESO])

    tr = TRACKING * tam
    anchos = [fnt.getlength(ch) for ch in texto]
    total = sum(anchos) + tr * (len(texto) - 1)
    # caja de tinta real, para centrar por ella y no por la metrica
    caja = d.textbbox((0, 0), texto, font=fnt)          # aproximacion
    x = (L - total) / 2
    # centrado vertical por la caja de tinta de la cadena entera
    bb = fnt.getbbox(texto)
    alto = bb[3] - bb[1]
    y = (L - alto) / 2 - bb[1]
    for i, ch in enumerate(texto):
        d.text((x, y), ch, font=fnt,
               fill=NARANJA if ch == "G" else BLANCO)
        x += anchos[i] + tr
    im.resize((lado, lado), Image.LANCZOS).save(ruta)


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)

    (DESTINO / "favicon.svg").write_text(svg("J"), encoding="utf-8")
    (DESTINO / "icon.svg").write_text(svg("JGP"), encoding="utf-8")

    # El disco no llega al borde: deja un anillo de campo claro, para
    # que en la pantalla de inicio se lea como un distintivo redondo
    # dentro del cuadrado redondeado que impone iOS, y no como un
    # cuadrado azul con cuatro astillas claras en las esquinas.
    for lado, nombre in [(180, "apple-touch-icon.png"), (192, "icon-192.png"),
                         (512, "icon-512.png"), (1024, "icon-1024.png")]:
        png("JGP", lado, DESTINO / nombre, campo=CAMPO,
            disco=DISCO_APP, ocupa=0.53)

    # A sangre y con la tinta dentro de la zona segura del 80 %.
    png("JGP", 512, DESTINO / "icon-512-maskable.png",
        campo=AZUL, disco=0.75, ocupa=0.46)

    print("iconos escritos en", DESTINO)


if __name__ == "__main__":
    main()
