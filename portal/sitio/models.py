"""Contenido editable de la web pública (spec 003, plan §5).

Todo lo que se escribe aquí se muestra escapado; las únicas marcas permitidas son las del filtro
`texto_simple` (**negrita**, _{subíndice} y saltos de línea). Las imágenes se guardan como `public_id`
de Cloudinary y la URL se arma en la plantilla con las mismas transformaciones de siempre (D7).
"""

import re

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from urllib.parse import quote

from .iconos import OPCIONES_ICONO

AYUDA_MARCAS = "Escriba **así** para poner negrita y CO_{2} para un subíndice."
AYUDA_IMAGEN = (
    "Suba una imagen nueva o escriba el nombre que ya tiene en Cloudinary "
    "(por ejemplo, bomberos-restrepo/foto-grupal)."
)

validar_public_id = RegexValidator(
    r"^[A-Za-z0-9_\-/.]+$",
    "Solo letras sin tilde, números, guiones, guiones bajos, puntos y barras.",
)


def solo_digitos(valor):
    return re.sub(r"\D", "", valor or "")


def en_la_web(slug, ancla=""):
    """Dirección de una página de la web, con su ancla: el enlace «Ver en la web» del panel."""
    base = reverse("sitio:inicio") if slug == "index" else reverse("sitio:pagina", args=[slug])
    return f"{base}#{ancla}" if ancla else base


class Ordenable(models.Model):
    orden = models.PositiveSmallIntegerField(
        default=0, help_text="Las de número menor salen primero."
    )
    visible = models.BooleanField(default=True, help_text="Desmárquela para ocultarla sin borrarla.")
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ("orden", "pk")


# --------------------------------------------------------------------------- configuración


class ConfiguracionSitio(models.Model):
    """Una sola fila: los datos de la entidad que se repiten en toda la web y en el portal (D12)."""

    nombre = models.CharField(
        "nombre de la entidad", max_length=120, default="Cuerpo de Bomberos Voluntarios de Restrepo"
    )
    nombre_legal = models.CharField(
        "razón social", max_length=160, default="Cuerpo de Bomberos Voluntarios Restrepo Meta"
    )
    nit = models.CharField("NIT", max_length=20, default="822006554-8")
    anio_fundacion = models.PositiveSmallIntegerField(
        "año de fundación", default=2003, help_text="Con él se calculan los «+23 años»."
    )
    telefono = models.CharField(
        "teléfono de la estación",
        max_length=20,
        default="310 399 7890",
        help_text="Como se lee en la web, por ejemplo 310 399 7890.",
    )
    whatsapp = models.CharField(
        "WhatsApp",
        max_length=16,
        default="573103997890",
        help_text="Número que recibe los mensajes de la web. Escriba el celular de 10 dígitos.",
    )
    correo = models.EmailField("correo", default="bomberosrestrepo@hotmail.es")
    direccion = models.CharField(
        "dirección", max_length=80, default="Calle 10 #2A", help_text="Sin el barrio ni el municipio."
    )
    barrio = models.CharField(max_length=60, default="La Plazuela")
    latitud = models.DecimalField(max_digits=9, decimal_places=6, default=4.256225)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, default=-73.571052)
    mapa_embebido = models.URLField(
        "mapa de Google (insertar)",
        max_length=600,
        default=(
            "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d7957.629815788822!2d-73.57105181045802"
            "!3d4.256225482157726!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x8e3fd380e5f66e4f"
            "%3A0xefad17445aad64b8!2sCuerpo%20De%20Bomberos%20Voluntarios%20De%20Restrepo!5e0!3m2!1sen!2sco"
            "!4v1782794023115!5m2!1sen!2sco"
        ),
        help_text="En Google Maps: Compartir → Insertar un mapa → copie solo la dirección que va en src=\"…\".",
    )
    facebook = models.URLField(default="https://www.facebook.com/bomberos.restrepometa")
    instagram = models.URLField(default="https://www.instagram.com/bomberosrestrepometa")
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "configuración del sitio"
        verbose_name_plural = "configuración del sitio"

    def __str__(self):
        return "Datos de la entidad"

    def clean(self):
        from bomberil.utils import normalizar_whatsapp

        try:
            self.whatsapp = normalizar_whatsapp(self.whatsapp)
        except ValidationError as error:
            raise ValidationError({"whatsapp": error.messages})
        digitos = solo_digitos(self.telefono)
        if len(digitos) != 10:
            raise ValidationError({"telefono": "Escriba el número de 10 dígitos, por ejemplo 310 399 7890."})

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("La configuración del sitio no se puede borrar.")

    @classmethod
    def cargar(cls):
        """La fila guardada o, si todavía no existe, una con los valores de siempre (sin guardar)."""
        return cls.objects.filter(pk=1).first() or cls(pk=1)

    @property
    def telefono_e164(self):
        return "+57" + solo_digitos(self.telefono)

    @property
    def whatsapp_url(self):
        return f"https://wa.me/{self.whatsapp}"

    def whatsapp_con(self, mensaje):
        return f"{self.whatsapp_url}?text={quote(mensaje, safe='')}"

    def get_absolute_url(self):
        return en_la_web("contacto")


# --------------------------------------------------------------------------- tarjetas


class Medio(models.TextChoices):
    FOTO = "foto", "Foto"
    VIDEO = "video", "Video (se muestra un cuadro del video)"


class Tarjeta(Ordenable):
    """Los cuadros que se abren en una ventana con el detalle: servicios, principios, ventas…"""

    class Grupo(models.TextChoices):
        SERVICIOS = "servicios", "Servicios"
        NATURALEZA = "naturaleza", "Quiénes somos · Naturaleza"
        PRINCIPIOS = "principios", "Quiénes somos · Principios"
        FINANCIACION = "financiacion", "Quiénes somos · Financiación"
        VENTAS = "ventas", "Certificado y ventas · Equipos"
        DONACIONES = "donaciones", "Donaciones · Formas de ayudar"

    class Recorte(models.TextChoices):
        AFICHE = "afiche", "Afiche vertical (3:4)"
        FOTO = "foto", "Foto horizontal (3:2)"

    class Estilo(models.TextChoices):
        SECUNDARIO = "secundario", "Contorno"
        PRIMARIO = "primario", "Rojo"

    grupo = models.CharField(max_length=14, choices=Grupo.choices, db_index=True)
    icono = models.CharField(max_length=60, choices=OPCIONES_ICONO)
    destacada = models.BooleanField(
        default=False, help_text="Pinta el icono con el color de acento."
    )
    nombre = models.CharField(max_length=80)
    entrada = models.CharField(
        "texto principal", max_length=300, help_text="La frase que abre el detalle. " + AYUDA_MARCAS
    )
    puntos = models.TextField(
        blank=True, help_text="Uno por línea. " + AYUDA_MARCAS
    )
    imagen = models.CharField(
        max_length=200, blank=True, validators=[validar_public_id], help_text=AYUDA_IMAGEN
    )
    medio = models.CharField(max_length=6, choices=Medio.choices, default=Medio.FOTO)
    segundo = models.PositiveSmallIntegerField(
        "segundo del video", null=True, blank=True, help_text="Solo para video: el cuadro que se muestra."
    )
    recorte = models.CharField(
        "forma de la imagen", max_length=8, choices=Recorte.choices, default=Recorte.AFICHE
    )
    imagen_alt = models.CharField(
        "descripción de la imagen",
        max_length=250,
        blank=True,
        help_text="Qué se ve en la imagen, para quien no puede verla.",
    )
    boton_texto = models.CharField("texto del botón", max_length=60, blank=True)
    boton_whatsapp = models.CharField(
        "mensaje de WhatsApp",
        max_length=200,
        blank=True,
        help_text="Si lo escribe, el botón abre WhatsApp con este mensaje y el número de la configuración.",
    )
    boton_url = models.CharField(
        "dirección del botón",
        max_length=200,
        blank=True,
        help_text="Si el botón no es de WhatsApp: una página de la web (/contacto.html) o una dirección completa.",
    )
    boton_estilo = models.CharField(
        "estilo del botón", max_length=10, choices=Estilo.choices, default=Estilo.SECUNDARIO
    )
    mostrar_en_inicio = models.BooleanField(
        "mostrar en Inicio", default=False, help_text="Solo para servicios: sale en la portada."
    )
    nombre_inicio = models.CharField(
        "nombre en Inicio", max_length=80, blank=True, help_text="Más corto, si hace falta. Vacío: el mismo nombre."
    )

    class Meta(Ordenable.Meta):
        verbose_name = "tarjeta"
        verbose_name_plural = "tarjetas"
        ordering = ("grupo", "orden", "pk")

    def __str__(self):
        return self.nombre

    def clean(self):
        if self.boton_texto and not (self.boton_whatsapp or self.boton_url):
            raise ValidationError({"boton_url": "Diga a dónde lleva el botón, o escriba un mensaje de WhatsApp."})
        if (self.boton_whatsapp or self.boton_url) and not self.boton_texto:
            raise ValidationError({"boton_texto": "Falta el texto del botón."})
        if self.imagen and not self.imagen_alt:
            raise ValidationError({"imagen_alt": "Describa la imagen."})
        if self.mostrar_en_inicio and self.grupo != self.Grupo.SERVICIOS:
            raise ValidationError({"mostrar_en_inicio": "Solo los servicios salen en Inicio."})

    def lista_puntos(self):
        return [p.strip() for p in self.puntos.splitlines() if p.strip()]

    def get_absolute_url(self):
        return en_la_web(*{
            self.Grupo.SERVICIOS: ("servicios",),
            self.Grupo.NATURALEZA: ("quienes-somos", "naturaleza"),
            self.Grupo.PRINCIPIOS: ("quienes-somos", "principios"),
            self.Grupo.FINANCIACION: ("quienes-somos", "financiacion"),
            self.Grupo.VENTAS: ("certificado-y-ventas", "ventas"),
            self.Grupo.DONACIONES: ("donaciones",),
        }.get(self.grupo, ("index",)))

    @property
    def boton_externo(self):
        return bool(self.boton_whatsapp) or self.boton_url.startswith("http")


# --------------------------------------------------------------------------- publicaciones


class Publicacion(Ordenable):
    """Noticias y actividades de Comunidad; las marcadas salen también en Inicio."""

    class Etiqueta(models.TextChoices):
        INSTITUCIONAL = "institucional", "Institucional"
        COMUNIDAD = "comunidad", "Comunidad"

    titulo = models.CharField("título", max_length=100)
    texto = models.CharField(max_length=300, help_text=AYUDA_MARCAS)
    medio = models.CharField(max_length=6, choices=Medio.choices, default=Medio.FOTO)
    segundo = models.PositiveSmallIntegerField(
        "segundo del video", null=True, blank=True, help_text="Solo para video: el cuadro que se muestra."
    )
    imagen = models.CharField(
        "imagen o video", max_length=200, validators=[validar_public_id], help_text=AYUDA_IMAGEN
    )
    imagen_alt = models.CharField("descripción de la imagen", max_length=250)
    etiqueta = models.CharField(max_length=14, choices=Etiqueta.choices, default=Etiqueta.COMUNIDAD)
    fecha = models.CharField(
        max_length=20, blank=True, help_text="Se muestra en Inicio. Por ejemplo, 2026 o marzo de 2026."
    )
    mostrar_en_inicio = models.BooleanField("mostrar en Inicio", default=False)

    class Meta(Ordenable.Meta):
        verbose_name = "publicación"
        verbose_name_plural = "publicaciones"

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return en_la_web("comunidad", "noticias-titulo")


class ImagenGaleria(Ordenable):
    class Galeria(models.TextChoices):
        CAMPANAS = "campanas", "Prevención · Campañas"
        COMUNIDAD = "comunidad", "Comunidad · Galería"

    galeria = models.CharField("galería", max_length=10, choices=Galeria.choices, db_index=True)
    imagen = models.CharField(max_length=200, validators=[validar_public_id], help_text=AYUDA_IMAGEN)
    medio = models.CharField(max_length=6, choices=Medio.choices, default=Medio.FOTO)
    imagen_alt = models.CharField("descripción de la imagen", max_length=300)
    etiqueta = models.CharField(
        "texto del enlace",
        max_length=150,
        help_text="Lo que oye quien usa lector de pantalla, por ejemplo «Ver foto del simulacro».",
    )

    class Meta(Ordenable.Meta):
        verbose_name = "imagen de galería"
        verbose_name_plural = "imágenes de galería"
        ordering = ("galeria", "orden", "pk")

    def __str__(self):
        return self.etiqueta

    def get_absolute_url(self):
        if self.galeria == self.Galeria.CAMPANAS:
            return en_la_web("prevencion", "campanas")
        return en_la_web("comunidad", "galeria-titulo")


class Consejo(Ordenable):
    icono = models.CharField(max_length=60, choices=OPCIONES_ICONO)
    titulo = models.CharField("título", max_length=100)
    texto = models.CharField(max_length=400, help_text=AYUDA_MARCAS)
    mostrar_en_inicio = models.BooleanField("mostrar en Inicio", default=False)
    texto_inicio = models.CharField(
        "texto en Inicio", max_length=400, blank=True, help_text="Vacío: el mismo texto."
    )

    class Meta(Ordenable.Meta):
        verbose_name = "consejo de prevención"
        verbose_name_plural = "consejos de prevención"

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return en_la_web("prevencion")


class PreguntaFrecuente(Ordenable):
    pregunta = models.CharField(max_length=200)
    respuesta = models.TextField(help_text=AYUDA_MARCAS + " Los números 119 y 123 se enlazan solos.")

    class Meta(Ordenable.Meta):
        verbose_name = "pregunta frecuente"
        verbose_name_plural = "preguntas frecuentes"

    def __str__(self):
        return self.pregunta

    def get_absolute_url(self):
        return en_la_web("prevencion", "faq")


class ImagenDestacada(models.Model):
    """Las imágenes grandes de las secciones partidas. Los lugares son fijos: solo se cambian."""

    class Lugar(models.TextChoices):
        INICIO_QUIENES = "inicio-quienes", "Inicio · Quiénes somos"
        QUIENES_MISION = "quienes-mision", "Quiénes somos · Misión"
        QUIENES_EQUIPO = "quienes-equipo", "Quiénes somos · Equipo"
        CERTIFICADO = "certificado", "Certificado · Qué es"
        TRANSPARENCIA = "transparencia", "Certificado · Transparencia"
        PREVENCION_1 = "prevencion-1", "Prevención · Primera pieza"
        PREVENCION_2 = "prevencion-2", "Prevención · Segunda pieza"
        VOLUNTARIADO = "voluntariado", "Voluntariado"
        DONACIONES = "donaciones", "Donaciones"

    lugar = models.CharField(max_length=20, choices=Lugar.choices, unique=True)
    imagen = models.CharField(
        max_length=200,
        validators=[validar_public_id],
        help_text=AYUDA_IMAGEN + " Use una imagen con la misma forma que la actual.",
    )
    imagen_alt = models.CharField("descripción de la imagen", max_length=300)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "imagen destacada"
        verbose_name_plural = "imágenes destacadas"
        ordering = ("lugar",)

    def __str__(self):
        return self.get_lugar_display()

    def get_absolute_url(self):
        return en_la_web(*{
            self.Lugar.INICIO_QUIENES: ("index", "quienes-somos"),
            self.Lugar.QUIENES_MISION: ("quienes-somos", "mision"),
            self.Lugar.QUIENES_EQUIPO: ("quienes-somos", "equipo"),
            self.Lugar.CERTIFICADO: ("certificado-y-ventas", "certificado"),
            self.Lugar.TRANSPARENCIA: ("certificado-y-ventas", "transparencia"),
            self.Lugar.PREVENCION_1: ("prevencion",),
            self.Lugar.PREVENCION_2: ("prevencion",),
            self.Lugar.VOLUNTARIADO: ("voluntariado",),
            self.Lugar.DONACIONES: ("donaciones",),
        }.get(self.lugar, ("index",)))


class Pagina(models.Model):
    """Título y textos para buscadores y redes de cada página (SEO). Las páginas son fijas."""

    slug = models.CharField(max_length=40, unique=True, editable=False)
    nombre = models.CharField(max_length=60, editable=False)
    titulo = models.CharField(
        "título de la pestaña", max_length=120, help_text="Lo que sale en Google y en la pestaña del navegador."
    )
    descripcion = models.CharField(
        "descripción", max_length=300, help_text="El texto bajo el título en Google. Unas 150 letras."
    )
    og_titulo = models.CharField("título al compartir", max_length=120)
    og_descripcion = models.CharField("descripción al compartir", max_length=300)
    og_imagen = models.CharField(
        "imagen al compartir",
        max_length=200,
        validators=[validar_public_id],
        help_text="Se recorta a 1200 × 630. " + AYUDA_IMAGEN,
    )
    og_imagen_alt = models.CharField("descripción de esa imagen", max_length=250)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "página (SEO)"
        verbose_name_plural = "páginas (SEO)"
        ordering = ("pk",)

    def __str__(self):
        return self.nombre

    def get_absolute_url(self):
        return en_la_web(self.slug)
