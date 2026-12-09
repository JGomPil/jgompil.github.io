#!/usr/bin/env python3
"""El favicon y los iconos de aplicacion, de una sola fuente.

   python3 scripts/iconos.py      (necesita playwright y Pillow)

Escribe:
  assets/img/favicon.svg        las letras solas, para la pestaña
  assets/img/icon.svg           las letras sobre el fondo, vectorial
  assets/img/apple-touch-icon.png   180, lo que pide iOS
  assets/img/icon-192.png  icon-512.png  icon-1024.png

Las letras son trazos de ancho constante con los extremos redondeados:
una J con cola curva, una G con su travesano y una P de ojo redondo.
La version anterior las dibujaba con esquinas en angulo y la G salia
como una C partida.

En el icono de aplicacion las letras van al 68% del lienzo y el fondo
llega hasta el borde: iOS y Android recortan el icono con su propia
mascara -squircle, circulo o lo que decida el lanzador- y lo que
sobresale de ese 68% se pierde.
"""
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "assets/img"

# Las tres letras, en un lienzo de 64x64. Altura de mayuscula de y=11
# a y=53; la cola de la J baja de la linea base, como debe.
LETRAS = """
    <path d="M13,11 V41 C13,48.5 9,52 5.5,50.5" stroke="{a}"/>
    <path d="M36.7,14.4 A9.5,21 0 1 0 41,32 H33.5" stroke="{b}"/>
    <path d="M49.5,53 V11 h3 a6,10.5 0 0 1 0,21 H49.5" stroke="{a}"/>"""

TRAZO = ('fill="none" stroke-width="5.2" stroke-linecap="round" '
         'stroke-linejoin="round"')

# Pestaña: sin fondo, para que las letras ocupen el lienzo entero y
# aguanten los 16 px de una pestaña. Los colores se invierten con el
# tema del sistema, que es cuando el fondo de la barra cambia.
FAVICON = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="JGP">
  <style>
    .t {{ stroke: #123778 }} .c {{ stroke: #c05a10 }}
    @media (prefers-color-scheme: dark) {{
      .t {{ stroke: #dfe8f5 }} .c {{ stroke: #f0902f }}
    }}
  </style>
  <g {TRAZO}>{LETRAS.format(a='', b='').replace(' stroke=""', '')}</g>
</svg>
"""
# Las clases van en los paths; el formato de arriba deja el hueco.
FAVICON = FAVICON.replace('<path d="M13', '<path class="t" d="M13')
FAVICON = FAVICON.replace('<path d="M36.7', '<path class="c" d="M36.7')
FAVICON = FAVICON.replace('<path d="M49.5', '<path class="t" d="M49.5')

ICONO = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="JGP">
  <defs>
    <linearGradient id="f" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1b4ea8"/>
      <stop offset="1" stop-color="#0d2a56"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" fill="url(#f)"/>
  <g transform="translate(32,32) scale(.68) translate(-32,-32)" {TRAZO}>{
      LETRAS.format(a='#ffffff', b='#f0902f')}</g>
</svg>
"""

MEDIDAS = [("apple-touch-icon.png", 180), ("icon-192.png", 192),
           ("icon-512.png", 512), ("icon-1024.png", 1024)]


def main():
    (DESTINO / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (DESTINO / "icon.svg").write_text(ICONO, encoding="utf-8")
    print(f"{DESTINO / 'favicon.svg'}\n{DESTINO / 'icon.svg'}")

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        navegador = pw.chromium.launch()
        for nombre, lado in MEDIDAS:
            pagina = navegador.new_page(viewport={"width": lado, "height": lado},
                                        device_scale_factor=1)
            pagina.set_content(
                f'<body style="margin:0">'
                f'<div style="width:{lado}px;height:{lado}px">{ICONO}</div></body>')
            pagina.wait_for_timeout(250)
            pagina.screenshot(path=str(DESTINO / nombre))
            pagina.close()
            print(f"{DESTINO / nombre}  ·  {lado}x{lado}")
        navegador.close()


if __name__ == "__main__":
    main()
