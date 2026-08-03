"""Portal del establecimiento: entrar, ver sus certificados y descargarlos."""

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_GET

from cuentas.forms import CambiarPasswordForm, LoginForm
from cuentas.models import IntentoFallido
from cuentas.utils import normalizar_documento

from .models import Certificado, DescargaCertificado

logger = logging.getLogger("portal")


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


class EntrarView(LoginView):
    template_name = "portal/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def post(self, request, *args, **kwargs):
        documento = normalizar_documento(request.POST.get("username"))
        if IntentoFallido.bloqueado(documento, obtener_ip(request)):
            formulario = self.get_form()
            formulario.add_error(
                None,
                "Demasiados intentos fallidos. Espere unos minutos y vuelva a "
                "intentarlo, o comuníquese con la estación de bomberos.",
            )
            return self.form_invalid(formulario, registrar=False)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form, registrar=True):
        if registrar:
            IntentoFallido.registrar(
                normalizar_documento(self.request.POST.get("username")),
                obtener_ip(self.request),
            )
        return super().form_invalid(form)

    def form_valid(self, form):
        IntentoFallido.limpiar(form.get_user().documento, obtener_ip(self.request))
        return super().form_valid(form)


@login_required
@require_GET
def panel(request):
    certificados = list(request.user.certificados.all())
    vigente = next((c for c in certificados if c.esta_vigente), None)
    return render(
        request,
        "portal/panel.html",
        {
            "certificados": certificados,
            "vigente": vigente,
            "historial": [c for c in certificados if c is not vigente],
        },
    )


@login_required
@require_GET
def descargar(request, pk):
    """Entrega el archivo solo a su dueño (o al personal administrativo)."""
    certificado = get_object_or_404(Certificado.objects.select_related("usuario"), pk=pk)

    es_dueno = certificado.usuario_id == request.user.pk
    if not es_dueno and not request.user.is_staff:
        # 404 y no 403: así no se confirma que ese certificado exista.
        raise Http404("Certificado no encontrado.")

    try:
        archivo = certificado.archivo.open("rb")
    except (FileNotFoundError, ValueError):
        logger.error("Certificado %s sin archivo en disco: %s", certificado.pk, certificado.archivo.name)
        messages.error(
            request,
            "No pudimos abrir el archivo. Comuníquese con la estación de bomberos "
            "para que lo carguen de nuevo.",
        )
        return redirect("portal:panel")

    if es_dueno:
        DescargaCertificado.objects.create(
            certificado=certificado,
            usuario=request.user,
            ip=obtener_ip(request),
            navegador=request.META.get("HTTP_USER_AGENT", "")[:250],
        )

    respuesta = FileResponse(
        archivo, as_attachment=True, filename=certificado.nombre_descarga
    )
    respuesta["X-Content-Type-Options"] = "nosniff"
    respuesta["Cache-Control"] = "private, no-store"
    return respuesta


class CambiarPasswordView(PasswordChangeView):
    template_name = "portal/password.html"
    form_class = CambiarPasswordForm
    success_url = reverse_lazy("portal:panel")

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        usuario = self.request.user
        if usuario.debe_cambiar_password:
            usuario.debe_cambiar_password = False
            usuario.save(update_fields=["debe_cambiar_password"])
        messages.success(self.request, "Contraseña actualizada.")
        return respuesta


@require_GET
def robots(request):
    """El portal no se indexa: son datos de establecimientos."""
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")
