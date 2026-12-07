"""Utilidades de cuentas: normalización de documentos y claves dictables."""

import re
import secrets

_NO_ALFANUMERICO = re.compile(r"[^0-9A-Za-z]")

# Alfabeto sin caracteres que se confunden al dictar por teléfono (I/1, O/0).
_ALFABETO_CLAVE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def normalizar_documento(valor):
    """Deja solo letras y dígitos, en mayúscula.

    Así "822.006.554-8", "822006554 8" y "8220065548" son el mismo documento y
    la persona puede escribirlo como lo recuerde.
    """
    if not valor:
        return ""
    return _NO_ALFANUMERICO.sub("", str(valor)).upper()


def sin_digito_verificacion(documento):
    """Devuelve el NIT sin su dígito de verificación, o None si no aplica.

    Un NIT colombiano tiene 9 dígitos + 1 de verificación. Se usa solo como
    segundo intento al iniciar sesión, para que dé igual si el administrativo
    lo grabó con DV y la persona lo escribe sin él (o al revés).
    """
    if documento and documento.isdigit() and len(documento) == 10:
        return documento[:-1]
    return None


def generar_password(grupos=3, largo=4):
    """Clave temporal fácil de dictar: 'K7RM-49TP-XW3D'."""
    return "-".join(
        "".join(secrets.choice(_ALFABETO_CLAVE) for _ in range(largo))
        for _ in range(grupos)
    )


def obtener_ip(request):
    """IP real del visitante detrás del proxy de Railway.

    Se toma la ÚLTIMA entrada de X-Forwarded-For: el proxy añade ahí la IP que
    él mismo observa, así que un cliente no puede falsearla anteponiendo la suya.
    """
    reenviadas = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if reenviadas:
        candidata = reenviadas.split(",")[-1].strip()
        if candidata:
            return candidata
    return request.META.get("REMOTE_ADDR") or None
