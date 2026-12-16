from django.urls import path

from . import views

app_name = "sitio"

urlpatterns = [
    path("", views.pagina, name="inicio"),
    # Las direcciones de la web estática se conservan (plan D2); /index.html pasa a /.
    path("index.html", views.inicio_html),
    path("robots.txt", views.robots, name="robots"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("favicon.ico", views.favicon),
    path("<slug:slug>.html", views.pagina, name="pagina"),
]
