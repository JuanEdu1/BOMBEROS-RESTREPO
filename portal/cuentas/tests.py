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
