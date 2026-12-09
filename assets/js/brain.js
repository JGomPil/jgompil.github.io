/* La cabeza que gira bajo el hero.
 *
 * No es un adorno ni un modelo descargado de ningun sitio: la
 * geometria se calcula aqui. Los sensores estan en las posiciones del
 * sistema internacional 10-20, las mismas en las que se registra un
 * EEG, y lo que se enciende entre ellos es una red funcional que pasa
 * una y otra vez por los dos estados que se miden en una tarea
 * cognitiva: el de antes del estimulo, con la red repartida en
 * conexiones cortas entre vecinos, y el de la respuesta, en el que
 * aparecen las conexiones largas entre frente y parietal. Esa
 * diferencia -la modulacion- es justo lo que se mide en los trabajos
 * de esquizofrenia y de psicosis de esta web.
 *
 * Canvas 2D y nada mas: una malla de verdad o una biblioteca 3D
 * pesarian cien veces mas que esto para una pieza decorativa que se
 * ve dos segundos.
 */
(function () {
  "use strict";

  /* Sensores del 10-20 en coordenadas de topografia: r es la
     distancia al vertice, con 0 en Cz y 0,5 en la linea que une
     nasion, inion y los puntos preauriculares; th es el angulo, con
     0 a la derecha y 90 al frente. Es la forma en que se dan las
     posiciones en cualquier manual, y de ahi se pasa a tres
     dimensiones sin tener que copiar tablas de coordenadas. */
  const SENSORES = [
    ["Fp1", 0.500, 108], ["Fp2", 0.500,  72],
    ["F7",  0.500, 144], ["F3",  0.333, 129], ["Fz", 0.250, 90],
    ["F4",  0.333,  51], ["F8",  0.500,  36],
    ["T7",  0.500, 180], ["C3",  0.250, 180], ["Cz", 0.000,  0],
    ["C4",  0.250,   0], ["T8",  0.500,   0],
    ["P7",  0.500, 216], ["P3",  0.333, 231], ["Pz", 0.250, 270],
    ["P4",  0.333, 309], ["P8",  0.500, 324],
    ["O1",  0.500, 252], ["O2",  0.500, 288],
  ];

  /* Una cabeza no es una esfera: es mas larga de frente a nuca que de
     oreja a oreja. Estos tres factores la estiran lo justo para que
     se reconozca al girar. */
  const FORMA = [0.90, 1.12, 1.06];   // x lateral, y anteroposterior, z vertical

  const rad = (g) => (g * Math.PI) / 180;

  /* De (r, th) a un punto sobre la superficie. r = 0 cae en el
     vertice y r = 0,5 en el ecuador, de modo que la elevacion baja de
     90 a 0 grados conforme el sensor se aleja de Cz. */
  function punto(r, th, radio) {
    const elev = rad((1 - r / 0.5) * 90);
    const az = rad(th);
    return [
      Math.cos(elev) * Math.cos(az) * FORMA[0] * radio,
      Math.cos(elev) * Math.sin(az) * FORMA[1] * radio,
      Math.sin(elev) * FORMA[2] * radio,
    ];
  }

  /* Conexiones de los dos estados.
     Antes del estimulo la red es local: cada sensor con sus vecinos.
     En la respuesta aparecen los pares largos, de frente a parietal y
     de un hemisferio al otro, que es por donde se integra. */
  const CORTAS = [
    ["Fp1", "F3"], ["Fp2", "F4"], ["F7", "F3"], ["F8", "F4"],
    ["F3", "Fz"], ["F4", "Fz"], ["F3", "C3"], ["F4", "C4"],
    ["T7", "C3"], ["T8", "C4"], ["C3", "Cz"], ["C4", "Cz"],
    ["C3", "P3"], ["C4", "P4"], ["P3", "Pz"], ["P4", "Pz"],
    ["P7", "P3"], ["P8", "P4"], ["P3", "O1"], ["P4", "O2"],
    ["O1", "O2"], ["Fp1", "Fp2"],
  ];
  const LARGAS = [
    ["Fz", "Pz"], ["F3", "P4"], ["F4", "P3"], ["Fp1", "O1"],
    ["Fp2", "O2"], ["F7", "P8"], ["F8", "P7"], ["F3", "Pz"],
    ["F4", "Pz"], ["Fz", "O1"], ["Fz", "O2"], ["C3", "C4"],
  ];

  function init() {
    const canvas = document.getElementById("brain");
    if (!canvas) return;
    const cx = canvas.getContext("2d", { alpha: true });
    if (!cx) return;

    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    const color = (nombre, respaldo) =>
      getComputedStyle(document.documentElement)
        .getPropertyValue(nombre).trim() || respaldo;

    /* Nube de la superficie. Los puntos se reparten por la espiral de
       Fibonacci, que es la forma barata de cubrir una esfera sin que
       se amontonen en los polos, y el radio se modula un poco para
       que la superficie tenga relieve y no parezca un globo. */
    const NUBE = (() => {
      const n = 520, oro = Math.PI * (3 - Math.sqrt(5)), out = [];
      for (let i = 0; i < n; i++) {
        const z = 1 - (i / (n - 1)) * 2;        // esfera entera, de polo a polo
        const r = Math.sqrt(Math.max(0, 1 - z * z));
        const th = oro * i;
        const x = Math.cos(th) * r, y = Math.sin(th) * r;
        // Relieve: tres senoides cruzadas hacen surcos sin ruido aleatorio,
        // que cambiaria en cada recarga.
        let s = 1 + 0.035 * Math.sin(x * 7.5) * Math.cos(y * 6.1)
                  + 0.025 * Math.sin(z * 9.3 + x * 4);
        // La mitad de abajo se estrecha y la nuca se llena: una cabeza
        // truncada en el ecuador parece un cuenco, no una cabeza.
        if (z < 0) s *= 1 + z * 0.26;
        out.push([x * FORMA[0] * s, y * FORMA[1] * s, z * FORMA[2] * s]);
      }
      return out;
    })();

    const POS = new Map(SENSORES.map(([n, r, th]) => [n, punto(r, th, 1.015)]));
    const red = (pares) => pares
      .map(([a, b]) => [POS.get(a), POS.get(b)])
      .filter(([a, b]) => a && b);
    const ARCOS_CORTOS = red(CORTAS);
    const ARCOS_LARGOS = red(LARGAS);

    let w = 0, h = 0, dpr = 1, raf = 0, t0 = 0;
    let giroRaton = 0, objetivo = 0;

    function medir() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      const caja = canvas.getBoundingClientRect();
      w = Math.max(1, Math.round(caja.width));
      h = Math.max(1, Math.round(caja.height));
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    /* Gira sobre el eje vertical y se mira desde algo por encima, que
       es como se ensena una cabeza en cualquier figura de EEG. */
    function proyecta(p, giro) {
      const INCL = rad(17);
      const c = Math.cos(giro), s = Math.sin(giro);
      const x1 = p[0] * c - p[1] * s;
      const y1 = p[0] * s + p[1] * c;
      const z1 = p[2];
      const y2 = y1 * Math.cos(INCL) - z1 * Math.sin(INCL);
      const z2 = y1 * Math.sin(INCL) + z1 * Math.cos(INCL);
      // Perspectiva suave: lo de delante crece poco, lo justo para
      // que se note que gira y no sea una silueta plana.
      const k = 1 / (1 - y2 * 0.22);
      const esc = Math.min(w, h) * 0.40;   // margen para que los arcos no se corten
      // La cabeza se extiende del vertice al cuello, de modo que su
      // centro queda por encima del centro de la caja: sin este
      // desplazamiento el dibujo cuelga arriba y deja un hueco abajo.
      return [w / 2 + x1 * esc * k, h / 2 + esc * 0.24 - z2 * esc * k, y2, k];
    }

    function pinta(ms) {
      if (!t0) t0 = ms;
      const t = (ms - t0) / 1000;
      cx.clearRect(0, 0, w, h);

      const frio = color("--accent", "#1b4ea8");
      const calido = color("--warm-mark", "#d2650f");

      giroRaton += (objetivo - giroRaton) * 0.06;
      const giro = (reduce.matches ? 0.6 : t * 0.28) + giroRaton;

      /* El ciclo de la tarea: seis segundos. La mayor parte del
         tiempo la red esta en basal y la respuesta dura poco, como
         dura poco la ventana que se analiza tras el estimulo. */
      const fase = (t % 6) / 6;
      const resp = reduce.matches ? 0.5
        : Math.max(0, Math.sin(Math.PI * Math.min(1, fase / 0.42)))
          * (fase < 0.42 ? 1 : 0);

      // 1. la superficie
      const nube = NUBE.map((p) => proyecta(p, giro))
                       .sort((a, b) => a[2] - b[2]);
      for (const [x, y, prof, k] of nube) {
        // Lo que queda detras se ve mas tenue y mas pequeno: sin eso
        // la nube parece plana por mucho que gire.
        const frente = (prof + 1) / 2;
        cx.globalAlpha = 0.07 + frente * 0.20;
        cx.fillStyle = frio;
        cx.beginPath();
        cx.arc(x, y, (0.5 + frente * 0.8) * k, 0, Math.PI * 2);
        cx.fill();
      }

      // 2. las conexiones
      cx.lineCap = "round";
      const arcos = [
        [ARCOS_CORTOS, frio, 0.80 * (1 - resp * 0.6), 1.1],
        [ARCOS_LARGOS, calido, 0.95 * resp, 1.8],
      ];
      for (const [lista, tinta, alfa, grosor] of arcos) {
        if (alfa < 0.02) continue;
        cx.strokeStyle = tinta;
        for (let i = 0; i < lista.length; i++) {
          const [pa, pb] = lista[i];
          const a = proyecta(pa, giro), b = proyecta(pb, giro);
          const frente = ((a[2] + b[2]) / 2 + 1) / 2;
          // Cada arco late a su ritmo: una red funcional no se
          // enciende entera a la vez.
          const latido = reduce.matches ? 1
            : 0.55 + 0.45 * Math.sin(t * 1.5 + i * 1.7);
          cx.globalAlpha = alfa * (0.25 + frente * 0.75) * latido;
          cx.lineWidth = grosor * (0.5 + frente * 0.7);
          // El arco se levanta sobre la superficie en lugar de cruzar
          // la cabeza en linea recta, que se lee como un palo suelto
          // delante del dibujo y no como una conexion.
          // Entre dos sensores opuestos el punto medio cae en el centro
          // de la cabeza y el arco saldria recto por dentro; sesgarlo
          // hacia arriba lo levanta siempre por encima del craneo.
          const m = [(pa[0] + pb[0]) / 2,
                     (pa[1] + pb[1]) / 2,
                     (pa[2] + pb[2]) / 2 + 0.42];
          const d = Math.hypot(m[0], m[1], m[2]) || 1;
          const alto = 1.05 + 0.26 * (1 - Math.min(1, d));
          const c = proyecta([m[0] / d * alto, m[1] / d * alto, m[2] / d * alto], giro);
          cx.beginPath();
          cx.moveTo(a[0], a[1]);
          cx.quadraticCurveTo(c[0], c[1], b[0], b[1]);
          cx.stroke();
        }
      }

      // 3. los sensores, lo ultimo para que no los tape nada
      for (const [nombre] of SENSORES) {
        const [x, y, prof, k] = proyecta(POS.get(nombre), giro);
        const frente = (prof + 1) / 2;
        cx.globalAlpha = 0.30 + frente * 0.70;
        cx.fillStyle = resp > 0.35 && LARGAS.some(
          (par) => par[0] === nombre || par[1] === nombre) ? calido : frio;
        cx.beginPath();
        cx.arc(x, y, (1.5 + frente * 1.5) * k, 0, Math.PI * 2);
        cx.fill();
      }
      cx.globalAlpha = 1;

      raf = reduce.matches ? 0 : requestAnimationFrame(pinta);
    }

    function arranca() {
      cancelAnimationFrame(raf);
      medir();
      t0 = 0;
      raf = requestAnimationFrame(pinta);
    }

    /* El raton adelanta o atrasa el giro, sin llegar a arrastrarlo:
       asi se puede mirar el otro lado sin que la pieza pida atencion
       ni se quede quieta cuando el raton se va. */
    canvas.addEventListener("pointermove", (e) => {
      const caja = canvas.getBoundingClientRect();
      objetivo = ((e.clientX - caja.left) / caja.width - 0.5) * 2.2;
    });
    canvas.addEventListener("pointerleave", () => { objetivo = 0; });

    let temporizador = 0;
    window.addEventListener("resize", () => {
      clearTimeout(temporizador);
      temporizador = setTimeout(arranca, 150);
    });
    reduce.addEventListener?.("change", arranca);

    /* Fuera de la pantalla no se dibuja: es la portada, y dejar un
       bucle de animacion corriendo mientras se lee el resto de la
       pagina gasta bateria para nada. */
    if ("IntersectionObserver" in window) {
      new IntersectionObserver((entradas) => {
        for (const e of entradas) {
          if (e.isIntersecting) { if (!raf) arranca(); }
          else { cancelAnimationFrame(raf); raf = 0; }
        }
      }, { threshold: 0 }).observe(canvas);
    }
    arranca();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else { init(); }
}());
