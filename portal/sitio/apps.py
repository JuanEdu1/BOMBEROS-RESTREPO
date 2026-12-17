from django.apps import AppConfig


class SitioConfig(AppConfig):
    """La web pública de la entidad (spec 003): páginas, robots, sitemap y su contenido editable."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "sitio"
    verbose_name = "Contenido de la web"

    def ready(self):
        from . import signals

        signals.conectar(self.get_models())
