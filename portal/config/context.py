"""Context processors globales."""

from django.conf import settings


def entidad(request):
    """Datos institucionales disponibles en cualquier plantilla como {{ entidad.x }}."""
    return {"entidad": settings.ENTIDAD}
