"""Formularios del panel para el contenido de la web: subida de imágenes a Cloudinary (plan §7)."""

from django import forms
from django.core.exceptions import ValidationError

from . import cloudinary

AYUDA_SUBIDA = f"{cloudinary.FORMATOS}, hasta 10 MB. Al guardar, reemplaza a la imagen de abajo."
AYUDA_SIN_CLOUDINARY = (
    "La subida no está disponible en este servidor. Escriba abajo el nombre de una imagen que ya "
    "esté en Cloudinary."
)


class FormularioConImagen(forms.ModelForm):
    """Agrega «Subir imagen» al campo que guarda el public_id (`campo_imagen`).

    Con archivo, la imagen se sube al guardar y su public_id reemplaza al escrito. Sin archivo, vale
    lo escrito. Los videos solo se cambian escribiendo su nombre (la subida de video es la P2 T373).
    """

    campo_imagen = "imagen"

    subir_imagen = forms.FileField(
        label="Subir imagen",
        required=False,
        help_text=AYUDA_SUBIDA,
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        campo = self.fields.get(self.campo_imagen)
        if campo is not None:
            # Puede llegar vacío si se sube un archivo: la falta se revisa en clean().
            self._imagen_obligatoria = campo.required
            campo.required = False
        if not cloudinary.habilitada():
            self.fields["subir_imagen"].disabled = True
            self.fields["subir_imagen"].help_text = AYUDA_SIN_CLOUDINARY

    def clean_subir_imagen(self):
        archivo = self.cleaned_data.get("subir_imagen")
        if not archivo:
            return None
        if archivo.size > cloudinary.MAX_BYTES:
            raise ValidationError("La imagen pesa más de 10 MB. Redúzcala o use otra.")
        cabecera = archivo.read(12)
        archivo.seek(0)
        if cloudinary.tipo_de_imagen(cabecera) is None:
            raise ValidationError(f"El archivo no es una imagen {cloudinary.FORMATOS}.")
        return archivo

    def clean(self):
        datos = super().clean()
        archivo = datos.get("subir_imagen")
        if archivo and datos.get("medio") == "video":
            self.add_error("subir_imagen", "Los videos se cambian escribiendo su nombre en Cloudinary.")
            return datos
        if archivo:
            # Se sube solo si el resto del formulario está bien, para no dejar imágenes sueltas.
            if self.errors or self._falta_descripcion(datos):
                return datos
            try:
                datos[self.campo_imagen] = cloudinary.subir(archivo)
            except cloudinary.ErrorDeSubida as error:
                self.add_error("subir_imagen", str(error))
        elif getattr(self, "_imagen_obligatoria", False) and not datos.get(self.campo_imagen):
            self.add_error(self.campo_imagen, "Suba una imagen o escriba su nombre en Cloudinary.")
        return datos

    def _falta_descripcion(self, datos):
        campo_alt = f"{self.campo_imagen}_alt"
        if campo_alt in self.fields and not datos.get(campo_alt):
            self.add_error(campo_alt, "Describa la imagen.")
            return True
        return False


class FormularioPagina(FormularioConImagen):
    campo_imagen = "og_imagen"
