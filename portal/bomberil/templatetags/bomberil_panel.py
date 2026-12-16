"""Etiquetas del panel para el certificado bomberil."""

from django import template

from bomberil.models import SolicitudCertificado

register = template.Library()


@register.simple_tag
def solicitudes_pendientes(usuario):
    """Cuántas solicitudes esperan atención, si el usuario puede verlas (T407)."""
    if not usuario.has_perm("bomberil.view_solicitudcertificado"):
        return 0
    return SolicitudCertificado.objects.filter(estado=SolicitudCertificado.Estado.PENDIENTE).count()
