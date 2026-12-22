"""Consulta pública del certificado bomberil por documento, sin cuenta.

Flujo (plan.md §3): la persona envía su documento por POST, la consulta queda
en su sesión anónima unos minutos y se la redirige a los resultados. El
documento nunca viaja en una dirección, y la descarga solo se permite para los
certificados que salieron en esa consulta.
"""

import logging

from django.conf import settings
from django.contrib import messages
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from cuentas.utils import obtener_ip

from .forms import ConsultaForm, SolicitudForm
from .models import (
    CertificadoBomberil,
    ClaveDescarga,
    ConsultaBomberil,
    DescargaBomberil,
    SolicitudCertificado,
)
from .utils import CLAVE_SESION, guardar_consulta, leer_consulta, limpiar_consulta

logger = logging.getLogger("portal")

# Tope de certificados por consulta: nadie tiene tantos, y acota la sesión.
MAX_RESULTADOS = 50

# Marca en la sesión de que la solicitud se envió: la confirmación se muestra
# una vez y sin datos en la dirección (spec 004 DT-2).
CLAVE_SOLICITUD = "bomberil_solicitud_enviada"


@never_cache
@require_http_methods(["GET", "POST"])
def consultar(request):
    if request.method == "GET":
        return render(request, "bomberil/consulta.html", {"form": ConsultaForm()})

    ip = obtener_ip(request)
    if ConsultaBomberil.excedido(ip):
        return render(
            request,
            "bomberil/consulta.html",
            {"form": ConsultaForm(), "excedido": True},
            status=429,
        )

    form = ConsultaForm(request.POST)
    if not form.is_valid():
        # Un error de escritura no cuenta para el límite.
        return render(request, "bomberil/consulta.html", {"form": form})

    documento = form.cleaned_data["documento"]  # ya normalizado

    if form.cleaned_data["sitio_web"]:
        # Campo trampa lleno: un programa automático. Se le responde como si no
        # hubiera nada, sin buscar.
        ConsultaBomberil.registrar("", ip, 0, trampa=True)
        guardar_consulta(request, [], documento)
        return redirect("bomberil:resultados")

    # PA-2 de la spec 002, respondida en la spec 006: además del documento hace
    # falta la clave dinámica que el personal mandó por WhatsApp.
    clave = ClaveDescarga.verificar(documento, form.cleaned_data["clave"])
    if clave is None:
        ConsultaBomberil.registrar(documento, ip, 0, clave_valida=False)
        # Un solo mensaje para clave equivocada, vencida, anulada o bloqueada, y
        # para la cédula sin clave: no se confirma si la cédula tiene algo (CA-2.1).
        form = ConsultaForm(initial={"documento": request.POST.get("documento", "")})
        return render(request, "bomberil/consulta.html", {"form": form, "clave_invalida": True})

    ids = list(
        CertificadoBomberil.objects.publicados()
        .filter(documento=documento)
        .values_list("pk", flat=True)[:MAX_RESULTADOS]
    )
    ConsultaBomberil.registrar(documento, ip, len(ids), clave_valida=True)
    guardar_consulta(request, ids, documento, clave_id=clave.pk)
    return redirect("bomberil:resultados")


@never_cache
@require_GET
def resultados(request):
    habia_consulta = CLAVE_SESION in request.session
    consulta = leer_consulta(request)
    if consulta is None:
        if habia_consulta:
            messages.info(
                request,
                "Por seguridad, los resultados se muestran solo durante "
                f"{settings.BOMBERIL_RESULTADOS_MINUTOS} minutos. Consulte de nuevo.",
            )
        return redirect("bomberil:consultar")

    # Se vuelve a filtrar por publicados: si el personal ocultó un certificado
    # después de la consulta, desaparece de la lista.
    certificados = list(
        CertificadoBomberil.objects.publicados()
        .filter(pk__in=consulta["ids"])
        .select_related("tipo")
    )
    return render(
        request,
        "bomberil/resultados.html",
        {
            "certificados": certificados,
            "titular": certificados[0].nombre_titular if certificados else "",
            "consultado": consulta["consultado"],
            "minutos": settings.BOMBERIL_RESULTADOS_MINUTOS,
        },
    )


@require_GET
def descargar(request, pk):
    """Entrega el archivo si salió en la consulta de esta sesión, o al personal."""
    certificado = get_object_or_404(CertificadoBomberil.objects.select_related("tipo"), pk=pk)

    es_personal = request.user.has_perm("bomberil.view_certificadobomberil")
    if not es_personal:
        consulta = leer_consulta(request)
        if consulta is None or pk not in consulta["ids"] or not certificado.publicado:
            # 404 y no 403: así no se confirma que ese certificado exista.
            raise Http404("Certificado no encontrado.")

    try:
        archivo = certificado.archivo.open("rb")
    except (FileNotFoundError, ValueError):
        logger.error(
            "Certificado bomberil %s sin archivo en disco: %s",
            certificado.pk,
            certificado.archivo.name,
        )
        messages.error(
            request,
            "No pudimos abrir el archivo. Comuníquese con la estación de bomberos "
            "para que lo carguen de nuevo.",
        )
        if es_personal:
            return redirect(reverse("admin:bomberil_certificadobomberil_change", args=[pk]))
        return redirect("bomberil:resultados")

    if not es_personal:
        # Abrirlo desde el panel no cuenta como entrega al titular.
        DescargaBomberil.objects.create(
            certificado=certificado,
            ip=obtener_ip(request),
            navegador=request.META.get("HTTP_USER_AGENT", "")[:250],
            # La clave pudo purgarse entre la consulta y la descarga.
            clave=ClaveDescarga.objects.filter(pk=consulta.get("clave")).first(),
        )

    respuesta = FileResponse(archivo, as_attachment=True, filename=certificado.nombre_descarga)
    respuesta["X-Content-Type-Options"] = "nosniff"
    respuesta["Cache-Control"] = "private, no-store"
    return respuesta


@require_POST
def nueva_consulta(request):
    limpiar_consulta(request)
    return redirect("bomberil:consultar")


# ---------------------------------------------------------------------------
# Solicitud del certificado (spec 004)
# ---------------------------------------------------------------------------


@never_cache
@require_http_methods(["GET", "POST"])
def solicitar(request):
    if request.method == "GET":
        inicial = {}
        consulta = leer_consulta(request)
        if consulta and consulta.get("consultado"):
            # Llega desde «No encontramos»: el documento sale de la sesión, nunca
            # de la dirección (DT-3).
            inicial["documento"] = consulta["consultado"]
        return render(request, "bomberil/solicitud.html", {"form": SolicitudForm(initial=inicial)})

    ip = obtener_ip(request)
    if SolicitudCertificado.excedido(ip):
        return render(
            request,
            "bomberil/solicitud.html",
            {"form": SolicitudForm(initial=request.POST.dict()), "excedido": True},
            status=429,
        )

    form = SolicitudForm(request.POST)
    if not form.is_valid():
        return render(request, "bomberil/solicitud.html", {"form": form})

    datos = form.cleaned_data
    if datos["sitio_web"]:
        # Campo trampa lleno: un programa. Misma respuesta, sin guardar (CA-7.2).
        logger.info("Solicitud bomberil descartada por el campo trampa")
    elif SolicitudCertificado.abierta_igual(datos["documento"], datos["curso"], datos["curso_otro"]):
        # Ya hay una abierta igual: no se duplica ni se le dice a quien envía (CA-7.3).
        pass
    else:
        solicitud = form.save(commit=False)
        solicitud.ip = ip
        solicitud.save()
        SolicitudCertificado.purgar_cerradas()
        logger.info("Solicitud de certificado bomberil %s recibida", solicitud.pk)

    request.session[CLAVE_SOLICITUD] = True
    return redirect("bomberil:solicitud_enviada")


@never_cache
@require_GET
def solicitud_enviada(request):
    if not request.session.pop(CLAVE_SOLICITUD, False):
        return redirect("bomberil:solicitar")
    return render(request, "bomberil/solicitud_enviada.html")
