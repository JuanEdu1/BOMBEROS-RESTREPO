"""Formularios del certificado bomberil: consulta pública y alta en el panel."""

from django import forms
from django.db.models import Q

from cuentas.utils import normalizar_documento

from .models import (
    CLAVE_DIGITOS,
    CertificadoBomberil,
    ClaveDescarga,
    SolicitudCertificado,
    TipoCertificado,
    normalizar_clave,
    validar_longitud_documento,
)
from .utils import normalizar_whatsapp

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
    # Clave dinámica (spec 006): la genera el personal y llega por WhatsApp.
    clave = forms.CharField(
        label="Clave de descarga",
        max_length=12,
        help_text="Los 6 números que le enviamos por WhatsApp.",
        error_messages={"required": "Escriba la clave que le enviamos por WhatsApp."},
        widget=forms.TextInput(
            attrs={
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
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

    def clean_clave(self):
        clave = normalizar_clave(self.cleaned_data["clave"])
        if len(clave) != CLAVE_DIGITOS:
            raise forms.ValidationError(
                f"La clave tiene {CLAVE_DIGITOS} números. Revise el mensaje de WhatsApp."
            )
        return clave


class GenerarClaveForm(forms.ModelForm):
    """Alta de una clave dinámica en el panel (spec 006)."""

    documento = forms.CharField(
        label="Número de documento",
        max_length=LARGO_ESCRITO,
        help_text="Con o sin puntos. Debe tener al menos un certificado publicado.",
    )
    whatsapp = forms.CharField(
        label="WhatsApp de la persona",
        max_length=LARGO_ESCRITO,
        required=False,
        help_text=(
            "Opcional. Si lo escribe, el botón abre ese chat; si no, usted elige el "
            "chat en WhatsApp. No se guarda."
        ),
        widget=forms.TextInput(attrs={"inputmode": "tel", "autocomplete": "off"}),
    )

    class Meta:
        model = ClaveDescarga
        fields = ["documento"]

    def clean_documento(self):
        documento = normalizar_documento(self.cleaned_data["documento"])
        validar_longitud_documento(documento)
        if not CertificadoBomberil.objects.publicados().filter(documento=documento).exists():
            raise forms.ValidationError(
                "No hay certificados publicados para este documento. Cárguelo o "
                "publíquelo primero, y después genere la clave."
            )
        return documento

    def clean_whatsapp(self):
        valor = self.cleaned_data.get("whatsapp", "")
        if not valor.strip():
            return ""
        return normalizar_whatsapp(valor)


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


class SolicitudForm(forms.ModelForm):
    """Solicitud pública del certificado (spec 004 HU-1 y HU-3)."""

    documento = forms.CharField(
        label="Número de documento",
        max_length=LARGO_ESCRITO,
        help_text="Escríbalo con o sin puntos.",
        error_messages={"required": "Escriba su número de documento."},
        widget=forms.TextInput(
            attrs={"inputmode": "numeric", "autocomplete": "off", "spellcheck": "false"}
        ),
    )
    curso = forms.ModelChoiceField(
        label="Curso",
        queryset=TipoCertificado.objects.none(),
        required=False,
        empty_label="Otro o no lo recuerdo",
        help_text="Si no está en la lista, elija «Otro o no lo recuerdo» y escríbalo abajo.",
    )
    # Declarado aquí y no desde el modelo: escrito con espacios, guiones o «+57»
    # supera los 16 caracteres del número ya normalizado.
    whatsapp = forms.CharField(
        label="WhatsApp",
        max_length=LARGO_ESCRITO,
        help_text="Le escribiremos a este número cuando su certificado esté listo.",
        error_messages={"required": "Escriba su número de WhatsApp."},
        widget=forms.TextInput(
            attrs={"inputmode": "tel", "autocomplete": "tel", "placeholder": "Ej.: 310 123 4567"}
        ),
    )
    autorizacion_datos = forms.BooleanField(
        label=(
            "Autorizo al Cuerpo de Bomberos Voluntarios de Restrepo a usar mis datos para "
            "atender esta solicitud y escribirme por WhatsApp (Ley 1581 de 2012)."
        ),
        error_messages={"required": "Sin su autorización no podemos atender la solicitud."},
    )
    # Campo trampa, como en la consulta: si llega lleno, no se guarda nada.
    sitio_web = forms.CharField(
        label="Deje este campo vacío",
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    class Meta:
        model = SolicitudCertificado
        fields = (
            "tipo_documento",
            "documento",
            "nombre_completo",
            "curso",
            "curso_otro",
            "fecha_curso",
            "whatsapp",
            "comentario",
            "autorizacion_datos",
        )
        labels = {
            "nombre_completo": "Nombre completo",
            "curso_otro": "¿Qué curso hizo?",
            "fecha_curso": "¿Cuándo lo hizo?",
            "comentario": "¿Algo más que debamos saber?",
        }
        help_texts = {
            "nombre_completo": "Como aparece en su documento.",
            "curso_otro": "Solo si no lo encontró en la lista.",
            "fecha_curso": "Mes y año aproximados. Por ejemplo: marzo de 2026.",
            "comentario": "Opcional. Por ejemplo, la empresa con la que hizo el curso.",
        }
        error_messages = {
            "nombre_completo": {"required": "Escriba su nombre completo."},
            "fecha_curso": {"required": "Escriba cuándo hizo el curso, aunque sea aproximado."},
        }
        widgets = {
            "nombre_completo": forms.TextInput(attrs={"autocomplete": "name"}),
            "fecha_curso": forms.TextInput(attrs={"placeholder": "Ej.: marzo de 2026"}),
            "comentario": forms.Textarea(attrs={"rows": 3, "maxlength": 500}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["curso"].queryset = TipoCertificado.objects.filter(activo=True)

    def clean_documento(self):
        documento = normalizar_documento(self.cleaned_data["documento"])
        validar_longitud_documento(documento)
        return documento

    def clean_nombre_completo(self):
        nombre = " ".join(self.cleaned_data["nombre_completo"].split())
        if len(nombre.split(" ")) < 2:
            raise forms.ValidationError("Escriba su nombre y sus apellidos.")
        return nombre

    def clean_whatsapp(self):
        return normalizar_whatsapp(self.cleaned_data["whatsapp"])

    def clean(self):
        datos = super().clean()
        curso = datos.get("curso")
        otro = " ".join((datos.get("curso_otro") or "").split())
        if curso is not None:
            datos["curso_otro"] = ""
        elif not otro:
            self.add_error("curso_otro", "Elija su curso en la lista o escriba cuál fue.")
        else:
            datos["curso_otro"] = otro
        return datos
