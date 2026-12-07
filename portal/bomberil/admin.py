"""Gestión de certificados bomberiles en el panel administrativo."""

from urllib.parse import urlencode

from django.contrib import admin, messages
from django.db.models import Count, Q
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils import formats
from django.utils.html import format_html

# Mismo widget de archivo y misma etiqueta de estado que el certificado de
# seguridad humana (ver el porqué en certificados/admin.py).
from certificados.admin import CAMPO_ARCHIVO, etiqueta_estado
from cuentas.utils import normalizar_documento

from .forms import CertificadoBomberilAdminForm
from .models import CertificadoBomberil, ConsultaBomberil, DescargaBomberil, TipoCertificado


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

    # -- Guardado ------------------------------------------------------------
    def save_model(self, request, obj, form, change):
        if not change and not obj.creado_por_id:
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)

    def response_add(self, request, obj, post_url_continue=None):
        """«Guardar y añadir otro» deja listos el curso y la fecha del anterior.

        Así se carga un curso completo cambiando solo titular, documento y archivo.
        """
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
    list_display = ("momento", "documento", "ip", "resultados", "trampa")
    list_filter = ("trampa",)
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
