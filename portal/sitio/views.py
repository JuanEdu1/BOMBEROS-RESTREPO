from xml.sax.saxutils import escape

from django.conf import settings
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.template import loader
from django.urls import reverse
from django.views.decorators.http import require_safe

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


@require_safe
def pagina(request, slug="index"):
    """Una página de la web. El slug sale de una lista cerrada: nunca se arma una plantilla con lo que llega."""
    datos = PAGINAS.get(slug)
    if datos is None:
        raise Http404("Página inexistente")
    contexto = {"pagina": {"slug": slug, **datos}, "url_canonica": url_canonica(slug)}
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
