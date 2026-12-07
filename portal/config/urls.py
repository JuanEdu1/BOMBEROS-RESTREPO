import os

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

# La ruta del panel es configurable: los bots escanean /admin/ a diario.
ADMIN_URL = os.getenv("ADMIN_URL", "gestion/").strip("/") + "/"

admin.site.site_header = "Bomberos Restrepo — Gestión de certificados"
admin.site.site_title = "Gestión de certificados"
admin.site.index_title = "Panel administrativo"


def salud(request):
    """Healthcheck de Railway: no toca la base de datos a propósito."""
    return JsonResponse({"estado": "ok"})


urlpatterns = [
    path(ADMIN_URL, admin.site.urls),
    path("salud/", salud, name="salud"),
    # Consulta pública del certificado bomberil por documento (sin cuenta).
    path("consulta/", include("bomberil.urls")),
    path("", include(("certificados.urls", "portal"), namespace="portal")),
]
