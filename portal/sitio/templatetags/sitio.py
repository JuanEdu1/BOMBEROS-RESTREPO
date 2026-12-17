"""Etiquetas de la web pública: iconos, imágenes de Cloudinary y texto del editor."""

import re

from django import template
from django.utils.html import conditional_escape, format_html
from django.utils.safestring import mark_safe

from ..cloudinary import url as url_cloudinary
from ..iconos import ICONOS

register = template.Library()


@register.simple_tag
def icono(nombre, tam=26):
    """El SVG del catálogo con el tamaño pedido. Un nombre desconocido no rompe la página."""
    datos = ICONOS.get(nombre)
    if not datos:
        return ""
    svg = datos[1].replace("<svg ", f'<svg width="{int(tam)}" height="{int(tam)}" ', 1)
    return mark_safe(svg)


@register.simple_tag
def cld(public_id, transformacion, medio="foto", segundo=None):
    return url_cloudinary(public_id, transformacion, medio, segundo)


_NEGRITA = re.compile(r"\*\*(.+?)\*\*")
_SUBINDICE = re.compile(r"_\{(.+?)\}")
_EMERGENCIA = re.compile(r"\b(119|123)\b")


@register.simple_tag(takes_context=True)
def texto_simple(context, texto, emergencias=False):
    """Texto del editor, escapado siempre (D8). Solo convierte:

    - **negrita** → <strong>, _{2} → <sub>, saltos de línea → <br>;
    - {whatsapp} → enlace al WhatsApp de la configuración con el teléfono visible;
    - con emergencias=True, 119 y 123 → enlaces para llamar.
    """
    html = str(conditional_escape(texto or ""))
    html = _NEGRITA.sub(r"<strong>\1</strong>", html)
    html = _SUBINDICE.sub(r"<sub>\1</sub>", html)
    if emergencias:
        html = _EMERGENCIA.sub(r'<a href="tel:\1">\1</a>', html)
    if "{whatsapp}" in html:
        config = context.get("config")
        enlace = format_html(
            '<a href="{}" target="_blank" rel="noopener">{}</a>', config.whatsapp_url, config.telefono
        )
        html = html.replace("{whatsapp}", enlace)
    return mark_safe(html.replace("\n", "<br>"))


@register.simple_tag
def retraso(indice, columnas, paso=40):
    """data-reveal-delay de una tarjeta según su columna: 0, 40, 80… (vacío en la primera)."""
    valor = (int(indice) % int(columnas)) * int(paso)
    return format_html(' data-reveal-delay="{}"', valor) if valor else ""


@register.simple_tag(takes_context=True)
def whatsapp(context, mensaje=""):
    """Enlace a WhatsApp con el número de la configuración y, si se da, un mensaje listo."""
    config = context.get("config")
    return config.whatsapp_con(mensaje) if mensaje else config.whatsapp_url


@register.simple_tag(takes_context=True)
def jsonld_preguntas(context, preguntas):
    """JSON-LD FAQPage con el mismo texto que se ve en la página (sin marcas)."""
    import json

    config = context.get("config")

    def plano(texto):
        texto = _NEGRITA.sub(r"\1", texto)
        texto = _SUBINDICE.sub(r"\1", texto)
        return texto.replace("{whatsapp}", config.telefono).replace("\n", " ")

    datos = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": p.pregunta,
                "acceptedAnswer": {"@type": "Answer", "text": plano(p.respuesta)},
            }
            for p in preguntas
        ],
    }
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    # Dentro de <script> nunca puede aparecer «</script>» ni «<!--».
    texto = texto.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(f'  <script type="application/ld+json">\n{texto}\n  </script>\n')
