# AGENTS.md — web personal de Javier Gómez Pilar

Sitio estático, sin paso de compilación y sin dependencias de ejecución.
`index.html` + `assets/` + `data/*.json`, servido por GitHub Pages desde
`main`. Un cron semanal regenera los datos y vuelve a escribir la página.
Los scripts de `scripts/` son Python 3 de biblioteca estándar.

Esto son las reglas que no se deducen leyendo el código. El manual largo
es `README.md` (unos 70 KB); el sistema visual está en `DESIGN.md`. **Lee
este fichero entero antes de tocar nada; es corto a propósito.**

## Las cinco que no se rompen

1. **Ninguna cifra se inventa, ni se redondea, ni se actualiza a mano.**
   Todo lo bibliométrico sale de `data/profile.json`, que escribe
   `scripts/update_data.py` desde GIB-UVa, OpenAlex, ORCID, Crossref, la
   Web of Science Starter API y el Portal de la Ciencia. Si un número de
   la web no cuadra, se arregla el script, nunca el HTML.
2. **Nada de terceros en el navegador de quien visita.** Las tipografías
   se sirven desde el propio dominio, no desde Google Fonts. No hay
   analítica, ni insignias, ni mapas ajenos, ni fuentes externas de
   ningún tipo. Altmetric se lee en el cron y lo pinta la propia página.
   Las dos únicas excepciones son ECharts, que se carga de cdnjs cuando
   la primera gráfica entra en pantalla, y pdfmake, que se carga cuando
   alguien pulsa el botón de PDF: las dos van con su huella SRI
   comprobada. **No añadas una tercera sin preguntar.**
3. **El correo no está en el HTML.** Sale de `data/content.json` y lo
   escribe `site.js` al cargar, para que no lo recojan los robots que
   recolectan direcciones. No lo pongas en una plantilla, ni en un
   `mailto:` del HTML, ni en el feed, ni en los metadatos.
4. **Todo tiene que funcionar sin JavaScript.** Lo que pinta el JS tiene
   su equivalente estático dentro de `<noscript>`, entre marcadores
   `<!-- prerender:x -->`. Lo escribe `scripts/prerender.py`. Si cambias
   lo que pinta el JS, cambia también el prerender.
5. **El material de `evidencias.html` es privado y se publica cifrado.**
   `data/privado.json` es la versión en claro y está en `.gitignore`:
   **nunca debe acabar en un commit.** Lo que se publica es
   `data/privado.enc` (AES-GCM de 256 bits, clave derivada por PBKDF2 de
   una contraseña que no está en ningún sitio del repositorio). No lo
   descifres, no lo vuelques a un fichero en claro, no lo pegues en un
   mensaje y no quites esa línea del `.gitignore`. `scripts/privado.py`
   es el único que toca ese par de ficheros.

   La carpeta `fuentes/` tampoco se publica: ahí está el CVN, que lleva
   DNI y fecha de nacimiento. El `.gitignore` bloquea además todo `.pdf`,
   `.docx` y `.xlsx` de cualquier carpeta, como segunda red. No la
   desactives para subir un documento.

## Antes de cada commit

```sh
python3 scripts/prerender.py        # si tocaste data/*.json o lo que pinta el JS
node --check assets/js/site.js      # y charts.js, si los tocaste
python3 -c "import json; json.load(open('data/content.json'))"
```

`prerender.py` es idempotente: correrlo dos veces no cambia nada.

Mensajes de commit **en castellano y sin tildes**, como el resto del
historial. Mira `git status` antes de `git add`: en la raíz hay capturas
de pantalla sueltas que no van al repositorio.

El cron publica en `main` los lunes, así que un `git push` puede salir
rechazado. Entonces: `git pull --rebase`, resolver y volver a empujar.
**Si el conflicto es en `data/profile.json`, no elijas un lado entero:**
el cron corre con la clave de Web of Science y tú probablemente no, así
que sus cifras de `metrics.wos` son mejores que las tuyas y el resto de
las tuyas es más reciente. Fusiona campo a campo y vuelve a pasar el
prerender.

## Lo que se regenera solo

| Cuándo | Qué |
|---|---|
| Lunes 05:10 UTC | `update-data.yml`: `data/profile.json`, `data/bibtex.json`, `data/altmetric.json`, borradores en `data/news.json`, `index.html`, `feed.xml`, `sitemap.xml` |
| Día 1, 06:20 UTC | `check-links.yml`: comprueba los 153 enlaces y abre issue si alguno cae |
| Día 1, 06:40 UTC | `calidad.yml`: axe sobre las cuatro páginas y Lighthouse sobre la web en vivo |

`update_data.py` lleva una red de seguridad: **si alguna cifra cae más de
un 15% respecto a lo publicado, no escribe nada y falla en rojo.** Es
deliberado; si hay que saltarla, `JGP_SIN_RED=1`, y solo tras mirar por
qué ha caído.

Claves en secretos del repositorio: `WOS_API_KEY` y `ALTMETRIC_API_KEY`
(esta última todavía no existe). Sin ellas los pasos se saltan sin fallar.
**Nunca escribas una clave en un fichero del repositorio ni en un mensaje
de commit.**

## Novedades: el cron propone, la persona publica

`update_data.py` deja entradas con `"draft": true` en `data/news.json`
cuando aparece un artículo o un proyecto nuevo. **Un agente no publica una
novedad**: redactar el texto y poner `"draft": false` lo hace el dueño de
la web. La sección y su enlace del menú están ocultos mientras no haya
nada publicado.

## Si tienes que preguntar

Pregunta en vez de decidir tú cuando se trate de: un color o una regla de
`DESIGN.md`, publicar una novedad, añadir una dependencia externa, tocar
la red de seguridad del 15%, cambiar lo que se considera primer decil o
primer cuartil, o cualquier cosa que afecte a cómo se cuenta un mérito.
Eso último no es código: es lo que esta web declara ante una comisión.
