"""
Configuración de Django — Portal de certificados de Bomberos Restrepo.

Un solo módulo con interruptores por variable de entorno: en desarrollo basta
con `DEBUG=1`; en producción (Railway) todo lo sensible llega por entorno.
"""

import os
import time
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def env_bool(nombre, por_defecto=False):
    valor = os.getenv(nombre)
    if valor is None:
        return por_defecto
    return valor.strip().lower() in {"1", "true", "yes", "on", "si", "sí"}


def env_list(nombre):
    return [x.strip() for x in os.getenv(nombre, "").split(",") if x.strip()]


DEBUG = env_bool("DEBUG", False)

SECRET_KEY = os.getenv("SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        # Clave fija de desarrollo: nunca sale de una máquina local.
        SECRET_KEY = "django-insecure-desarrollo-bomberos-restrepo-portal"
    else:
        raise RuntimeError(
            "Falta la variable de entorno SECRET_KEY. Generar una con:\n"
            "  python -c \"import secrets; print(secrets.token_urlsafe(64))\""
        )

# ---------------------------------------------------------------------------
# Hosts y orígenes de confianza
# ---------------------------------------------------------------------------
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = [
    o if "://" in o else f"https://{o}" for o in env_list("CSRF_TRUSTED_ORIGINS")
]

# Railway publica el dominio del servicio en esta variable; se añade solo.
_dominio_railway = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
if _dominio_railway:
    ALLOWED_HOSTS.append(_dominio_railway)
    CSRF_TRUSTED_ORIGINS.append(f"https://{_dominio_railway}")

if DEBUG and not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

if not DEBUG and not ALLOWED_HOSTS:
    raise RuntimeError(
        "Falta ALLOWED_HOSTS (lista separada por comas con el dominio del portal)."
    )

# ---------------------------------------------------------------------------
# Aplicaciones
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "cuentas.apps.CuentasConfig",
    "certificados.apps.CertificadosConfig",
    "bomberil.apps.BomberilConfig",
    "sitio.apps.SitioConfig",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # En desarrollo los estáticos los sirve runserver: incluir WhiteNoise aquí
    # solo avisaría de que falta STATIC_ROOT (se genera al construir la imagen).
    *([] if DEBUG else ["whitenoise.middleware.WhiteNoiseMiddleware"]),
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "sitio.middleware.PermissionsPolicyMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "config.context.entidad",
                "sitio.context_processors.sitio",
            ],
        },
    },
]

# ---------------------------------------------------------------------------
# Datos persistentes (base de datos y archivos de certificados)
#
# En Railway se monta un volumen en /data; en local se usa portal/.data.
# Los PDF NUNCA se sirven por URL directa: viven fuera de STATIC/MEDIA y solo
# salen por la vista de descarga, que valida la sesión (ver certificados/views.py).
# ---------------------------------------------------------------------------
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / ".data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

CERTIFICADOS_ROOT = DATA_DIR / "certificados"
CERTIFICADOS_ROOT.mkdir(parents=True, exist_ok=True)

# Tamaño máximo aceptado para un certificado (MB).
CERTIFICADO_MAX_MB = int(os.getenv("CERTIFICADO_MAX_MB", "15"))
CERTIFICADO_EXTENSIONES = [".pdf", ".jpg", ".jpeg", ".png"]

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{DATA_DIR / 'portal.sqlite3'}",
        conn_max_age=600,
        conn_health_checks=True,
    )
}
if DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3":
    # WAL: los visitantes leen mientras alguien guarda en el panel. IMMEDIATE: la escritura toma el
    # turno al empezar y no a mitad de camino, así se evitan los «database is locked» (plan D10).
    DATABASES["default"]["OPTIONS"] = {
        "transaction_mode": "IMMEDIATE",
        "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
    }

AUTH_USER_MODEL = "cuentas.Usuario"
AUTHENTICATION_BACKENDS = ["cuentas.backends.DocumentoBackend"]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Bloqueo por intentos fallidos (ver cuentas/models.py IntentoFallido).
LOGIN_MAX_INTENTOS = int(os.getenv("LOGIN_MAX_INTENTOS", "8"))
LOGIN_VENTANA_MINUTOS = int(os.getenv("LOGIN_VENTANA_MINUTOS", "15"))

# Consulta pública del certificado bomberil por documento (ver bomberil/).
# Freno por IP: consultas permitidas dentro de la ventana. Es más alto que el
# del login porque los empleados de una empresa pueden consultar desde la
# misma conexión.
BOMBERIL_MAX_CONSULTAS = int(os.getenv("BOMBERIL_MAX_CONSULTAS", "20"))
BOMBERIL_VENTANA_MINUTOS = int(os.getenv("BOMBERIL_VENTANA_MINUTOS", "15"))
# Minutos durante los que los resultados de una consulta siguen descargables.
BOMBERIL_RESULTADOS_MINUTOS = int(os.getenv("BOMBERIL_RESULTADOS_MINUTOS", "15"))
# Días que se guarda el registro de consultas (son datos personales).
BOMBERIL_RETENCION_DIAS = int(os.getenv("BOMBERIL_RETENCION_DIAS", "90"))

# Solicitudes del certificado bomberil (spec 004).
# Freno por conexión: solicitudes guardadas dentro de la ventana.
BOMBERIL_MAX_SOLICITUDES = int(os.getenv("BOMBERIL_MAX_SOLICITUDES", "5"))
BOMBERIL_SOLICITUDES_VENTANA_MINUTOS = int(os.getenv("BOMBERIL_SOLICITUDES_VENTANA_MINUTOS", "60"))
# Días que se guardan las solicitudes ya cerradas (son datos personales).
BOMBERIL_SOLICITUDES_RETENCION_DIAS = int(os.getenv("BOMBERIL_SOLICITUDES_RETENCION_DIAS", "180"))

# Clave dinámica de descarga (spec 006): horas que sirve y fallos que aguanta.
BOMBERIL_CLAVE_HORAS = int(os.getenv("BOMBERIL_CLAVE_HORAS", "72"))
BOMBERIL_CLAVE_INTENTOS = int(os.getenv("BOMBERIL_CLAVE_INTENTOS", "5"))

LOGIN_URL = "portal:login"
LOGIN_REDIRECT_URL = "portal:panel"
LOGOUT_REDIRECT_URL = "portal:login"

# ---------------------------------------------------------------------------
# Localización
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Archivos estáticos (WhiteNoise)
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        # El backend con manifiesto exige haber ejecutado collectstatic: en
        # desarrollo y en los tests se usa el simple, que no lo necesita.
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Subidas: pasar siempre por disco temporal en vez de memoria para archivos grandes.
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = (CERTIFICADO_MAX_MB + 5) * 1024 * 1024

# ---------------------------------------------------------------------------
# Seguridad
# ---------------------------------------------------------------------------
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 8  # 8 horas
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
CSRF_COOKIE_SAMESITE = "Lax"

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

if not DEBUG:
    # Railway termina TLS en el borde y reenvía por HTTP: sin esto Django
    # creería que la petición es insegura y entraría en bucle de redirección.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    # El healthcheck de Railway llega por HTTP interno: si lo redirigiéramos a
    # HTTPS respondería 301 y el despliegue se marcaría como caído.
    SECURE_REDIRECT_EXEMPT = [r"^salud/$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# ---------------------------------------------------------------------------
# Datos de la entidad (se inyectan en todas las plantillas)
# ---------------------------------------------------------------------------
ENTIDAD = {
    "nombre": "Cuerpo de Bomberos Voluntarios de Restrepo",
    "nombre_legal": "Cuerpo de Bomberos Voluntarios Restrepo Meta",
    "nit": "822006554-8",
    "direccion": "Calle 10 #2A, barrio La Plazuela, Restrepo (Meta)",
    "telefono": "310 399 7890",
    "telefono_e164": "+573103997890",
    "whatsapp": "https://wa.me/573103997890",
    "correo": "bomberosrestrepo@hotmail.es",
    "logo": (
        "https://res.cloudinary.com/dxpt1bcki/image/upload/f_auto,q_auto,w_160/v1/"
        "bomberos-restrepo/loogo-bomberos-sin-fondo"
    ),
}

# ---------------------------------------------------------------------------
# Web pública (app sitio, spec 003)
# ---------------------------------------------------------------------------
# Mientras no haya dominio propio la web no se indexa: noindex y robots.txt con
# «Disallow: /». Al conectar el dominio, SITIO_INDEXABLE=1 (plan D11).
SITIO_INDEXABLE = env_bool("SITIO_INDEXABLE", False)
# Dirección pública para canonical, og:url, JSON-LD y sitemap.
SITIO_URL_CANONICA = os.getenv("SITIO_URL_CANONICA", "https://bomberosrestrepo.org/").rstrip("/") + "/"

# Las páginas de la web se guardan ya armadas en disco (los dos procesos de gunicorn comparten la
# carpeta) y se vacían al guardar contenido en el panel (plan D9). La versión del despliegue va en
# la clave: tras desplegar, ninguna página guardada apunta a un CSS que ya no existe. Con DEBUG no
# se guarda nada, para ver al instante los cambios de plantilla.
CACHES = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"},
    "paginas": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": DATA_DIR / "cache" / "paginas",
        "TIMEOUT": 3600,
        "KEY_PREFIX": os.getenv("RAILWAY_DEPLOYMENT_ID") or f"arranque-{int(time.time())}",
    },
}
if DEBUG:
    CACHES["paginas"] = {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}

# La subida de imágenes del panel usa CLOUDINARY_URL (solo en Railway); sin ella se desactiva.
CLOUDINARY_CARPETA = "bomberos-restrepo/contenido"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "portal": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}
