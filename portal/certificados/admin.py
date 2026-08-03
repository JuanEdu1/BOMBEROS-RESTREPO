"""Gestión de certificados en el panel administrativo."""

from django import forms
from django.contrib import admin
from django.db import models
from django.urls import reverse
from django.utils.html import format_html

from .models import Certificado, DescargaCertificado

# El widget por defecto (ClearableFileInput) pinta un enlace "Actualmente:" y
# para eso pide `archivo.url`, que el almacenamiento privado prohíbe a
# propósito. FileInput no lo pide; el archivo actual se ve en la columna
# "Comprobar", que enlaza a la vista de descarga con sesión.
CAMPO_ARCHIVO = {models.FileField: {"widget": forms.FileInput}}

def etiqueta_estado(certificado):
    """Estado con punto + texto (nunca solo color: regla de accesibilidad).

    El color va por clase y no en línea: así templates/admin/base_site.html
    puede darle una variante legible en el tema oscuro del admin.
    """
    return format_html(
        '<span class="estado estado--{}"><b aria-hidden="true">●</b> {}</span>',
        certificado.estado,
        certificado.estado_texto,
    )


class CertificadoInline(admin.TabularInline):
    """Permite subir el certificado en la misma pantalla en que se crea la cuenta."""

    model = Certificado
    fk_name = "usuario"
    extra = 1
    formfield_overrides = CAMPO_ARCHIVO
    fields = (
        "archivo",
        "numero",
        "fecha_expedicion",
        "fecha_vencimiento",
        "observaciones",
        "descarga",
    )
    readonly_fields = ("descarga",)
    verbose_name = "certificado"
    verbose_name_plural = "Certificados del establecimiento"
    ordering = ("-fecha_expedicion",)

    @admin.display(description="Archivo actual")
    def descarga(self, obj):
        if not obj.pk or not obj.archivo:
            return "—"
        url = reverse("portal:descargar", args=[obj.pk])
        return format_html(
            '{}<br><a href="{}" target="_blank" rel="noopener">{}</a> '
            '<span style="color:#4A4F55">({})</span><br>'
            '<small style="color:#4A4F55">Suba otro archivo solo si quiere reemplazarlo.</small>',
            etiqueta_estado(obj),
            url,
            obj.nombre_archivo or "Abrir archivo",
            obj.tamano_legible,
        )


@admin.register(Certificado)
class CertificadoAdmin(admin.ModelAdmin):
    list_display = (
        "establecimiento",
        "documento",
        "fecha_expedicion",
        "fecha_vencimiento",
        "estado_coloreado",
        "veces_descargado",
        "enlace_archivo",
    )
    list_filter = ("fecha_expedicion", "fecha_vencimiento")
    search_fields = (
        "usuario__documento",
        "usuario__establecimiento",
        "usuario__responsable",
        "numero",
    )
    date_hierarchy = "fecha_expedicion"
    autocomplete_fields = ("usuario",)
    formfield_overrides = CAMPO_ARCHIVO
    readonly_fields = ("creado_en", "creado_por", "nombre_archivo", "tamano_legible")
    fieldsets = (
        (None, {"fields": ("usuario", "numero")}),
        ("Archivo", {"fields": ("archivo", "nombre_archivo", "tamano_legible")}),
        ("Vigencia", {"fields": ("fecha_expedicion", "fecha_vencimiento")}),
        ("Otros", {"fields": ("observaciones", "creado_en", "creado_por")}),
    )
    list_select_related = ("usuario",)

    @admin.display(description="Establecimiento", ordering="usuario__establecimiento")
    def establecimiento(self, obj):
        return obj.usuario.get_full_name()

    @admin.display(description="Documento", ordering="usuario__documento")
    def documento(self, obj):
        return obj.usuario.documento

    @admin.display(description="Estado")
    def estado_coloreado(self, obj):
        return etiqueta_estado(obj)

    @admin.display(description="Descargas")
    def veces_descargado(self, obj):
        return obj.descargas.count()

    @admin.display(description="Archivo")
    def enlace_archivo(self, obj):
        if not obj.archivo:
            return "—"
        url = reverse("portal:descargar", args=[obj.pk])
        return format_html('<a href="{}" target="_blank" rel="noopener">Abrir</a>', url)

    def save_model(self, request, obj, form, change):
        if not change and not obj.creado_por_id:
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)


@admin.register(DescargaCertificado)
class DescargaAdmin(admin.ModelAdmin):
    """Solo lectura: es la evidencia de que el establecimiento recibió su documento."""

    list_display = ("momento", "establecimiento", "documento", "certificado", "ip")
    list_filter = ("momento",)
    search_fields = ("usuario__documento", "usuario__establecimiento")
    date_hierarchy = "momento"
    list_select_related = ("usuario", "certificado")

    @admin.display(description="Establecimiento")
    def establecimiento(self, obj):
        return obj.usuario.get_full_name()

    @admin.display(description="Documento")
    def documento(self, obj):
        return obj.usuario.documento

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
