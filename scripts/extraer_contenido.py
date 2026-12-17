"""Spec 003, T331 (una sola vez): extrae el contenido de web/*.html para la app `sitio`.

Uso, desde la raíz del repositorio (Python con beautifulsoup4):

    python scripts/extraer_contenido.py

Escribe:
- portal/sitio/iconos.py: los iconos de las tarjetas y los consejos, con nombre;
- portal/sitio/fixtures/contenido_inicial.json: tarjetas, publicaciones, galerías, consejos,
  preguntas frecuentes, imágenes destacadas, páginas y la configuración.

Se detiene si encuentra algo que el modelo no puede guardar sin perderlo (una etiqueta HTML no prevista,
un botón sin texto…). El texto se guarda con las marcas de `texto_simple`: **negrita** y _{subíndice}.
"""

import io
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup, NavigableString, Tag

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"
SITIO = RAIZ / "portal" / "sitio"
sys.path.insert(0, str(SITIO))
from paginas import PAGINAS  # noqa: E402

CLD = "https://res.cloudinary.com/dxpt1bcki/"
PORTAL = "https://portal-certificados-production.up.railway.app/"
sys.stdout.reconfigure(encoding="utf-8")


def sopa(slug):
    return BeautifulSoup(io.open(WEB / f"{slug}.html", encoding="utf-8").read(), "html.parser")


def limpio(t):
    return re.sub(r"\s+", " ", t).strip()


def marcas(el):
    """El contenido de un elemento con las marcas de texto_simple. Falla ante etiquetas no previstas."""
    partes = []
    for hijo in el.children:
        if isinstance(hijo, NavigableString):
            partes.append(str(hijo))
        elif hijo.name == "strong":
            partes.append(f"**{marcas(hijo)}**")
        elif hijo.name == "sub":
            partes.append(f"_{{{marcas(hijo)}}}")
        elif hijo.name == "a" and hijo.get("href") in ("tel:119", "tel:123"):
            partes.append(hijo.get_text())
        elif (hijo.name == "a" and hijo.get("href") == "https://wa.me/573103997890"
              and hijo.get_text() == "310 399 7890" and hijo.get("target") == "_blank"):
            partes.append("{whatsapp}")
        elif hijo.name == "br":
            partes.append("\n")
        else:
            raise SystemExit(f"Etiqueta no prevista <{hijo.name}> en: {el}")
    return limpio("".join(partes))


def segundo(url):
    m = re.search(r",so_(\d+)/", url)
    return int(m.group(1)) if m else None


def public_id(url):
    assert url.startswith(CLD), url
    pid = url.split("/v1/", 1)[1]
    medio = "video" if "/video/upload/" in url else "foto"
    if medio == "video":
        pid = re.sub(r"\.jpg$", "", pid)
    return pid, medio


def destino(href):
    if href == PORTAL or href == "https://certificados.bomberosrestrepo.org/":
        return "/certificados/"
    if href.startswith("index.html"):
        return "/" + href[len("index.html"):]
    if re.match(r"^[a-z0-9-]+\.html", href):
        return "/" + href
    return href


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# --------------------------------------------------------------------------- iconos
ICONOS = {}  # firma -> (nombre, etiqueta, svg)


def icono(svg, etiqueta):
    # Sin width ni height en la etiqueta <svg> (el tamaño lo pone la plantilla); los <rect> internos los conservan.
    apertura, resto = str(svg).split(">", 1)
    marcado = re.sub(r'\s(width|height)="\d+"', "", apertura) + ">" + resto
    marcado = marcado.replace(" viewbox=", " viewBox=")
    marcado = re.sub(r"\s+", " ", marcado)
    if marcado not in ICONOS:
        nombre = slug(etiqueta)
        assert nombre not in {v[0] for v in ICONOS.values()}, nombre
        ICONOS[marcado] = (nombre, etiqueta, marcado)
    return ICONOS[marcado][0]


# --------------------------------------------------------------------------- tarjetas
objetos = []


def agregar(modelo, pk, **campos):
    objetos.append({"model": f"sitio.{modelo}", "pk": pk, "fields": campos})


def leer_tarjeta(li):
    boton = li.select_one("button.tile")
    nombre = limpio(boton.select_one(".tile__label").get_text())
    caja = boton.select_one(".tile__icon")
    det = li.select_one(".tile__detail")
    hijos = [h for h in det.children if isinstance(h, Tag)]
    conocidos = {"p": "modal__lead", "ul": "modal-points", "figure": "modal-figure", "div": "modal__cta"}
    for h in hijos:
        assert conocidos.get(h.name) in h.get("class", []), (nombre, h.name, h.get("class"))
    t = {
        "icono": icono(caja.find("svg"), nombre),
        "destacada": "tile__icon--accent" in caja["class"],
        "nombre": nombre,
        "entrada": marcas(det.select_one(".modal__lead")),
        "puntos": "\n".join(marcas(x) for x in det.select(".modal-points > li")),
        "imagen": "", "medio": "foto", "segundo": None, "recorte": "afiche", "imagen_alt": "",
        "boton_texto": "", "boton_whatsapp": "", "boton_url": "", "boton_estilo": "secundario",
    }
    fig = det.select_one(".modal-figure")
    if fig:
        img = fig.find("img")
        t["imagen"], t["medio"] = public_id(img["src"])
        t["segundo"] = segundo(img["src"])
        assert limpio(fig.figcaption.get_text()) == "Toca la imagen para verla completa.", nombre
        t["recorte"] = {"1067": "afiche", "533": "foto"}[img["height"]]
        t["imagen_alt"] = img["alt"]
    cta = det.select_one(".modal__cta a")
    if cta:
        t["boton_texto"] = limpio(cta.get_text())
        t["boton_estilo"] = "primario" if "btn--primary" in cta["class"] else "secundario"
        href = cta["href"]
        if href.startswith("https://wa.me/"):
            t["boton_whatsapp"] = parse_qs(urlparse(href).query)["text"][0]
            assert cta.get("target") == "_blank"
        else:
            t["boton_url"] = destino(href)
            assert (cta.get("target") == "_blank") == t["boton_url"].startswith("http"), nombre
    return t


pk = 0
grupos = [
    ("servicios", "servicios", None),
    ("quienes-somos", "naturaleza", "naturaleza"),
    ("quienes-somos", "principios", "principios"),
    ("quienes-somos", "financiacion", "financiacion"),
    ("certificado-y-ventas", "ventas", "ventas"),
    ("donaciones", "donaciones", None),
]
servicios = {}
for pagina, grupo, seccion in grupos:
    b = sopa(pagina)
    uls = b.select("ul.grid--tiles")
    if seccion:
        uls = [u for u in uls if u.find_parent("section").get("id") == seccion]
    assert len(uls) == 1, (pagina, grupo)
    for i, li in enumerate(uls[0].select(":scope > li.tile-item")):
        pk += 1
        t = leer_tarjeta(li)
        agregar("tarjeta", pk, grupo=grupo, orden=(i + 1) * 10, visible=True,
                mostrar_en_inicio=False, nombre_inicio="", **t)
        if grupo == "servicios":
            servicios[t["entrada"]] = objetos[-1]["fields"]

for li in sopa("index").select("#servicios li.tile-item"):
    t = leer_tarjeta(li)
    s = servicios[t["entrada"]]
    # En Inicio cada servicio lleva su propio botón; si no tiene, «Ver todos los servicios».
    if s["boton_texto"]:
        for k in ("boton_texto", "boton_url", "boton_whatsapp", "boton_estilo"):
            assert t[k] == s[k], (t["nombre"], k)
    else:
        assert (t["boton_texto"], t["boton_url"], t["boton_estilo"]) == ("Ver todos los servicios", "/servicios.html", "secundario")
    for k in ("icono", "destacada", "puntos", "imagen", "imagen_alt", "recorte", "medio", "segundo"):
        assert t[k] == s[k], (t["nombre"], k)
    s["mostrar_en_inicio"] = True
    if t["nombre"] != s["nombre"]:
        s["nombre_inicio"] = t["nombre"]

# --------------------------------------------------------------------------- publicaciones
pk = 0
publicaciones = {}
for i, li in enumerate(sopa("comunidad").select("li.card--post")):
    pk += 1
    img = li.select_one(".card__media img")
    pid, medio = public_id(img["src"])
    agregar("publicacion", pk, orden=(i + 1) * 10, visible=True,
            titulo=limpio(li.select_one(".card__title").get_text()),
            texto=marcas(li.select_one(".card__text")),
            medio=medio, segundo=segundo(img["src"]), imagen=pid, imagen_alt=img["alt"],
            etiqueta="institucional" if li.select_one(".badge--inst") else "comunidad",
            fecha="", mostrar_en_inicio=False)
    publicaciones[objetos[-1]["fields"]["titulo"]] = objetos[-1]["fields"]
anterior = 0
for li in sopa("index").select("li.card--post"):
    p = publicaciones[limpio(li.select_one(".card__title").get_text())]
    assert p["orden"] > anterior, "Inicio ordena las publicaciones distinto que Comunidad"
    anterior = p["orden"]
    assert marcas(li.select_one(".card__text")) == p["texto"]
    assert li.select_one(".card__link")["href"] == "comunidad.html"
    p["mostrar_en_inicio"] = True
    p["fecha"] = limpio(li.select_one("time").get_text())

# --------------------------------------------------------------------------- galerías
pk = 0
for pagina, galeria in (("prevencion", "campanas"), ("comunidad", "comunidad")):
    for i, a in enumerate(sopa(pagina).select(".gallery-grid .gallery-item")):
        pk += 1
        img = a.find("img")
        pid, medio = public_id(img["src"])
        agregar("imagengaleria", pk, orden=(i + 1) * 10, visible=True, galeria=galeria,
                imagen=pid, medio=medio, imagen_alt=img["alt"], etiqueta=a["aria-label"])

# --------------------------------------------------------------------------- consejos
pk = 0
consejos = {}
for i, li in enumerate(sopa("prevencion").select("li.card--tip")):
    pk += 1
    caja = li.select_one(".card__icon")
    titulo = limpio(li.select_one(".card__title").get_text())
    assert "card__icon--accent" in caja["class"], titulo
    agregar("consejo", pk, orden=(i + 1) * 10, visible=True, icono=icono(caja.find("svg"), titulo),
            titulo=titulo, texto=marcas(li.select_one(".card__text")),
            mostrar_en_inicio=False, texto_inicio="")
    consejos[titulo] = objetos[-1]["fields"]
anterior = 0
for li in sopa("index").select("li.card--tip"):
    c = consejos[limpio(li.select_one(".card__title").get_text())]
    assert c["orden"] > anterior
    anterior = c["orden"]
    assert icono(li.select_one(".card__icon svg"), "?") == c["icono"]
    c["mostrar_en_inicio"] = True
    texto = marcas(li.select_one(".card__text"))
    if texto != c["texto"]:
        c["texto_inicio"] = texto

# --------------------------------------------------------------------------- preguntas
for i, d in enumerate(sopa("prevencion").select(".faq details")):
    agregar("preguntafrecuente", i + 1, orden=(i + 1) * 10, visible=True,
            pregunta=limpio(d.summary.get_text()), respuesta=marcas(d.find("p")))

# --------------------------------------------------------------------------- imágenes destacadas
lugares = [
    ("index", "inicio-quienes"), ("quienes-somos", "quienes-mision"), ("quienes-somos", "quienes-equipo"),
    ("certificado-y-ventas", "certificado"), ("certificado-y-ventas", "transparencia"),
    ("prevencion", "prevencion-1"), ("prevencion", "prevencion-2"),
    ("voluntariado", "voluntariado"), ("donaciones", "donaciones"),
]
vistos = {}
for i, (pagina, lugar) in enumerate(lugares):
    n = vistos.get(pagina, 0)
    vistos[pagina] = n + 1
    img = sopa(pagina).select(".framed")[n].find("img")
    pid, medio = public_id(img["src"])
    assert medio == "foto"
    agregar("imagendestacada", i + 1, lugar=lugar, imagen=pid, imagen_alt=img["alt"])
for pagina, n in vistos.items():
    assert len(sopa(pagina).select(".framed")) == n, pagina

# --------------------------------------------------------------------------- páginas y configuración
NOMBRES = {
    "index": "Inicio", "quienes-somos": "Quiénes somos", "servicios": "Servicios",
    "certificado-y-ventas": "Certificado y ventas", "prevencion": "Prevención", "comunidad": "Comunidad",
    "voluntariado": "Voluntariado", "donaciones": "Donaciones", "contacto": "Contacto",
    "politica-de-datos": "Política de datos",
}
for i, (s, m) in enumerate(PAGINAS.items()):
    og, medio = public_id(m["og_imagen"].replace("f_auto,q_auto,w_1200,h_630,c_fill,g_auto/", ""))
    assert m["og_imagen"] == f"{CLD}image/upload/f_auto,q_auto,w_1200,h_630,c_fill,g_auto/v1/{og}"
    agregar("pagina", i + 1, slug=s, nombre=NOMBRES[s], titulo=m["titulo"], descripcion=m["descripcion"],
            og_titulo=m["og_titulo"], og_descripcion=m["og_descripcion"], og_imagen=og,
            og_imagen_alt=m["og_imagen_alt"])

agregar("configuracionsitio", 1)  # los valores por defecto del modelo son los de hoy

# --------------------------------------------------------------------------- salida
lineas = [
    '"""Iconos de las tarjetas y los consejos (spec 003, D6). Generado por scripts/extraer_contenido.py."""',
    "",
    "ICONOS = {",
]
for nombre, etiqueta, svg in sorted(ICONOS.values()):
    lineas.append(f"    {json.dumps(nombre)}: ({json.dumps(etiqueta, ensure_ascii=False)}, {json.dumps(svg, ensure_ascii=False)}),")
lineas += ["}", "", "OPCIONES_ICONO = [(nombre, etiqueta) for nombre, (etiqueta, _) in ICONOS.items()]", ""]
io.open(SITIO / "iconos.py", "w", encoding="utf-8", newline="\n").write("\n".join(lineas))

(SITIO / "fixtures").mkdir(exist_ok=True)
io.open(SITIO / "fixtures" / "contenido_inicial.json", "w", encoding="utf-8", newline="\n").write(
    json.dumps(objetos, ensure_ascii=False, indent=1) + "\n"
)
cuenta = {}
for o in objetos:
    cuenta[o["model"]] = cuenta.get(o["model"], 0) + 1
print(cuenta, "| iconos:", len(ICONOS))
