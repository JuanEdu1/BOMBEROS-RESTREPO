"""Formularios del certificado bomberil: consulta pública y alta en el panel."""

from django import forms
from django.db.models import Q

from cuentas.utils import normalizar_documento

from .models import CertificadoBomberil, TipoCertificado, validar_longitud_documento

# Margen para que quepan puntos, espacios y guiones antes de normalizar.
LARGO_ESCRITO = 30


class ConsultaForm(forms.Form):
    documento = forms.CharField(
        label="Número de documento",
        max_length=LARGO_ESCRITO,
        help_text="Escríbalo con o sin puntos.",
        error_messages={"required": "Escriba su número de documento."},
        widget=forms.TextInput(
            attrs={
                "inputmode": "numeric",
                "autocomplete": "off",
                "autocapitalize": "off",
                "spellcheck": "false",
            }
        ),
    )
    # Campo trampa: invisible para las personas. Los programas que llenan todos
    # los campos lo completan y su consulta se responde sin resultados. Se usa
    # en vez de un CAPTCHA, que pondría cookies de terceros (plan.md DT-7).
    sitio_web = forms.CharField(
        label="Deje este campo vacío",
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    def clean_documento(self):
        documento = normalizar_documento(self.cleaned_data["documento"])
        validar_longitud_documento(documento)
        return documento


class CertificadoBomberilAdminForm(forms.ModelForm):
    documento = forms.CharField(
        label="Número de documento",
        max_length=LARGO_ESCRITO,
        help_text="Con o sin puntos: se guarda solo con números y letras.",
    )

    class Meta:
        model = CertificadoBomberil
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        campo_tipo = self.fields.get("tipo")
        if campo_tipo is not None:
            # Solo cursos activos, más el actual si se edita un certificado de
            # un curso que ya se desactivó.
            filtro = Q(activo=True)
            if self.instance.pk and self.instance.tipo_id:
                filtro |= Q(pk=self.instance.tipo_id)
            campo_tipo.queryset = TipoCertificado.objects.filter(filtro)

        campo_autorizacion = self.fields.get("autorizacion_titular")
        if campo_autorizacion is not None:
            # Supuesto de PA-3 (spec.md §7): sin autorización no se publica.
            campo_autorizacion.required = True
            campo_autorizacion.error_messages["required"] = (
                "Sin la autorización del titular el certificado no se puede "
                "publicar en la consulta."
            )

    def clean_documento(self):
        documento = normalizar_documento(self.cleaned_data["documento"])
        validar_longitud_documento(documento)
        return documento
