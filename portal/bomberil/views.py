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

from certificados.views import obtener_ip

from .forms import ConsultaForm
from .models import CertificadoBomberil, ConsultaBomberil, DescargaBomberil
from .utils import CLAVE_SESION, guardar_consulta, leer_consulta, limpiar_consulta

logger = logging.getLogger("portal")

# Tope de certificados por consulta: nadie tiene tantos, y acota la sesión.
MAX_RESULTADOS = 50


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

    # Punto de extensión de PA-2 (spec.md §7): si la entidad decide pedir un
    # segundo dato, aquí se exige y se compara antes de buscar.
    ids = list(
        CertificadoBomberil.objects.publicados()
        .filter(documento=documento)
        .values_list("pk", flat=True)[:MAX_RESULTADOS]
    )
    ConsultaBomberil.registrar(documento, ip, len(ids))
    guardar_consulta(request, ids, documento)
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
        )

    respuesta = FileResponse(archivo, as_attachment=True, filename=certificado.nombre_descarga)
    respuesta["X-Content-Type-Options"] = "nosniff"
    respuesta["Cache-Control"] = "private, no-store"
    return respuesta


@require_POST
def nueva_consulta(request):
    limpiar_consulta(request)
    return redirect("bomberil:consultar")
