"""Pruebas de la web pública servida por Django (spec 003). Cada clase nombra el criterio que cubre."""

import re

from django.test import TestCase, override_settings
from django.urls import reverse

from .paginas import PAGINAS
from .views import SITEMAP

PUBLICAS = [s for s in PAGINAS if s != "politica-de-datos"]


def ruta(slug):
    return "/" if slug == "index" else f"/{slug}.html"


class RutasDeLaWeb(TestCase):
    """HU-1 y CE-03: las direcciones de la web estática siguen existiendo."""

    def test_las_diez_paginas_responden(self):
        for slug in PAGINAS:
            with self.subTest(slug=slug):
                r = self.client.get(ruta(slug))
                self.assertEqual(r.status_code, 200)
                self.assertTemplateUsed(r, f"sitio/paginas/{slug}.html")
                self.assertContains(r, '<main id="main">')
                self.assertEqual(len(re.findall(r"<h1[\s>]", r.content.decode())), 1)

    def test_index_html_redirige_a_la_raiz(self):
        r = self.client.get("/index.html")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "/")

    def test_el_menu_marca_la_pagina_actual(self):
        for slug in ("index", "servicios", "contacto"):
            with self.subTest(slug=slug):
                html = self.client.get(ruta(slug)).content.decode()
                actual = re.findall(r'<a class="nav__link" href="([^"]+)" aria-current="page">', html)
                self.assertEqual(actual, [ruta(slug)])

    def test_las_paginas_fuera_del_menu_no_marcan_nada(self):
        html = self.client.get("/donaciones.html").content.decode()
        self.assertNotIn('aria-current="page">', html.split('<main id="main">')[0])

    def test_solo_se_aceptan_lecturas(self):
        self.assertEqual(self.client.post("/servicios.html").status_code, 405)

    def test_los_enlaces_internos_son_absolutos(self):
        # La 404 se sirve en cualquier ruta: un enlace relativo se rompería en /a/b/.
        for slug in PAGINAS:
            html = self.client.get(ruta(slug)).content.decode()
            relativos = re.findall(r'href="(?!/|#|https?:|tel:|mailto:)([^"]+)"', html)
            self.assertEqual(relativos, [], slug)


class PaginaNoEncontrada(TestCase):
    """La 404 y la 500 tienen el diseño de la web (D15)."""

    def test_ruta_inexistente(self):
        for url in ("/no-existe.html", "/404.html", "/a/b/c/", "/assets/css/styles.css"):
            with self.subTest(url=url):
                r = self.client.get(url)
                self.assertEqual(r.status_code, 404)
                self.assertTemplateUsed(r, "sitio/404.html")
                self.assertContains(r, "No encontramos esta página", status_code=404)

    def test_slug_con_trucos(self):
        for url in ("/..%2Fbase.html", "/base.html", "/paginas%2Findex.html"):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def test_error_500(self):
        from .views import error_500

        r = error_500(None)
        self.assertEqual(r.status_code, 500)
        self.assertIn("Tuvimos un problema", r.content.decode())


class Indexacion(TestCase):
    """HU-8 y CE-08: noindex, robots.txt, canonical y sitemap según SITIO_INDEXABLE."""

    @override_settings(SITIO_INDEXABLE=False)
    def test_sin_dominio_nada_se_indexa(self):
        for slug in PUBLICAS:
            self.assertContains(self.client.get(ruta(slug)), '<meta name="robots" content="noindex, follow" />')
        r = self.client.get("/robots.txt")
        self.assertEqual(r.content.decode(), "User-agent: *\nDisallow: /\n")
        self.assertEqual(r["Content-Type"], "text/plain; charset=utf-8")

    @override_settings(SITIO_INDEXABLE=True)
    def test_con_dominio_las_paginas_publicas_se_indexan(self):
        for slug in PUBLICAS:
            self.assertNotContains(self.client.get(ruta(slug)), 'name="robots"')
        robots = self.client.get("/robots.txt").content.decode()
        for disallow in ("/certificados/", "/consulta/", reverse("admin:index"), "/salud/"):
            self.assertIn(f"Disallow: {disallow}\n", robots)
        self.assertNotIn("Disallow: /\n", robots)
        self.assertIn("Sitemap: https://bomberosrestrepo.org/sitemap.xml", robots)

    @override_settings(SITIO_INDEXABLE=True)
    def test_la_politica_nunca_se_indexa(self):
        self.assertContains(self.client.get("/politica-de-datos.html"), '<meta name="robots" content="noindex" />')

    @override_settings(SITIO_URL_CANONICA="https://ejemplo.org/")
    def test_canonical_og_y_json_ld_usan_la_direccion_publica(self):
        html = self.client.get("/servicios.html").content.decode()
        self.assertIn('<link rel="canonical" href="https://ejemplo.org/servicios.html" />', html)
        self.assertIn('<meta property="og:url" content="https://ejemplo.org/servicios.html" />', html)
        self.assertIn('"url": "https://ejemplo.org/"', html)
        self.assertNotIn("bomberosrestrepo.org/servicios", html)
        inicio = self.client.get("/").content.decode()
        self.assertIn('<link rel="canonical" href="https://ejemplo.org/" />', inicio)

    def test_sitemap(self):
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/xml; charset=utf-8")
        urls = re.findall(r"<loc>([^<]+)</loc>", r.content.decode())
        self.assertEqual(len(urls), len(SITEMAP))
        self.assertIn("https://bomberosrestrepo.org/", urls)
        self.assertNotIn("https://bomberosrestrepo.org/politica-de-datos.html", urls)

    def test_el_portal_no_tiene_robots_propio(self):
        self.assertEqual(self.client.get("/certificados/robots.txt").status_code, 404)


class Cabeceras(TestCase):
    """RNF-5 y D15: lo que antes ponía Caddy."""

    def test_permissions_policy_y_frame(self):
        r = self.client.get("/")
        self.assertEqual(r["Permissions-Policy"], "camera=(), microphone=(), geolocation=(), interest-cohort=()")
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")

    def test_la_404_tambien_lleva_las_cabeceras(self):
        r = self.client.get("/no-existe.html")
        self.assertIn("Permissions-Policy", r)

    def test_favicon(self):
        r = self.client.get("/favicon.ico")
        self.assertEqual(r.status_code, 302)
        self.assertIn("res.cloudinary.com", r["Location"])


class PortalEnCertificados(TestCase):
    """HU-7 y PA-1: el portal de establecimientos pasa a /certificados/ sin romper enlaces viejos."""

    def test_rutas_nuevas(self):
        self.assertEqual(reverse("portal:login"), "/certificados/")
        self.assertEqual(reverse("portal:panel"), "/certificados/mis-certificados/")
        self.assertEqual(self.client.get("/certificados/").status_code, 200)

    def test_rutas_viejas_redirigen(self):
        casos = {
            "/mis-certificados/": "/certificados/mis-certificados/",
            "/certificado/7/descargar/": "/certificados/certificado/7/descargar/",
            "/cambiar-contrasena/": "/certificados/cambiar-contrasena/",
        }
        for vieja, nueva in casos.items():
            with self.subTest(vieja=vieja):
                r = self.client.get(vieja)
                self.assertEqual(r.status_code, 301)
                self.assertEqual(r["Location"], nueva)

    def test_salir_conserva_el_post(self):
        r = self.client.post("/salir/")
        self.assertEqual(r.status_code, 308)
        self.assertEqual(r["Location"], "/certificados/salir/")

    def test_la_consulta_y_el_panel_no_cambian(self):
        self.assertEqual(reverse("bomberil:consultar"), "/consulta/")
        self.assertEqual(self.client.get("/consulta/").status_code, 200)
        self.assertEqual(self.client.get("/salud/").status_code, 200)

    def test_enlaces_cruzados(self):
        """T317: el menú y la página de certificados llevan al portal y al panel de este mismo sitio."""
        html = self.client.get("/certificado-y-ventas.html").content.decode()
        self.assertIn('<a href="/certificados/">', html)
        self.assertIn(f'<a href="{reverse("admin:index")}" rel="nofollow">', html)
        self.assertIn('href="/consulta/"', html)
        for slug in PAGINAS:
            html = self.client.get(ruta(slug)).content.decode()
            self.assertNotIn("portal-certificados-production", html, slug)
            self.assertNotIn("certificados.bomberosrestrepo.org", html, slug)

    def test_el_portal_vuelve_a_la_web(self):
        html = self.client.get("/certificados/").content.decode()
        self.assertIn('<a href="/">Volver al sitio web</a>', html)
        consulta = self.client.get("/consulta/").content.decode()
        self.assertIn('href="/politica-de-datos.html"', consulta)


# --------------------------------------------------------------------------- Fase 2: contenido editable

import os
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.forms.models import model_to_dict
from django.template import Context, Template

from .models import ConfiguracionSitio, ImagenGaleria, Pagina, Tarjeta

PAGINAS_LOCALES = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "por-defecto"},
    "paginas": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "paginas-prueba"},
}
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


def html_de(slug, client):
    return client.get(ruta(slug)).content.decode()


class ContenidoInicial(TestCase):
    """T331: la migración 0002 deja el contenido de la web estática."""

    def test_conteos(self):
        from .models import Consejo, ImagenDestacada, PreguntaFrecuente, Publicacion

        self.assertEqual(ConfiguracionSitio.objects.count(), 1)
        self.assertEqual(Tarjeta.objects.count(), 29)
        self.assertEqual(Publicacion.objects.count(), 4)
        self.assertEqual(ImagenGaleria.objects.count(), 14)
        self.assertEqual(Consejo.objects.count(), 6)
        self.assertEqual(PreguntaFrecuente.objects.count(), 4)
        self.assertEqual(ImagenDestacada.objects.count(), 9)
        self.assertEqual(Pagina.objects.count(), len(PAGINAS))


class ConfiguracionEnTodaLaWeb(TestCase):
    """CE-05: cambiar el WhatsApp o el teléfono en un solo lugar llega a toda la web y al portal."""

    def test_el_whatsapp_cambia_en_todas_partes(self):
        config = ConfiguracionSitio.cargar()
        config.whatsapp = "300 123 4567"
        config.full_clean()
        config.save()
        self.assertEqual(config.whatsapp, "573001234567")
        for slug in PAGINAS:
            with self.subTest(slug=slug):
                html = html_de(slug, self.client)
                self.assertNotIn("wa.me/573103997890", html)
        self.assertIn("wa.me/573001234567", html_de("contacto", self.client))
        portal = self.client.get(reverse("portal:login")).content.decode()
        self.assertIn("https://wa.me/573001234567", portal)
        self.assertNotIn("wa.me/573103997890", portal)

    def test_el_telefono_cambia_en_todas_partes(self):
        config = ConfiguracionSitio.cargar()
        config.telefono = "311 222 3333"
        config.full_clean()
        config.save()
        for slug in PAGINAS:
            with self.subTest(slug=slug):
                html = html_de(slug, self.client)
                self.assertNotIn("310 399 7890", html)
                self.assertNotIn("+573103997890", html)
        contacto = html_de("contacto", self.client)
        self.assertIn("311 222 3333", contacto)
        self.assertIn("tel:+573112223333", contacto)
        self.assertIn("311 222 3333", self.client.get(reverse("portal:login")).content.decode())

    def test_un_whatsapp_invalido_se_rechaza(self):
        config = ConfiguracionSitio.cargar()
        config.whatsapp = "12"
        with self.assertRaises(Exception) as error:
            config.full_clean()
        self.assertIn("whatsapp", error.exception.message_dict)

    def test_la_configuracion_no_se_borra(self):
        with self.assertRaises(Exception):
            ConfiguracionSitio.cargar().delete()
        self.assertTrue(ConfiguracionSitio.objects.filter(pk=1).exists())


class TarjetasDesdeLaBase(TestCase):
    """T333: las páginas muestran lo que hay en la base, escapado."""

    def test_una_tarjeta_oculta_no_sale(self):
        tarjeta = Tarjeta.objects.get(grupo="servicios", nombre="Rescate vehicular")
        self.assertIn("Rescate vehicular", html_de("servicios", self.client))
        tarjeta.visible = False
        tarjeta.save()
        self.assertNotIn("Rescate vehicular", html_de("servicios", self.client))

    def test_una_tarjeta_nueva_sale_escapada(self):
        Tarjeta.objects.create(
            grupo="servicios", orden=999, icono="rescate-vehicular", nombre='Servicio <script>x</script>',
            entrada="Texto con **negrita**", puntos="Uno\nDos",
        )
        html = html_de("servicios", self.client)
        self.assertIn("Servicio &lt;script&gt;x&lt;/script&gt;", html)
        self.assertNotIn("<script>x</script>", html)
        self.assertIn("Texto con <strong>negrita</strong>", html)

    def test_sin_la_fila_de_la_pagina_usa_los_textos_de_siempre(self):
        Pagina.objects.filter(slug="servicios").delete()
        r = self.client.get(ruta("servicios"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, f"<title>{PAGINAS['servicios']['titulo']}</title>", html=False)


class TextoSimple(TestCase):
    """T334 (D8): el texto del editor se escapa siempre; solo pasan las marcas permitidas."""

    def render(self, texto, emergencias=False):
        plantilla = Template("{% load sitio %}{% texto_simple texto emergencias %}")
        contexto = Context({"texto": texto, "emergencias": emergencias, "config": ConfiguracionSitio.cargar()})
        return plantilla.render(contexto)

    def test_escapa_html_y_comillas(self):
        self.assertEqual(
            self.render("<script>alert('x')</script> \"hola\" & más"),
            "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt; &quot;hola&quot; &amp; más",
        )

    def test_marcas(self):
        self.assertEqual(self.render("**fuego**"), "<strong>fuego</strong>")
        self.assertEqual(self.render("CO_{2}"), "CO<sub>2</sub>")
        self.assertEqual(self.render("**CO_{2}**"), "<strong>CO<sub>2</sub></strong>")
        self.assertEqual(self.render("uno\ndos"), "uno<br>dos")

    def test_las_marcas_no_abren_html(self):
        self.assertEqual(self.render("**<img src=x onerror=y>**"), "<strong>&lt;img src=x onerror=y&gt;</strong>")
        self.assertEqual(self.render("_{<b>}"), "<sub>&lt;b&gt;</sub>")

    def test_numeros_de_emergencia(self):
        self.assertEqual(self.render("llama al 119"), "llama al 119")
        self.assertEqual(self.render("llama al 119 o al 123", True),
                         'llama al <a href="tel:119">119</a> o al <a href="tel:123">123</a>')
        self.assertEqual(self.render("año 1190", True), "año 1190")

    def test_marcador_de_whatsapp(self):
        self.assertEqual(
            self.render("Escríbenos al {whatsapp}."),
            'Escríbenos al <a href="https://wa.me/573103997890" target="_blank" rel="noopener">310 399 7890</a>.',
        )

    def test_el_json_ld_no_cierra_el_script(self):
        from .models import PreguntaFrecuente

        pregunta = PreguntaFrecuente(pregunta="¿</script><script>?", respuesta="**a** & b")
        plantilla = Template("{% load sitio %}{% jsonld_preguntas preguntas %}")
        html = plantilla.render(Context({"preguntas": [pregunta], "config": ConfiguracionSitio.cargar()}))
        self.assertEqual(html.count("</script>"), 1)
        self.assertIn("\\u003c/script\\u003e", html)
        self.assertIn('"text": "a \\u0026 b"', html)


@override_settings(CACHES=PAGINAS_LOCALES)
class CacheDePaginas(TestCase):
    """T338 (D9): en caliente, 0 consultas; guardar contenido vacía la caché."""

    def setUp(self):
        from django.core.cache import caches

        caches["paginas"].clear()

    def test_en_caliente_no_consulta_la_base(self):
        self.client.get(ruta("servicios"))
        with self.assertNumQueries(0):
            r = self.client.get(ruta("servicios"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Rescate vehicular")

    def test_guardar_vacia_la_cache(self):
        self.assertIn("Rescate vehicular", html_de("servicios", self.client))
        tarjeta = Tarjeta.objects.get(grupo="servicios", nombre="Rescate vehicular")
        tarjeta.nombre = "Rescate en vías"
        tarjeta.save()
        self.assertIn("Rescate en vías", html_de("servicios", self.client))

    def test_borrar_vacia_la_cache(self):
        self.assertIn("Rescate vehicular", html_de("servicios", self.client))
        Tarjeta.objects.filter(nombre="Rescate vehicular").delete()
        self.assertNotIn("Rescate vehicular", html_de("servicios", self.client))

    def test_la_configuracion_tambien_vacia_la_cache(self):
        html_de("contacto", self.client)
        config = ConfiguracionSitio.cargar()
        config.telefono = "311 222 3333"
        config.save()
        self.assertIn("311 222 3333", html_de("contacto", self.client))

    def test_un_ajuste_distinto_no_reusa_la_pagina(self):
        with override_settings(SITIO_INDEXABLE=True):
            self.assertNotIn("noindex", html_de("servicios", self.client))
        self.assertIn("noindex", html_de("servicios", self.client))

    def test_no_guarda_los_404(self):
        self.client.get("/no-existe.html")
        from django.core.cache import caches

        self.assertEqual(caches["paginas"]._cache, {})


class Panel(TestCase):
    """T335: el panel «Contenido de la web» abre todas sus listas y formularios."""

    def setUp(self):
        self.admin = get_user_model().objects.create_superuser("900000001", "clave-larga-de-prueba")
        self.admin.debe_cambiar_password = False
        self.admin.save()
        self.client.force_login(self.admin)

    def test_listas_y_formularios(self):
        for modelo in ("tarjeta", "publicacion", "imagengaleria", "consejo", "preguntafrecuente",
                       "imagendestacada", "pagina"):
            with self.subTest(modelo=modelo):
                lista = self.client.get(reverse(f"admin:sitio_{modelo}_changelist"))
                self.assertEqual(lista.status_code, 200)
                primero = lista.context["cl"].result_list[0]
                cambio = self.client.get(reverse(f"admin:sitio_{modelo}_change", args=[primero.pk]))
                self.assertEqual(cambio.status_code, 200)

    def test_la_configuracion_va_directo_al_formulario(self):
        r = self.client.get(reverse("admin:sitio_configuracionsitio_changelist"))
        self.assertRedirects(r, reverse("admin:sitio_configuracionsitio_change", args=[1]))

    def test_filas_fijas_sin_agregar_ni_borrar(self):
        for modelo, pk in (("configuracionsitio", 1), ("pagina", Pagina.objects.first().pk)):
            with self.subTest(modelo=modelo):
                self.assertEqual(self.client.get(reverse(f"admin:sitio_{modelo}_add")).status_code, 403)
                self.assertEqual(
                    self.client.get(reverse(f"admin:sitio_{modelo}_delete", args=[pk])).status_code, 403
                )

    def test_guardar_la_configuracion_desde_el_panel(self):
        datos = model_to_dict(ConfiguracionSitio.cargar())
        datos.update(whatsapp="3001234567", latitud="4.256225", longitud="-73.571052")
        r = self.client.post(reverse("admin:sitio_configuracionsitio_change", args=[1]), datos)
        self.assertEqual(r.status_code, 302, r.content.decode()[:2000])
        self.assertIn("wa.me/573001234567", html_de("index", self.client))

    def test_orden_y_visible_desde_la_lista(self):
        lista = self.client.get(reverse("admin:sitio_preguntafrecuente_changelist"))
        self.assertContains(lista, 'name="form-0-orden"')
        self.assertContains(lista, 'name="form-0-visible"')

    def test_ver_en_la_web(self):
        tarjeta = Tarjeta.objects.filter(grupo="principios").first()
        self.assertEqual(tarjeta.get_absolute_url(), "/quienes-somos.html#principios")
        lista = self.client.get(reverse("admin:sitio_tarjeta_changelist"))
        self.assertContains(lista, 'href="/quienes-somos.html#principios"')


class EditorDeContenido(TestCase):
    """CE-07 (T337): el editor cambia la web y nada más."""

    def setUp(self):
        self.editor = get_user_model().objects.create_user(
            "1000000001", "clave-larga-de-prueba", is_staff=True, es_administrativo=True,
            debe_cambiar_password=False,
        )
        self.editor.groups.add(Group.objects.get(name="Editor de contenido"))
        self.client.force_login(self.editor)

    def test_puede_editar_la_web(self):
        for url in (
            reverse("admin:sitio_tarjeta_changelist"),
            reverse("admin:sitio_tarjeta_add"),
            reverse("admin:sitio_publicacion_add"),
            reverse("admin:sitio_imagengaleria_add"),
            reverse("admin:sitio_configuracionsitio_change", args=[1]),
            reverse("admin:sitio_pagina_change", args=[Pagina.objects.first().pk]),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_no_entra_al_portal_de_certificados(self):
        for url in (
            reverse("admin:cuentas_usuario_changelist"),
            reverse("admin:certificados_certificado_changelist"),
            reverse("admin:bomberil_certificadobomberil_changelist"),
            reverse("admin:bomberil_solicitudcertificado_changelist"),
            reverse("admin:auth_group_changelist"),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_no_agrega_ni_borra_filas_fijas(self):
        self.assertEqual(self.client.get(reverse("admin:sitio_configuracionsitio_add")).status_code, 403)
        pk = Pagina.objects.first().pk
        self.assertEqual(self.client.get(reverse("admin:sitio_pagina_delete", args=[pk])).status_code, 403)

    def test_no_sale_como_establecimiento(self):
        self.assertNotIn(self.editor, get_user_model().objects.establecimientos())

    def test_el_indice_del_panel_solo_muestra_la_web(self):
        r = self.client.get(reverse("admin:index"))
        self.assertContains(r, "Contenido de la web")
        self.assertNotContains(r, "/gestion/cuentas/")
        self.assertNotContains(r, "/gestion/bomberil/")

    def test_la_portada_ofrece_los_accesos_de_la_web(self):
        r = self.client.get(reverse("admin:index"))
        self.assertContains(r, "Datos de contacto de la web")
        self.assertContains(r, reverse("admin:sitio_configuracionsitio_change", args=[1]))
        self.assertContains(r, "Publicar en Comunidad")
        self.assertContains(r, "Ver la web")
        self.assertNotContains(r, "Cargar certificado bomberil")
        self.assertNotContains(r, "Crear cuenta")


class PersonalDeCertificados(TestCase):
    """CE-07, la otra mitad: quien solo atiende certificados no edita la web."""

    def test_no_entra_al_contenido(self):
        from django.contrib.auth.models import Permission

        personal = get_user_model().objects.create_user(
            "1000000002", "clave-larga-de-prueba", is_staff=True, es_administrativo=True,
            debe_cambiar_password=False,
        )
        personal.user_permissions.set(
            Permission.objects.filter(content_type__app_label__in=("certificados", "bomberil"))
        )
        self.client.force_login(personal)
        self.assertEqual(self.client.get(reverse("admin:bomberil_certificadobomberil_changelist")).status_code, 200)
        for url in (
            reverse("admin:sitio_tarjeta_changelist"),
            reverse("admin:sitio_configuracionsitio_change", args=[1]),
            reverse("admin:sitio_pagina_changelist"),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)


class SubidaDeImagenes(TestCase):
    """T336 (PA-2 A): subida a Cloudinary validada; sin CLOUDINARY_URL el campo se desactiva."""

    def setUp(self):
        admin = get_user_model().objects.create_superuser("900000001", "clave-larga-de-prueba")
        admin.debe_cambiar_password = False
        admin.save()
        self.client.force_login(admin)
        self.url = reverse("admin:sitio_imagengaleria_add")

    def datos(self, **extra):
        datos = {"galeria": "comunidad", "etiqueta": "Ver foto de prueba", "imagen": "", "imagen_alt": "Una prueba",
                 "medio": "foto", "orden": "5", "visible": "on"}
        datos.update(extra)
        return datos

    def test_sin_cloudinary_el_campo_se_desactiva(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CLOUDINARY_URL", None)
            r = self.client.get(self.url)
        self.assertContains(r, "La subida no está disponible en este servidor")
        self.assertRegex(r.content.decode(), r'<input[^>]*name="subir_imagen"[^>]*disabled')

    def test_sin_cloudinary_se_puede_escribir_el_nombre(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CLOUDINARY_URL", None)
            r = self.client.post(self.url, self.datos(imagen="bomberos-restrepo/una-foto"))
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ImagenGaleria.objects.filter(imagen="bomberos-restrepo/una-foto").exists())

    @mock.patch.dict(os.environ, {"CLOUDINARY_URL": "cloudinary://123:secreto@dxpt1bcki"})
    @mock.patch("cloudinary.uploader.upload", return_value={"public_id": "bomberos-restrepo/contenido/prueba"})
    def test_sube_y_guarda_el_public_id(self, subir):
        archivo = SimpleUploadedFile("foto.png", PNG, content_type="image/png")
        r = self.client.post(self.url, self.datos(subir_imagen=archivo))
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ImagenGaleria.objects.filter(imagen="bomberos-restrepo/contenido/prueba").exists())
        self.assertEqual(subir.call_count, 1)
        self.assertEqual(subir.call_args.kwargs["folder"], "bomberos-restrepo/contenido")

    @mock.patch.dict(os.environ, {"CLOUDINARY_URL": "cloudinary://123:secreto@dxpt1bcki"})
    @mock.patch("cloudinary.uploader.upload")
    def test_rechaza_lo_que_no_es_imagen(self, subir):
        archivo = SimpleUploadedFile("foto.png", b"<?php echo 1; ?>", content_type="image/png")
        r = self.client.post(self.url, self.datos(subir_imagen=archivo))
        self.assertContains(r, "El archivo no es una imagen JPG, PNG o WebP.")
        subir.assert_not_called()

    @mock.patch.dict(os.environ, {"CLOUDINARY_URL": "cloudinary://123:secreto@dxpt1bcki"})
    @mock.patch("cloudinary.uploader.upload")
    def test_rechaza_mas_de_10_mb(self, subir):
        archivo = SimpleUploadedFile("foto.png", PNG + b"\x00" * (10 * 1024 * 1024), content_type="image/png")
        r = self.client.post(self.url, self.datos(subir_imagen=archivo))
        self.assertContains(r, "La imagen pesa más de 10 MB.")
        subir.assert_not_called()

    @mock.patch.dict(os.environ, {"CLOUDINARY_URL": "cloudinary://123:secreto@dxpt1bcki"})
    @mock.patch("cloudinary.uploader.upload")
    def test_no_sube_si_falta_la_descripcion(self, subir):
        archivo = SimpleUploadedFile("foto.png", PNG, content_type="image/png")
        r = self.client.post(self.url, self.datos(subir_imagen=archivo, imagen_alt=""))
        self.assertEqual(r.status_code, 200)
        subir.assert_not_called()

    def test_falta_la_imagen(self):
        r = self.client.post(self.url, self.datos())
        self.assertContains(r, "Suba una imagen o escriba su nombre en Cloudinary.")

    @mock.patch.dict(os.environ, {"CLOUDINARY_URL": "cloudinary://123:secreto@otra-cuenta"})
    @mock.patch("cloudinary.uploader.upload")
    def test_otra_cuenta_de_cloudinary(self, subir):
        archivo = SimpleUploadedFile("foto.png", PNG, content_type="image/png")
        r = self.client.post(self.url, self.datos(subir_imagen=archivo))
        self.assertContains(r, "La cuenta de Cloudinary configurada no es la de la web.")
        subir.assert_not_called()
