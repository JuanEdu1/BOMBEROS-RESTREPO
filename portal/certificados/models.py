"""Certificados de seguridad humana asociados a cada establecimiento.

Una cuenta acumula todos sus certificados: cada año el administrativo sube el
nuevo y el anterior queda como historial. La persona ve la lista completa y
descarga el que necesite.
"""

import unicodedata
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .storage import almacenamiento_privado

# Días antes del vencimiento en los que se avisa al establecimiento.
DIAS_AVISO_VENCIMIENTO = 30


def ruta_certificado(instancia, nombre_archivo):
    """Ruta en disco: carpeta por documento y nombre aleatorio.

    El nombre original no se conserva en la ruta: así, aunque el directorio se
    expusiera por accidente, ningún archivo es adivinable.
    """
    extension = Path(nombre_archivo).suffix.lower()
    if extension not in settings.CERTIFICADO_EXTENSIONES:
        extension = ".pdf"
    documento = getattr(instancia.usuario, "documento", "sin-documento")
    return f"{documento}/{uuid4().hex}{extension}"


def validar_certificado(archivo):
    """Valida extensión y tamaño del archivo subido."""
    extension = Path(archivo.name).suffix.lower()
    if extension not in settings.CERTIFICADO_EXTENSIONES:
        permitidas = ", ".join(settings.CERTIFICADO_EXTENSIONES)
        raise ValidationError(
            f"Formato no admitido ({extension or 'sin extensión'}). "
            f"Suba un archivo {permitidas}."
        )
    maximo = settings.CERTIFICADO_MAX_MB * 1024 * 1024
    if archivo.size and archivo.size > maximo:
        raise ValidationError(
            f"El archivo pesa {archivo.size / 1024 / 1024:.1f} MB y el máximo "
            f"son {settings.CERTIFICADO_MAX_MB} MB."
        )


def _slug_simple(texto, por_defecto="establecimiento"):
    """Slug ASCII para el nombre con el que se descarga el archivo."""
    normalizado = unicodedata.normalize("NFKD", texto or "")
    ascii_texto = normalizado.encode("ascii", "ignore").decode("ascii")
    limpio = "".join(c if c.isalnum() else "-" for c in ascii_texto.lower())
    partes = [p for p in limpio.split("-") if p]
    return "-".join(partes)[:60] or por_defecto


class Certificado(models.Model):
    class Estado(models.TextChoices):
        VIGENTE = "vigente", "Vigente"
        POR_VENCER = "por_vencer", "Por vencer"
        VENCIDO = "vencido", "Vencido"
        SIN_FECHA = "sin_fecha", "Sin fecha de vencimiento"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="certificados",
        verbose_name="establecimiento",
    )
    numero = models.CharField(
        "número o radicado",
        max_length=60,
        blank=True,
        help_text="Consecutivo del certificado, si lo tiene.",
    )
    archivo = models.FileField(
        "archivo del certificado",
        upload_to=ruta_certificado,
        storage=almacenamiento_privado,
        validators=[validar_certificado],
        max_length=255,
        help_text=(
            f"PDF o imagen, máximo {settings.CERTIFICADO_MAX_MB} MB. "
            "No queda publicado: solo lo descarga el establecimiento tras entrar."
        ),
    )
    nombre_archivo = models.CharField(max_length=200, blank=True, editable=False)
    tamano = models.PositiveIntegerField("tamaño", default=0, editable=False)

    fecha_expedicion = models.DateField(
        "fecha de expedición", default=timezone.localdate
    )
    fecha_vencimiento = models.DateField(
        "fecha de vencimiento",
        null=True,
        blank=True,
        help_text="Si se deja vacía se calcula un año después de la expedición.",
    )
    observaciones = models.TextField(
        "observaciones",
        blank=True,
        help_text="Visible para el establecimiento en su panel.",
    )

    creado_en = models.DateTimeField("subido el", auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="certificados_cargados",
        verbose_name="subido por",
        editable=False,
    )

    class Meta:
        verbose_name = "certificado"
        verbose_name_plural = "certificados"
        ordering = ["-fecha_expedicion", "-creado_en"]
        indexes = [models.Index(fields=["usuario", "-fecha_expedicion"])]

    def __str__(self):
        return f"Certificado {self.fecha_expedicion:%Y} · {self.usuario}"

    # -- Guardado -----------------------------------------------------------
    def save(self, *args, **kwargs):
        if self.fecha_expedicion and not self.fecha_vencimiento:
            self.fecha_vencimiento = self.fecha_expedicion + timedelta(days=365)

        archivo_anterior = None
        if self.pk:
            anterior = (
                Certificado.objects.filter(pk=self.pk).values_list("archivo", flat=True).first()
            )
            if anterior and anterior != self.archivo.name:
                archivo_anterior = anterior

        if self.archivo:
            # Mientras el archivo no se ha escrito en disco, `name` sigue siendo
            # el nombre original que envió el navegador: es el momento de anotarlo.
            if not getattr(self.archivo, "_committed", True):
                nombre_subido = getattr(self.archivo, "name", "") or ""
                self.nombre_archivo = Path(nombre_subido).name[:200]
            try:
                self.tamano = self.archivo.size
            except (OSError, ValueError):
                self.tamano = 0

        super().save(*args, **kwargs)

        # El reemplazo deja huérfano el archivo viejo: se borra del disco.
        if archivo_anterior:
            self.archivo.storage.delete(archivo_anterior)

    def delete(self, *args, **kwargs):
        nombre = self.archivo.name if self.archivo else None
        almacen = self.archivo.storage if self.archivo else None
        resultado = super().delete(*args, **kwargs)
        if nombre and almacen:
            almacen.delete(nombre)
        return resultado

    # -- Estado -------------------------------------------------------------
    @property
    def dias_restantes(self):
        if not self.fecha_vencimiento:
            return None
        return (self.fecha_vencimiento - timezone.localdate()).days

    @property
    def esta_vigente(self):
        dias = self.dias_restantes
        return True if dias is None else dias >= 0

    @property
    def estado(self):
        dias = self.dias_restantes
        if dias is None:
            return self.Estado.SIN_FECHA
        if dias < 0:
            return self.Estado.VENCIDO
        if dias <= DIAS_AVISO_VENCIMIENTO:
            return self.Estado.POR_VENCER
        return self.Estado.VIGENTE

    @property
    def estado_texto(self):
        return self.Estado(self.estado).label

    @property
    def extension(self):
        return Path(self.archivo.name).suffix.lower().lstrip(".") if self.archivo else ""

    @property
    def tamano_legible(self):
        if not self.tamano:
            return "—"
        if self.tamano < 1024:
            return "menos de 1 KB"
        if self.tamano < 1024 * 1024:
            return f"{self.tamano / 1024:.0f} KB"
        return f"{self.tamano / 1024 / 1024:.1f} MB"

    @property
    def nombre_descarga(self):
        """Nombre con el que el navegador guarda el archivo."""
        establecimiento = _slug_simple(self.usuario.get_full_name())
        extension = self.extension or "pdf"
        return f"certificado-{establecimiento}-{self.fecha_expedicion:%Y}.{extension}"


class DescargaCertificado(models.Model):
    """Bitácora de descargas: evidencia de entrega para la entidad."""

    certificado = models.ForeignKey(
        Certificado, on_delete=models.CASCADE, related_name="descargas"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="descargas",
        verbose_name="quién descargó",
    )
    momento = models.DateTimeField("fecha y hora", default=timezone.now, db_index=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    navegador = models.CharField("navegador", max_length=250, blank=True)

    class Meta:
        verbose_name = "descarga"
        verbose_name_plural = "descargas"
        ordering = ["-momento"]

    def __str__(self):
        return f"{self.usuario} · {self.momento:%d/%m/%Y %H:%M}"
