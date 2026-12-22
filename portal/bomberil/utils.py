"""Utilidades del certificado bomberil: fechas, archivos y sesión de consulta."""

import calendar
import time
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

# ---------------------------------------------------------------------------
# Fechas
# ---------------------------------------------------------------------------


def sumar_meses(fecha: date, meses: int) -> date:
    """Suma meses de calendario respetando el fin de mes.

    31 de enero + 1 mes = 28 (o 29) de febrero, no 3 de marzo.
    """
    total = fecha.month - 1 + meses
    anio = fecha.year + total // 12
    mes = total % 12 + 1
    dia = min(fecha.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)


# ---------------------------------------------------------------------------
# Archivos
# ---------------------------------------------------------------------------

# Primeros bytes que debe tener cada formato admitido.
_FIRMAS = {
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
}
# Los lectores de PDF aceptan basura antes de la cabecera dentro del primer
# kilobyte, y algunos programas de escaneo la dejan: se busca en ese rango.
_FIRMA_PDF = b"%PDF-"
_BYTES_A_LEER = 1024


def validar_firma_archivo(archivo):
    """Comprueba que el contenido corresponde a la extensión.

    Evita guardar, por ejemplo, una página web renombrada a «.pdf». La descarga
    como adjunto con `nosniff` es la segunda barrera.
    """
    # Un archivo ya guardado se validó al subirlo: no se vuelve a abrir del
    # disco cada vez que se edita otro campo del certificado.
    if getattr(archivo, "_committed", False):
        return

    extension = Path(archivo.name or "").suffix.lower()
    if extension != ".pdf" and extension not in _FIRMAS:
        return  # validar_certificado ya rechaza la extensión

    try:
        archivo.seek(0)
        cabecera = archivo.read(_BYTES_A_LEER) or b""
    finally:
        archivo.seek(0)

    if extension == ".pdf":
        valido = _FIRMA_PDF in cabecera
    else:
        valido = cabecera.startswith(_FIRMAS[extension])

    if not valido:
        raise ValidationError(
            f"El contenido del archivo no corresponde a un {extension.lstrip('.').upper()}. "
            "Ábralo en su computador para comprobar que es el certificado y vuelva a "
            "guardarlo desde el programa original."
        )


# ---------------------------------------------------------------------------
# Sesión de consulta
#
# No hay cuentas: los ids que devolvió la consulta se guardan en la sesión
# anónima del navegador durante unos minutos, y la descarga solo se permite
# para esos ids. Así nadie descarga un certificado cambiando el número de la
# dirección, y un enlace compartido no sirve en otro navegador.
# ---------------------------------------------------------------------------

CLAVE_SESION = "bomberil"


def _ahora():
    return int(time.time())


def guardar_consulta(request, ids, consultado, clave_id=None):
    request.session[CLAVE_SESION] = {
        "ids": [int(pk) for pk in ids],
        # Solo para repetirle a quien consultó el número que escribió.
        "consultado": consultado,
        # Clave dinámica con la que se abrió la consulta (spec 006): la descarga
        # la anota como evidencia de entrega.
        "clave": clave_id,
        "vence": _ahora() + settings.BOMBERIL_RESULTADOS_MINUTOS * 60,
    }


def leer_consulta(request):
    """La consulta vigente ({ids, consultado, vence}) o None. Borra la caducada."""
    datos = request.session.get(CLAVE_SESION)
    if not isinstance(datos, dict):
        return None
    if datos.get("vence", 0) <= _ahora():
        limpiar_consulta(request)
        return None
    return datos


def limpiar_consulta(request):
    request.session.pop(CLAVE_SESION, None)


# ---------------------------------------------------------------------------
# WhatsApp de las solicitudes (spec 004)
# ---------------------------------------------------------------------------

_MENSAJE_WHATSAPP_INVALIDO = (
    "Escriba su número de celular de 10 dígitos, por ejemplo 310 123 4567. "
    "Si es de otro país, empiece por + y el código del país."
)


def normalizar_whatsapp(valor):
    """Deja el número como lo pide wa.me: solo dígitos y con código de país.

    Acepta un celular colombiano de 10 dígitos (con o sin 57 o +57 delante) o un
    número internacional que empiece por «+». Lanza ValidationError si no sirve.
    """
    texto = str(valor or "").strip()
    internacional = texto.startswith("+") or texto.startswith("00")
    digitos = "".join(c for c in texto if c.isdigit())
    if texto.startswith("00"):
        digitos = digitos[2:]

    if not internacional and len(digitos) == 10 and digitos.startswith("3"):
        return "57" + digitos
    if len(digitos) == 12 and digitos.startswith("573"):
        return digitos
    if internacional and not digitos.startswith("57") and 8 <= len(digitos) <= 15:
        return digitos
    raise ValidationError(_MENSAJE_WHATSAPP_INVALIDO)


def whatsapp_legible(digitos):
    """«573101234567» → «+57 310 123 4567». Otros países: «+» y los dígitos."""
    if len(digitos or "") == 12 and digitos.startswith("57"):
        return f"+57 {digitos[2:5]} {digitos[5:8]} {digitos[8:]}"
    return f"+{digitos}" if digitos else ""
