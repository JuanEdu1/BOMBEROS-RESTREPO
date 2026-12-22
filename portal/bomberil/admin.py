"""Gestión de certificados bomberiles en el panel administrativo."""

import time
from urllib.parse import quote, urlencode

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db.models import Case, Count, IntegerField, OuterRef, Q, Subquery, Value, When
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import formats, timezone
from django.utils.html import format_html, format_html_join

# Mismo widget de archivo y misma etiqueta de estado que el certificado de
# seguridad humana (ver el porqué en certificados/admin.py).
from certificados.admin import CAMPO_ARCHIVO, etiqueta_estado
from cuentas.utils import normalizar_documento

from certificados.templatetags.formato import fecha_larga

from .forms import CertificadoBomberilAdminForm, GenerarClaveForm
from .models import (
    CertificadoBomberil,
    ClaveDescarga,
    ConsultaBomberil,
    DescargaBomberil,
    SolicitudCertificado,
    TipoCertificado,
)
from .utils import whatsapp_legible


# ---------------------------------------------------------------------------
# Clave dinámica (spec 006): piezas que usan varias fichas
# ---------------------------------------------------------------------------

# Claves recién generadas, en la sesión del personal (que vive en la base, no en
# la cookie): {pk: {clave, whatsapp, hasta}}. Es la única copia legible.
CLAVES_SESION = "bomberil_claves"
MINUTOS_VER_CLAVE = 30


def puede_generar_clave(request):
    return request.user.has_perm("bomberil.add_clavedescarga")


def url_generar_clave(documento, whatsapp=""):
    datos = {"documento": documento}
    if whatsapp:
        datos["whatsapp"] = whatsapp
    return reverse("admin:bomberil_clavedescarga_add") + "?" + urlencode(datos)


def titular_de(documento):
    """Nombre del titular en el certificado más reciente de la cédula."""
    return (
        CertificadoBomberil.objects.filter(documento=documento)
        .order_by("-fecha_expedicion", "-creado_en")
        .values_list("nombre_titular", flat=True)
        .first()
        or ""
    )


def texto_vence(momento):
    """«24 de diciembre de 2026 a las 20:35», en la hora de Colombia."""
    local = timezone.localtime(momento)
    return f"{fecha_larga(local.date())} a las {local:%H:%M}"


def mensaje_clave(nombre, url_consulta, clave, vence_en):
    """Mensaje de WhatsApp con la clave (plan.md §4)."""
    saludo = f"Hola, {nombre}." if nombre else "Hola."
    return (
        f"{saludo} Le escribimos del Cuerpo de Bomberos Voluntarios de Restrepo. "
        f"Para descargar su certificado bomberil entre a {url_consulta}, escriba su "
        f"número de documento y esta clave: {clave}. La clave sirve hasta el "
        f"{texto_vence(vence_en)}. No la comparta con nadie."
    )


class BusquedaPorDocumentoMixin:
    """Encuentra el documento aunque se escriba con puntos, espacios o guiones.

    La búsqueda normal del admin compara el texto tal cual; los documentos se
    guardan normalizados, así que «1.121.234.567» no encontraría nada.
    """

    campo_documento = "documento"

    def get_search_results(self, request, queryset, search_term):
        resultado, duplicados = super().get_search_results(request, queryset, search_term)
        normalizado = normalizar_documento(search_term)
        if (
            normalizado
            and normalizado != search_term.strip()
            and any(c.isdigit() for c in normalizado)
        ):
            # Con Q y una subconsulta, y no uniendo querysets con «|», que falla
            # cuando el queryset del listado lleva anotaciones.
            resultado = queryset.filter(
                Q(pk__in=resultado.values("pk"))
                | Q(**{f"{self.campo_documento}__icontains": normalizado})
            )
        return resultado, duplicados


class SoloLecturaAdmin(admin.ModelAdmin):
    """Registros que sirven de evidencia: se consultan, no se crean ni se editan."""

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(TipoCertificado)
class TipoCertificadoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "vigencia", "activo", "total_certificados")
    list_filter = ("activo",)
    search_fields = ("nombre",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total=Count("certificados"))

    @admin.display(description="Vigencia", ordering="vigencia_meses")
    def vigencia(self, obj):
        return obj.vigencia_texto

    @admin.display(description="Certificados", ordering="total")
    def total_certificados(self, obj):
        return obj.total


@admin.register(CertificadoBomberil)
class CertificadoBomberilAdmin(BusquedaPorDocumentoMixin, admin.ModelAdmin):
    form = CertificadoBomberilAdminForm
    formfield_overrides = CAMPO_ARCHIVO

    # Pocas columnas y cortas: con el menú lateral y el filtro abiertos, a la
    # tabla le quedan unos 630 px a 1280 px de ancho. «Publicado» va dentro de
    # «Estado» (un oculto se ve como «Oculto») y las descargas tienen su registro.
    list_display = (
        "titular",
        "documento_titular",
        "tipo",
        "expedido",
        "estado_coloreado",
        "enlace_archivo",
    )
    list_filter = ("tipo", "publicado")
    date_hierarchy = "fecha_expedicion"
    search_fields = ("documento", "nombre_titular", "numero")
    list_select_related = ("tipo",)
    actions = ("publicar", "ocultar")

    readonly_fields = ("archivo_actual", "creado_en", "creado_por", "actualizado_en")
    fieldsets = (
        ("Titular", {"fields": ("tipo_documento", "documento", "nombre_titular")}),
        (
            "Certificado",
            {"fields": ("tipo", "numero", "fecha_expedicion", "fecha_vencimiento", "observaciones")},
        ),
        ("Archivo", {"fields": ("archivo", "archivo_actual")}),
        ("Publicación", {"fields": ("publicado", "autorizacion_titular")}),
        ("Registro", {"fields": ("creado_en", "creado_por", "actualizado_en")}),
    )

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if obj is None:
            # Al dar de alta no hay archivo actual ni registro que mostrar.
            return [
                (nombre, {**opciones, "fields": [c for c in opciones["fields"] if c != "archivo_actual"]})
                for nombre, opciones in fieldsets
                if nombre != "Registro"
            ]
        return fieldsets

    # -- Columnas y campos de solo lectura -----------------------------------
    # Encabezados de una palabra: no se parten en líneas y fijan el ancho mínimo.
    @admin.display(description="Titular", ordering="nombre_titular")
    def titular(self, obj):
        return obj.nombre_titular

    @admin.display(description="Documento", ordering="documento")
    def documento_titular(self, obj):
        return obj.documento

    @admin.display(description="Fecha", ordering="fecha_expedicion")
    def expedido(self, obj):
        return obj.fecha_expedicion.strftime("%d/%m/%Y")

    @admin.display(description="Estado")
    def estado_coloreado(self, obj):
        if not obj.publicado:
            return format_html(
                '<span class="estado estado--sin_fecha"><b aria-hidden="true">●</b> Oculto</span>'
            )
        return etiqueta_estado(obj)

    @admin.display(description="Archivo")
    def enlace_archivo(self, obj):
        if not obj.archivo:
            return "—"
        url = reverse("bomberil:descargar", args=[obj.pk])
        return format_html('<a href="{}" target="_blank" rel="noopener">Abrir</a>', url)

    @admin.display(description="Archivo actual")
    def archivo_actual(self, obj):
        if not obj or not obj.pk or not obj.archivo:
            return "—"
        url = reverse("bomberil:descargar", args=[obj.pk])
        return format_html(
            '<a href="{}" target="_blank" rel="noopener">{}</a> '
            '<span style="color:#4A4F55">({})</span><br>'
            '<small style="color:#4A4F55">Suba otro archivo solo si quiere reemplazarlo.</small>',
            url,
            obj.nombre_archivo or "Abrir archivo",
            obj.tamano_legible,
        )

    # -- Acciones en lote ----------------------------------------------------
    @admin.action(description="Publicar en la consulta", permissions=["change"])
    def publicar(self, request, queryset):
        cantidad = queryset.update(publicado=True)
        self.message_user(
            request, f"{cantidad} certificado(s) publicado(s) en la consulta.", messages.SUCCESS
        )

    @admin.action(description="Ocultar de la consulta", permissions=["change"])
    def ocultar(self, request, queryset):
        cantidad = queryset.update(publicado=False)
        self.message_user(
            request,
            f"{cantidad} certificado(s) ocultado(s). Siguen en el panel y se pueden volver a publicar.",
            messages.SUCCESS,
        )

    # -- Botón de la clave dinámica (spec 006, CA-3.4) -------------------------
    def change_view(self, request, object_id, form_url="", extra_context=None):
        extra_context = extra_context or {}
        certificado = self.get_object(request, object_id)
        if certificado is not None and certificado.publicado and puede_generar_clave(request):
            extra_context["enlace_clave"] = url_generar_clave(certificado.documento)
        return super().change_view(request, object_id, form_url, extra_context)

    # -- Alta desde una solicitud (spec 004 DT-7) ------------------------------
    def _solicitud(self, request):
        """La solicitud abierta de `?solicitud=<id>`, si el usuario puede atenderla."""
        pk = request.GET.get("solicitud", "")
        if not pk.isdigit() or not request.user.has_perm("bomberil.change_solicitudcertificado"):
            return None
        return (
            SolicitudCertificado.objects.filter(pk=pk, estado__in=SolicitudCertificado.ABIERTAS)
            .select_related("curso")
            .first()
        )

    def get_changeform_initial_data(self, request):
        inicial = super().get_changeform_initial_data(request)
        inicial.pop("solicitud", None)
        solicitud = self._solicitud(request)
        if solicitud is not None:
            inicial.update(
                tipo_documento=solicitud.tipo_documento,
                documento=solicitud.documento,
                nombre_titular=solicitud.nombre_completo,
            )
            if solicitud.curso_id and solicitud.curso.activo:
                inicial["tipo"] = solicitud.curso_id
        return inicial

    # -- Guardado ------------------------------------------------------------
    def save_model(self, request, obj, form, change):
        if not change and not obj.creado_por_id:
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)

    def response_add(self, request, obj, post_url_continue=None):
        """«Guardar y añadir otro» deja listos el curso y la fecha del anterior.

        Así se carga un curso completo cambiando solo titular, documento y archivo.
        Si el alta venía de una solicitud, la deja atendida y vuelve a ella para
        avisar por WhatsApp.
        """
        solicitud = self._solicitud(request)
        if solicitud is not None:
            solicitud.cerrar(SolicitudCertificado.Estado.ATENDIDA, request.user, certificado=obj)
            self.message_user(
                request,
                f"La solicitud de {solicitud.nombre_completo} quedó atendida. "
                "Avísele con el botón «Generar clave y avisar por WhatsApp».",
                messages.SUCCESS,
            )
            if "_addanother" not in request.POST and "_continue" not in request.POST:
                return HttpResponseRedirect(
                    reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk])
                )
        respuesta = super().response_add(request, obj, post_url_continue)
        if "_addanother" in request.POST and isinstance(respuesta, HttpResponseRedirect):
            valores = urlencode(
                {
                    "tipo": obj.tipo_id,
                    "fecha_expedicion": formats.localize_input(obj.fecha_expedicion),
                }
            )
            separador = "&" if "?" in respuesta.url else "?"
            respuesta["Location"] = f"{respuesta.url}{separador}{valores}"
        return respuesta


@admin.register(ConsultaBomberil)
class ConsultaBomberilAdmin(BusquedaPorDocumentoMixin, SoloLecturaAdmin):
    list_display = ("momento", "documento", "ip", "clave_valida", "resultados", "trampa")
    list_filter = ("clave_valida", "trampa")
    search_fields = ("documento", "ip")
    date_hierarchy = "momento"


@admin.register(DescargaBomberil)
class DescargaBomberilAdmin(BusquedaPorDocumentoMixin, SoloLecturaAdmin):
    campo_documento = "certificado__documento"

    list_display = ("momento", "titular", "documento", "curso", "ip")
    search_fields = ("certificado__documento", "certificado__nombre_titular", "ip")
    date_hierarchy = "momento"
    list_select_related = ("certificado", "certificado__tipo")

    @admin.display(description="Titular", ordering="certificado__nombre_titular")
    def titular(self, obj):
        return obj.certificado.nombre_titular

    @admin.display(description="Documento", ordering="certificado__documento")
    def documento(self, obj):
        return obj.certificado.documento

    @admin.display(description="Curso", ordering="certificado__tipo__nombre")
    def curso(self, obj):
        return obj.certificado.tipo


# ---------------------------------------------------------------------------
# Solicitudes del certificado (spec 004)
# ---------------------------------------------------------------------------

# Color de cada estado con las clases que ya usa el panel (punto + texto).
_CLASE_ESTADO_SOLICITUD = {
    SolicitudCertificado.Estado.PENDIENTE: "por_vencer",
    SolicitudCertificado.Estado.EN_PROCESO: "sin_fecha",
    SolicitudCertificado.Estado.ATENDIDA: "vigente",
    SolicitudCertificado.Estado.NO_ENCONTRADA: "vencido",
}


def mensaje_whatsapp(solicitud, url_consulta):
    """Mensaje listo para la persona según el estado de su solicitud (HU-6)."""
    saludo = (
        f"Hola, {solicitud.nombre_completo}. Le escribimos del Cuerpo de Bomberos "
        "Voluntarios de Restrepo"
    )
    curso = solicitud.curso_texto
    if solicitud.estado == SolicitudCertificado.Estado.ATENDIDA:
        # Con certificados publicados, la ficha ofrece generar la clave (spec
        # 006); este mensaje queda para cuando el certificado está oculto.
        return (
            f"{saludo}. Su certificado del curso «{curso}» ya está cargado. Para "
            f"descargarlo en {url_consulta} necesita su número de documento y una "
            "clave que le enviaremos por este medio."
        )
    if solicitud.estado == SolicitudCertificado.Estado.NO_ENCONTRADA:
        return (
            f"{saludo} por su solicitud del certificado del curso «{curso}». No "
            "encontramos el registro del curso con los datos que nos dio. ¿Nos puede "
            "contar con más detalle cuándo y dónde lo hizo?"
        )
    return f"{saludo} por su solicitud del certificado del curso «{curso}»."


@admin.register(SolicitudCertificado)
class SolicitudCertificadoAdmin(BusquedaPorDocumentoMixin, admin.ModelAdmin):
    list_display = ("nombre_completo", "documento", "curso_solicitado", "recibida", "estado_coloreado")
    list_filter = ("estado", "curso")
    search_fields = ("documento", "nombre_completo")
    list_select_related = ("curso",)
    actions = ("marcar_en_proceso",)
    autocomplete_fields = ("certificado",)

    readonly_fields = (
        "nombre_completo",
        "tipo_documento",
        "documento",
        "whatsapp_visible",
        "curso_solicitado",
        "fecha_curso",
        "comentario",
        "certificados_de_la_cedula",
        "autorizacion_datos",
        "creada_en",
        "atendida_por",
        "atendida_en",
    )
    fieldsets = (
        ("Persona", {"fields": ("nombre_completo", "tipo_documento", "documento", "whatsapp_visible")}),
        ("Curso", {"fields": ("curso_solicitado", "fecha_curso", "comentario")}),
        ("Certificados ya cargados para este documento", {"fields": ("certificados_de_la_cedula",)}),
        ("Atención", {"fields": ("estado", "certificado", "nota_interna", "atendida_por", "atendida_en")}),
        ("Registro", {"fields": ("creada_en", "autorizacion_datos")}),
    )

    def has_add_permission(self, request):
        # Las crea el público desde /consulta/solicitar/ (DT-10).
        return False

    # Abiertas primero y, dentro de cada grupo, las más recientes (CA-4.1). El
    # listado del admin ordena con get_ordering (no con el order_by del
    # queryset), y super().get_queryset() aplicaría ese orden antes de anotar.
    def get_queryset(self, request):
        return self.model._default_manager.get_queryset().annotate(
            abierta_primero=Case(
                When(estado__in=SolicitudCertificado.ABIERTAS, then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        )

    def get_ordering(self, request):
        return ("abierta_primero", "-creada_en")

    # -- Columnas y campos de solo lectura -----------------------------------
    @admin.display(description="Curso")
    def curso_solicitado(self, obj):
        return obj.curso_texto

    @admin.display(description="Recibida", ordering="creada_en")
    def recibida(self, obj):
        return timezone.localtime(obj.creada_en).strftime("%d/%m/%Y %H:%M")

    @admin.display(description="Estado", ordering="estado")
    def estado_coloreado(self, obj):
        return format_html(
            '<span class="estado estado--{}"><b aria-hidden="true">●</b> {}</span>',
            _CLASE_ESTADO_SOLICITUD.get(obj.estado, "sin_fecha"),
            obj.get_estado_display(),
        )

    @admin.display(description="WhatsApp")
    def whatsapp_visible(self, obj):
        return whatsapp_legible(obj.whatsapp)

    @admin.display(description="Certificados")
    def certificados_de_la_cedula(self, obj):
        certificados = (
            CertificadoBomberil.objects.filter(documento=obj.documento)
            .select_related("tipo")
            .order_by("-fecha_expedicion")
        )
        if not certificados:
            return "Ninguno todavía."
        return format_html(
            "<ul style=\"margin:0;padding-left:1.1rem\">{}</ul>",
            format_html_join(
                "",
                '<li><a href="{}">{} · expedido el {}</a>{}</li>',
                (
                    (
                        reverse("admin:bomberil_certificadobomberil_change", args=[c.pk]),
                        c.tipo.nombre,
                        c.fecha_expedicion.strftime("%d/%m/%Y"),
                        "" if c.publicado else " (oculto)",
                    )
                    for c in certificados
                ),
            ),
        )

    # -- Botones de la ficha (HU-5 y HU-6) -----------------------------------
    def change_view(self, request, object_id, form_url="", extra_context=None):
        extra_context = extra_context or {}
        solicitud = self.get_object(request, object_id)
        if solicitud is not None:
            atendida_con_certificado = (
                solicitud.estado == SolicitudCertificado.Estado.ATENDIDA
                and CertificadoBomberil.objects.publicados().filter(documento=solicitud.documento).exists()
            )
            if atendida_con_certificado and puede_generar_clave(request):
                # CA-4.1: el aviso de una solicitud atendida lleva la clave.
                extra_context["enlace_clave"] = url_generar_clave(
                    solicitud.documento, solicitud.whatsapp
                )
            else:
                url_consulta = request.build_absolute_uri(reverse("bomberil:consultar"))
                extra_context["enlace_whatsapp"] = (
                    f"https://wa.me/{solicitud.whatsapp}?text="
                    f"{quote(mensaje_whatsapp(solicitud, url_consulta))}"
                )
            if solicitud.abierta and request.user.has_perm("bomberil.add_certificadobomberil"):
                extra_context["enlace_cargar"] = (
                    reverse("admin:bomberil_certificadobomberil_add") + f"?solicitud={solicitud.pk}"
                )
        return super().change_view(request, object_id, form_url, extra_context)

    # -- Guardado ------------------------------------------------------------
    def save_model(self, request, obj, form, change):
        if change and "certificado" in form.changed_data and obj.certificado_id and obj.abierta:
            # Enlazar un certificado es atenderla.
            obj.estado = SolicitudCertificado.Estado.ATENDIDA
        if change and ("estado" in form.changed_data or "certificado" in form.changed_data):
            if obj.abierta:
                obj.atendida_por = None
                obj.atendida_en = None
            else:
                obj.atendida_por = request.user
                obj.atendida_en = timezone.now()
        super().save_model(request, obj, form, change)

    # -- Acciones en lote ----------------------------------------------------
    @admin.action(description="Marcar en proceso", permissions=["change"])
    def marcar_en_proceso(self, request, queryset):
        cantidad = queryset.filter(estado=SolicitudCertificado.Estado.PENDIENTE).update(
            estado=SolicitudCertificado.Estado.EN_PROCESO
        )
        self.message_user(request, f"{cantidad} solicitud(es) en proceso.", messages.SUCCESS)


# ---------------------------------------------------------------------------
# Claves dinámicas de descarga (spec 006)
# ---------------------------------------------------------------------------

_CLASE_ESTADO_CLAVE = {
    ClaveDescarga.Estado.VIGENTE: "vigente",
    ClaveDescarga.Estado.VENCIDA: "vencido",
    ClaveDescarga.Estado.ANULADA: "sin_fecha",
    ClaveDescarga.Estado.BLOQUEADA: "por_vencer",
}


@admin.register(ClaveDescarga)
class ClaveDescargaAdmin(BusquedaPorDocumentoMixin, admin.ModelAdmin):
    """Se generan y se anulan; no se editan (CA-5.1)."""

    form = GenerarClaveForm
    list_display = ("documento", "titular", "generada", "vence", "estado_coloreado", "usos", "creada_por")
    search_fields = ("documento",)
    list_select_related = ("creada_por",)
    actions = ("anular",)
    detalle = (
        "documento",
        "titular",
        "estado_coloreado",
        "creada_en",
        "vence_en",
        "usos",
        "ultimo_uso",
        "intentos_fallidos",
        "anulada_en",
        "creada_por",
    )

    def get_queryset(self, request):
        titular = (
            CertificadoBomberil.objects.filter(documento=OuterRef("documento"))
            .order_by("-fecha_expedicion", "-creado_en")
            .values("nombre_titular")[:1]
        )
        return super().get_queryset(request).annotate(titular_certificado=Subquery(titular))

    # -- Alta: solo cédula y WhatsApp; el detalle es de solo lectura ----------
    def get_fields(self, request, obj=None):
        return ("documento", "whatsapp") if obj is None else self.detalle

    def get_readonly_fields(self, request, obj=None):
        return () if obj is None else self.detalle

    def get_form(self, request, obj=None, **kwargs):
        if obj is not None:
            kwargs["form"] = forms.ModelForm
        return super().get_form(request, obj, **kwargs)

    def has_change_permission(self, request, obj=None):
        return False

    def has_anular_permission(self, request):
        return puede_generar_clave(request)

    def add_view(self, request, form_url="", extra_context=None):
        extra_context = {
            "title": "Generar clave de descarga",
            # Siempre se sigue a la pantalla de la clave: los otros botones sobran.
            "show_save_and_add_another": False,
            "show_save_and_continue": False,
            **(extra_context or {}),
        }
        return super().add_view(request, form_url, extra_context)

    def save_model(self, request, obj, form, change):
        registro, clave = ClaveDescarga.generar(
            form.cleaned_data["documento"], request.user, registro=obj
        )
        ahora = int(time.time())
        guardadas = {
            pk: datos
            for pk, datos in request.session.get(CLAVES_SESION, {}).items()
            if datos.get("hasta", 0) > ahora
        }
        guardadas[str(registro.pk)] = {
            "clave": clave,
            "whatsapp": form.cleaned_data.get("whatsapp", ""),
            "hasta": ahora + MINUTOS_VER_CLAVE * 60,
        }
        request.session[CLAVES_SESION] = guardadas

    def response_add(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(reverse("admin:bomberil_clavedescarga_generada", args=[obj.pk]))

    # -- Pantalla de la clave recién generada (CA-3.2, CA-3.3) -----------------
    def get_urls(self):
        propias = [
            path(
                "<int:pk>/generada/",
                self.admin_site.admin_view(self.vista_generada),
                name="bomberil_clavedescarga_generada",
            )
        ]
        return propias + super().get_urls()

    def vista_generada(self, request, pk):
        if not puede_generar_clave(request):
            raise PermissionDenied
        registro = get_object_or_404(ClaveDescarga, pk=pk)
        datos = request.session.get(CLAVES_SESION, {}).get(str(pk))
        visible = (
            isinstance(datos, dict)
            and datos.get("hasta", 0) > time.time()
            and registro.creada_por_id == request.user.pk
            and registro.estado == ClaveDescarga.Estado.VIGENTE
        )
        titular = titular_de(registro.documento)
        contexto = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Clave generada" if visible else "Clave de descarga",
            "registro": registro,
            "titular": titular,
            "visible": visible,
            "vence": texto_vence(registro.vence_en),
            "url_lista": reverse("admin:bomberil_clavedescarga_changelist"),
            "url_otra": url_generar_clave(registro.documento, (datos or {}).get("whatsapp", "")),
        }
        if visible:
            url_consulta = request.build_absolute_uri(reverse("bomberil:consultar"))
            mensaje = mensaje_clave(titular, url_consulta, datos["clave"], registro.vence_en)
            numero = datos.get("whatsapp", "")
            contexto.update(
                clave=datos["clave"],
                mensaje=mensaje,
                whatsapp=whatsapp_legible(numero),
                enlace_whatsapp=f"https://wa.me/{numero}?text={quote(mensaje)}",
            )
        return TemplateResponse(request, "admin/bomberil/clavedescarga/generada.html", contexto)

    # -- Columnas ------------------------------------------------------------
    @admin.display(description="Titular", ordering="titular_certificado")
    def titular(self, obj):
        return getattr(obj, "titular_certificado", None) or titular_de(obj.documento) or "—"

    @admin.display(description="Generada", ordering="creada_en")
    def generada(self, obj):
        return timezone.localtime(obj.creada_en).strftime("%d/%m/%Y %H:%M")

    @admin.display(description="Vence", ordering="vence_en")
    def vence(self, obj):
        return timezone.localtime(obj.vence_en).strftime("%d/%m/%Y %H:%M")

    @admin.display(description="Estado")
    def estado_coloreado(self, obj):
        return format_html(
            '<span class="estado estado--{}"><b aria-hidden="true">●</b> {}</span>',
            _CLASE_ESTADO_CLAVE.get(obj.estado, "sin_fecha"),
            obj.estado_texto,
        )

    # -- Acciones en lote ----------------------------------------------------
    @admin.action(description="Anular las claves seleccionadas", permissions=["anular"])
    def anular(self, request, queryset):
        cantidad = queryset.filter(anulada_en__isnull=True).update(anulada_en=timezone.now())
        self.message_user(
            request,
            f"{cantidad} clave(s) anulada(s). Ya no sirven para descargar.",
            messages.SUCCESS,
        )
