"""Etiquetas de la portada y la navegación del panel (spec 005, D4).

Cada cifra y cada acceso rápido se muestra solo si el usuario tiene el permiso
correspondiente: la portada no debe adelantar lo que el usuario no puede abrir.
"""

from datetime import timedelta

from django import template
from django.contrib.admin.views.main import SEARCH_VAR
from django.urls import reverse
from django.utils import timezone
from django.utils.timesince import timesince

from bomberil.models import (
    CertificadoBomberil,
    ConsultaBomberil,
    DescargaBomberil,
    SolicitudCertificado,
)
from certificados.models import Certificado

register = template.Library()

DIAS_ACTIVIDAD = 30


def _plural(n, singular, plural):
    return f"{n} {singular if n == 1 else plural}"


@register.simple_tag
def saludo_panel():
    """«Buenos días», «Buenas tardes» o «Buenas noches» según la hora de Colombia."""
    hora = timezone.localtime().hour
    if hora < 12:
        return "Buenos días"
    if hora < 19:
        return "Buenas tardes"
    return "Buenas noches"


@register.simple_tag
def nombre_panel(usuario, para_saludo=False):
    """Cómo se nombra a la persona en el panel.

    El personal entra con su documento, así que `get_short_name()` suele devolver un número. Se
    prefiere el nombre de la persona responsable (su primer nombre en el saludo), luego el del
    establecimiento. En el saludo, si no hay nombre, se devuelve "" para no saludar a un número.
    """
    persona = (getattr(usuario, "responsable", "") or "").strip()
    if persona:
        return persona.split()[0] if para_saludo else persona
    establecimiento = (getattr(usuario, "establecimiento", "") or "").strip()
    if establecimiento:
        return establecimiento
    return "" if para_saludo else usuario.get_username()


@register.simple_tag
def resumen_panel(usuario):
    """Cifras de la portada que el usuario puede ver, en orden de importancia."""
    cifras = []

    if usuario.has_perm("bomberil.view_solicitudcertificado"):
        url = reverse("admin:bomberil_solicitudcertificado_changelist")
        pendientes = SolicitudCertificado.objects.filter(
            estado=SolicitudCertificado.Estado.PENDIENTE
        ).count()
        en_proceso = SolicitudCertificado.objects.filter(
            estado=SolicitudCertificado.Estado.EN_PROCESO
        ).count()
        cifras.append({
            "clave": "solicitudes",
            "etiqueta": "Solicitudes pendientes",
            "valor": pendientes,
            "detalle": _plural(en_proceso, "en proceso", "en proceso") if en_proceso else "Ninguna en proceso",
            "url": f"{url}?estado__exact=pendiente",
            "enlace": "Atender" if pendientes else "Ver solicitudes",
            "alerta": pendientes > 0,
        })

    if usuario.has_perm("bomberil.view_certificadobomberil"):
        total = CertificadoBomberil.objects.count()
        publicados = CertificadoBomberil.objects.publicados().count()
        ocultos = total - publicados
        cifras.append({
            "clave": "bomberiles",
            "etiqueta": "Certificados bomberiles",
            "valor": publicados,
            "detalle": _plural(ocultos, "sin publicar", "sin publicar") if ocultos else "Todos publicados en la consulta",
            "url": reverse("admin:bomberil_certificadobomberil_changelist"),
            "enlace": "Ver certificados",
            "alerta": False,
        })

    if usuario.has_perm("certificados.view_certificado"):
        total = Certificado.objects.count()
        cuentas = Certificado.objects.values("usuario").distinct().count()
        cifras.append({
            "clave": "establecimientos",
            "etiqueta": "Certificados de establecimientos",
            "valor": total,
            "detalle": f"En {_plural(cuentas, 'cuenta', 'cuentas')}" if total else "Ninguno cargado todavía",
            "url": reverse("admin:certificados_certificado_changelist"),
            "enlace": "Ver certificados",
            "alerta": False,
        })

    if usuario.has_perm("bomberil.view_consultabomberil"):
        desde = timezone.now() - timedelta(days=DIAS_ACTIVIDAD)
        consultas = ConsultaBomberil.objects.filter(momento__gte=desde, trampa=False).count()
        detalle = f"Últimos {DIAS_ACTIVIDAD} días"
        if usuario.has_perm("bomberil.view_descargabomberil"):
            descargas = DescargaBomberil.objects.filter(momento__gte=desde).count()
            detalle = f"{_plural(descargas, 'descarga', 'descargas')} en {DIAS_ACTIVIDAD} días"
        cifras.append({
            "clave": "consultas",
            "etiqueta": "Consultas por cédula",
            "valor": consultas,
            "detalle": detalle,
            "url": reverse("admin:bomberil_consultabomberil_changelist"),
            "enlace": "Ver consultas",
            "alerta": False,
        })

    return cifras


@register.simple_tag
def accesos_panel(usuario):
    """Accesos rápidos de la portada, según lo que el usuario puede hacer."""
    accesos = []
    if usuario.has_perm("bomberil.add_certificadobomberil"):
        accesos.append({
            "texto": "Cargar certificado bomberil",
            "ayuda": "Subir el PDF de un curso a la consulta por cédula",
            "url": reverse("admin:bomberil_certificadobomberil_add"),
            "icono": "subir",
            "principal": True,
        })
    if usuario.has_perm("bomberil.view_solicitudcertificado"):
        accesos.append({
            "texto": "Atender solicitudes",
            "ayuda": "Personas que pidieron su certificado",
            "url": reverse("admin:bomberil_solicitudcertificado_changelist") + "?estado__exact=pendiente",
            "icono": "bandeja",
        })
    if usuario.has_perm("certificados.add_certificado"):
        accesos.append({
            "texto": "Cargar certificado de establecimiento",
            "ayuda": "Para la cuenta de un negocio en el portal",
            "url": reverse("admin:certificados_certificado_add"),
            "icono": "edificio",
        })
    if usuario.has_perm("cuentas.add_usuario"):
        accesos.append({
            "texto": "Crear cuenta",
            "ayuda": "Acceso de un establecimiento o del personal",
            "url": reverse("admin:cuentas_usuario_add"),
            "icono": "persona",
        })
    # Contenido de la web (spec 003): solo para quien puede editarlo.
    if usuario.has_perm("sitio.change_configuracionsitio"):
        accesos.append({
            "texto": "Datos de contacto de la web",
            "ayuda": "Teléfono, WhatsApp, dirección y redes de toda la web",
            "url": reverse("admin:sitio_configuracionsitio_change", args=[1]),
            "icono": "telefono",
        })
    if usuario.has_perm("sitio.add_publicacion"):
        accesos.append({
            "texto": "Publicar en Comunidad",
            "ayuda": "Una noticia o actividad con su foto",
            "url": reverse("admin:sitio_publicacion_add"),
            "icono": "noticia",
        })
    if usuario.has_perm("sitio.view_tarjeta"):
        accesos.append({
            "texto": "Ver la web",
            "ayuda": "La página pública, tal como la ve la comunidad",
            "url": reverse("sitio:inicio"),
            "icono": "externo",
            "externo": True,
        })
    accesos.append({
        "texto": "Abrir la consulta pública",
        "ayuda": "Ver lo que ve la persona que busca su certificado",
        "url": reverse("bomberil:consultar"),
        "icono": "externo",
        "externo": True,
    })
    return accesos


@register.simple_tag(takes_context=True)
def seccion_actual(context, app, excluir=""):
    """True si la página abierta pertenece a la sección (app) dada.

    `excluir` es una ruta que ya tiene su propio enlace en la barra (las
    solicitudes): estando ahí, se marca ese enlace y no la sección entera.
    """
    request = context.get("request")
    if not (request and app.get("app_url")):
        return False
    if excluir and request.path.startswith(excluir):
        return False
    return request.path.startswith(app["app_url"])


# Orden y nombre corto de las secciones en la navegación y la portada. Lo más
# usado va primero; las apps que no estén aquí van al final, por nombre.
ORDEN_SECCIONES = {"bomberil": 0, "certificados": 1, "cuentas": 2, "sitio": 3, "auth": 9}
NOMBRE_CORTO = {"auth": "Grupos y permisos"}
# Icono de cada sección en la barra lateral (nombres de admin/panel/_icono.html).
ICONO_SECCION = {"bomberil": "escudo", "certificados": "edificio", "cuentas": "llave", "sitio": "web", "auth": "grupo"}


@register.simple_tag
def secciones_panel(apps):
    """Las apps del panel en el orden de trabajo de la estación."""
    secciones = []
    for app in sorted(apps or [], key=lambda a: (ORDEN_SECCIONES.get(a["app_label"], 5), a["name"])):
        secciones.append({
            **app,
            "nombre": NOMBRE_CORTO.get(app["app_label"], app["name"]),
            "icono": ICONO_SECCION.get(app["app_label"], "carpeta"),
        })
    return secciones


@register.simple_tag
def cola_solicitudes(usuario, limite=5):
    """Las solicitudes pendientes más antiguas, para atenderlas desde la portada.

    Van de la más vieja a la más nueva: quien pidió primero espera más. Devuelve
    None si el usuario no puede ver las solicitudes.
    """
    if not usuario.has_perm("bomberil.view_solicitudcertificado"):
        return None
    pendientes = SolicitudCertificado.objects.filter(
        estado=SolicitudCertificado.Estado.PENDIENTE
    ).select_related("curso")
    ahora = timezone.now()
    filas = [
        {
            "nombre": s.nombre_completo,
            "documento": s.documento,
            "curso": s.curso_texto,
            "recibida": s.creada_en,
            "espera": timesince(s.creada_en, ahora, depth=1),
            "url": reverse("admin:bomberil_solicitudcertificado_change", args=[s.pk]),
        }
        for s in pendientes.order_by("creada_en")[:limite]
    ]
    return {
        "filas": filas,
        "total": pendientes.count(),
        "url": reverse("admin:bomberil_solicitudcertificado_changelist") + "?estado__exact=pendiente",
    }


@register.simple_tag
def filtros_activos(cl):
    """Lo que está recortando el listado (búsqueda y filtros), cada cosa con su enlace para quitarla.

    Se muestra encima de la tabla: sin esto, quien abre una lista filtrada puede creer que ve
    todos los registros. El primer valor de cada filtro es «Todo»: su enlace quita ese filtro.
    """
    activos = []
    if cl.query:
        activos.append({
            "titulo": "Búsqueda",
            "valor": f"«{cl.query}»",
            "quitar": cl.get_query_string(remove=[SEARCH_VAR]),
        })
    for spec in cl.filter_specs:
        opciones = list(spec.choices(cl))
        if len(opciones) < 2:
            continue
        for opcion in opciones[1:]:
            if opcion.get("selected"):
                activos.append({
                    "titulo": str(spec.title).capitalize(),
                    "valor": opcion["display"],
                    "quitar": opciones[0]["query_string"],
                })
    quitar_todo = cl.get_query_string(remove=[SEARCH_VAR, *cl.get_filters_params()]) if activos else ""
    return {"lista": activos, "quitar_todo": quitar_todo, "filtros": sum(1 for a in activos if a["titulo"] != "Búsqueda")}
