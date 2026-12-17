"""Context processors globales."""

from django.conf import settings


def entidad(request):
    """Datos institucionales en cualquier plantilla del portal como {{ entidad.x }}.

    Salen de la configuración del sitio (spec 003, D12); settings.ENTIDAD queda para el logo y como
    reserva si la tabla todavía no existe.
    """
    from sitio.context_processors import configuracion

    c = configuracion()
    return {
        "entidad": {
            **settings.ENTIDAD,
            "nombre": c.nombre,
            "nombre_legal": c.nombre_legal,
            "nit": c.nit,
            "direccion": f"{c.direccion}, barrio {c.barrio}, Restrepo (Meta)",
            "telefono": c.telefono,
            "telefono_e164": c.telefono_e164,
            "whatsapp": c.whatsapp_url,
            "correo": c.correo,
        }
    }
