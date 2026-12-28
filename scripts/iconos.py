#!/usr/bin/env python3
"""El favicon y los iconos de aplicacion, de una sola fuente.

    python3 scripts/iconos.py          (necesita Pillow)

Escribe:
  assets/img/favicon.svg             la pestana: la onda ampliada
  assets/img/icon.svg                la aplicacion, vectorial
  assets/img/apple-touch-icon.png    180, lo que pide iOS
  assets/img/icon-192.png  icon-512.png  icon-1024.png
  assets/img/icon-512-maskable.png   el que recorta el lanzador de Android

La marca: un disco azul con una traza oscilante blanca, de las que salen
de un registro de EEG, y un pico en naranja. Dice de que va el trabajo
sin escribir una palabra, y se lee a cualquier tamano, que es mas de lo
que conseguia el monograma de iniciales que habia antes.

De donde sale la curva. De un boceto generado con Gemini, vectorizado
aqui: se midio la linea central del trazo pixel a pixel, se simplifico
con Douglas-Peucker y se paso a cubicas de Bezier por Catmull-Rom. Los
puntos de abajo son el resultado, en el mismo lienzo de 64x64 de los
SVG. El boceto no esta en el repositorio y no hace falta: el script es
autonomo.

Tres decisiones que no son de gusto:

- **La onda es continua.** En el boceto el trazo blanco estaba partido y
  el pico naranja flotaba suelto en el hueco, 38 px por encima de los dos
  extremos. A tamano grande pasa por un detalle; a 16 px parece que el
  icono no ha terminado de cargar. Aqui el naranja es un tramo de la
  misma curva: un suceso marcado dentro de un registro, que ademas es lo
  que la marca quiere decir.

- **La pestana lleva la onda ampliada 2,1 veces.** Es la misma curva, no
  otro dibujo: al acercarla caben menos ciclos en el disco, cada uno es
  mas grande y a 16 px -el tamano real de una pestana- se distinguen los
  picos. Sin ampliar, a ese tamano la traza entera es una mancha blanca.
  La curva se recorta contra el disco por geometria y no con un
  clip-path, porque un SVG cargado como imagen no siempre lo aplica.

- **El disco solo es un disco donde puede serlo.** En los SVG el fondo es
  transparente y el icono es un circulo. En los PNG de aplicacion no:
  iOS no admite transparencia en el icono de inicio -la rellena de
  negro- e impone su propia mascara de cuadrado redondeado. Asi que el
  disco va sobre un campo claro y en la pantalla de inicio se lee como un
  distintivo redondo dentro del redondeado de iOS. El PNG marcado
  maskable, que es cosa de Android, si va a sangre: alli la mascara del
  lanzador suele ser un circulo y el recorte devuelve el disco limpio.
"""
import math
import pathlib

from PIL import Image, ImageDraw

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "assets/img"

AZUL     = "#123778"      # --accent-ink
AZUL_OSC = "#1b4ea8"      # --accent: el disco, sobre barra de pestanas oscura
BLANCO   = "#ffffff"
NARANJA  = "#f0902f"      # 4,74 de contraste sobre el azul; el --warm-mark
CAMPO    = "#e9edf0"      # --surface, el campo de los PNG de aplicacion

LIENZO = 64.0             # el viewBox de los SVG

# La traza, en el lienzo de 64x64. Tres tramos encadenados: el blanco de
# la izquierda, el pico naranja y el blanco de la derecha. Comparten
# extremos, asi que la curva no tiene cortes.
IZQ = [(0.54,32.31), (4.11,32.31), (4.57,32.15), (5.27,31.50), (7.13,28.75),
       (7.98,28.16), (8.91,29.33), (11.31,36.26), (11.85,37.42), (12.47,38.08),
       (13.02,37.15), (13.64,35.10), (15.65,24.06), (16.35,21.15), (16.81,20.03),
       (17.28,21.11), (17.74,23.13), (19.99,39.24), (20.53,41.92), (21.08,43.47),
       (21.69,42.27), (22.86,37.23), (24.17,33.16)]
NAR = [(24.17,33.16), (25.69,26.34), (27.20,32.89)]
DER = [(27.20,32.89), (28.44,33.98), (29.21,35.14), (29.60,35.18), (30.53,33.90),
       (32.31,30.33), (32.93,29.52), (33.32,29.37), (33.86,29.91), (34.40,30.92),
       (36.34,35.60), (36.80,36.38), (37.19,36.61), (37.81,35.49), (38.20,34.25),
       (40.21,24.21), (40.91,21.58), (41.38,20.61), (42.00,22.51), (42.46,25.03),
       (44.55,40.52), (45.48,43.97), (45.79,43.62), (46.57,41.34), (49.12,30.41),
       (50.05,28.16), (50.91,27.12), (51.53,27.16), (52.53,28.55), (55.09,35.10),
       (55.79,36.34), (56.56,37.04), (57.41,36.34), (59.89,32.54), (60.51,32.31),
       (63.46,32.31)]
TRAMOS = [(IZQ, BLANCO, 1.0), (NAR, NARANJA, 0.55), (DER, BLANCO, 1.0)]

# Como se ve la onda en cada sitio: (ampliacion, grosor del trazo).
PESTANA = (2.1, 1.30)
APP     = (1.0, 2.20)


def _escala(p, k):
    return (32 + (p[0] - 32) * k, 32 + (p[1] - 32) * k)


def _recorta(puntos, r):
    """Trocea la polilinea por el circulo de radio r centrado en (32,32),
    interpolando donde cruza. Es el recorte del disco, hecho a mano."""
    def dentro(p):
        return (p[0] - 32) ** 2 + (p[1] - 32) ** 2 <= r * r

    def corte(a, b):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            m = (lo + hi) / 2
            if dentro((a[0] + (b[0]-a[0])*m, a[1] + (b[1]-a[1])*m)): lo = m
            else: hi = m
        return (a[0] + (b[0]-a[0])*lo, a[1] + (b[1]-a[1])*lo)

    fuera, act = [], []
    for i, p in enumerate(puntos):
        if dentro(p):
            if not act and i > 0: act.append(corte(p, puntos[i-1]))
            act.append(p)
        elif act:
            act.append(corte(puntos[i-1], p)); fuera.append(act); act = []
    if act: fuera.append(act)
    return [t for t in fuera if len(t) > 1]


def _bezier(p, tension=1.0):
    """Catmull-Rom a cubicas de Bezier: (p1, c1, c2, p2) por tramo."""
    segs = []
    for i in range(len(p) - 1):
        p0 = p[i-1] if i > 0 else p[0]
        p1, p2 = p[i], p[i+1]
        p3 = p[i+2] if i + 2 < len(p) else p[-1]
        c1 = (p1[0] + (p2[0]-p0[0])/6*tension, p1[1] + (p2[1]-p0[1])/6*tension)
        c2 = (p2[0] - (p3[0]-p1[0])/6*tension, p2[1] - (p3[1]-p1[1])/6*tension)
        segs.append((p1, c1, c2, p2))
    return segs


def _curvas(k, g):
    """Los trazos de la onda, ampliados y recortados por el disco.
    Devuelve [(color, segmentos de Bezier)]. El recorte deja el borde
    exterior del trazo justo en el canto del disco, de ahi el g/2."""
    salida = []
    for pts, color, tension in TRAMOS:
        n = [_escala(p, k) for p in pts]
        for trozo in _recorta(n, 32 - g / 2):
            salida.append((color, _bezier(trozo, tension)))
    return salida


def svg(k, g, oscuro=True):
    cuerpo = []
    for color, segs in _curvas(k, g):
        d = [f"M{segs[0][0][0]:.2f},{segs[0][0][1]:.2f}"]
        for _, c1, c2, p2 in segs:
            d.append(f"C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f}"
                     f" {p2[0]:.2f},{p2[1]:.2f}")
        cuerpo.append(f'<path d="{"".join(d)}" stroke="{color}"/>')
    # Sobre una barra de pestanas oscura el azul del tema claro se hunde
    # en el fondo; el disco sube al acento, como hacen los enlaces.
    estilo = ("<style>.d{fill:" + AZUL + "}"
              "@media(prefers-color-scheme:dark){.d{fill:" + AZUL_OSC + "}}"
              "</style>") if oscuro else f"<style>.d{{fill:{AZUL}}}</style>"
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
            'role="img" aria-label="Javier Gomez Pilar">'
            f'{estilo}<circle class="d" cx="32" cy="32" r="32"/>'
            f'<g fill="none" stroke-width="{g}" stroke-linecap="round" '
            f'stroke-linejoin="round">{"".join(cuerpo)}</g></svg>\n')


def _aplana(segs, pasos=18):
    """La cubica, en puntos: Pillow no sabe de Bezier."""
    pts = [segs[0][0]]
    for p1, c1, c2, p2 in segs:
        for i in range(1, pasos + 1):
            t = i / pasos; u = 1 - t
            pts.append((u*u*u*p1[0] + 3*u*u*t*c1[0] + 3*u*t*t*c2[0] + t*t*t*p2[0],
                        u*u*u*p1[1] + 3*u*u*t*c1[1] + 3*u*t*t*c2[1] + t*t*t*p2[1]))
    return pts


def png(lado, ruta, k, g, campo=None, ocupa=1.0, sup=4):
    """El mismo dibujo, rasterizado. Se pinta a 4x y se reduce, que es la
    unica antialiasing decente que da Pillow en una curva gruesa."""
    L = lado * sup
    s = (ocupa * L / 2) / 32.0          # de unidades del lienzo a pixeles
    def xy(p): return (L/2 + (p[0]-32)*s, L/2 + (p[1]-32)*s)

    im = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if campo: d.rectangle([0, 0, L, L], fill=campo)
    r = 32 * s
    d.ellipse([L/2-r, L/2-r, L/2+r, L/2+r], fill=AZUL)

    w = max(1, round(g * s))
    for color, segs in _curvas(k, g):
        pts = [xy(p) for p in _aplana(segs)]
        d.line(pts, fill=color, width=w, joint="curve")
        for p in (pts[0], pts[-1]):      # los extremos, redondeados
            d.ellipse([p[0]-w/2, p[1]-w/2, p[0]+w/2, p[1]+w/2], fill=color)
    im.resize((lado, lado), Image.LANCZOS).save(ruta)


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)

    (DESTINO / "favicon.svg").write_text(svg(*PESTANA), encoding="utf-8")
    (DESTINO / "icon.svg").write_text(svg(*APP), encoding="utf-8")

    # El disco no llega al borde: deja un anillo de campo claro para que
    # se lea como un distintivo redondo dentro del cuadrado de iOS.
    for lado, nombre in [(180, "apple-touch-icon.png"), (192, "icon-192.png"),
                         (512, "icon-512.png"), (1024, "icon-1024.png")]:
        png(lado, DESTINO / nombre, *APP, campo=CAMPO, ocupa=0.88)

    # A sangre, con el dibujo dentro de la zona segura del 80%.
    png(512, DESTINO / "icon-512-maskable.png", *APP, campo=AZUL, ocupa=0.78)

    print("iconos escritos en", DESTINO)


if __name__ == "__main__":
    main()
