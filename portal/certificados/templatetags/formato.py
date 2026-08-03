"""Filtros de presentación del portal."""

from django import template
from django.utils.formats import date_format

register = template.Library()


@register.filter
def fecha_larga(valor):
    """«3 de agosto de 2026».

    El catálogo es_CO de Django devuelve los meses en mayúscula («Agosto»),
    que no es la forma correcta en español. Se pasa a minúscula: en una fecha
    no hay nombres propios que respetar.
    """
    if not valor:
        return ""
    return date_format(valor, "DATE_FORMAT").lower()
