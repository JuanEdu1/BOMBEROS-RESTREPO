"""Cloudinary (plan D7): URLs armadas desde el public_id y subida de imágenes desde el panel.

La subida necesita la variable CLOUDINARY_URL (solo en Railway, nunca en el repositorio). Sin ella el
panel sigue funcionando: se escribe el nombre de una imagen que ya esté en Cloudinary.
"""

import os

from django.conf import settings

NUBE_NOMBRE = "dxpt1bcki"
NUBE = f"https://res.cloudinary.com/{NUBE_NOMBRE}/"
MAX_BYTES = 10 * 1024 * 1024
FORMATOS = "JPG, PNG o WebP"


class ErrorDeSubida(Exception):
    """La imagen no se pudo subir; el mensaje se muestra tal cual en el panel."""


def url(public_id, transformacion, medio="foto", segundo=None):
    """Imagen, o un cuadro del video en .jpg (con `so_N` si se pide un segundo)."""
    if medio == "video":
        if segundo is not None:
            transformacion = f"{transformacion},so_{segundo}"
        return f"{NUBE}video/upload/{transformacion}/v1/{public_id}.jpg"
    return f"{NUBE}image/upload/{transformacion}/v1/{public_id}"


def habilitada():
    return bool(os.environ.get("CLOUDINARY_URL"))


def tipo_de_imagen(cabecera):
    """El formato según los primeros bytes del archivo, no según su nombre: 'jpg', 'png', 'webp' o None."""
    if cabecera.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if cabecera.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if cabecera[:4] == b"RIFF" and cabecera[8:12] == b"WEBP":
        return "webp"
    return None


def subir(archivo):
    """Sube la imagen a la carpeta de contenido y devuelve su public_id."""
    import cloudinary
    import cloudinary.uploader

    if not habilitada():
        raise ErrorDeSubida("La subida de imágenes no está configurada.")
    cloudinary.reset_config()  # vuelve a leer CLOUDINARY_URL del entorno
    if cloudinary.config().cloud_name != NUBE_NOMBRE:
        # Las URLs de la web apuntan a esta cuenta: una imagen subida a otra no se vería.
        raise ErrorDeSubida("La cuenta de Cloudinary configurada no es la de la web.")
    try:
        respuesta = cloudinary.uploader.upload(
            archivo,
            folder=settings.CLOUDINARY_CARPETA,
            resource_type="image",
            use_filename=True,
            unique_filename=True,
            overwrite=False,
        )
    except Exception as error:  # el SDK lanza varios tipos; al editor solo le sirve saber que falló
        raise ErrorDeSubida("Cloudinary no recibió la imagen. Intente de nuevo en un momento.") from error
    return respuesta["public_id"]
