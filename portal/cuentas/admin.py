"""Panel administrativo de cuentas de establecimientos."""

from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from certificados.admin import CertificadoInline, etiqueta_estado

from .forms import PanelLoginForm, UsuarioChangeForm, UsuarioCreationForm
from .models import IntentoFallido, Usuario
from .utils import generar_password

# El login del panel pasa por el mismo freno de intentos que el del portal.
admin.site.login_form = PanelLoginForm


def aviso_credenciales(request, usuario, password, titulo):
    """Muestra las credenciales una sola vez, para poder entregarlas.

    La contraseña se guarda cifrada: después de esta pantalla ya no hay forma
    de consultarla, solo de generar otra.
    """
    url = request.build_absolute_uri(reverse("portal:login"))
    messages.warning(
        request,
        format_html(
            "<strong>{}</strong><br>"
            "Entregue estos datos al establecimiento. No se volverán a mostrar.<br>"
            "Página: <code>{}</code><br>"
            "Usuario (NIT o cédula): <code style='font-size:1.1em'>{}</code><br>"
            "Contraseña: <code style='font-size:1.1em'>{}</code>",
            titulo,
            url,
            usuario.documento,
            password,
        ),
    )


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    add_form = UsuarioCreationForm
    form = UsuarioChangeForm
    model = Usuario
    inlines = [CertificadoInline]
    # La plantilla de alta que trae UserAdmin avisa de que "después podrá editar
    # más opciones", y aquí no aplica: la cuenta y su certificado se crean juntos.
    add_form_template = None

    list_display = (
        "nombre",
        "documento",
        "telefono",
        "estado_certificado",
        "total_certificados",
        "is_active",
        "ultimo_acceso",
    )
    list_display_links = ("nombre", "documento")
    list_filter = ("is_active", "es_administrativo", "tipo_documento")
    search_fields = ("documento", "establecimiento", "responsable", "email", "telefono")
    ordering = ("establecimiento", "documento")
    readonly_fields = ("last_login", "date_joined", "resumen_certificados")
    actions = ["restablecer_password", "activar", "desactivar"]
    list_per_page = 50

    fieldsets = (
        (
            "Acceso",
            {
                "fields": ("tipo_documento", "documento", "password"),
                "description": (
                    "El documento es el usuario con el que entra el establecimiento."
                ),
            },
        ),
        (
            "Establecimiento",
            {
                "fields": (
                    "establecimiento",
                    "responsable",
                    "direccion",
                    "telefono",
                    "email",
                )
            },
        ),
        ("Certificados", {"fields": ("resumen_certificados",)}),
        ("Uso interno", {"fields": ("notas", "is_active", "debe_cambiar_password")}),
        ("Registro", {"fields": ("last_login", "date_joined"), "classes": ("collapse",)}),
    )

    fieldsets_permisos = (
        "Permisos",
        {
            "classes": ("collapse",),
            "fields": (
                "es_administrativo",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            ),
        },
    )

    add_fieldsets = (
        (
            "Acceso",
            {
                "fields": ("tipo_documento", "documento", "password"),
                "description": (
                    "Escriba el NIT o la cédula tal como lo va a recordar el "
                    "establecimiento. Los puntos y guiones se quitan solos."
                ),
            },
        ),
        (
            "Establecimiento",
            {
                "fields": (
                    "establecimiento",
                    "responsable",
                    "direccion",
                    "telefono",
                    "email",
                )
            },
        ),
        ("Uso interno", {"fields": ("notas",)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("certificados")

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        # Los permisos solo los toca un superusuario: si no, cualquier
        # administrativo podría ascenderse a sí mismo.
        if obj is not None and request.user.is_superuser:
            fieldsets = tuple(fieldsets) + (self.fieldsets_permisos,)
        return fieldsets

    # -- Columnas del listado ----------------------------------------------
    @admin.display(description="Establecimiento", ordering="establecimiento")
    def nombre(self, obj):
        return obj.get_full_name()

    @admin.display(description="Certificado")
    def estado_certificado(self, obj):
        certificados = list(obj.certificados.all())
        if not certificados:
            return format_html('<span class="estado estado--falta">Sin certificado</span>')
        return etiqueta_estado(certificados[0])

    @admin.display(description="Total")
    def total_certificados(self, obj):
        return len(obj.certificados.all())

    @admin.display(description="Último ingreso", ordering="last_login")
    def ultimo_acceso(self, obj):
        return obj.last_login or "Nunca"

    @admin.display(description="Historial")
    def resumen_certificados(self, obj):
        certificados = list(obj.certificados.all()) if obj and obj.pk else []
        if not certificados:
            return "Todavía no tiene certificados. Suba el primero más abajo."
        return format_html_join(
            "",
            '<div style="margin-bottom:4px">{} · expedido {} · vence {} · '
            '<a href="{}" target="_blank" rel="noopener">abrir</a></div>',
            (
                (
                    etiqueta_estado(c),
                    c.fecha_expedicion.strftime("%d/%m/%Y"),
                    c.fecha_vencimiento.strftime("%d/%m/%Y") if c.fecha_vencimiento else "—",
                    reverse("portal:descargar", args=[c.pk]),
                )
                for c in certificados
            ),
        )

    # -- Guardado -----------------------------------------------------------
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        password = getattr(form, "password_generada", None)
        if password:
            aviso_credenciales(request, obj, password, "Cuenta creada")

    def save_formset(self, request, form, formset, change):
        instancias = formset.save(commit=False)
        for borrado in formset.deleted_objects:
            borrado.delete()
        for instancia in instancias:
            if isinstance(instancia, formset.model) and not instancia.creado_por_id:
                instancia.creado_por = request.user
            instancia.save()
        formset.save_m2m()

    # -- Acciones -----------------------------------------------------------
    @admin.action(description="Restablecer contraseña (genera una nueva)")
    def restablecer_password(self, request, queryset):
        for usuario in queryset:
            nueva = generar_password()
            usuario.set_password(nueva)
            usuario.debe_cambiar_password = True
            usuario.save(update_fields=["password", "debe_cambiar_password"])
            aviso_credenciales(
                request, usuario, nueva, f"Nueva contraseña · {usuario.get_full_name()}"
            )

    @admin.action(description="Activar el acceso")
    def activar(self, request, queryset):
        actualizadas = queryset.update(is_active=True)
        self.message_user(
            request, f"{actualizadas} cuenta(s) activadas.", messages.SUCCESS
        )

    @admin.action(description="Bloquear el acceso (conserva el historial)")
    def desactivar(self, request, queryset):
        actualizadas = queryset.exclude(pk=request.user.pk).update(is_active=False)
        self.message_user(
            request, f"{actualizadas} cuenta(s) bloqueadas.", messages.SUCCESS
        )


@admin.register(IntentoFallido)
class IntentoFallidoAdmin(admin.ModelAdmin):
    list_display = ("momento", "documento", "ip")
    list_filter = ("momento",)
    search_fields = ("documento", "ip")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
