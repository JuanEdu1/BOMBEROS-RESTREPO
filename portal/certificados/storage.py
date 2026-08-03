"""Almacenamiento privado de los certificados.

Los archivos viven en `settings.CERTIFICADOS_ROOT` (un volumen persistente en
producción), FUERA de STATIC_ROOT y de MEDIA_ROOT. No hay ninguna URL que los
sirva: la única salida es `certificados.views.descargar`, que comprueba la
sesión antes de entregar el archivo.
"""

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.functional import cached_property


class AlmacenamientoPrivado(FileSystemStorage):
    def __init__(self, **kwargs):
        # location=None deja que la ruta se resuelva tarde, leyendo el ajuste
        # al usarla y no al importar el módulo.
        kwargs.setdefault("location", None)
        super().__init__(**kwargs)

    @cached_property
    def base_location(self):
        return self._value_or_setting(self._location, settings.CERTIFICADOS_ROOT)

    def url(self, name):
        # Barrera explícita: si algún día una plantilla hiciera {{ obj.archivo.url }},
        # el error salta en desarrollo en vez de publicar el certificado.
        raise ValueError(
            "Los certificados no se sirven por URL directa. "
            "Use la vista portal:descargar, que valida la sesión."
        )

    def _clear_cached_properties(self, setting, **kwargs):
        # FileSystemStorage ya se suscribió a setting_changed; aquí solo se añade
        # el ajuste propio para que los tests puedan usar override_settings.
        super()._clear_cached_properties(setting, **kwargs)
        if setting == "CERTIFICADOS_ROOT":
            self.__dict__.pop("base_location", None)
            self.__dict__.pop("location", None)


def almacenamiento_privado():
    """Callable para `FileField(storage=...)`: mantiene limpias las migraciones."""
    return AlmacenamientoPrivado()
