from django.urls import path

from . import views

app_name = "bomberil"

urlpatterns = [
    path("", views.consultar, name="consultar"),
    path("resultados/", views.resultados, name="resultados"),
    path("certificado/<int:pk>/descargar/", views.descargar, name="descargar"),
    path("nueva/", views.nueva_consulta, name="nueva"),
]
