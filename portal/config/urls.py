import os

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

# La ruta del panel es configurable: los bots escanean /admin/ a diario.
ADMIN_URL = os.getenv("ADMIN_URL", "gestion/").strip("/") + "/"

admin.site.site_header = "Bomberos Restrepo — Panel de gestión"
admin.site.site_title = "Panel de gestión"
admin.site.index_title = "Inicio"
# La navegación va en una barra bajo la cabecera (spec 005, D3), no en la columna de Django.
admin.site.enable_nav_sidebar = False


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
