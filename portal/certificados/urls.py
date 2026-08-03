from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.EntrarView.as_view(), name="login"),
    path("mis-certificados/", views.panel, name="panel"),
    path("certificado/<int:pk>/descargar/", views.descargar, name="descargar"),
    path("cambiar-contrasena/", views.CambiarPasswordView.as_view(), name="password"),
    path("salir/", LogoutView.as_view(), name="logout"),
    path("robots.txt", views.robots, name="robots"),
]
