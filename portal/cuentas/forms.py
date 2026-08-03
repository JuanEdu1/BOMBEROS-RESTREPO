"""Formularios de acceso y de gestión de cuentas."""

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    ReadOnlyPasswordHashField,
)

from .models import Usuario
from .utils import generar_password, normalizar_documento

CAMPOS_PERFIL = (
    "documento",
    "tipo_documento",
    "establecimiento",
    "responsable",
    "direccion",
    "telefono",
    "email",
    "notas",
)


class LoginForm(AuthenticationForm):
    """Acceso del establecimiento con su documento."""

    error_messages = {
        "invalid_login": (
            "El documento o la contraseña no coinciden. Revise que el documento "
            "esté completo y que la contraseña respete mayúsculas y guiones."
        ),
        "inactive": (
            "Esta cuenta está inactiva. Comuníquese con la estación de bomberos."
        ),
    }

    username = forms.CharField(
        label="NIT o cédula",
        max_length=20,
        strip=True,
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "autocapitalize": "off",
                "spellcheck": "false",
                "placeholder": "Ej.: 822006554",
            }
        ),
        help_text="Puede escribirlo con o sin puntos y guiones.",
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"autocomplete": "current-password", "autocapitalize": "off"}
        ),
    )

    def clean_username(self):
        return normalizar_documento(self.cleaned_data.get("username"))


class CambiarPasswordForm(PasswordChangeForm):
    """Cambio de contraseña desde el portal."""

    old_password = forms.CharField(
        label="Contraseña actual",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
    new_password1 = forms.CharField(
        label="Nueva contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Mínimo 8 caracteres. Evite datos obvios como el mismo NIT.",
    )
    new_password2 = forms.CharField(
        label="Repita la nueva contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )


# ---------------------------------------------------------------------------
# Formularios del panel administrativo
# ---------------------------------------------------------------------------
class UsuarioCreationForm(forms.ModelForm):
    """Alta de un establecimiento.

    La contraseña se genera sola y se muestra una única vez tras guardar
    (ver cuentas/admin.py). El administrativo también puede escribirla.
    """

    password = forms.CharField(
        label="Contraseña",
        required=False,
        strip=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
        help_text=(
            "Déjelo vacío para generar una contraseña automática. "
            "Se mostrará al guardar para poder entregarla al establecimiento."
        ),
    )

    class Meta:
        model = Usuario
        fields = CAMPOS_PERFIL

    def clean_documento(self):
        documento = normalizar_documento(self.cleaned_data.get("documento"))
        if Usuario.objects.filter(documento=documento).exists():
            raise forms.ValidationError(
                "Ya existe una cuenta con este documento. Búsquela en el listado "
                "y súbale el certificado nuevo en vez de crear otra."
            )
        return documento

    def clean(self):
        datos = super().clean()
        if not datos.get("establecimiento") and not datos.get("responsable"):
            raise forms.ValidationError(
                "Indique al menos el nombre del establecimiento o el responsable."
            )
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        # Se guarda en el formulario para que el admin pueda mostrarla al final.
        self.password_generada = self.cleaned_data.get("password") or generar_password()
        usuario.set_password(self.password_generada)
        usuario.debe_cambiar_password = True
        if commit:
            usuario.save()
            self.save_m2m()
        return usuario


class UsuarioChangeForm(forms.ModelForm):
    """Edición de una cuenta existente. La contraseña no se edita aquí."""

    password = ReadOnlyPasswordHashField(
        label="Contraseña",
        help_text=(
            "Las contraseñas se guardan cifradas y no se pueden consultar. "
            "Para generar una nueva y poder dictarla, use la acción "
            "«Restablecer contraseña» del listado de cuentas; para escribir una "
            'concreta, <a href="../password/">use este formulario</a>.'
        ),
    )

    class Meta:
        model = Usuario
        fields = "__all__"

    def clean_documento(self):
        return normalizar_documento(self.cleaned_data.get("documento"))
