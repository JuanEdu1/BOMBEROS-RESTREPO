"""Datos de la web disponibles en todas las plantillas."""

from django.conf import settings
from django.db import DatabaseError
from django.utils import timezone


def configuracion():
    """La configuración guardada o, si la tabla aún no existe (antes de migrar), la de siempre."""
    from .models import ConfiguracionSitio

    try:
        return ConfiguracionSitio.cargar()
    except DatabaseError:
        return ConfiguracionSitio(pk=1)


def sitio(request):
    config = configuracion()
    return {
        "config": config,
        "anios_de_servicio": timezone.localdate().year - config.anio_fundacion,
        "sitio_indexable": settings.SITIO_INDEXABLE,
        # Dirección pública con barra final: canonical, og:url, JSON-LD y sitemap (plan D11).
        "sitio_url": settings.SITIO_URL_CANONICA,
    }
