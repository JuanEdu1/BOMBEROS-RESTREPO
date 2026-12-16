"""Datos de la web disponibles en todas las plantillas."""

from django.conf import settings


def sitio(request):
    return {
        "sitio_indexable": settings.SITIO_INDEXABLE,
        # Dirección pública con barra final: canonical, og:url, JSON-LD y sitemap (plan D11).
        "sitio_url": settings.SITIO_URL_CANONICA,
    }
