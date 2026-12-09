#!/usr/bin/env python3
"""Genera las dos imagenes sociales a partir de scripts/og-card.html.

   python3 scripts/og.py          (necesita playwright instalado)

Salen dos, y no una, porque cada sitio las pide de una forma:

  og-tarjeta-2.png 1200x630, la proporcion que esperan WhatsApp,
                   LinkedIn, Mastodon y Twitter al desplegar un enlace.
  og-cuadrada.jpg  1200x1200, para la miniatura del resultado de
                   Google, que es cuadrada. Antes solo habia la
                   apaisada y Google la recortaba por el centro, lo que
                   partia el nombre por la mitad.

El mismo HTML sirve para las dos porque la composicion va centrada y
apilada: lo que cambia es el alto de la ventana.

Una en PNG y otra en JPEG a proposito. En PNG la cuadrada pesaba 482 KB
-degradados anchos, que es justo lo que el PNG comprime mal- y bajarle
la paleta llenaba el aro de anillos. En JPEG de calidad 92 son 135 KB
sin bandas visibles. La apaisada se queda en PNG.

El numero del nombre no es un capricho: Google y las redes cachean las
imagenes por direccion y no vuelven a pedirlas aunque el fichero
cambie. Al rehacer la tarjeta manteniendo el nombre, el buscador
siguio enseñando la vieja durante dias. Asi que cada vez que cambie el
diseño hay que subir ese numero -y actualizar index.html y
sitemap.xml-, que es lo unico que obliga a descargarla de nuevo.
"""
import pathlib
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
TARJETA = RAIZ / "og-card.html"
DESTINO = RAIZ.parent / "assets/img"

MEDIDAS = [("og-tarjeta-2.png", 1200, 630), ("og-cuadrada.jpg", 1200, 1200)]


def main():
    # El retrato recortado es una pieza intermedia y esta en
    # .gitignore: hay que rehacerlo antes de cada captura.
    subprocess.run([sys.executable, str(RAIZ / "recorta_og.py")], check=True)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        navegador = pw.chromium.launch()
        for nombre, ancho, alto in MEDIDAS:
            pagina = navegador.new_page(
                viewport={"width": ancho, "height": alto},
                device_scale_factor=1)
            pagina.goto(TARJETA.as_uri())
            # Las fuentes vienen de Google Fonts: sin esperarlas, la
            # captura sale con la tipografia de reserva.
            pagina.wait_for_timeout(2500)
            destino = DESTINO / nombre
            if destino.suffix == ".jpg":
                # screenshot() solo escribe PNG, asi que la conversion
                # va aparte. subsampling=0 conserva el naranja del aro:
                # el submuestreo de color por defecto lo emborrona.
                from io import BytesIO

                from PIL import Image
                crudo = pagina.screenshot()
                Image.open(BytesIO(crudo)).convert("RGB").save(
                    destino, quality=92, subsampling=0,
                    optimize=True, progressive=True)
            else:
                pagina.screenshot(path=str(destino))
            pagina.close()
            print(f"{destino}  ·  {ancho}x{alto}  ·  "
                  f"{destino.stat().st_size // 1024} KB")
        navegador.close()


if __name__ == "__main__":
    main()
