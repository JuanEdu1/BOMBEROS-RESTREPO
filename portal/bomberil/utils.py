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


def guardar_consulta(request, ids, consultado):
    request.session[CLAVE_SESION] = {
        "ids": [int(pk) for pk in ids],
        # Solo para repetirle a quien consultó el número que escribió.
        "consultado": consultado,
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
