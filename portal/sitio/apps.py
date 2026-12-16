from django.apps import AppConfig


class SitioConfig(AppConfig):
    """La web pública de la entidad (spec 003): páginas, robots, sitemap y, en la Fase 2, su contenido."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "sitio"
    verbose_name = "Contenido de la web"
