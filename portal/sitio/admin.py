"""Panel «Contenido de la web» (spec 003, plan §7, T335)."""

from django import forms
from django.contrib import admin
from django.db import models
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from . import cloudinary
from .forms import FormularioConImagen, FormularioPagina
from .iconos import ICONOS
from .models import (
    ConfiguracionSitio,
    Consejo,
    ImagenDestacada,
    ImagenGaleria,
    Pagina,
    PreguntaFrecuente,
    Publicacion,
    Tarjeta,
)

MINIATURA = "f_auto,q_auto,w_120,h_90,c_fill,g_auto"
VISTA_PREVIA = "f_auto,q_auto,w_480"
ORDEN_Y_VISIBILIDAD = ("Publicación", {"fields": ("orden", "visible")})


def imagen_html(public_id, medio, segundo, transformacion, ancho):
    if not public_id:
        return "—"
    return format_html(
        '<img src="{}" width="{}" alt="" style="border-radius:4px;max-width:100%;height:auto">',
        cloudinary.url(public_id, transformacion, medio, segundo),
        ancho,
    )


class TextosLargos:
    """Los textos de más de una frase se escriben en una caja de varias líneas, no en una sola."""

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, models.CharField) and db_field.max_length >= 250 and not db_field.choices:
            kwargs["widget"] = forms.Textarea(attrs={"rows": 3, "cols": 80})
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class ContenidoAdmin(TextosLargos, admin.ModelAdmin):
    """Base de las listas: miniatura, orden y visible editables desde la lista, y «Ver en la web»."""

    form = FormularioConImagen
    list_editable = ("orden", "visible")
    list_per_page = 50
    readonly_fields = ("vista_previa",)

    @admin.display(description="Imagen")
    def miniatura(self, obj):
        return imagen_html(obj.imagen, getattr(obj, "medio", "foto"), getattr(obj, "segundo", None), MINIATURA, 60)

    @admin.display(description="Vista previa")
    def vista_previa(self, obj):
        return imagen_html(obj.imagen, getattr(obj, "medio", "foto"), getattr(obj, "segundo", None), VISTA_PREVIA, 240)

    @admin.display(description="En la web")
    def ver_en_la_web(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">Ver</a>', obj.get_absolute_url())


class FilaFijaAdmin(TextosLargos, admin.ModelAdmin):
    """Filas que existen siempre: se cambian, pero no se agregan ni se borran."""

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ConfiguracionSitio)
class ConfiguracionSitioAdmin(FilaFijaAdmin):
    fieldsets = (
        ("Entidad", {"fields": ("nombre", "nombre_legal", "nit", "anio_fundacion")}),
        (
            "Contacto",
            {
                "fields": ("telefono", "whatsapp", "correo"),
                "description": "Cambian en toda la web y en el portal de certificados.",
            },
        ),
        ("Ubicación", {"fields": ("direccion", "barrio", "latitud", "longitud", "mapa_embebido")}),
        ("Redes sociales", {"fields": ("facebook", "instagram")}),
    )

    def changelist_view(self, request, extra_context=None):
        # Hay una sola configuración: la lista lleva directo a editarla.
        if not self.has_view_or_change_permission(request):
            return super().changelist_view(request, extra_context)
        ConfiguracionSitio.objects.get_or_create(pk=1)
        return redirect(reverse("admin:sitio_configuracionsitio_change", args=[1]))


@admin.register(Tarjeta)
class TarjetaAdmin(ContenidoAdmin):
    list_display = ("icono_html", "nombre", "grupo", "miniatura", "orden", "visible", "ver_en_la_web")
    list_display_links = ("nombre",)
    list_filter = ("grupo", "visible", "mostrar_en_inicio")
    search_fields = ("nombre", "entrada", "puntos")
    fieldsets = (
        (None, {"fields": ("grupo", "nombre", "icono", "destacada")}),
        ("Detalle", {"fields": ("entrada", "puntos")}),
        (
            "Imagen (opcional)",
            {"fields": ("subir_imagen", "imagen", "vista_previa", "imagen_alt", "recorte", "medio", "segundo")},
        ),
        (
            "Botón (opcional)",
            {"fields": ("boton_texto", "boton_whatsapp", "boton_url", "boton_estilo")},
        ),
        ("Inicio", {"fields": ("mostrar_en_inicio", "nombre_inicio")}),
        ORDEN_Y_VISIBILIDAD,
    )

    @admin.display(description="Icono")
    def icono_html(self, obj):
        datos = ICONOS.get(obj.icono)
        if not datos:
            return "—"
        return mark_safe(datos[1].replace("<svg ", '<svg width="22" height="22" aria-hidden="true" ', 1))


@admin.register(Publicacion)
class PublicacionAdmin(ContenidoAdmin):
    list_display = ("titulo", "miniatura", "etiqueta", "fecha", "orden", "visible", "mostrar_en_inicio", "ver_en_la_web")
    list_display_links = ("titulo",)
    list_filter = ("etiqueta", "visible", "mostrar_en_inicio")
    search_fields = ("titulo", "texto")
    fieldsets = (
        (None, {"fields": ("titulo", "texto", "etiqueta", "fecha", "mostrar_en_inicio")}),
        ("Imagen", {"fields": ("subir_imagen", "imagen", "vista_previa", "imagen_alt", "medio", "segundo")}),
        ORDEN_Y_VISIBILIDAD,
    )


@admin.register(ImagenGaleria)
class ImagenGaleriaAdmin(ContenidoAdmin):
    list_display = ("etiqueta", "miniatura", "galeria", "orden", "visible", "ver_en_la_web")
    list_display_links = ("etiqueta",)
    list_filter = ("galeria", "visible")
    search_fields = ("etiqueta", "imagen_alt")
    fieldsets = (
        (None, {"fields": ("galeria", "etiqueta")}),
        ("Imagen", {"fields": ("subir_imagen", "imagen", "vista_previa", "imagen_alt", "medio")}),
        ORDEN_Y_VISIBILIDAD,
    )


@admin.register(Consejo)
class ConsejoAdmin(ContenidoAdmin):
    form = forms.ModelForm
    list_display = ("titulo", "orden", "visible", "mostrar_en_inicio", "ver_en_la_web")
    list_display_links = ("titulo",)
    list_filter = ("visible", "mostrar_en_inicio")
    readonly_fields = ()
    fieldsets = (
        (None, {"fields": ("titulo", "icono", "texto")}),
        ("Inicio", {"fields": ("mostrar_en_inicio", "texto_inicio")}),
        ORDEN_Y_VISIBILIDAD,
    )


@admin.register(PreguntaFrecuente)
class PreguntaFrecuenteAdmin(ContenidoAdmin):
    form = forms.ModelForm
    list_display = ("pregunta", "orden", "visible", "ver_en_la_web")
    list_display_links = ("pregunta",)
    list_filter = ("visible",)
    readonly_fields = ()
    fields = ("pregunta", "respuesta", "orden", "visible")


@admin.register(ImagenDestacada)
class ImagenDestacadaAdmin(FilaFijaAdmin):
    form = FormularioConImagen
    list_display = ("lugar", "miniatura", "imagen_alt", "ver_en_la_web")
    readonly_fields = ("lugar", "vista_previa")
    fields = ("lugar", "subir_imagen", "imagen", "vista_previa", "imagen_alt")

    miniatura = ContenidoAdmin.miniatura
    vista_previa = ContenidoAdmin.vista_previa
    ver_en_la_web = ContenidoAdmin.ver_en_la_web


@admin.register(Pagina)
class PaginaAdmin(FilaFijaAdmin):
    form = FormularioPagina
    list_display = ("nombre", "titulo", "ver_en_la_web")
    readonly_fields = ("nombre", "vista_previa")
    fieldsets = (
        (None, {"fields": ("nombre",)}),
        ("Google y la pestaña", {"fields": ("titulo", "descripcion")}),
        (
            "Al compartir en redes",
            {"fields": ("og_titulo", "og_descripcion", "subir_imagen", "og_imagen", "vista_previa", "og_imagen_alt")},
        ),
    )

    @admin.display(description="Vista previa")
    def vista_previa(self, obj):
        return imagen_html(obj.og_imagen, "foto", None, "f_auto,q_auto,w_1200,h_630,c_fill,g_auto", 300)

    ver_en_la_web = ContenidoAdmin.ver_en_la_web
