---
version: 1
name: "javiergomezpilar — web personal"
description: "Web de un investigador, leída como una monografía: rejilla de dos
  pistas con el rótulo del apartado en el margen, un solo acento azul sobre
  grises azulados, cada cifra con su fuente y su fecha al lado. Sin gradientes,
  sin tarjetas flotantes, sin un solo script ajeno."
colors:
  claro:
    paper:      "#dbe1e5"
    paper-alt:  "#d0d9de"
    surface:    "#e9edf0"
    ink:        "#121d2b"
    ink-soft:   "#35475a"
    muted:      "#62748a"
    rule:       "#b3c0c8"
    rule-soft:  "#c3cdd4"
    accent:     "#1b4ea8"
    accent-ink: "#123778"
    accent-bg:  "#cad7ea"
    warm:       "#a8480a"
    warm-ink:   "#8d3c07"
    warm-mark:  "#d2650f"
    warm-bg:    "#f1ddcb"
  oscuro:
    paper:      "#0e1621"
    paper-alt:  "#131d2a"
    surface:    "#192536"
    ink:        "#dfe7ef"
    ink-soft:   "#a8bacb"
    muted:      "#74899d"
    rule:       "#27364a"
    rule-soft:  "#1c2836"
    accent:     "#6f9fe8"
    accent-ink: "#a6c6f3"
    accent-bg:  "#16263d"
    warm:       "#f0995c"
    warm-ink:   "#f8bc90"
    warm-mark:  "#f0995c"
    warm-bg:    "#3a2412"
typography:
  familias:
    display: 'Manrope — nombre, títulos de apartado, cifras grandes'
    reading: 'Inter — epígrafe y títulos de publicación'
    ui:      'Inter — texto corrido, controles'
    data:    'IBM Plex Mono — versalitas, cifras, DOI, rótulos'
  nombre:
    fontFamily: Manrope
    fontSize: clamp(1.9rem, 7.4vw, 4.6rem)
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: -0.028em
    nota: "en una sola línea, nunca parte"
  titulo-apartado:
    fontFamily: Manrope
    fontSize: clamp(1.5rem, 3.3vw, 2.15rem)
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: -0.028em
  epigrafe:
    fontFamily: Inter
    fontSize: clamp(1.05rem, 2vw, 1.26rem)
    fontWeight: 400
    fontStyle: italic
    lineHeight: 1.6
  titulo-publicacion:
    fontFamily: Inter
    fontSize: 1.03rem
    fontWeight: 500
    lineHeight: 1.42
  cuerpo:
    fontFamily: Inter
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.7
  rotulo:
    fontFamily: IBM Plex Mono
    fontSize: 0.685rem
    fontWeight: 500
    letterSpacing: 0.15em
    textTransform: uppercase
    nota: "el único texto en versalitas de la página"
spacing:
  medida:  64ch
  ancho:   78rem
  canal:   clamp(1.15rem, 4.5vw, 3.25rem)
  pista:   9.5rem
  banda:   clamp(3.4rem, 8vw, 6.5rem)
  curva:   cubic-bezier(.22, .61, .36, 1)
rupturas:
  58rem: "la pista del margen deja de ser columna y el rótulo pasa a línea"
  46rem: "la barra se reordena: nombre y botones arriba, apartados en una fila que se arrastra"
  40rem: "una sola columna en lo que quedaba en dos"
---

## De qué va

Es la web de un investigador que tiene que sostener una acreditación. Eso
manda sobre todo lo demás: **quien entra no viene a mirarla, viene a
comprobar algo**, y casi siempre con prisa —una comisión, un revisor, un
coordinador de proyecto—. Así que cada cifra lleva al lado de dónde sale y
de qué día es, cada afirmación se puede seguir hasta su fuente, y no hay
una sola animación que retrase la lectura de un dato.

La forma es la de una monografía: el rótulo del apartado corre por el
margen izquierdo mientras el contenido ocupa una columna medida a la
derecha, como los títulos de página de un libro. De ahí sale casi todo lo
demás.

## Colores

Dos temas, claro y oscuro, con los mismos nombres de variable: el oscuro
se activa por `prefers-color-scheme` y el conmutador escribe
`data-theme` en el `<html>`, que manda sobre el sistema. **Ningún color
está escrito dos veces**: las gráficas leen las mismas variables CSS, así
que los dos temas no se pueden desincronizar.

- **La página nunca es blanca.** El fondo es un gris azulado medio
  (`--paper`), y los neutros llevan el azul del acento dentro, de modo que
  los grises leen como elegidos y no como heredados del navegador.
- **Un acento, el azul** (`--accent`): enlaces, Q1, la serie principal de
  las gráficas, el filete del epígrafe, el foco. Nada más.
- **Un segundo acento, el naranja quemado** (`--warm`), reservado: lo que
  está vivo (un proyecto en curso), el subrayado de la barra al pasar, las
  instituciones del mapa y el primer decil. Si empieza a aparecer en más
  sitios deja de significar nada.
- `--warm` es el tono que cumple contraste y vale para texto;
  `--warm-mark` es más vivo y **solo** para manchas de color, donde no hay
  que leer nada.
- **Tres colores de serie en las gráficas**, no seis, validados para
  daltonismo (deutan, protan y tritan) en **todos** los pares y contra el
  fondo real de cada tema: claro `#1d4ed8 #c2410c #15803d`, oscuro
  `#3b82f6 #d97706 #16a34a`. Lo ordinal (cuartiles, antigüedad) va en
  rampa de un solo tono, nunca en tonos distintos.
- El texto corriente necesita 4,5:1 contra su fondo. **Hoy `--muted` no lo
  cumple en el tema claro** (3,3-4,1 según el fondo); es la única regla de
  accesibilidad que falla en toda la web y está documentada en el README.

## Tipografía

Cuatro papeles y tres familias, todas servidas desde el propio dominio en
woff2, solo latin y latin-ext. Inter y Manrope son variables: un fichero
por alfabeto para todos los pesos.

- **Manrope** para el nombre, los títulos de apartado y las cifras
  grandes: peso 700, interletrado negativo (-0.028em) e interlineado 1.1.
  Lo grande va siempre apretado.
- **Inter** para el epígrafe de portada (en cursiva) y para los títulos de
  publicación (peso 500, 1.03rem): texto para leer, no para mirar.
- **Inter** otra vez para el cuerpo y los controles, a 1rem/1.7.
- **IBM Plex Mono** para todo lo que es dato o rótulo: versalitas de
  apartado, cifras, DOI, cuartiles, fechas, filtros. Es la que dice «esto
  es un dato comprobable», y es **la única que va en versalitas**.

El nombre de la portada se encoge para caber en una línea y nunca parte.
La medida de lectura es de 64 caracteres.

## Rejilla

Una columna de 78rem como máximo, centrada, con un canal que crece de
1,15 a 3,25rem. Dentro, cada apartado es una rejilla de dos pistas:

```
[ 9.5rem rótulo ][ el contenido, medido ]
```

El rótulo del margen va pegado (`position: sticky`) a 4,6rem del borde
superior, así que acompaña al apartado mientras se baja. Por debajo de
58rem de ancho deja de ser columna: pasa a ser una línea en azul encima
del contenido.

Las bandas alternan `--paper` y `--paper-alt`, separadas por un filete de
1px, con 3,4 a 6,5rem de aire arriba y abajo. **Si se añade un apartado
hay que mantener la alternancia**, o aparecen dos fondos iguales seguidos.

## Profundidad

Casi no hay. La jerarquía la hacen los filetes y el aire, no las sombras:
el único relieve de verdad es el menú de PDF que cuelga de su botón y el
aviso que sube desde abajo. Las tarjetas de publicación y de proyecto son
planas y solo responden al cursor con un tinte del 5% del acento y un
desplazamiento de 0,7rem a la derecha, que es lo mismo que hace un dedo
al recorrer una lista en papel.

**Nunca hay gradientes de fondo.** Los únicos degradados de la hoja son
funcionales: el filete que se dibuja bajo un enlace y el desvanecido del
borde de la barra de apartados en móvil, que avisa de que la fila sigue.

## Formas

Los bordes son rectos salvo donde hay una razón. Esquinas de 0 en bandas,
filas y bloques; 2px donde algo tiene que leerse como control (el salto de
navegación, los chips de cuartil); 7-8px en los menús y la ficha de
descarga; 999px solo en lo que es una píldora de verdad —los filtros, el
botón de PDF, el conmutador de tema—; 50% en el retrato y los puntos de
las gráficas. El retrato es un busto recortado con canal alfa, no una
foto rectangular.

### La marca: una traza

El favicon y el icono de aplicación son un disco azul `--accent-ink` con
una traza oscilante blanca, de las que salen de un registro de EEG, y un
pico en `#f0902f`. No lleva letras: dice de qué va el trabajo sin
escribir una palabra y se lee a cualquier tamaño, que es más de lo que
conseguía el monograma de iniciales que hubo antes.

La curva nace de un boceto generado con Gemini y está vectorizada: se
midió la línea central del trazo píxel a píxel, se simplificó con
Douglas-Peucker y se pasó a cúbicas de Bézier por Catmull-Rom. Los
puntos viven dentro de `scripts/iconos.py`, en el mismo lienzo de 64×64
de los SVG, así que el script es autónomo y el boceto no está en el
repositorio.

Tres decisiones que no son de gusto:

- **La onda es continua.** En el boceto el trazo blanco estaba partido y
  el pico naranja flotaba suelto en el hueco, 38px por encima de los dos
  extremos. A tamaño grande pasa por un detalle; a 16px parece que el
  icono no ha terminado de cargar. Aquí el naranja es un tramo de la
  misma curva: un suceso marcado dentro de un registro, que además es lo
  que la marca quiere decir.
- **La pestaña lleva la onda ampliada 2,1 veces.** Es la misma curva, no
  otro dibujo: al acercarla caben menos ciclos en el disco, cada uno es
  más grande y a 16px —el tamaño real de una pestaña— se distinguen los
  picos. Sin ampliar, a ese tamaño la traza entera es una mancha. La
  curva se recorta contra el disco por geometría y no con un `clip-path`,
  porque un SVG cargado como imagen no siempre lo aplica.
- **El disco solo es un disco donde puede serlo.** En los SVG el fondo es
  transparente y el icono es un círculo. En los PNG de aplicación no:
  iOS no admite transparencia en el icono de inicio —la rellena de
  negro— e impone su propia máscara de cuadrado redondeado. Así que el
  disco va sobre un campo `--surface`, y en la pantalla de inicio se lee
  como un distintivo redondo dentro del redondeado de iOS. El PNG
  marcado `maskable`, que es cosa de Android, sí va a sangre: allí la
  máscara del lanzador suele ser un círculo y el recorte devuelve el
  disco limpio.

El naranja es `#f0902f` y no el `--warm-mark` del tema claro: sobre el
azul del disco, el claro da 4,74 de contraste y el oscuro 3,04. Y el
disco sube a `--accent` cuando el sistema está en oscuro, porque en una
barra de pestañas negra el azul del tema claro se hunde en el fondo.

## Movimiento

Discreto y siempre prescindible. Hay dos caminos para la aparición al
entrar en pantalla y solo corre uno: si el navegador sabe de animaciones
ligadas al scroll lo hace el CSS solo (`animation-timeline: view()`, en
`style.css`, dentro de un `@supports` y de
`@media (prefers-reduced-motion: no-preference) and (scripting: enabled)`);
si no, `site.js` añade `.reveal` y un `IntersectionObserver` pone `.seen`.
Sin JavaScript no se oculta nada.

### Una sola idea: los filetes se dibujan

El movimiento de esta página no es un repertorio de efectos sino **una
sola idea aplicada cuatro veces**. La página está construida con filetes
—el del margen, el de la barra, los que separan las cifras, el que separa
una publicación de la siguiente— y lo que se mueve es ese filete
dibujándose. Nada de lo que se mueve desplaza una palabra de sitio, y
nada tapa un dato mientras se lee.

1. **El hilo de lectura.** El borde inferior de la barra se dibuja según
   se baja (`animation-timeline: scroll(root)`). La portada mide
   veinticinco mil píxeles con la lista desplegada: esto dice cuánto
   queda. Es el único que no es decoración, es información.
2. **El filete del rótulo del margen** se dibuja cuando su apartado
   entra, y así marca cuál se está leyendo.
3. **Los filetes que separan las seis cifras de portada** crecen de
   arriba abajo, uno tras otro, mientras las cifras suben desde cero.
   Aquí no hay scroll que seguir —la portada se ve al cargar—, así que
   van por tiempo.
4. **El filete de cada publicación** se traza en el azul del acento
   cuando la fila sube por el medio de la pantalla, y una vez trazado
   se apaga hasta el gris de siempre: una línea tirada con tinta que
   luego seca. En una lista de sesenta y ocho da el pulso de ir pasando
   páginas, y nunca hay más de una en tinta a la vez.

   Es la única de las cuatro que usa el acento sin ser un enlace, como
   el filete del epígrafe. Se gana el permiso porque dura lo que dura
   el gesto: cuando la fila llega al centro ya es gris.

Todas se miden en píxeles y ninguna empieza en `entry 0`: con el tramo
pegado al borde inferior, la animación termina antes de que la cabecera
sea legible y no la ve nadie. El tramo de las bandas empieza cuando la
banda lleva 380 px dentro, que es cuando su cabecera cruza el centro de
la pantalla.

**Dos trampas del CSS que costaron un rato, por si vuelven:**

- La forma corta `animation:` **reinicia `animation-timeline` y
  `animation-range`**. Si se declaran antes del atajo, la animación cae
  en la línea de tiempo del documento, corre entera al cargar y no se
  ve jamás. Van siempre detrás.
- Animar un **color** obliga a repintar y se nota en una lista larga. La
  línea que seca son dos capas, la gris definitiva y la de tinta encima
  que se desvanece, porque `transform` y `opacity` los lleva el
  compositor sin repintar nada. Medido sobre la lista de 68: mediana de
  20 ms y percentil 95 de 21 ms **con y sin**, y 0,6 fotogramas largos
  de cada 151 frente a 0.

**Lo que se probó y se descartó:** que el icono de cada cabecera se
dibujara solo, corriendo el guion del trazo. A 22 píxeles y con seis
círculos y un camino animándose a la vez, lo que se ve a medio camino no
es un dibujo haciéndose sino un icono roto. La prueba de si algo entra o
no es esa: a mitad de la animación, ¿parece deliberado o parece averiado?

Reglas que no se saltan:

- **Todo lo que se mueve va dentro de
  `@media (prefers-reduced-motion: no-preference)`,** incluidas las
  transiciones de color. Quien pide menos movimiento recibe la página
  entera, quieta y completa.
- **El tramo de una animación ligada al scroll se mide en píxeles**
  (`entry 0 entry 180px`), nunca en porcentaje del bloque: un bloque más
  alto que la pantalla —la lista de publicaciones desplegada mide
  16 000 px— no termina nunca de entrar y se quedaría a medio pintar.
- Las cifras suben desde cero la primera vez que se ven, con cifras
  tabulares para que no bailen.
- Nada se mueve por sí solo, nada se repite en bucle y nada secuestra el
  scroll.

## Componentes

- **Filtro (`.chips button`):** píldora de 1px, mono en versalitas, con el
  recuento dentro en un óvalo. Activo = relleno de tinta.
- **Cuartil (`.q`):** cuadro de 1px, mono, muy pequeño. Q1 va en relleno
  azul, D1 en naranja suave. El percentil de citas, el acceso abierto y
  Altmetric van **en contorno y no en relleno**, porque son datos de otra
  naturaleza y no deben competir con Q1.
- **Fila de publicación (`.pub`):** insignias a la izquierda en una
  columna estrecha, título, revista, firmantes, DOI y dos desplegables
  (`Resumen y aportación`, `Citar`). Lleva `id="pub-..."` y, al final del
  título, una almohadilla que es el enlace a ese trabajo: invisible hasta
  que se pasa el ratón o llega el foco.
- **Rótulo de apartado (`.idx`):** mono en versalitas con un filete de
  tinta encima, pegado al margen.
- **Epígrafe (`.epigraph`):** filete de acento de 2px a la izquierda,
  cursiva, con la atribución en mono.
- **Enlace:** sin subrayado por defecto; el filete se dibuja al pasar. En
  los títulos de publicación va al revés: aparece al pasar.
- **Logotipos de afiliación (`.affil`):** los tres llevan al sitio de su
  institución. En reposo son la silueta del fichero teñida de `--muted`,
  usada como máscara, para que no compitan con el nombre. Al pasar el
  ratón o al recibir el foco se enciende **solo el señalado**, y lo hace
  con los colores originales de la marca: el mismo PNG, descubierto
  debajo. En el tema oscuro aparece además una chapa clara detrás,
  porque el logotipo de la UVa es negro y sin ella encenderlo lo
  apagaría; es lo que piden los manuales de identidad de las tres para
  fondo oscuro, y es preferible a retocarle el color a la marca de
  otro.

## Lo que sí y lo que no

- **Sí** poner al lado de cada cifra de dónde sale y de qué fecha es.
- **Sí** un solo acento azul; el naranja solo para lo que está vivo.
- **Sí** apretar la tipografía grande: peso 700, interletrado negativo,
  interlineado por debajo de 1,2.
- **Sí** alternar los fondos de banda, y mantener la alternancia al añadir
  una.
- **Sí** que todo funcione sin JavaScript: lo que pinta el JS tiene su
  resumen en el `<noscript>`, que escribe `scripts/prerender.py`.
- **No** cargar nada de un tercero: ni tipografías de Google, ni insignias
  de Altmetric, ni analítica, ni mapas de nadie. Quien visita esta web no
  le dice a nadie más que ha estado aquí. Las dos únicas excepciones son
  ECharts, que se carga cuando la primera gráfica entra en pantalla, y
  pdfmake, cuando se pulsa el botón de PDF; las dos con huella SRI.
- **No** usar el acento para texto corrido, ni `--warm-mark` para nada que
  haya que leer.
- **No** añadir una cuarta familia tipográfica ni una quinta función.
- **No** meter gradientes de fondo, sombras largas ni tarjetas flotantes:
  la jerarquía es de filetes y aire.
- **No** poner una animación que retrase la lectura de un dato, ni que
  dependa de JavaScript para no dejar algo invisible.
- **No** inventar una cifra, una fecha ni un cuartil. Si no sale de
  `data/profile.json` o de `data/content.json`, no se escribe.
