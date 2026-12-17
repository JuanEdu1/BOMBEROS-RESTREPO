from functools import wraps
from xml.sax.saxutils import escape

from django.conf import settings
from django.core.cache import caches
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.template import loader
from django.urls import reverse
from django.views.decorators.http import require_safe

from .models import Consejo, ImagenDestacada, ImagenGaleria, Pagina, PreguntaFrecuente, Publicacion, Tarjeta
from .paginas import PAGINAS

FAVICON = (
    "https://res.cloudinary.com/dxpt1bcki/image/upload/f_auto,q_auto,w_64,h_64,c_fit/v1/"
    "bomberos-restrepo/loogo-bomberos-sin-fondo"
)

# Las 9 páginas del sitemap, con la frecuencia y la prioridad que tenían en web/sitemap.xml.
# La política de datos y la 404 no van: llevan siempre noindex.
SITEMAP = [
    ("index", "weekly", "1.0"),
    ("quienes-somos", "monthly", "0.8"),
    ("servicios", "monthly", "0.8"),
    ("certificado-y-ventas", "monthly", "0.9"),
    ("voluntariado", "monthly", "0.9"),
    ("donaciones", "monthly", "0.7"),
    ("prevencion", "monthly", "0.8"),
    ("comunidad", "weekly", "0.7"),
    ("contacto", "monthly", "0.8"),
]


def url_canonica(slug):
    base = settings.SITIO_URL_CANONICA
    return base if slug == "index" else f"{base}{slug}.html"


# Robots fijos por página: la política de datos nunca se indexa (plan §8).
ROBOTS = {"politica-de-datos": "noindex"}


class Destacadas:
    """destacadas.inicio_quienes, destacadas.prevencion_1…: una sola consulta, y solo si la página la usa."""

    def __init__(self):
        self._filas = None

    def __getattr__(self, lugar):
        if lugar.startswith("_"):
            raise AttributeError(lugar)
        if self._filas is None:
            self._filas = {d.lugar.replace("-", "_"): d for d in ImagenDestacada.objects.all()}
        return self._filas.get(lugar)


def contenido():
    """Todo el contenido editable, en consultas perezosas: cada plantilla solo evalúa lo que usa."""
    tarjetas = Tarjeta.objects.filter(visible=True)
    publicaciones = Publicacion.objects.filter(visible=True)
    consejos = Consejo.objects.filter(visible=True)
    galeria = ImagenGaleria.objects.filter(visible=True)
    return {
        "tarjetas": {g: tarjetas.filter(grupo=g) for g in Tarjeta.Grupo.values},
        "tarjetas_inicio": tarjetas.filter(grupo=Tarjeta.Grupo.SERVICIOS, mostrar_en_inicio=True),
        "publicaciones": publicaciones,
        "publicaciones_inicio": publicaciones.filter(mostrar_en_inicio=True),
        "consejos": consejos,
        "consejos_inicio": consejos.filter(mostrar_en_inicio=True),
        "galerias": {g: galeria.filter(galeria=g) for g in ImagenGaleria.Galeria.values},
        "preguntas": PreguntaFrecuente.objects.filter(visible=True),
        "destacadas": Destacadas(),
    }


def datos_pagina(slug):
    fila = Pagina.objects.filter(slug=slug).first()
    if fila:
        return fila
    # Sin la fila (base recién creada, antes de cargar el contenido): los textos de siempre.
    datos = dict(PAGINAS[slug])
    datos["og_imagen"] = datos["og_imagen"].split("/v1/", 1)[1]
    datos.pop("robots", None)
    return Pagina(slug=slug, **datos)


def cachear(vista):
    """Guarda la página ya armada (plan D9): una visita en caliente no consulta la base.

    La clave lleva los ajustes que cambian el HTML; las señales de `sitio` vacían la caché al guardar
    o borrar contenido. Solo se guardan las respuestas 200.
    """

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        cache = caches["paginas"]
        clave = f"{int(settings.SITIO_INDEXABLE)}:{settings.SITIO_URL_CANONICA}:{request.path}"
        html = cache.get(clave)
        if html is not None:
            return HttpResponse(html, content_type="text/html; charset=utf-8")
        respuesta = vista(request, *args, **kwargs)
        if respuesta.status_code == 200:
            cache.set(clave, respuesta.content)
        return respuesta

    return envoltura


@require_safe
@cachear
def pagina(request, slug="index"):
    """Una página de la web. El slug sale de una lista cerrada: nunca se arma una plantilla con lo que llega."""
    if slug not in PAGINAS:
        raise Http404("Página inexistente")
    contexto = {
        "pagina": datos_pagina(slug),
        "pagina_robots": ROBOTS.get(slug),
        "url_canonica": url_canonica(slug),
        **contenido(),
    }
    return render(request, f"sitio/paginas/{slug}.html", contexto)


def inicio_html(request):
    return HttpResponseRedirect("/", status=301)


def favicon(request):
    # 302 como en Caddy: si el logo cambia, los navegadores no guardan la redirección vieja.
    return HttpResponseRedirect(FAVICON)


@require_safe
def robots(request):
    if settings.SITIO_INDEXABLE:
        lineas = [
            "User-agent: *",
            f"Disallow: {reverse('portal:login')}",
            f"Disallow: {reverse('bomberil:consultar')}",
            f"Disallow: {reverse('admin:index')}",
            f"Disallow: {reverse('salud')}",
            "",
            f"Sitemap: {settings.SITIO_URL_CANONICA}sitemap.xml",
        ]
    else:
        # Sin dominio propio no se indexa nada (plan §8).
        lineas = ["User-agent: *", "Disallow: /"]
    return HttpResponse("\n".join(lineas) + "\n", content_type="text/plain; charset=utf-8")


@require_safe
def sitemap(request):
    urls = "".join(
        f"  <url><loc>{escape(url_canonica(slug))}</loc><changefreq>{freq}</changefreq>"
        f"<priority>{prioridad}</priority></url>\n"
        for slug, freq, prioridad in SITEMAP
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n"
    )
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


def error_404(request, exception):
    return render(request, "sitio/404.html", status=404)


def error_500(request):
    # Sin contexto de la petición: si falló la base o un procesador de contexto, la página de error
    # no debe volver a fallar por lo mismo.
    return HttpResponse(loader.get_template("sitio/500.html").render(), status=500)
