"""Certificados bomberiles de personas: cursos y capacitaciones.

A diferencia del certificado de seguridad humana (app `certificados`), aquí no
hay cuentas: el personal sube el certificado con el documento del titular y la
persona lo consulta y descarga escribiendo ese documento (ver views.py).
"""

from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

# Reutilización deliberada de piezas ya probadas del portal (plan.md DT-10).
from certificados.models import DIAS_AVISO_VENCIMIENTO, _slug_simple, validar_certificado
from certificados.storage import almacenamiento_privado
from cuentas.utils import normalizar_documento

from .utils import sumar_meses, validar_firma_archivo

DOCUMENTO_MIN = 5
DOCUMENTO_MAX = 20


def validar_longitud_documento(documento):
    """Longitud del documento ya normalizado (solo letras y dígitos)."""
    if not DOCUMENTO_MIN <= len(documento) <= DOCUMENTO_MAX:
        raise ValidationError(
            f"El número de documento debe tener entre {DOCUMENTO_MIN} y "
            f"{DOCUMENTO_MAX} caracteres, sin contar puntos ni espacios."
        )


def ruta_bomberil(instancia, nombre_archivo):
    """Ruta en disco: `bomberiles/<documento>/<aleatorio>.<ext>`.

    El nombre original no se conserva en la ruta, para que ningún archivo sea
    adivinable. La carpeta `bomberiles` va en minúscula y los documentos
    normalizados en mayúscula, así que no choca con las carpetas de los
    establecimientos, que cuelgan de la misma raíz.
    """
    extension = Path(nombre_archivo).suffix.lower()
    if extension not in settings.CERTIFICADO_EXTENSIONES:
        extension = ".pdf"
    documento = normalizar_documento(instancia.documento) or "sin-documento"
    return f"bomberiles/{documento}/{uuid4().hex}{extension}"


class TipoCertificado(models.Model):
    """Curso o capacitación por el que se expide el certificado."""

    nombre = models.CharField(
        "nombre del curso",
        max_length=120,
        unique=True,
        help_text="Tal como aparece en el certificado. Ej.: «Curso de brigadista nivel básico».",
    )
    vigencia_meses = models.PositiveSmallIntegerField(
        "vigencia en meses",
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text="Déjela vacía si el certificado de este curso no vence.",
    )
    activo = models.BooleanField(
        "activo",
        default=True,
        help_text=(
            "Desmárquelo cuando el curso ya no se dicte: deja de ofrecerse para "
            "certificados nuevos y los existentes lo conservan."
        ),
    )

    class Meta:
        verbose_name = "curso"
        verbose_name_plural = "cursos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    @property
    def vigencia_texto(self):
        if not self.vigencia_meses:
            return "No vence"
        if self.vigencia_meses % 12 == 0:
            anios = self.vigencia_meses // 12
            return f"{anios} año{'s' if anios != 1 else ''}"
        return f"{self.vigencia_meses} mes{'es' if self.vigencia_meses != 1 else ''}"


class CertificadoBomberilQuerySet(models.QuerySet):
    def publicados(self):
        return self.filter(publicado=True)


class CertificadoBomberil(models.Model):
    class TipoDocumento(models.TextChoices):
        CC = "CC", "Cédula de ciudadanía"
        CE = "CE", "Cédula de extranjería"
        TI = "TI", "Tarjeta de identidad"
        PAS = "PAS", "Pasaporte"
        PPT = "PPT", "Permiso por Protección Temporal (PPT)"

    class Estado(models.TextChoices):
        # Mismos valores que certificados.Certificado.Estado: así se reutilizan
        # las clases CSS `etiqueta--*` del portal y `estado--*` del panel.
        VIGENTE = "vigente", "Vigente"
        POR_VENCER = "por_vencer", "Por vencer"
        VENCIDO = "vencido", "Vencido"
        SIN_FECHA = "sin_fecha", "No vence"

    # -- Titular ----------------------------------------------------------------
    tipo_documento = models.CharField(
        "tipo de documento",
        max_length=4,
        choices=TipoDocumento.choices,
        default=TipoDocumento.CC,
    )
    documento = models.CharField(
        "número de documento",
        max_length=DOCUMENTO_MAX,
        db_index=True,
        help_text="Con o sin puntos: se guarda solo con números y letras.",
    )
    nombre_titular = models.CharField(
        "nombre del titular",
        max_length=160,
        help_text="Tal como figura en el certificado.",
    )

    # -- Certificado ------------------------------------------------------------
    tipo = models.ForeignKey(
        TipoCertificado,
        on_delete=models.PROTECT,
        related_name="certificados",
        verbose_name="curso",
    )
    numero = models.CharField(
        "número del certificado",
        max_length=60,
        blank=True,
        help_text="Consecutivo del certificado, si lo tiene.",
    )
    archivo = models.FileField(
        "archivo del certificado",
        upload_to=ruta_bomberil,
        storage=almacenamiento_privado,
        validators=[validar_certificado, validar_firma_archivo],
        max_length=255,
        help_text=(
            f"PDF o imagen (JPG o PNG), máximo {settings.CERTIFICADO_MAX_MB} MB. "
            "No queda publicado en ninguna dirección: solo lo descarga quien "
            "consulta con el documento del titular."
        ),
    )
    nombre_archivo = models.CharField(max_length=200, blank=True, editable=False)
    tamano = models.PositiveIntegerField("tamaño", default=0, editable=False)

    fecha_expedicion = models.DateField("fecha de expedición", default=timezone.localdate)
    fecha_vencimiento = models.DateField(
        "fecha de vencimiento",
        null=True,
        blank=True,
        help_text=(
            "Si se deja vacía se calcula con la vigencia del curso; si el curso no "
            "tiene vigencia, el certificado no vence. Si cambia la fecha de "
            "expedición, borre esta para que se vuelva a calcular."
        ),
    )
    observaciones = models.TextField(
        "observaciones",
        blank=True,
        help_text="Las ve el titular al consultar. No escriba datos de contacto.",
    )

    # -- Publicación -----------------------------------------------------------
    publicado = models.BooleanField(
        "publicado en la consulta",
        default=True,
        help_text="Si lo desmarca, deja de aparecer en la consulta pero se conserva aquí.",
    )
    autorizacion_titular = models.BooleanField(
        "el titular autorizó la consulta en línea",
        default=False,
        help_text=(
            "Confirme que la persona autorizó por escrito (por ejemplo, en el "
            "formato de inscripción) que su certificado se consulte en la página. "
            "Ley 1581 de 2012."
        ),
    )

    # -- Registro --------------------------------------------------------------
    creado_en = models.DateTimeField("subido el", auto_now_add=True)
    actualizado_en = models.DateTimeField("actualizado el", auto_now=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="certificados_bomberiles_cargados",
        verbose_name="subido por",
        editable=False,
    )

    objects = CertificadoBomberilQuerySet.as_manager()

    class Meta:
        verbose_name = "certificado bomberil"
        verbose_name_plural = "certificados bomberiles"
        ordering = ["-fecha_expedicion", "-creado_en"]
        indexes = [models.Index(fields=["documento", "-fecha_expedicion"])]
        constraints = [
            models.UniqueConstraint(
                fields=["documento", "tipo", "fecha_expedicion"],
                name="bomberil_unico_por_curso_y_fecha",
                violation_error_message=(
                    "Ya hay un certificado de este curso para este documento con la "
                    "misma fecha de expedición. Ábralo y reemplace el archivo en vez "
                    "de crear otro."
                ),
            )
        ]

    def __str__(self):
        return f"{self.nombre_titular} · {self.tipo} · {self.fecha_expedicion:%Y}"

    # -- Validación y guardado -------------------------------------------------
    def clean(self):
        super().clean()
        self.documento = normalizar_documento(self.documento)
        try:
            validar_longitud_documento(self.documento)
        except ValidationError as error:
            raise ValidationError({"documento": error.messages}) from error

    def save(self, *args, **kwargs):
        self.documento = normalizar_documento(self.documento)

        if self.fecha_expedicion and not self.fecha_vencimiento and self.tipo_id:
            meses = self.tipo.vigencia_meses
            if meses:
                self.fecha_vencimiento = sumar_meses(self.fecha_expedicion, meses)

        # Desde aquí, mismo manejo del archivo que certificados.Certificado.save
        # (cubierto también por sus pruebas).
        archivo_anterior = None
        if self.pk:
            anterior = (
                CertificadoBomberil.objects.filter(pk=self.pk)
                .values_list("archivo", flat=True)
                .first()
            )
            if anterior and anterior != self.archivo.name:
                archivo_anterior = anterior

        if self.archivo:
            # Mientras el archivo no se ha escrito en disco, `name` sigue siendo
            # el nombre original que envió el navegador: es el momento de anotarlo.
            if not getattr(self.archivo, "_committed", True):
                self.nombre_archivo = Path(getattr(self.archivo, "name", "") or "").name[:200]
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

    # -- Estado y presentación -------------------------------------------------
    @property
    def dias_restantes(self):
        if not self.fecha_vencimiento:
            return None
        return (self.fecha_vencimiento - timezone.localdate()).days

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
        titular = _slug_simple(self.nombre_titular, por_defecto="titular")
        extension = self.extension or "pdf"
        return f"certificado-bomberil-{titular}-{self.fecha_expedicion:%Y}.{extension}"


class ConsultaBomberil(models.Model):
    """Registro de cada consulta pública y base del freno por conexión.

    Cuenta también las consultas con resultados, porque recorrer cédulas ajenas
    también acierta. Va en base de datos y no en caché porque cada worker de
    gunicorn tendría su propio contador.
    """

    documento = models.CharField("documento consultado", max_length=DOCUMENTO_MAX, blank=True, db_index=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    momento = models.DateTimeField("fecha y hora", default=timezone.now, db_index=True)
    resultados = models.PositiveSmallIntegerField("resultados", default=0)
    trampa = models.BooleanField(
        "bot detectado",
        default=False,
        help_text="El formulario llegó con el campo invisible lleno: no se buscó nada.",
    )

    class Meta:
        verbose_name = "consulta"
        verbose_name_plural = "consultas"
        ordering = ["-momento"]
        indexes = [models.Index(fields=["ip", "momento"])]

    def __str__(self):
        return f"{self.documento or '—'} · {self.momento:%d/%m/%Y %H:%M}"

    @classmethod
    def excedido(cls, ip):
        """¿Esta conexión ya agotó las consultas de la ventana? Sin IP no se limita."""
        if not ip:
            return False
        desde = timezone.now() - timedelta(minutes=settings.BOMBERIL_VENTANA_MINUTOS)
        return (
            cls.objects.filter(ip=ip, momento__gte=desde).count()
            >= settings.BOMBERIL_MAX_CONSULTAS
        )

    @classmethod
    def registrar(cls, documento, ip, resultados, trampa=False):
        cls.objects.create(
            documento=(documento or "")[:DOCUMENTO_MAX],
            ip=ip,
            resultados=min(resultados, 32767),
            trampa=trampa,
        )
        # Limpieza oportunista: son datos personales y no se guardan para siempre.
        limite = timezone.now() - timedelta(days=settings.BOMBERIL_RETENCION_DIAS)
        cls.objects.filter(momento__lt=limite).delete()


class DescargaBomberil(models.Model):
    """Bitácora de descargas del público: evidencia de entrega para la entidad."""

    certificado = models.ForeignKey(
        CertificadoBomberil, on_delete=models.CASCADE, related_name="descargas"
    )
    momento = models.DateTimeField("fecha y hora", default=timezone.now, db_index=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    navegador = models.CharField("navegador", max_length=250, blank=True)

    class Meta:
        verbose_name = "descarga"
        verbose_name_plural = "descargas"
        ordering = ["-momento"]

    def __str__(self):
        return f"{self.certificado} · {self.momento:%d/%m/%Y %H:%M}"
