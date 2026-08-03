"""Pruebas del flujo completo: el admin crea el perfil, la persona descarga."""

import re
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Certificado, DescargaCertificado

Usuario = get_user_model()

PDF_MINIMO = b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"


def pdf(nombre="certificado.pdf"):
    return SimpleUploadedFile(nombre, PDF_MINIMO, content_type="application/pdf")


class BaseCertificados(TestCase):
    """Aísla los archivos de prueba en una carpeta temporal."""

    @classmethod
    def setUpClass(cls):
        cls.carpeta = Path(tempfile.mkdtemp(prefix="certificados-test-"))
        cls.override = override_settings(CERTIFICADOS_ROOT=cls.carpeta)
        cls.override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.override.disable()
        shutil.rmtree(cls.carpeta, ignore_errors=True)


class AltaDesdeElAdmin(BaseCertificados):
    """El administrativo crea el perfil y sube el certificado en una sola pantalla."""

    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="1122334455", password="clave-administrativa-larga"
        )
        self.client.force_login(self.admin)

    def _datos_alta(self, **extra):
        datos = {
            "tipo_documento": "NIT",
            "documento": "900.123.456-7",
            "password": "",
            "establecimiento": "Panadería Central",
            "responsable": "Ana Ruiz",
            "direccion": "Calle 8 #3-21",
            "telefono": "3101112233",
            "email": "",
            "notas": "",
            "certificados-TOTAL_FORMS": "1",
            "certificados-INITIAL_FORMS": "0",
            "certificados-MIN_NUM_FORMS": "0",
            "certificados-MAX_NUM_FORMS": "1000",
            "certificados-0-id": "",
            "certificados-0-usuario": "",
            "certificados-0-numero": "CSH-2026-001",
            "certificados-0-fecha_expedicion": "01/08/2026",
            "certificados-0-fecha_vencimiento": "",
            "certificados-0-observaciones": "",
            "certificados-0-archivo": pdf(),
        }
        datos.update(extra)
        return datos

    def test_crea_cuenta_y_certificado_en_una_sola_pantalla(self):
        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_add"), self._datos_alta(), follow=True
        )
        self.assertEqual(respuesta.status_code, 200)

        usuario = Usuario.objects.get(documento="9001234567")
        self.assertEqual(usuario.establecimiento, "Panadería Central")
        self.assertEqual(usuario.certificados.count(), 1)

        certificado = usuario.certificados.first()
        self.assertEqual(certificado.numero, "CSH-2026-001")
        self.assertEqual(certificado.creado_por, self.admin)
        # La vigencia se completa sola un año después de la expedición.
        self.assertEqual(certificado.fecha_vencimiento, date(2027, 8, 1))
        self.assertEqual(certificado.nombre_archivo, "certificado.pdf")

    def test_muestra_las_credenciales_una_vez(self):
        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_add"), self._datos_alta(), follow=True
        )
        cuerpo = respuesta.content.decode()
        self.assertIn("9001234567", cuerpo)
        self.assertRegex(cuerpo, r"[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}")

    def test_la_contrasena_mostrada_sirve_para_entrar(self):
        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_add"), self._datos_alta(), follow=True
        )
        clave = re.search(
            r"[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}", respuesta.content.decode()
        ).group()

        self.client.logout()
        entrada = self.client.post(
            reverse("portal:login"),
            {"username": "900.123.456-7", "password": clave},
            follow=True,
        )
        self.assertContains(entrada, "Panadería Central")

    def test_no_permite_duplicar_el_documento(self):
        self.client.post(reverse("admin:cuentas_usuario_add"), self._datos_alta())
        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_add"),
            self._datos_alta(**{"certificados-0-archivo": pdf()}),
        )
        self.assertEqual(respuesta.status_code, 200)  # vuelve al formulario
        self.assertContains(respuesta, "Ya existe una cuenta con este documento")
        self.assertEqual(Usuario.objects.filter(documento="9001234567").count(), 1)

    def test_la_pantalla_de_edicion_se_abre(self):
        """El widget de archivo no debe pedir una URL pública (no existe)."""
        self.client.post(reverse("admin:cuentas_usuario_add"), self._datos_alta())
        usuario = Usuario.objects.get(documento="9001234567")

        respuesta = self.client.get(
            reverse("admin:cuentas_usuario_change", args=[usuario.pk])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "CSH-2026-001")
        self.assertContains(respuesta, "certificado.pdf")

    def test_renovar_anade_un_certificado_a_la_misma_cuenta(self):
        self.client.post(reverse("admin:cuentas_usuario_add"), self._datos_alta())
        usuario = Usuario.objects.get(documento="9001234567")
        anterior = usuario.certificados.get()

        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_change", args=[usuario.pk]),
            {
                "tipo_documento": "NIT",
                "documento": "9001234567",
                "establecimiento": "Panadería Central",
                "responsable": "Ana Ruiz",
                "direccion": "Calle 8 #3-21",
                "telefono": "3101112233",
                "email": "",
                "notas": "",
                "is_active": "on",
                "es_administrativo": "",
                "is_staff": "",
                "is_superuser": "",
                "certificados-TOTAL_FORMS": "2",
                "certificados-INITIAL_FORMS": "1",
                "certificados-MIN_NUM_FORMS": "0",
                "certificados-MAX_NUM_FORMS": "1000",
                "certificados-0-id": str(anterior.pk),
                "certificados-0-usuario": str(usuario.pk),
                "certificados-0-numero": anterior.numero,
                "certificados-0-fecha_expedicion": "01/08/2026",
                "certificados-0-fecha_vencimiento": "01/08/2027",
                "certificados-0-observaciones": "",
                "certificados-1-id": "",
                "certificados-1-usuario": str(usuario.pk),
                "certificados-1-numero": "CSH-2027-045",
                "certificados-1-fecha_expedicion": "01/08/2027",
                "certificados-1-fecha_vencimiento": "",
                "certificados-1-observaciones": "",
                "certificados-1-archivo": pdf("renovacion.pdf"),
            },
        )
        self.assertEqual(respuesta.status_code, 302, "el formulario no validó")

        # La cuenta es la misma y conserva los dos certificados.
        self.assertEqual(Usuario.objects.count(), 2)  # admin + establecimiento
        self.assertEqual(usuario.certificados.count(), 2)
        self.assertEqual(usuario.certificados.first().numero, "CSH-2027-045")
        anterior.refresh_from_db()
        self.assertTrue(anterior.archivo.storage.exists(anterior.archivo.name))

    def test_rechaza_archivos_que_no_son_certificados(self):
        malicioso = SimpleUploadedFile("virus.exe", b"MZ", content_type="application/exe")
        respuesta = self.client.post(
            reverse("admin:cuentas_usuario_add"),
            self._datos_alta(**{"certificados-0-archivo": malicioso}),
        )
        self.assertContains(respuesta, "Formato no admitido")
        self.assertFalse(Certificado.objects.exists())


class DescargaDelEstablecimiento(BaseCertificados):
    def setUp(self):
        self.panaderia = Usuario.objects.create_user(
            documento="9001234567", password="clave-de-prueba-1", establecimiento="Panadería"
        )
        self.ferreteria = Usuario.objects.create_user(
            documento="9007654321", password="clave-de-prueba-2", establecimiento="Ferretería"
        )
        self.certificado = Certificado.objects.create(
            usuario=self.panaderia,
            archivo=pdf(),
            fecha_expedicion=date.today() - timedelta(days=10),
        )

    def test_el_dueno_descarga_y_queda_registrado(self):
        self.client.force_login(self.panaderia)
        respuesta = self.client.get(
            reverse("portal:descargar", args=[self.certificado.pk])
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(b"".join(respuesta.streaming_content), PDF_MINIMO)
        self.assertIn("attachment", respuesta["Content-Disposition"])
        self.assertIn("certificado-panaderia", respuesta["Content-Disposition"])
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")
        self.assertEqual(DescargaCertificado.objects.count(), 1)

    def test_otro_establecimiento_no_alcanza_el_certificado(self):
        self.client.force_login(self.ferreteria)
        respuesta = self.client.get(
            reverse("portal:descargar", args=[self.certificado.pk])
        )
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(DescargaCertificado.objects.count(), 0)

    def test_sin_sesion_se_pide_entrar(self):
        respuesta = self.client.get(
            reverse("portal:descargar", args=[self.certificado.pk])
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("portal:login"), respuesta["Location"])

    def test_el_panel_solo_muestra_lo_propio(self):
        self.client.force_login(self.ferreteria)
        respuesta = self.client.get(reverse("portal:panel"))
        self.assertContains(respuesta, "Todavía no hay un certificado cargado")
        self.assertNotContains(
            respuesta, reverse("portal:descargar", args=[self.certificado.pk])
        )

    def test_el_archivo_no_tiene_url_publica(self):
        with self.assertRaises(ValueError):
            self.certificado.archivo.url

        ruta = Path(self.certificado.archivo.path)
        self.assertTrue(ruta.is_relative_to(self.carpeta))
        # El nombre en disco es aleatorio: no se puede adivinar desde fuera.
        self.assertNotIn("certificado.pdf", str(ruta))


class ReutilizacionDeLaCuenta(BaseCertificados):
    """La misma cuenta acumula el certificado de cada año."""

    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            documento="9001234567", password="clave-de-prueba-1", establecimiento="Hotel Los Llanos"
        )
        self.viejo = Certificado.objects.create(
            usuario=self.usuario,
            archivo=pdf("2025.pdf"),
            fecha_expedicion=date.today() - timedelta(days=400),
        )
        self.nuevo = Certificado.objects.create(
            usuario=self.usuario,
            archivo=pdf("2026.pdf"),
            fecha_expedicion=date.today() - timedelta(days=20),
        )

    def test_el_panel_destaca_el_vigente_y_conserva_el_historial(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("portal:panel"))

        self.assertEqual(respuesta.context["vigente"], self.nuevo)
        self.assertEqual(respuesta.context["historial"], [self.viejo])
        self.assertContains(respuesta, "Historial")
        # Ambos siguen descargables.
        self.assertContains(respuesta, reverse("portal:descargar", args=[self.viejo.pk]))
        self.assertContains(respuesta, reverse("portal:descargar", args=[self.nuevo.pk]))

    def test_estados_de_vigencia(self):
        self.assertEqual(self.nuevo.estado, Certificado.Estado.VIGENTE)
        self.assertEqual(self.viejo.estado, Certificado.Estado.VENCIDO)

        por_vencer = Certificado.objects.create(
            usuario=self.usuario,
            archivo=pdf(),
            fecha_expedicion=date.today() - timedelta(days=350),
        )
        self.assertEqual(por_vencer.estado, Certificado.Estado.POR_VENCER)

    def test_reemplazar_el_archivo_borra_el_anterior(self):
        anterior = Path(self.nuevo.archivo.path)
        self.assertTrue(anterior.exists())

        self.nuevo.archivo = pdf("corregido.pdf")
        self.nuevo.save()

        self.assertFalse(anterior.exists())
        self.assertTrue(Path(self.nuevo.archivo.path).exists())

    def test_borrar_el_certificado_borra_el_archivo(self):
        ruta = Path(self.viejo.archivo.path)
        self.viejo.delete()
        self.assertFalse(ruta.exists())

    def test_bloquear_la_cuenta_corta_el_acceso_sin_perder_el_historial(self):
        self.usuario.is_active = False
        self.usuario.save()

        entrada = self.client.post(
            reverse("portal:login"),
            {"username": "9001234567", "password": "clave-de-prueba-1"},
        )
        self.assertEqual(entrada.status_code, 200)  # no entra
        self.assertEqual(self.usuario.certificados.count(), 2)
