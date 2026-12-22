import os

from django.contrib import admin
from django.http import HttpResponsePermanentRedirect, JsonResponse
from django.urls import include, path, reverse
from django.views.generic import RedirectView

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


def salir_viejo(request):
    # 308 y no 301: «salir» se envía por POST y un 301 lo convertiría en GET.
    return HttpResponsePermanentRedirect(reverse("portal:logout"), status=308)


def antiguo(nombre):
    """Redirección permanente desde una ruta del portal anterior a /certificados/ (spec 003, D3)."""
    return RedirectView.as_view(pattern_name=nombre, permanent=True, query_string=True)


urlpatterns = [
    path(ADMIN_URL, admin.site.urls),
    path("salud/", salud, name="salud"),
    # Consulta pública del certificado bomberil por documento (sin cuenta).
    path("consulta/", include("bomberil.urls")),
    # Portal de establecimientos (PA-1). Hasta la spec 003 vivía en la raíz.
    path("certificados/", include(("certificados.urls", "portal"), namespace="portal")),
    path("mis-certificados/", antiguo("portal:panel")),
    path("certificado/<int:pk>/descargar/", antiguo("portal:descargar")),
    path("cambiar-contrasena/", antiguo("portal:password")),
    path("salir/", salir_viejo),
    # La web pública ocupa la raíz: /, /servicios.html, robots.txt, sitemap.xml…
    path("", include("sitio.urls")),
]

handler404 = "sitio.views.error_404"
handler500 = "sitio.views.error_500"
