"""Modelo de usuario del portal.

Un usuario = un establecimiento. La cuenta se reutiliza año tras año: el
administrativo le sube el certificado nuevo al mismo perfil y el historial
queda completo (ver certificados/models.py).

El identificador de acceso es el documento (NIT o cédula), no un nombre de
usuario inventado: es lo que el establecimiento ya conoce y evita duplicados.
"""

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MinLengthValidator
from django.db import models
from django.utils import timezone

from .utils import normalizar_documento


class UsuarioManager(BaseUserManager):
    """Alta de cuentas normalizando siempre el documento."""

    use_in_migrations = True

    def _crear(self, documento, password, **extra):
        documento = normalizar_documento(documento)
        if not documento:
            raise ValueError("El documento es obligatorio.")
        usuario = self.model(documento=documento, **extra)
        if password:
            usuario.set_password(password)
        else:
            usuario.set_unusable_password()
        usuario.full_clean(exclude=["password", "last_login"], validate_unique=False)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, documento, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._crear(documento, password, **extra)

    def create_superuser(self, documento, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("es_administrativo", True)
        if not extra["is_staff"] or not extra["is_superuser"]:
            raise ValueError("Un superusuario debe tener is_staff e is_superuser.")
        return self._crear(documento, password, **extra)

    def establecimientos(self):
        return self.filter(es_administrativo=False)


class Usuario(AbstractBaseUser, PermissionsMixin):
    class TipoDocumento(models.TextChoices):
        NIT = "NIT", "NIT"
        CC = "CC", "Cédula de ciudadanía"
        CE = "CE", "Cédula de extranjería"
        PAS = "PAS", "Pasaporte"

    documento = models.CharField(
        "documento",
        max_length=20,
        unique=True,
        validators=[MinLengthValidator(4)],
        help_text=(
            "NIT o cédula, sin puntos ni guiones. Es lo que la persona escribe "
            "para entrar. Se normaliza solo: «822.006.554-8» se guarda «8220065548»."
        ),
    )
    tipo_documento = models.CharField(
        "tipo de documento",
        max_length=4,
        choices=TipoDocumento.choices,
        default=TipoDocumento.NIT,
    )
    establecimiento = models.CharField(
        "establecimiento",
        max_length=160,
        blank=True,
        help_text="Razón social o nombre comercial del negocio.",
    )
    responsable = models.CharField(
        "persona responsable",
        max_length=160,
        blank=True,
        help_text="Quién recibe el certificado (propietario o administrador).",
    )
    direccion = models.CharField("dirección", max_length=200, blank=True)
    telefono = models.CharField("teléfono", max_length=40, blank=True)
    email = models.EmailField("correo", blank=True)
    notas = models.TextField(
        "notas internas",
        blank=True,
        help_text="Solo visible para el personal administrativo.",
    )

    es_administrativo = models.BooleanField(
        "es personal administrativo",
        default=False,
        help_text="Marcar solo para el personal de bomberos que gestiona el portal.",
    )
    debe_cambiar_password = models.BooleanField(
        "debe cambiar la contraseña",
        default=True,
        help_text="Se marca al crear la cuenta o al restablecer la clave.",
    )

    is_active = models.BooleanField(
        "activo",
        default=True,
        help_text="Desmarcar para bloquear el acceso sin borrar el historial.",
    )
    is_staff = models.BooleanField("puede entrar al panel", default=False)
    date_joined = models.DateTimeField("creado el", default=timezone.now)

    objects = UsuarioManager()

    USERNAME_FIELD = "documento"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "cuenta"
        verbose_name_plural = "cuentas"
        ordering = ["establecimiento", "documento"]

    def __str__(self):
        if self.establecimiento:
            return f"{self.establecimiento} ({self.documento})"
        return self.documento

    def save(self, *args, **kwargs):
        self.documento = normalizar_documento(self.documento)
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        self.documento = normalizar_documento(self.documento)

    def get_full_name(self):
        return self.establecimiento or self.responsable or self.documento

    def get_short_name(self):
        return self.establecimiento or self.documento

    @property
    def nombre_visible(self):
        return self.get_full_name()

    @property
    def certificado_vigente(self):
        """El certificado más reciente que todavía no se ha vencido."""
        for certificado in self.certificados.all():
            if certificado.esta_vigente:
                return certificado
        return None


class IntentoFallido(models.Model):
    """Registro de intentos de acceso fallidos, para frenar la fuerza bruta.

    Va en base de datos y no en caché porque con varios workers de gunicorn la
    caché local de cada proceso no compartiría el contador.
    """

    documento = models.CharField(max_length=20, db_index=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    momento = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        verbose_name = "intento fallido"
        verbose_name_plural = "intentos fallidos"
        ordering = ["-momento"]

    def __str__(self):
        return f"{self.documento} · {self.momento:%d/%m/%Y %H:%M}"

    @classmethod
    def _desde(cls):
        return timezone.now() - timedelta(minutes=settings.LOGIN_VENTANA_MINUTOS)

    @classmethod
    def bloqueado(cls, documento, ip):
        """¿Se agotaron los intentos para este documento o esta IP?"""
        desde = cls._desde()
        consulta = models.Q(documento=documento)
        if ip:
            consulta |= models.Q(ip=ip)
        return (
            cls.objects.filter(consulta, momento__gte=desde).count()
            >= settings.LOGIN_MAX_INTENTOS
        )

    @classmethod
    def registrar(cls, documento, ip):
        cls.objects.create(documento=documento or "", ip=ip)
        # Limpieza oportunista: sin esto la tabla crece sin control.
        cls.objects.filter(momento__lt=cls._desde()).delete()

    @classmethod
    def limpiar(cls, documento, ip):
        """Tras un acceso correcto se borra el contador."""
        consulta = models.Q(documento=documento)
        if ip:
            consulta |= models.Q(ip=ip)
        cls.objects.filter(consulta).delete()
