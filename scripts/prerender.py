#!/usr/bin/env python3
"""Escribe en index.html lo esencial de la web, para quien no ejecuta JS.

   python3 scripts/prerender.py

La pagina se pinta desde data/*.json con JavaScript. Google ejecuta
el JS, pero otros buscadores, los lectores de enlaces y los resumenes
de IA leen solo el HTML que llega, y ahi no habia mas que la cabecera.
Este script mete en el HTML, en espanol, lo que mas pesa:

- las líneas de investigación, con el mismo marcado que pinta site.js,
  asi que al cargar el JS las reemplaza sin que se note el cambio;
- un <noscript> con las cuatro cifras de la portada y la lista entera de
  publicaciones, por años y con un ancla por trabajo (la misma que usa
  site.js, de modo que #pub-10-1016-... vale con JavaScript y sin el);
- un <noscript> con los proyectos;
- los textos de la interfaz (data-i18n, data-i18n-aria y data-i18n-ph)
  copiados de content.json -> ui.es, para que el HTML no se quede con
  textos viejos ni con claves como "g.tab.output" en las pestañas.

Las cifras no se escriben en sus <dd> de la portada, aunque seria lo
natural: initCounters() las hace subir desde cero al verlas, y con un
valor ya puesto se veria "68", luego 0 y luego otra vez hasta 68.

Cada bloque va entre marcadores <!-- prerender:x --> y
<!-- /prerender:x -->. Fuera de ellos no toca nada, y si falta un
marcador se niega a escribir. Es idempotente: con los mismos datos
deja el fichero igual, que es lo que permite al cron de los lunes
saber si hay algo que publicar.

Nunca escribe el correo: no esta en el HTML a proposito (ver README).
"""
import html
import json
import pathlib
import re
import sys
import unicodedata
from datetime import datetime, timezone
from urllib.parse import quote

RAIZ = pathlib.Path(__file__).resolve().parent.parent
INDEX = RAIZ / "index.html"
CONTENT = RAIZ / "data/content.json"
PROFILE = RAIZ / "data/profile.json"


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""), quote=True)


def num_es(n: int) -> str:
    """Como Intl.NumberFormat("es-ES"): punto de millares, pero solo a
    partir de cinco cifras (2037, 12.345). Asi no cambia el numero
    cuando el JS lo reescribe."""
    s = str(int(n))
    if len(s) < 5:
        return s
    return f"{int(n):,}".replace(",", ".")


def lineas(content: dict) -> str:
    out = []
    for i, line in enumerate(content["lines"], start=1):
        L = line["es"]
        senales = "".join(f"<li>{esc(s)}</li>" for s in line["signals"])
        out.append(
            "\n        <article class=\"line\">\n"
            f"          <span class=\"line-n\"><svg class=\"icon line-icon\" aria-hidden=\"true\" focusable=\"false\"><use href=\"#i-line-{i}\"></use></svg><b>{i:02d}</b></span>\n"
            f"          <h3>{esc(L['title'])}</h3>\n"
            f"          <p>{esc(L['text'])}</p>\n"
            f"          <ul class=\"signals\">{senales}</ul>\n"
            "        </article>"
        )
    return "".join(out)


# Lo que encodeURI() deja sin escapar, ademas de letras y cifras.
ENCODE_URI = ";,/?:@&=+$!*'()#"


def doi_de(p: dict) -> str:
    """Igual que doiLimpio() en site.js: el GIB da unos DOI con
    https://doi.org/ delante y otros sin el."""
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", p.get("doi") or "",
                  flags=re.I).strip().rstrip(".").lower()


def slug_pub(p: dict) -> str:
    """El ancla de una publicacion, la misma que escribe slugPub() en
    site.js: asi #pub-10-1016-j-tics-2021-11-007 lleva al mismo trabajo
    en la lista que pinta el JavaScript y en esta de aqui."""
    # Sin DOI entra el tipo, porque el GIB lista algunas actas en dos
    # categorias a la vez —congreso internacional y congreso docente— y
    # sin el las dos entradas pedirian la misma ancla.
    base = doi_de(p) or (f"{p.get('kind') or 'journal'}-{p.get('year')}-"
                         f"{(p.get('title') or '')[:60]}")
    base = unicodedata.normalize("NFKD", base.lower())
    base = "".join(c for c in base if not unicodedata.combining(c))
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    return f"pub-{base}"


def enlace_de(p: dict) -> str:
    doi = doi_de(p)
    return f"https://doi.org/{quote(doi, safe=ENCODE_URI)}" if doi \
        else (p.get("url") or "")


# Lo mismo que YO en site.js: su nombre entero, con o sin acento y con
# o sin inicial, para poder destacarlo en la lista de firmantes.
YO_RE = re.compile(
    r"((?:Javier\s+|J\.\s*)?G[oó]mez[-\s]?Pilar(?:,\s*(?:Javier|J\.))?)",
    re.I)

# Los rotulos de tipo, los mismos que pinta site.js (content.json -> k.*).
TIPOS = {
    "book": "k.book", "conf_int": "k.conf_int", "conf_nat": "k.conf_nat",
    "conf_teach": "k.conf_teach", "journal_other": "k.journal_other",
}


def firmantes(autores: str) -> str:
    """La lista de firmantes con su nombre en negrita, como en la web."""
    return YO_RE.sub(lambda mt: f"<b>{esc(mt.group(1))}</b>",
                     esc(autores or ""))


def entrada(p: dict, ui: dict, con_ancla: bool) -> str:
    """Una publicacion como linea de lista.

    Lleva lo mismo que la ficha que pinta el JavaScript —firmantes,
    revista, volumen, paginas, cuartil, acceso abierto y DOI—, porque
    quien lee esta version no tiene otra."""
    enlace = enlace_de(p)
    titulo = esc(p["title"])
    if enlace:
        titulo = f'<a href="{esc(enlace)}">{titulo}</a>'

    donde = []
    rotulo = TIPOS.get(p.get("kind") or "journal")
    if rotulo and ui.get(rotulo):
        donde.append(esc(ui[rotulo]))
    if p.get("journal"):
        donde.append(f"<i>{esc(p['journal'])}</i>")
    if p.get("volume"):
        donde.append(f"vol. {esc(p['volume'])}")
    if p.get("pages"):
        donde.append(f"pp. {esc(p['pages'])}")
    donde.append(esc(p.get("year")))

    marcas = []
    if p.get("quartile"):
        marcas.append(esc(p["quartile"]))
    if p.get("top_decile"):
        marcas.append("primer decil")
    if p.get("top1"):
        marcas.append("1 % más citado de su campo")
    elif p.get("top10"):
        marcas.append("10 % más citado de su campo")
    if p.get("oa"):
        marcas.append("acceso abierto")

    partes = [f"{titulo}. {', '.join(x for x in donde if x)}."]
    if p.get("authors"):
        partes.append(f"{firmantes(p['authors'])}.")
    if marcas:
        partes.append(f"{' · '.join(marcas)}.")
    doi = doi_de(p)
    if doi:
        partes.append(f"DOI: {esc(doi)}.")

    ancla = f' id="{esc(slug_pub(p))}"' if con_ancla else ""
    return f"<li{ancla}>{' '.join(partes)}</li>"


def publicaciones(content: dict, profile: dict) -> str:
    """Las publicaciones enteras en el HTML, para quien no ejecuta JS.

    Antes aqui solo estaban los dieciseis articulos de primer decil, que
    es poco mas del diez por ciento de la obra: el resto solo existia
    si el navegador ejecutaba el JavaScript, y no habia manera de
    enlazar un trabajo concreto. Ahora va la lista entera, por años, y
    cada entrada lleva su ancla —la misma que usa site.js—, de modo que
    jgompil.github.io/#pub-10-1016-j-tics-2021-11-007 abre ese articulo
    con JavaScript y sin el.

    El primer decil se queda arriba, que es lo que se mira primero, y
    sus entradas enlazan a la lista de abajo para no repetir el ancla.
    """
    ui = content["ui"]["es"]
    # El mismo orden que la lista que pinta el JavaScript: año y mes de
    # mas reciente a mas antiguo, y dentro, el titulo de la A a la Z.
    pubs = sorted(profile["publications"],
                  key=lambda p: (-(p.get("year") or 0),
                                 -(p.get("month") or 0),
                                 p.get("title") or ""))

    d1 = [p for p in pubs
          if p.get("kind") == "journal" and p.get("top_decile")]
    items_d1 = []
    for p in d1:
        items_d1.append(
            f'<li><a href="#{esc(slug_pub(p))}">{esc(p["title"])}</a>. '
            f'<i>{esc(p.get("journal"))}</i>, {esc(p.get("year"))}.</li>')

    c = cifras(content, profile)
    resumen = (f"{c['jcr']} artículos en revistas JCR, {c['q1']} de ellos en "
               "el primer cuartil")
    if "citations" in c and "h" in c:
        resumen += (f"; {c['citations']} citas e índice h {c['h']} "
                    "en Web of Science")

    fuera = [f"\n          <p>{esc(resumen)}.</p>",
             "\n          <h3>Artículos en revistas del primer decil "
             f"({len(d1)})</h3>",
             "\n          <ol>\n            "
             + "\n            ".join(items_d1)
             + "\n          </ol>"]

    fuera.append(f"\n          <h3>Todas las publicaciones ({len(pubs)})</h3>")
    ano = None
    for p in pubs:
        if p.get("year") != ano:
            if ano is not None:
                fuera.append("\n          </ul>")
            ano = p.get("year")
            fuera.append(f"\n          <h4>{esc(ano)}</h4>"
                         "\n          <ul>")
        fuera.append("\n            " + entrada(p, ui, con_ancla=True))
    if ano is not None:
        fuera.append("\n          </ul>")

    return "".join(fuera) + "\n        "


# Las mismas etiquetas que pone site.js en la lista de proyectos.
ROL = {"ip": "Investigador principal", "co-ip": "co-IP · coordinador"}


def proyectos(content: dict) -> str:
    ps = sorted(content["projects"], key=lambda p: (str(p["from"]), str(p["to"])),
                reverse=True)
    items = []
    for p in ps:
        nombre = esc(p["es"]["title"])
        sigla = p.get("acronym")
        if sigla and not p["es"]["title"].upper().startswith(sigla.upper()):
            nombre = f"{esc(sigla)}: {nombre}"
        partes = [esc(p.get("funder")), f"{esc(p['from'])}–{esc(p['to'])}"]
        if p.get("role") in ROL:
            partes.append(ROL[p["role"]])
        elif p.get("role") == "director":
            partes.append(content["ui"]["es"]["proj.director"])
        linea = f"{nombre} · {' · '.join(x for x in partes if x)}"
        # El resumen tambien sin JavaScript: es la unica version de la
        # pagina que lee un buscador y quien la abre con el script
        # bloqueado, y es justo lo que se busca de un proyecto.
        if p["es"].get("summary"):
            linea += f" — {esc(p['es']['summary'])}"
        items.append(f"<li>{linea}</li>")
    return (
        f"\n          <h3>Proyectos de investigación ({len(ps)})</h3>"
        "\n          <ul>\n            "
        + "\n            ".join(items)
        + "\n          </ul>\n        "
    )


# ── novedades ────────────────────────────────────────────────────────
#
# La seccion nace oculta en index.html. Aqui se destapa si hay algo
# publicado, se escribe su version sin JavaScript y se genera el canal
# Atom. Los borradores que propone el cron no salen en ninguno de los
# tres sitios: para eso son borradores.

SITIO = "https://jgompil.github.io/"
NEWS = RAIZ / "data/news.json"
FEED = RAIZ / "feed.xml"

MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre")


def lee_novedades() -> list[dict]:
    """Las novedades publicadas, de la mas reciente a la mas antigua."""
    try:
        datos = json.loads(NEWS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    items = [x for x in (datos.get("items") or [])
             if isinstance(x, dict) and not x.get("draft")]
    items.sort(key=lambda x: str(x.get("date") or ""), reverse=True)
    return items


def fecha_larga(iso: str) -> str:
    """Como fechaLarga() en site.js: 1 de octubre de 2026."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", str(iso or ""))
    if not m:
        return ""
    a, me, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{d} de {MESES[me - 1]} de {a}"


def novedades_html(items: list[dict], ui: dict) -> str:
    """Las novedades para quien no ejecuta JavaScript."""
    if not items:
        return ""
    fuera = []
    for n in items:
        texto = n.get("es") or n.get("en") or {}
        titulo = esc(texto.get("title") or "")
        if n.get("url"):
            titulo = f'<a href="{esc(n["url"])}">{titulo}</a>'
        rotulo = ui.get("news.kind." + str(n.get("kind") or ""), "")
        cabeza = f'<time datetime="{esc(n.get("date"))}">' \
                 f'{esc(fecha_larga(n.get("date")))}</time>'
        if rotulo:
            cabeza += f" · {esc(rotulo)}"
        cuerpo = f"<p>{cabeza}</p><p><b>{titulo}</b></p>"
        if texto.get("text"):
            cuerpo += f"<p>{esc(texto['text'])}</p>"
        fuera.append(f"\n          <li>{cuerpo}</li>")
    return ("\n          <h3>Novedades</h3>\n          <ul>"
            + "".join(fuera) + "\n          </ul>\n        ")


def destapa(texto: str, hay: bool) -> str:
    """Quita (o repone) el hidden de la seccion y del enlace del menu.

    Es lo unico que este script toca fuera de los marcadores, y se hace
    con el patron exacto de cada etiqueta: si alguna cambia, no se toca
    nada y la seccion se queda como estaba, que es oculta."""
    etiquetas = (
        r'<section class="band alt" id="news"',
        r'<a href="#news" data-i18n="nav.news"',
    )
    for inicio in etiquetas:
        patron = re.compile(re.escape(inicio) + r"( hidden)?>")
        texto = patron.sub(inicio + ("" if hay else " hidden") + ">", texto, count=1)
    return texto


def escribe_feed(items: list[dict]) -> bool:
    """El canal Atom, con lo publicado. Devuelve si el fichero cambia.

    Se escribe aunque no haya nada: el <link rel="alternate"> de
    index.html apunta aqui y un canal vacio es valido, mientras que un
    404 no lo es."""
    sello = (f"{items[0].get('date')}T00:00:00Z" if items
             else datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00Z"))
    fuera = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="es">',
        "  <title>Javier Gómez Pilar — novedades</title>",
        "  <subtitle>Neurociencia computacional y procesado de señales "
        "biomédicas · Universidad de Valladolid</subtitle>",
        f'  <link rel="self" href="{SITIO}feed.xml"/>',
        f'  <link rel="alternate" type="text/html" href="{SITIO}"/>',
        f"  <id>{SITIO}</id>",
        f"  <updated>{sello}</updated>",
        "  <author><name>Javier Gómez Pilar</name></author>",
    ]
    for n in items:
        texto = n.get("es") or n.get("en") or {}
        fecha = str(n.get("date") or "")
        # El identificador no es la direccion: una entrada sin enlace
        # tambien necesita uno, y debe seguir siendo el mismo si algun
        # dia cambia la direccion.
        ref = str(n.get("ref") or texto.get("title") or fecha)
        ident = re.sub(r"[^a-zA-Z0-9.\-]+", "-", ref).strip("-").lower()
        fuera.append("  <entry>")
        fuera.append(f"    <title>{esc(texto.get('title') or '')}</title>")
        if n.get("url"):
            fuera.append(f'    <link rel="alternate" type="text/html" '
                         f'href="{esc(n["url"])}"/>')
        fuera.append(f"    <id>tag:jgompil.github.io,{fecha[:4] or '2026'}:"
                     f"news/{esc(ident)}</id>")
        fuera.append(f"    <updated>{esc(fecha)}T00:00:00Z</updated>")
        if texto.get("text"):
            fuera.append(f"    <summary>{esc(texto['text'])}</summary>")
        fuera.append("  </entry>")
    fuera.append("</feed>")

    nuevo = "\n".join(fuera) + "\n"
    antes = FEED.read_text(encoding="utf-8") if FEED.exists() else ""
    if nuevo == antes:
        return False
    FEED.write_text(nuevo, encoding="utf-8")
    return True


def texto_cv(content: dict, profile: dict, clave: str, clase: str) -> str:
    """El resumen libre y los indicadores, con sus cifras puestas.

    Son dos textos largos y es lo primero que se lee de la pagina: sin
    esto, quien llegue sin JavaScript —o un robot de indexacion— se
    encuentra dos pestañas vacias. Los marcadores entre llaves se
    resuelven igual que en site.js; si alguno no se conoce, se deja tal
    cual, que se vea.
    """
    parrafos = (content.get(clave) or {}).get("es") or []
    if not parrafos:
        return ""
    datos = marcadores(content, profile)
    salida = []
    for p in parrafos:
        texto = re.sub(r"\{(\w+)\}",
                       lambda mt: datos.get(mt.group(1), mt.group(0)), p)
        salida.append(f'<p class="{clase}">{esc(texto)}</p>')
    return "\n        " + "\n        ".join(salida) + "\n        "


def marcadores(content: dict, profile: dict) -> dict:
    """Los mismos nombres que cifrasTexto() en site.js."""
    m = profile["metrics"]
    oa = m.get("openalex") or {}
    wos = m.get("wos") or content.get("wos") or {}
    rev = m.get("reviews") or {}
    q = m.get("quartiles") or {}
    kind = m.get("by_kind") or {}
    jcr = m.get("jcr_articles") or 0
    pct = lambda x: str(round(x / jcr * 100)) if jcr else "0"   # noqa: E731
    con_oa = [p for p in profile["publications"] if p.get("oa") is not None]
    proy = content.get("projects") or []
    ambito = lambda e: sum(1 for x in proy if x.get("scope") == e)  # noqa: E731
    a_mano = (content.get("contracts") or {}).get("items") or []
    meses = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre")
    fecha = "—"
    if wos.get("as_of"):
        a, me, d = wos["as_of"].split("-")
        fecha = f"{int(d)} de {meses[int(me) - 1]} de {a}"
    return {
        "jcr": num_es(jcr),
        "q1": num_es(q.get("Q1", 0)), "q1pct": pct(q.get("Q1", 0)),
        "d1": num_es(q.get("D1", 0)), "d1pct": pct(q.get("D1", 0)),
        "libros": num_es(kind.get("book", 0)),
        "congint": num_es(kind.get("conf_int", 0)),
        "congnac": num_es(kind.get("conf_nat", 0) + kind.get("conf_teach", 0)),
        "congresos": num_es(kind.get("conf_int", 0) + kind.get("conf_nat", 0)
                            + kind.get("conf_teach", 0)),
        "woscitas": num_es(wos.get("citations", 0)),
        "wosh": num_es(wos.get("h_index", 0)),
        "wosfecha": fecha,
        "oacitas": num_es(oa.get("citations", 0)),
        "oah": num_es(oa.get("h_index", 0)),
        "oai10": num_es(oa.get("i10_index", 0)),
        "oapct": (str(round(sum(1 for p in con_oa if p.get("oa"))
                            / len(con_oa) * 100)) if con_oa else "0"),
        "paises": num_es(len(profile.get("countries") or [])),
        "coautores": num_es((profile.get("collaboration") or {})
                            .get("total_coauthors", 0)),
        "tesis": num_es(len(content.get("theses") or [])),
        "tfg": num_es(len(content.get("tfgs") or [])),
        "proyectos": num_es(len(proy)),
        "europeos": num_es(ambito("europeo")),
        "nacionales": num_es(ambito("nacional")),
        "autonomicos": num_es(ambito("autonomico")),
        "sexenios": num_es((content.get("sexenios") or {}).get("count", 0)),
        "sexeniospan": ((content.get("sexenios") or {}).get("span", "")
                        .replace(" · ", " y ")),
        "revisiones": num_es(rev.get("count", 0)),
        "revistas": num_es(rev.get("journals", 0)),
        "revdesde": str(rev.get("from", "")),
        "revhasta": str(rev.get("to", "")),
        "premios": num_es(len(profile.get("awards") or [])
                          + len(content.get("awards_extra") or [])),
        "software": num_es(len(content.get("ip") or [])),
        "patentes": num_es(len(content.get("patents") or [])),
        # A mano mas los que solo estan en el Portal, sin repetir.
        "contratos": num_es(len(a_mano) + sum(
            1 for x in (profile.get("contracts") or [])
            if x.get("portal_id") not in {y.get("portal_id") for y in a_mano})),
    }


def cifras(content: dict, profile: dict) -> dict:
    m = profile["metrics"]
    wos = m.get("wos") or content.get("wos") or {}
    out = {
        "jcr": num_es(m["jcr_articles"]),
        "q1": num_es(m["quartiles"].get("Q1", 0)),
    }
    if wos.get("citations") is not None:
        out["citations"] = num_es(wos["citations"])
    if wos.get("h_index") is not None:
        out["h"] = num_es(wos["h_index"])
    return out


def textos_ui(texto: str, ui: dict) -> str:
    """Pone en el HTML los mismos textos que pone applyLang() en site.js.
    Solo toca elementos sin hijos: applyLang() usa textContent, asi que
    todos los data-i18n son texto plano."""
    def cuerpo(mt):
        clave = mt.group(3)
        if clave not in ui or "<" in mt.group(5):
            return mt.group(0)
        return (mt.group(1) + mt.group(4) + ">"
                + html.escape(ui[clave], quote=False) + "</" + mt.group(2) + ">")
    texto = re.sub(
        r'(<([a-z0-9]+)\b[^>]*?\bdata-i18n="([^"]+)")([^>]*)>([^<]*)</\2>',
        cuerpo, texto)

    def atributo(nombre_data, atributo_html):
        def cambia(mt):
            etiqueta, clave = mt.group(0), mt.group(1)
            if clave not in ui:
                return etiqueta
            valor = html.escape(ui[clave], quote=True)
            if re.search(rf'\b{atributo_html}="[^"]*"', etiqueta):
                return re.sub(rf'\b{atributo_html}="[^"]*"',
                              f'{atributo_html}="{valor}"', etiqueta)
            return etiqueta[:-1] + f' {atributo_html}="{valor}">'
        return lambda t: re.sub(
            rf'<[a-z0-9]+\b[^>]*\b{nombre_data}="([^"]+)"[^>]*>', cambia, t)

    texto = atributo("data-i18n-aria", "aria-label")(texto)
    texto = atributo("data-i18n-ph", "placeholder")(texto)
    return texto


def sustituye(texto: str, nombre: str, nuevo: str) -> str:
    patron = re.compile(
        rf"(<!-- prerender:{nombre} -->)(.*?)(<!-- /prerender:{nombre} -->)", re.S)
    if len(patron.findall(texto)) != 1:
        sys.exit(f"prerender: falta el marcador '{nombre}' en index.html "
                 "(o esta repetido). No se escribe nada.")
    return patron.sub(lambda mt: mt.group(1) + nuevo + mt.group(3), texto)


def main() -> int:
    content = json.loads(CONTENT.read_text(encoding="utf-8"))
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    antes = INDEX.read_text(encoding="utf-8")

    texto = sustituye(antes, "summary",
                      texto_cv(content, profile, "cv_summary", "sum-p"))
    texto = sustituye(texto, "indicators",
                      texto_cv(content, profile, "cv_indicators", "ind-p"))
    texto = sustituye(texto, "lines", lineas(content))
    texto = sustituye(texto, "pubs", publicaciones(content, profile))
    texto = sustituye(texto, "projects", proyectos(content))

    # Las novedades: la lista sin JavaScript, el canal Atom y el
    # destape de la seccion, que nace oculta.
    publicadas = lee_novedades()
    texto = sustituye(texto, "news",
                      novedades_html(publicadas, content["ui"]["es"]))
    texto = destapa(texto, bool(publicadas))
    if escribe_feed(publicadas):
        print(f"prerender: feed.xml actualizado ({len(publicadas)} entradas).")

    texto = textos_ui(texto, content["ui"]["es"])

    if texto == antes:
        print("prerender: index.html ya estaba al dia.")
        return 0
    INDEX.write_text(texto, encoding="utf-8")
    print("prerender: index.html actualizado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
