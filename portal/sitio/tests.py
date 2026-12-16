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
