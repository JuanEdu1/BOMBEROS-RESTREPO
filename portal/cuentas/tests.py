"""Pruebas de acceso: normalización del documento y freno a la fuerza bruta."""

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import IntentoFallido
from .utils import generar_password, normalizar_documento

Usuario = get_user_model()


class NormalizacionDelDocumento(TestCase):
    def test_quita_puntos_espacios_y_guiones(self):
        self.assertEqual(normalizar_documento("822.006.554-8"), "8220065548")
        self.assertEqual(normalizar_documento(" 822 006 554 "), "822006554")
        self.assertEqual(normalizar_documento("ab-12"), "AB12")
        self.assertEqual(normalizar_documento(None), "")

    def test_se_normaliza_al_guardar(self):
        usuario = Usuario.objects.create_user(
            documento="900.123.456-7", password="clave-de-prueba-1"
        )
        usuario.refresh_from_db()
        self.assertEqual(usuario.documento, "9001234567")


class Acceso(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            documento="900123456",
            password="clave-de-prueba-1",
            establecimiento="Tienda La Esquina",
        )

    def _entrar(self, documento, password="clave-de-prueba-1"):
        return self.client.post(
            reverse("portal:login"), {"username": documento, "password": password}
        )

    def test_entra_escriba_como_escriba_el_documento(self):
        for escrito in ["900123456", "900.123.456", "900 123 456", "9001234567"]:
            with self.subTest(escrito=escrito):
                self.client.logout()
                self.assertEqual(self._entrar(escrito).status_code, 302)

    def test_no_entra_con_la_contrasena_equivocada(self):
        respuesta = self._entrar("900123456", "otra-cosa")
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "no coinciden")

    def test_el_digito_de_verificacion_ambiguo_no_se_adivina(self):
        # Dos cuentas cuyo NIT empieza igual: la coincidencia aproximada se apaga.
        Usuario.objects.create_user(documento="9001234568", password="x-clave-larga-1")
        Usuario.objects.create_user(documento="9001234569", password="x-clave-larga-2")
        self.usuario.documento = "9001234561"
        self.usuario.save()

        self.assertEqual(self._entrar("900123456").status_code, 200)

    @override_settings(LOGIN_MAX_INTENTOS=3, LOGIN_VENTANA_MINUTOS=15)
    def test_bloquea_tras_varios_intentos_fallidos(self):
        for _ in range(3):
            self._entrar("900123456", "mal")
        self.assertEqual(IntentoFallido.objects.count(), 3)

        # Ahora ni siquiera la contraseña correcta pasa: hay que esperar.
        respuesta = self._entrar("900123456")
        self.assertContains(respuesta, "Demasiados intentos")

    @override_settings(LOGIN_MAX_INTENTOS=3)
    def test_el_acceso_correcto_limpia_el_contador(self):
        self._entrar("900123456", "mal")
        self._entrar("900123456", "mal")
        self.assertEqual(self._entrar("900123456").status_code, 302)
        self.assertEqual(IntentoFallido.objects.count(), 0)


@override_settings(LOGIN_MAX_INTENTOS=3, LOGIN_VENTANA_MINUTOS=15)
class AccesoAlPanel(TestCase):
    """El login de /gestion/ tiene el mismo freno que el del portal (riesgo R3)."""

    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="ADMINPRUEBA", password="clave-del-panel-1"
        )
        self.url = reverse("admin:login")

    def _entrar(self, documento="ADMINPRUEBA", password="clave-del-panel-1", ip="203.0.113.7"):
        return self.client.post(
            self.url,
            {"username": documento, "password": password, "next": reverse("admin:index")},
            REMOTE_ADDR=ip,
        )

    def test_el_panel_usa_el_formulario_con_freno(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(type(respuesta.context["form"]).__name__, "PanelLoginForm")

    def test_entra_con_la_clave_correcta(self):
        respuesta = self._entrar()
        self.assertRedirects(respuesta, reverse("admin:index"))

    def test_bloquea_tras_varios_intentos_fallidos(self):
        for _ in range(3):
            self.assertEqual(self._entrar(password="mal").status_code, 200)
        self.assertEqual(IntentoFallido.objects.count(), 3)

        # Ni la clave correcta pasa mientras dure el bloqueo.
        respuesta = self._entrar()
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Demasiados intentos")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_bloquea_por_ip_aunque_cambie_el_usuario(self):
        for numero in range(3):
            self._entrar(documento=f"OTRO{numero}", password="mal")
        self.assertContains(self._entrar(), "Demasiados intentos")
        # Desde otra IP y con el documento correcto, sí entra.
        self.assertEqual(self._entrar(ip="198.51.100.9").status_code, 302)

    def test_comparte_el_contador_con_el_portal(self):
        for _ in range(3):
            self.client.post(
                reverse("portal:login"),
                {"username": "ADMINPRUEBA", "password": "mal"},
                REMOTE_ADDR="203.0.113.7",
            )
        self.assertContains(self._entrar(), "Demasiados intentos")

    def test_una_cuenta_sin_permiso_de_panel_cuenta_como_intento(self):
        Usuario.objects.create_user(documento="900123456", password="clave-de-prueba-1")
        respuesta = self._entrar(documento="900123456", password="clave-de-prueba-1")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(IntentoFallido.objects.count(), 1)

    def test_el_acceso_correcto_limpia_el_contador(self):
        self._entrar(password="mal")
        self._entrar(password="mal")
        self.assertEqual(self._entrar().status_code, 302)
        self.assertEqual(IntentoFallido.objects.count(), 0)


class CambioDeContrasena(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            documento="900123456",
            password="clave-de-prueba-1",
            establecimiento="Tienda La Esquina",
        )
        self.client.force_login(self.usuario)

    def test_el_panel_avisa_mientras_use_la_clave_entregada(self):
        respuesta = self.client.get(reverse("portal:panel"))
        self.assertContains(respuesta, "Está usando la contraseña que le entregó")

    def test_cambiarla_quita_el_aviso(self):
        respuesta = self.client.post(
            reverse("portal:password"),
            {
                "old_password": "clave-de-prueba-1",
                "new_password1": "mi-clave-nueva-2026",
                "new_password2": "mi-clave-nueva-2026",
            },
            follow=True,
        )
        self.assertContains(respuesta, "Contraseña actualizada")

        self.usuario.refresh_from_db()
        self.assertFalse(self.usuario.debe_cambiar_password)
        self.assertTrue(self.usuario.check_password("mi-clave-nueva-2026"))


class ClavesGeneradas(TestCase):
    def test_formato_dictable_y_sin_caracteres_ambiguos(self):
        for _ in range(20):
            clave = generar_password()
            self.assertRegex(clave, r"^[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$")
            self.assertFalse(set("IO01") & set(clave))


class AparienciaDelPanel(TestCase):
    """Entrada, portada y navegación del panel (spec 005)."""

    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="ADMINPRUEBA", password="clave-del-panel-1"
        )

    def _personal(self, *permisos):
        from django.contrib.auth.models import Permission

        usuario = Usuario.objects.create_user(
            documento="PERSONAL1", password="clave-del-personal-1", is_staff=True
        )
        for codigo in permisos:
            app, nombre = codigo.split(".")
            usuario.user_permissions.add(
                Permission.objects.get(content_type__app_label=app, codename=nombre)
            )
        return usuario

    def test_la_entrada_lleva_logo_campos_y_enlace_a_la_consulta(self):
        from django.conf import settings

        respuesta = self.client.get(reverse("admin:login"))
        self.assertContains(respuesta, settings.ENTIDAD["logo"])
        self.assertContains(respuesta, "Panel de gestión")
        self.assertContains(respuesta, 'name="username"')
        self.assertContains(respuesta, 'name="password"')
        self.assertContains(respuesta, "Entrar al panel")
        self.assertContains(respuesta, reverse("bomberil:consultar"))

    def test_la_entrada_muestra_el_error_de_clave(self):
        respuesta = self.client.post(
            reverse("admin:login"),
            {"username": "ADMINPRUEBA", "password": "mala", "next": reverse("admin:index")},
            REMOTE_ADDR="203.0.113.9",
        )
        self.assertContains(respuesta, 'class="errornote"')
        self.assertContains(respuesta, 'value="ADMINPRUEBA"')

    def test_el_superusuario_ve_las_cuatro_cifras_y_los_accesos(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("admin:index"))
        for texto in (
            "Solicitudes pendientes",
            "Certificados bomberiles",
            "Certificados de establecimientos",
            "Consultas por cédula",
            "Cargar certificado bomberil",
            "Cargar certificado de establecimiento",
            "Crear cuenta",
            "Abrir la consulta pública",
        ):
            self.assertContains(respuesta, texto)
        self.assertContains(respuesta, reverse("admin:bomberil_certificadobomberil_add"))

    def test_sin_permiso_no_se_ve_la_cifra_ni_el_acceso(self):
        self.client.force_login(self._personal("bomberil.view_certificadobomberil"))
        respuesta = self.client.get(reverse("admin:index"))
        self.assertContains(respuesta, "br-cifra--bomberiles")
        for clase in ("br-cifra--solicitudes", "br-cifra--establecimientos", "br-cifra--consultas"):
            self.assertNotContains(respuesta, clase)
        self.assertNotContains(respuesta, "Cargar certificado bomberil")
        self.assertNotContains(respuesta, "Crear cuenta")
        self.assertNotContains(respuesta, reverse("admin:bomberil_solicitudcertificado_changelist"))

    def test_la_navegacion_marca_una_sola_seccion(self):
        self.client.force_login(self.admin)
        certificados = self.client.get(reverse("admin:bomberil_certificadobomberil_changelist"))
        solicitudes = self.client.get(reverse("admin:bomberil_solicitudcertificado_changelist"))
        self.assertEqual(certificados.content.decode().count("br-nav__item es-actual"), 1)
        self.assertEqual(solicitudes.content.decode().count("br-nav__item es-actual"), 1)
        self.assertContains(certificados, "Secciones del panel")
        # La navegación propia reemplaza la columna de Django.
        self.assertNotContains(certificados, 'id="nav-sidebar"')

    def test_el_listado_se_titula_con_el_nombre_de_la_seccion(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("admin:bomberil_certificadobomberil_changelist"))
        self.assertContains(respuesta, "<h1>Certificados bomberiles</h1>", html=True)
        self.assertNotContains(respuesta, "a modificar</h1>")
