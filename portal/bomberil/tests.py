"""Pruebas del certificado bomberil: modelo, panel, consulta, descarga y privacidad.

Los grupos siguen plan.md §15; cada prueba nombra el criterio de spec.md que cubre.
"""

import re
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest import mock
from urllib.parse import unquote

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from certificados.tests import PDF_MINIMO

from . import utils
from .models import (
    CertificadoBomberil,
    ClaveDescarga,
    ConsultaBomberil,
    DescargaBomberil,
    SolicitudCertificado,
    TipoCertificado,
)
from .utils import sumar_meses

Usuario = get_user_model()

PNG_MINIMO = b"\x89PNG\r\n\x1a\n" + b"\x00" * 24
HTML_DISFRAZADO = b"<!doctype html><html><script>alert(1)</script></html>"


def pdf(nombre="certificado.pdf", contenido=PDF_MINIMO):
    return SimpleUploadedFile(nombre, contenido, content_type="application/pdf")


class BaseBomberil(TestCase):
    """Aísla los archivos de prueba en una carpeta temporal y crea dos cursos."""

    @classmethod
    def setUpClass(cls):
        cls.carpeta = Path(tempfile.mkdtemp(prefix="bomberil-test-"))
        cls.override = override_settings(CERTIFICADOS_ROOT=cls.carpeta)
        cls.override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.override.disable()
        shutil.rmtree(cls.carpeta, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cls.curso = TipoCertificado.objects.create(
            nombre="Curso de brigadista nivel básico", vigencia_meses=12
        )
        cls.curso_sin_vigencia = TipoCertificado.objects.create(nombre="Primeros auxilios básicos")

    def crear(self, **datos):
        valores = {
            "documento": "1121234567",
            "nombre_titular": "Ana María Ruiz",
            "tipo": self.curso,
            "archivo": pdf(),
            "fecha_expedicion": timezone.localdate() - timedelta(days=10),
            "autorizacion_titular": True,
        }
        valores.update(datos)
        return CertificadoBomberil.objects.create(**valores)

    def consultar(self, documento="1121234567", clave=None, **extra):
        """Consulta como la persona que recibió su clave por WhatsApp (spec 006).

        Sin `clave`, genera una vigente para el documento, como haría el personal.
        """
        if clave is None:
            _, clave = ClaveDescarga.generar(documento)
        return self.client.post(
            reverse("bomberil:consultar"), {"documento": documento, "clave": clave, **extra}
        )


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------


class Modelo(BaseBomberil):
    def test_normaliza_el_documento_al_guardar(self):  # CA-3.2
        certificado = self.crear(documento="1.121.234.567")
        self.assertEqual(certificado.documento, "1121234567")

    def test_vencimiento_calculado_con_la_vigencia_del_curso(self):  # CA-3.5
        certificado = self.crear(fecha_expedicion=date(2026, 3, 15))
        self.assertEqual(certificado.fecha_vencimiento, date(2027, 3, 15))

    def test_sumar_meses_respeta_el_fin_de_mes(self):  # CA-3.5
        self.assertEqual(sumar_meses(date(2026, 1, 31), 1), date(2026, 2, 28))
        self.assertEqual(sumar_meses(date(2028, 1, 31), 1), date(2028, 2, 29))
        self.assertEqual(sumar_meses(date(2026, 11, 15), 14), date(2028, 1, 15))

    def test_curso_sin_vigencia_no_vence(self):  # CA-3.5
        certificado = self.crear(tipo=self.curso_sin_vigencia)
        self.assertIsNone(certificado.fecha_vencimiento)
        self.assertEqual(certificado.estado, CertificadoBomberil.Estado.SIN_FECHA)
        self.assertEqual(certificado.estado_texto, "No vence")

    def test_estados_de_vigencia(self):  # CA-1.1
        hoy = timezone.localdate()
        vigente = self.crear(fecha_expedicion=hoy - timedelta(days=10))
        por_vencer = self.crear(
            fecha_expedicion=hoy - timedelta(days=11), fecha_vencimiento=hoy + timedelta(days=5)
        )
        vencido = self.crear(
            fecha_expedicion=hoy - timedelta(days=400), fecha_vencimiento=hoy - timedelta(days=35)
        )
        self.assertEqual(vigente.estado, CertificadoBomberil.Estado.VIGENTE)
        self.assertEqual(por_vencer.estado, CertificadoBomberil.Estado.POR_VENCER)
        self.assertEqual(vencido.estado, CertificadoBomberil.Estado.VENCIDO)

    def test_el_archivo_no_tiene_url_publica(self):  # CA-3.1
        certificado = self.crear()
        with self.assertRaises(ValueError):
            certificado.archivo.url
        ruta = Path(certificado.archivo.path)
        self.assertTrue(ruta.is_relative_to(self.carpeta / "bomberiles" / "1121234567"))
        self.assertNotIn("certificado.pdf", ruta.name)

    def test_reemplazar_el_archivo_borra_el_anterior(self):  # CA-5.4
        certificado = self.crear()
        anterior = Path(certificado.archivo.path)
        certificado.archivo = pdf("corregido.pdf")
        certificado.save()
        self.assertFalse(anterior.exists())
        self.assertTrue(Path(certificado.archivo.path).exists())
        self.assertEqual(certificado.nombre_archivo, "corregido.pdf")

    def test_eliminar_el_certificado_borra_el_archivo(self):  # CA-5.4
        certificado = self.crear()
        ruta = Path(certificado.archivo.path)
        certificado.delete()
        self.assertFalse(ruta.exists())

    def test_rechaza_una_pagina_web_renombrada_a_pdf(self):  # CA-3.3
        certificado = CertificadoBomberil(
            documento="1121234567",
            nombre_titular="Ana María Ruiz",
            tipo=self.curso,
            archivo=pdf("certificado.pdf", HTML_DISFRAZADO),
            autorizacion_titular=True,
        )
        with self.assertRaises(ValidationError) as error:
            certificado.full_clean()
        self.assertIn("no corresponde a un PDF", str(error.exception))

    def test_acepta_png_y_rechaza_jpg_falso(self):  # CA-3.3
        con_png = CertificadoBomberil(
            documento="1121234567",
            nombre_titular="Ana",
            tipo=self.curso,
            archivo=SimpleUploadedFile("foto.png", PNG_MINIMO, content_type="image/png"),
        )
        con_png.full_clean()  # no lanza

        jpg_falso = CertificadoBomberil(
            documento="1121234567",
            nombre_titular="Ana",
            tipo=self.curso,
            archivo=SimpleUploadedFile("foto.jpg", PNG_MINIMO, content_type="image/jpeg"),
        )
        with self.assertRaises(ValidationError):
            jpg_falso.full_clean()

    def test_rechaza_el_duplicado_del_mismo_curso_y_fecha(self):  # CA-3.4
        self.crear(fecha_expedicion=date(2026, 8, 1))
        duplicado = CertificadoBomberil(
            documento="1.121.234.567",
            nombre_titular="Ana María Ruiz",
            tipo=self.curso,
            archivo=pdf(),
            fecha_expedicion=date(2026, 8, 1),
        )
        with self.assertRaises(ValidationError) as error:
            duplicado.full_clean()
        self.assertIn("Ya hay un certificado de este curso", str(error.exception))

    def test_nombre_de_descarga_legible(self):  # CA-1.3
        certificado = self.crear(fecha_expedicion=date(2026, 3, 1))
        self.assertEqual(
            certificado.nombre_descarga, "certificado-bomberil-ana-maria-ruiz-2026.pdf"
        )


# ---------------------------------------------------------------------------
# Panel administrativo
# ---------------------------------------------------------------------------


class Panel(BaseBomberil):
    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="1122334455", password="clave-administrativa-larga"
        )
        self.client.force_login(self.admin)

    def _datos_alta(self, **extra):
        datos = {
            "tipo_documento": "CC",
            "documento": "1.121.234.567",
            "nombre_titular": "Ana María Ruiz",
            "tipo": str(self.curso.pk),
            "numero": "BOM-2026-001",
            "fecha_expedicion": "01/08/2026",
            "fecha_vencimiento": "",
            "observaciones": "",
            "archivo": pdf(),
            "publicado": "on",
            "autorizacion_titular": "on",
        }
        datos.update(extra)
        return datos

    def test_alta_desde_el_panel(self):  # CA-3.1, CA-3.2, CA-3.5, CA-3.7
        respuesta = self.client.post(
            reverse("admin:bomberil_certificadobomberil_add"), self._datos_alta()
        )
        self.assertEqual(respuesta.status_code, 302, "el formulario no validó")

        certificado = CertificadoBomberil.objects.get()
        self.assertEqual(certificado.documento, "1121234567")
        self.assertEqual(certificado.creado_por, self.admin)
        self.assertEqual(certificado.fecha_vencimiento, date(2027, 8, 1))
        self.assertEqual(certificado.nombre_archivo, "certificado.pdf")
        self.assertTrue(Path(certificado.archivo.path).is_relative_to(self.carpeta))

    def test_la_autorizacion_del_titular_es_obligatoria(self):  # CA-8.3
        datos = self._datos_alta()
        del datos["autorizacion_titular"]
        respuesta = self.client.post(reverse("admin:bomberil_certificadobomberil_add"), datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Sin la autorización del titular")
        self.assertFalse(CertificadoBomberil.objects.exists())

    def test_rechaza_archivos_disfrazados_o_de_otro_formato(self):  # CA-3.3
        for archivo, mensaje in (
            (pdf("certificado.pdf", HTML_DISFRAZADO), "no corresponde a un PDF"),
            (SimpleUploadedFile("virus.exe", b"MZ"), "Formato no admitido"),
        ):
            with self.subTest(archivo=archivo.name):
                respuesta = self.client.post(
                    reverse("admin:bomberil_certificadobomberil_add"),
                    self._datos_alta(archivo=archivo),
                )
                self.assertContains(respuesta, mensaje)
        self.assertFalse(CertificadoBomberil.objects.exists())

    def test_impide_el_duplicado(self):  # CA-3.4
        self.crear(fecha_expedicion=date(2026, 8, 1))
        respuesta = self.client.post(
            reverse("admin:bomberil_certificadobomberil_add"), self._datos_alta()
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ya hay un certificado de este curso")
        self.assertEqual(CertificadoBomberil.objects.count(), 1)

    def test_guardar_y_anadir_otro_conserva_curso_y_fecha(self):  # CA-3.6
        respuesta = self.client.post(
            reverse("admin:bomberil_certificadobomberil_add"),
            self._datos_alta(_addanother="1"),
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(f"tipo={self.curso.pk}", respuesta["Location"])

        siguiente = self.client.get(respuesta["Location"])
        inicial = siguiente.context["adminform"].form.initial
        self.assertEqual(inicial["tipo"], str(self.curso.pk))
        self.assertEqual(inicial["fecha_expedicion"], "01/08/2026")
        self.assertContains(siguiente, 'value="01/08/2026"')

    def test_busca_por_documento_con_puntos_nombre_o_numero(self):  # CA-5.1
        self.crear(numero="BOM-77")
        self.crear(documento="99887766", nombre_titular="Pedro Gómez", tipo=self.curso_sin_vigencia)
        url = reverse("admin:bomberil_certificadobomberil_changelist")
        for termino in ("1.121.234.567", "1121234567", "María Ruiz", "BOM-77"):
            with self.subTest(termino=termino):
                respuesta = self.client.get(url, {"q": termino})
                self.assertContains(respuesta, "Ana María Ruiz")
                self.assertNotContains(respuesta, "Pedro Gómez")

    def test_filtra_por_curso_y_por_publicacion(self):  # CA-5.2
        self.crear()
        self.crear(
            documento="99887766",
            nombre_titular="Pedro Gómez",
            tipo=self.curso_sin_vigencia,
            publicado=False,
        )
        url = reverse("admin:bomberil_certificadobomberil_changelist")

        ocultos = self.client.get(url, {"publicado__exact": "0"})
        self.assertContains(ocultos, "Pedro Gómez")
        self.assertContains(ocultos, "Oculto")
        self.assertNotContains(ocultos, "Ana María Ruiz")

        por_curso = self.client.get(url, {"tipo__id__exact": self.curso.pk})
        self.assertContains(por_curso, "Ana María Ruiz")
        self.assertNotContains(por_curso, "Pedro Gómez")

    def test_ocultar_y_volver_a_publicar_en_lote(self):  # CA-5.3
        certificado = self.crear()
        url = reverse("admin:bomberil_certificadobomberil_changelist")

        self.client.post(url, {"action": "ocultar", "_selected_action": [certificado.pk]})
        certificado.refresh_from_db()
        self.assertFalse(certificado.publicado)

        self.client.post(url, {"action": "publicar", "_selected_action": [certificado.pk]})
        certificado.refresh_from_db()
        self.assertTrue(certificado.publicado)

    def test_la_pantalla_de_edicion_se_abre(self):  # CA-3.7 y gotcha del widget de archivo
        certificado = self.crear(nombre_archivo="")
        respuesta = self.client.get(
            reverse("admin:bomberil_certificadobomberil_change", args=[certificado.pk])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "certificado.pdf")
        self.assertContains(respuesta, reverse("bomberil:descargar", args=[certificado.pk]))

    def test_curso_inactivo_fuera_del_selector_salvo_el_actual(self):  # CA-5.6
        inactivo = TipoCertificado.objects.create(nombre="Curso retirado", activo=False)
        alta = self.client.get(reverse("admin:bomberil_certificadobomberil_add"))
        self.assertNotIn(inactivo, alta.context["adminform"].form.fields["tipo"].queryset)

        certificado = self.crear(tipo=inactivo)
        edicion = self.client.get(
            reverse("admin:bomberil_certificadobomberil_change", args=[certificado.pk])
        )
        self.assertIn(inactivo, edicion.context["adminform"].form.fields["tipo"].queryset)

    def test_los_registros_son_de_solo_lectura(self):  # CA-5.7
        ConsultaBomberil.registrar("1121234567", "10.0.0.1", 1)
        for modelo in ("consultabomberil", "descargabomberil"):
            with self.subTest(modelo=modelo):
                listado = self.client.get(reverse(f"admin:bomberil_{modelo}_changelist"))
                self.assertEqual(listado.status_code, 200)
                alta = self.client.get(reverse(f"admin:bomberil_{modelo}_add"))
                self.assertEqual(alta.status_code, 403)

        consulta = ConsultaBomberil.objects.get()
        edicion = self.client.post(
            reverse("admin:bomberil_consultabomberil_change", args=[consulta.pk]),
            {"documento": "otro"},
        )
        self.assertEqual(edicion.status_code, 403)

    def test_cursos_con_vigencia_y_total(self):  # PA-5, PA-6
        self.crear()
        respuesta = self.client.get(reverse("admin:bomberil_tipocertificado_changelist"))
        self.assertContains(respuesta, "1 año")
        self.assertContains(respuesta, "No vence")


# ---------------------------------------------------------------------------
# Consulta pública
# ---------------------------------------------------------------------------


class Consulta(BaseBomberil):
    def test_el_formulario_se_abre_sin_sesion(self):  # CA-1.1
        respuesta = self.client.get(reverse("bomberil:consultar"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Consulte su certificado")
        self.assertContains(respuesta, 'inputmode="numeric"')

    def test_consulta_con_puntos_sin_el_documento_en_la_direccion(self):  # CA-1.2, CA-1.4, CA-1.5
        self.crear()
        respuesta = self.consultar("1.121.234.567")
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(respuesta["Location"], reverse("bomberil:resultados"))
        self.assertNotIn("1121234567", respuesta["Location"])

        resultados = self.client.get(respuesta["Location"])
        self.assertContains(resultados, "Ana María Ruiz")
        self.assertContains(resultados, "Curso de brigadista nivel básico")
        self.assertContains(resultados, "Vigente")

    def test_solo_publicados_y_el_mas_reciente_primero(self):  # CA-1.1, CA-5.3
        hoy = timezone.localdate()
        viejo = self.crear(fecha_expedicion=hoy - timedelta(days=500))
        nuevo = self.crear(fecha_expedicion=hoy - timedelta(days=5), tipo=self.curso_sin_vigencia)
        self.crear(fecha_expedicion=hoy - timedelta(days=50), publicado=False)

        self.consultar()
        resultados = self.client.get(reverse("bomberil:resultados"))
        self.assertEqual(resultados.context["certificados"], [nuevo, viejo])

    def test_mismo_mensaje_para_documento_inexistente_y_oculto(self):  # CA-2.1, CA-2.2
        self.crear(documento="55667788", nombre_titular="Titular Oculto", publicado=False)

        self.consultar("55667788")
        oculto = self.client.get(reverse("bomberil:resultados")).content.decode()
        self.client.post(reverse("bomberil:nueva"))
        self.consultar("55667789")
        inexistente = self.client.get(reverse("bomberil:resultados")).content.decode()

        self.assertIn("No encontramos certificados para el documento 55667788", oculto)
        self.assertNotIn("Titular Oculto", oculto)

        def sin_variables(html, documento):
            # El token CSRF cambia en cada respuesta; el documento es el escrito.
            html = re.sub(r'name="csrfmiddlewaretoken" value="[^"]+"', "", html)
            return html.replace(documento, "X")

        self.assertEqual(sin_variables(oculto, "55667788"), sin_variables(inexistente, "55667789"))

    def test_valida_el_documento_sin_buscar(self):  # CA-2.3
        for documento, mensaje in (
            ("", "Escriba su número de documento."),
            ("1.234", "entre 5 y 20 caracteres"),
            ("1" * 21, "entre 5 y 20 caracteres"),
        ):
            with self.subTest(documento=documento):
                respuesta = self.consultar(documento)
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, mensaje)
        self.assertFalse(ConsultaBomberil.objects.exists())

    def test_el_campo_trampa_responde_sin_resultados(self):  # CA-6.4
        self.crear()
        respuesta = self.consultar(sitio_web="https://spam.example")
        self.assertEqual(respuesta.status_code, 302)
        resultados = self.client.get(reverse("bomberil:resultados"))
        self.assertContains(resultados, "No encontramos certificados")
        self.assertNotContains(resultados, "Ana María Ruiz")

        registro = ConsultaBomberil.objects.get()
        self.assertTrue(registro.trampa)
        self.assertEqual(registro.documento, "")

    @override_settings(BOMBERIL_MAX_CONSULTAS=3)
    def test_freno_por_conexion(self):  # CA-6.1
        self.crear()
        for _ in range(3):
            self.assertEqual(self.consultar().status_code, 302)

        bloqueada = self.consultar()
        self.assertEqual(bloqueada.status_code, 429)
        self.assertContains(bloqueada, "muchas consultas", status_code=429)
        self.assertEqual(ConsultaBomberil.objects.count(), 3)

    def test_resultados_sin_consulta_vuelven_al_formulario(self):  # CA-1.6
        respuesta = self.client.get(reverse("bomberil:resultados"))
        self.assertRedirects(respuesta, reverse("bomberil:consultar"))

    def test_la_consulta_caduca(self):  # CA-1.6
        certificado = self.crear()
        self.consultar()
        mas_tarde = utils._ahora() + 16 * 60
        with mock.patch("bomberil.utils._ahora", return_value=mas_tarde):
            resultados = self.client.get(reverse("bomberil:resultados"), follow=True)
            self.assertContains(resultados, "Consulte de nuevo")
            descarga = self.client.get(reverse("bomberil:descargar", args=[certificado.pk]))
            self.assertEqual(descarga.status_code, 404)

    def test_nueva_consulta_borra_la_anterior(self):  # CA-1.6
        self.crear()
        self.consultar()
        respuesta = self.client.post(reverse("bomberil:nueva"))
        self.assertRedirects(respuesta, reverse("bomberil:consultar"))
        self.assertRedirects(
            self.client.get(reverse("bomberil:resultados")), reverse("bomberil:consultar")
        )

    def test_no_queda_en_la_cache_del_navegador(self):  # RNF-6
        self.crear()
        self.consultar()
        for nombre in ("bomberil:consultar", "bomberil:resultados"):
            with self.subTest(vista=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertIn("no-store", respuesta["Cache-Control"])

    def test_el_login_lleva_a_la_consulta_y_viceversa(self):  # CA-7.1, CA-7.2
        login = self.client.get(reverse("portal:login"))
        self.assertContains(login, reverse("bomberil:consultar"))
        consulta = self.client.get(reverse("bomberil:consultar"))
        self.assertContains(consulta, f'href="{reverse("portal:login")}"')

    def test_aviso_de_datos_personales(self):  # CA-8.1
        respuesta = self.client.get(reverse("bomberil:consultar"))
        self.assertContains(respuesta, "solo para buscar sus certificados")
        self.assertContains(respuesta, "politica-de-datos.html")


# ---------------------------------------------------------------------------
# Descarga
# ---------------------------------------------------------------------------


class Descarga(BaseBomberil):
    def setUp(self):
        self.certificado = self.crear(fecha_expedicion=date(2026, 3, 1))

    def test_descarga_tras_consultar_y_queda_registrada(self):  # CA-1.3, CA-6.6
        self.consultar()
        respuesta = self.client.get(
            reverse("bomberil:descargar", args=[self.certificado.pk]),
            HTTP_USER_AGENT="Navegador de prueba",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(b"".join(respuesta.streaming_content), PDF_MINIMO)
        self.assertIn("attachment", respuesta["Content-Disposition"])
        self.assertIn("certificado-bomberil-ana-maria-ruiz-2026.pdf", respuesta["Content-Disposition"])
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")
        self.assertEqual(respuesta["X-Content-Type-Options"], "nosniff")

        descarga = DescargaBomberil.objects.get()
        self.assertEqual(descarga.certificado, self.certificado)
        self.assertEqual(descarga.ip, "127.0.0.1")
        self.assertEqual(descarga.navegador, "Navegador de prueba")

    def test_sin_consulta_no_se_encuentra(self):  # CA-6.2
        respuesta = self.client.get(reverse("bomberil:descargar", args=[self.certificado.pk]))
        self.assertEqual(respuesta.status_code, 404)
        self.assertFalse(DescargaBomberil.objects.exists())

    def test_cambiar_el_numero_de_la_direccion_no_sirve(self):  # CA-6.2
        ajeno = self.crear(documento="99887766", nombre_titular="Pedro Gómez")
        self.consultar()
        respuesta = self.client.get(reverse("bomberil:descargar", args=[ajeno.pk]))
        self.assertEqual(respuesta.status_code, 404)

    def test_ocultado_despues_de_consultar(self):  # CA-6.3
        self.consultar()
        CertificadoBomberil.objects.filter(pk=self.certificado.pk).update(publicado=False)

        descarga = self.client.get(reverse("bomberil:descargar", args=[self.certificado.pk]))
        self.assertEqual(descarga.status_code, 404)
        resultados = self.client.get(reverse("bomberil:resultados"))
        self.assertContains(resultados, "No encontramos certificados")

    def test_el_personal_abre_sin_consultar_y_no_cuenta(self):  # CA-5.5
        admin = Usuario.objects.create_superuser(documento="1122334455", password="clave-larga-123")
        self.client.force_login(admin)
        respuesta = self.client.get(reverse("bomberil:descargar", args=[self.certificado.pk]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(DescargaBomberil.objects.exists())

    def test_personal_sin_permiso_no_abre(self):  # CA-6.2
        empleado = Usuario.objects.create_user(documento="5566778899", password="clave-larga-123")
        empleado.is_staff = True
        empleado.save()
        self.client.force_login(empleado)
        respuesta = self.client.get(reverse("bomberil:descargar", args=[self.certificado.pk]))
        self.assertEqual(respuesta.status_code, 404)

        empleado.user_permissions.add(
            Permission.objects.get(codename="view_certificadobomberil")
        )
        empleado = Usuario.objects.get(pk=empleado.pk)  # limpia la caché de permisos
        self.client.force_login(empleado)
        respuesta = self.client.get(reverse("bomberil:descargar", args=[self.certificado.pk]))
        self.assertEqual(respuesta.status_code, 200)

    def test_archivo_ausente_muestra_un_mensaje(self):
        self.consultar()
        self.certificado.archivo.storage.delete(self.certificado.archivo.name)
        respuesta = self.client.get(
            reverse("bomberil:descargar", args=[self.certificado.pk]), follow=True
        )
        self.assertContains(respuesta, "No pudimos abrir el archivo")
        self.assertFalse(DescargaBomberil.objects.exists())


# ---------------------------------------------------------------------------
# Privacidad
# ---------------------------------------------------------------------------


class Privacidad(BaseBomberil):
    def test_cada_consulta_queda_registrada(self):  # CA-6.5
        self.crear()
        self.consultar("1.121.234.567")
        registro = ConsultaBomberil.objects.get()
        self.assertEqual(registro.documento, "1121234567")
        self.assertEqual(registro.ip, "127.0.0.1")
        self.assertEqual(registro.resultados, 1)
        self.assertFalse(registro.trampa)

    @override_settings(BOMBERIL_RETENCION_DIAS=90)
    def test_los_registros_viejos_se_borran_solos(self):  # CA-6.5
        ahora = timezone.now()
        viejo = ConsultaBomberil.objects.create(documento="1", momento=ahora - timedelta(days=91))
        reciente = ConsultaBomberil.objects.create(documento="2", momento=ahora - timedelta(days=89))

        ConsultaBomberil.registrar("1121234567", "10.0.0.1", 0)

        self.assertFalse(ConsultaBomberil.objects.filter(pk=viejo.pk).exists())
        self.assertTrue(ConsultaBomberil.objects.filter(pk=reciente.pk).exists())

    def test_los_resultados_no_muestran_datos_internos(self):  # CA-8.2
        admin = Usuario.objects.create_superuser(
            documento="1122334455", password="clave-larga-123", responsable="Funcionaria Interna"
        )
        self.crear(nombre_archivo="", archivo=pdf("acta-interna-2026.pdf"), creado_por=admin)
        self.consultar()
        resultados = self.client.get(reverse("bomberil:resultados")).content.decode()
        self.assertIn("Ana María Ruiz", resultados)
        for dato in ("acta-interna-2026.pdf", "1122334455", "Funcionaria Interna"):
            self.assertNotIn(dato, resultados)


# ---------------------------------------------------------------------------
# Solicitud del certificado (spec 004). Cada prueba nombra el criterio de
# specs/004-solicitud-certificado/spec.md que cubre.
# ---------------------------------------------------------------------------


class WhatsAppSolicitud(TestCase):
    def test_acepta_celulares_colombianos_e_internacionales(self):  # CA-3.2
        for escrito, esperado in (
            ("310 123 4567", "573101234567"),
            ("3101234567", "573101234567"),
            ("+57 (310) 123-4567", "573101234567"),
            ("57 310 123 4567", "573101234567"),
            ("+1 415 555 0101", "14155550101"),
            ("0034 612 345 678", "34612345678"),
        ):
            with self.subTest(escrito=escrito):
                self.assertEqual(utils.normalizar_whatsapp(escrito), esperado)

    def test_rechaza_lo_que_no_es_un_celular(self):  # CA-3.2
        for escrito in ("", "12345", "6012345678", "+57 601 234 5678", "+12", "abc"):
            with self.subTest(escrito=escrito), self.assertRaises(ValidationError):
                utils.normalizar_whatsapp(escrito)

    def test_formato_legible(self):
        self.assertEqual(utils.whatsapp_legible("573101234567"), "+57 310 123 4567")
        self.assertEqual(utils.whatsapp_legible("14155550101"), "+14155550101")


class BaseSolicitud(BaseBomberil):
    def datos_solicitud(self, **extra):
        datos = {
            "tipo_documento": "CC",
            "documento": "1.121.234.567",
            "nombre_completo": "Ana María Ruiz",
            "curso": str(self.curso.pk),
            "curso_otro": "",
            "fecha_curso": "marzo de 2026",
            "whatsapp": "310 123 4567",
            "comentario": "",
            "autorizacion_datos": "on",
            "sitio_web": "",
        }
        datos.update(extra)
        return datos

    def solicitar(self, ip="203.0.113.10", **extra):
        return self.client.post(
            reverse("bomberil:solicitar"), self.datos_solicitud(**extra), REMOTE_ADDR=ip
        )

    def crear_solicitud(self, **datos):
        valores = {
            "documento": "1121234567",
            "nombre_completo": "Ana María Ruiz",
            "curso": self.curso,
            "fecha_curso": "marzo de 2026",
            "whatsapp": "573101234567",
            "autorizacion_datos": True,
        }
        valores.update(datos)
        return SolicitudCertificado.objects.create(**valores)


class SolicitudPublica(BaseSolicitud):
    def test_pide_el_certificado(self):  # CA-1.1, CA-1.2, CA-1.3
        respuesta = self.solicitar()
        self.assertRedirects(respuesta, reverse("bomberil:solicitud_enviada"), fetch_redirect_response=False)
        self.assertNotIn("1121234567", respuesta["Location"])

        solicitud = SolicitudCertificado.objects.get()
        self.assertEqual(solicitud.documento, "1121234567")
        self.assertEqual(solicitud.whatsapp, "573101234567")
        self.assertEqual(solicitud.curso, self.curso)
        self.assertEqual(solicitud.estado, SolicitudCertificado.Estado.PENDIENTE)
        self.assertEqual(solicitud.ip, "203.0.113.10")
        self.assertTrue(solicitud.autorizacion_datos)

        confirmacion = self.client.get(respuesta["Location"])
        self.assertContains(confirmacion, "Recibimos su solicitud")
        self.assertContains(confirmacion, "le escribiremos por WhatsApp")

    def test_la_confirmacion_solo_se_ve_tras_enviar(self):  # CA-1.1 (PRG)
        self.assertRedirects(
            self.client.get(reverse("bomberil:solicitud_enviada")), reverse("bomberil:solicitar")
        )
        self.solicitar()
        self.assertEqual(self.client.get(reverse("bomberil:solicitud_enviada")).status_code, 200)
        # Al recargar ya no se repite.
        self.assertEqual(self.client.get(reverse("bomberil:solicitud_enviada")).status_code, 302)

    def test_sin_cache(self):  # RNF-4
        respuesta = self.client.get(reverse("bomberil:solicitar"))
        self.assertIn("no-store", respuesta["Cache-Control"])

    def test_curso_de_la_lista_u_otro_es_obligatorio(self):  # CA-3.1
        respuesta = self.solicitar(curso="", curso_otro="")
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Elija su curso en la lista o escriba cuál fue.")
        self.assertFalse(SolicitudCertificado.objects.exists())

        self.solicitar(curso="", curso_otro="  Manejo de   extintores ")
        solicitud = SolicitudCertificado.objects.get()
        self.assertIsNone(solicitud.curso)
        self.assertEqual(solicitud.curso_otro, "Manejo de extintores")
        self.assertEqual(solicitud.curso_texto, "Manejo de extintores")

    def test_si_elige_curso_no_guarda_el_otro(self):  # CA-3.1
        self.solicitar(curso_otro="algo escrito por error")
        self.assertEqual(SolicitudCertificado.objects.get().curso_otro, "")

    def test_solo_ofrece_cursos_activos(self):  # CA-3.1
        TipoCertificado.objects.create(nombre="Curso que ya no se dicta", activo=False)
        respuesta = self.client.get(reverse("bomberil:solicitar"))
        self.assertContains(respuesta, self.curso.nombre)
        self.assertNotContains(respuesta, "Curso que ya no se dicta")
        self.assertContains(respuesta, "Otro o no lo recuerdo")

    def test_errores_junto_al_campo_y_conserva_lo_escrito(self):  # HU-3, CA-3.2
        respuesta = self.solicitar(whatsapp="12345", nombre_completo="Ana María Ruiz")
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Escriba su número de celular de 10 dígitos")
        self.assertContains(respuesta, 'value="Ana María Ruiz"')
        self.assertFalse(SolicitudCertificado.objects.exists())

    def test_pide_nombre_y_apellidos(self):  # HU-3
        respuesta = self.solicitar(nombre_completo="Ana")
        self.assertContains(respuesta, "Escriba su nombre y sus apellidos.")

    def test_la_autorizacion_de_datos_es_obligatoria(self):  # CA-8.1
        datos = self.datos_solicitud()
        del datos["autorizacion_datos"]
        respuesta = self.client.post(reverse("bomberil:solicitar"), datos)
        self.assertContains(respuesta, "Sin su autorización no podemos atender la solicitud.")
        self.assertFalse(SolicitudCertificado.objects.exists())
        self.assertContains(respuesta, "politica-de-datos.html")

    def test_llega_desde_la_consulta_sin_resultados(self):  # HU-2
        respuesta = self.consultar("1.121.234.567", sitio_web="")
        resultados = self.client.get(respuesta["Location"])
        self.assertContains(resultados, reverse("bomberil:solicitar"))
        self.assertContains(resultados, "Solicitar mi certificado")

        formulario = self.client.get(reverse("bomberil:solicitar"))
        self.assertContains(formulario, 'value="1121234567"')

    def test_la_consulta_enlaza_la_solicitud(self):  # HU-2
        self.assertContains(self.client.get(reverse("bomberil:consultar")), reverse("bomberil:solicitar"))

    @override_settings(BOMBERIL_MAX_SOLICITUDES=2, BOMBERIL_SOLICITUDES_VENTANA_MINUTOS=60)
    def test_freno_por_conexion(self):  # CA-7.1
        self.solicitar(documento="1000000001")
        self.solicitar(documento="1000000002")
        respuesta = self.solicitar(documento="1000000003")
        self.assertEqual(respuesta.status_code, 429)
        self.assertContains(respuesta, "muchas solicitudes", status_code=429)
        self.assertEqual(SolicitudCertificado.objects.count(), 2)
        # Desde otra conexión sí entra.
        self.assertEqual(self.solicitar(ip="198.51.100.7", documento="1000000003").status_code, 302)

    def test_campo_trampa(self):  # CA-7.2
        respuesta = self.solicitar(sitio_web="https://spam.example")
        self.assertRedirects(respuesta, reverse("bomberil:solicitud_enviada"), fetch_redirect_response=False)
        self.assertFalse(SolicitudCertificado.objects.exists())
        self.assertContains(self.client.get(respuesta["Location"]), "Recibimos su solicitud")

    def test_sin_duplicados_abiertos(self):  # CA-7.3, CE-4
        primera = self.solicitar()
        segunda = self.solicitar(documento="1121234567", whatsapp="3009998877")
        self.assertEqual(primera["Location"], segunda["Location"])
        self.assertEqual(SolicitudCertificado.objects.count(), 1)

        # Otro curso es otra solicitud.
        self.solicitar(curso=str(self.curso_sin_vigencia.pk))
        self.assertEqual(SolicitudCertificado.objects.count(), 2)

        # «Otro curso» igual sin distinguir mayúsculas.
        self.solicitar(curso="", curso_otro="Rescate vehicular")
        self.solicitar(curso="", curso_otro="rescate VEHICULAR")
        self.assertEqual(SolicitudCertificado.objects.count(), 3)

        # Cerrada la primera, se puede volver a pedir.
        SolicitudCertificado.objects.filter(curso=self.curso).update(
            estado=SolicitudCertificado.Estado.NO_ENCONTRADA
        )
        self.solicitar()
        self.assertEqual(SolicitudCertificado.objects.count(), 4)

    @override_settings(BOMBERIL_SOLICITUDES_RETENCION_DIAS=180)
    def test_las_cerradas_viejas_se_borran_solas(self):  # CA-8.2
        vieja_cerrada = self.crear_solicitud(documento="1000000001", estado="atendida")
        vieja_abierta = self.crear_solicitud(documento="1000000002")
        reciente_cerrada = self.crear_solicitud(documento="1000000003", estado="no_encontrada")
        hace_un_anio = timezone.now() - timedelta(days=365)
        SolicitudCertificado.objects.filter(pk__in=[vieja_cerrada.pk, vieja_abierta.pk]).update(
            actualizada_en=hace_un_anio
        )

        self.solicitar(documento="1000000009")

        quedan = set(SolicitudCertificado.objects.values_list("pk", flat=True))
        self.assertNotIn(vieja_cerrada.pk, quedan)
        self.assertIn(vieja_abierta.pk, quedan)
        self.assertIn(reciente_cerrada.pk, quedan)


class SolicitudPanel(BaseSolicitud):
    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="1122334455", password="clave-administrativa-larga"
        )
        self.client.force_login(self.admin)

    def test_lista_con_las_abiertas_primero(self):  # CA-4.1
        pendiente = self.crear_solicitud(documento="1000000001")
        atendida = self.crear_solicitud(documento="1000000002", estado="atendida")
        SolicitudCertificado.objects.filter(pk=pendiente.pk).update(
            creada_en=timezone.now() - timedelta(days=3)
        )
        respuesta = self.client.get(reverse("admin:bomberil_solicitudcertificado_changelist"))
        orden = [s.pk for s in respuesta.context["cl"].result_list]
        self.assertEqual(orden, [pendiente.pk, atendida.pk])
        self.assertContains(respuesta, "Pendiente")

    def test_busca_el_documento_con_puntos(self):  # CA-4.2
        self.crear_solicitud()
        self.crear_solicitud(documento="1000000001", nombre_completo="Pedro Gómez")
        respuesta = self.client.get(
            reverse("admin:bomberil_solicitudcertificado_changelist"), {"q": "1.121.234.567"}
        )
        self.assertEqual(len(respuesta.context["cl"].result_list), 1)

    def test_la_ficha_muestra_los_certificados_del_documento(self):  # CA-4.3
        solicitud = self.crear_solicitud()
        self.crear(numero="BOM-1")
        respuesta = self.client.get(
            reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk])
        )
        self.assertContains(respuesta, self.curso.nombre)
        self.assertContains(respuesta, "+57 310 123 4567")
        self.assertContains(respuesta, "expedido el")

    def test_no_se_crean_desde_el_panel(self):  # DT-10
        respuesta = self.client.get(reverse("admin:bomberil_solicitudcertificado_add"))
        self.assertEqual(respuesta.status_code, 403)

    def test_cargar_el_certificado_desde_la_solicitud(self):  # HU-5, CE-3
        solicitud = self.crear_solicitud(tipo_documento="CE", nombre_completo="Luis Pérez Gil")
        ficha = self.client.get(reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk]))
        url_alta = ficha.context["enlace_cargar"]
        self.assertEqual(url_alta, reverse("admin:bomberil_certificadobomberil_add") + f"?solicitud={solicitud.pk}")

        alta = self.client.get(url_alta)
        inicial = alta.context["adminform"].form.initial
        self.assertEqual(inicial["documento"], "1121234567")
        self.assertEqual(inicial["nombre_titular"], "Luis Pérez Gil")
        self.assertEqual(inicial["tipo_documento"], "CE")
        self.assertEqual(inicial["tipo"], self.curso.pk)

        respuesta = self.client.post(
            url_alta,
            {
                "tipo_documento": "CE",
                "documento": "1121234567",
                "nombre_titular": "Luis Pérez Gil",
                "tipo": str(self.curso.pk),
                "numero": "",
                "fecha_expedicion": "01/12/2026",
                "fecha_vencimiento": "",
                "observaciones": "",
                "archivo": pdf(),
                "publicado": "on",
                "autorizacion_titular": "on",
                "_save": "Guardar",
            },
        )
        self.assertRedirects(
            respuesta, reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk])
        )
        solicitud.refresh_from_db()
        certificado = CertificadoBomberil.objects.get()
        self.assertEqual(solicitud.estado, SolicitudCertificado.Estado.ATENDIDA)
        self.assertEqual(solicitud.certificado, certificado)
        self.assertEqual(solicitud.atendida_por, self.admin)
        self.assertIsNotNone(solicitud.atendida_en)

    def test_una_solicitud_cerrada_no_llena_el_alta(self):  # HU-5
        solicitud = self.crear_solicitud(estado="atendida")
        alta = self.client.get(
            reverse("admin:bomberil_certificadobomberil_add") + f"?solicitud={solicitud.pk}"
        )
        self.assertNotIn("documento", alta.context["adminform"].form.initial)

    def test_boton_de_whatsapp_con_el_mensaje_segun_el_estado(self):  # HU-6
        solicitud = self.crear_solicitud()
        url = reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk])
        enlace = self.client.get(url).context["enlace_whatsapp"]
        self.assertTrue(enlace.startswith("https://wa.me/573101234567?text="))
        self.assertIn("por su solicitud del certificado del curso", unquote(enlace))

        solicitud.estado = SolicitudCertificado.Estado.ATENDIDA
        solicitud.save()
        texto = unquote(self.client.get(url).context["enlace_whatsapp"])
        self.assertIn("ya está cargado", texto)
        self.assertIn("http://testserver" + reverse("bomberil:consultar"), texto)

        solicitud.estado = SolicitudCertificado.Estado.NO_ENCONTRADA
        solicitud.save()
        texto = unquote(self.client.get(url).context["enlace_whatsapp"])
        self.assertIn("No encontramos el registro del curso", texto)

    def _guardar_ficha(self, solicitud, **datos):
        valores = {"estado": solicitud.estado, "certificado": "", "nota_interna": "", "_save": "Guardar"}
        valores.update(datos)
        return self.client.post(
            reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk]), valores
        )

    def test_cerrarla_a_mano_deja_constancia(self):  # HU-4
        solicitud = self.crear_solicitud()
        respuesta = self._guardar_ficha(solicitud, estado="no_encontrada", nota_interna="No aparece.")
        self.assertEqual(respuesta.status_code, 302)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, "no_encontrada")
        self.assertEqual(solicitud.atendida_por, self.admin)
        self.assertEqual(solicitud.nota_interna, "No aparece.")

        # Si se reabre, se borra quién la cerró.
        self._guardar_ficha(solicitud, estado="en_proceso")
        solicitud.refresh_from_db()
        self.assertIsNone(solicitud.atendida_por)

    def test_enlazar_un_certificado_la_atiende(self):  # HU-5
        solicitud = self.crear_solicitud()
        certificado = self.crear()
        self._guardar_ficha(solicitud, certificado=str(certificado.pk))
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, SolicitudCertificado.Estado.ATENDIDA)
        self.assertEqual(solicitud.certificado, certificado)

    def test_accion_marcar_en_proceso(self):  # HU-4
        pendiente = self.crear_solicitud(documento="1000000001")
        atendida = self.crear_solicitud(documento="1000000002", estado="atendida")
        self.client.post(
            reverse("admin:bomberil_solicitudcertificado_changelist"),
            {"action": "marcar_en_proceso", "_selected_action": [pendiente.pk, atendida.pk]},
        )
        pendiente.refresh_from_db()
        atendida.refresh_from_db()
        self.assertEqual(pendiente.estado, "en_proceso")
        self.assertEqual(atendida.estado, "atendida")

    def test_la_portada_avisa_las_pendientes(self):  # T407
        self.assertNotContains(self.client.get(reverse("admin:index")), "solicitud de certificado pendiente")
        self.crear_solicitud()
        respuesta = self.client.get(reverse("admin:index"))
        self.assertContains(respuesta, "Hay 1 solicitud de certificado pendiente")
        self.assertContains(respuesta, "?estado__exact=pendiente")

    def test_un_visitante_no_ve_las_solicitudes(self):  # CA-8.3
        solicitud = self.crear_solicitud()
        self.client.logout()
        for url in (
            reverse("admin:bomberil_solicitudcertificado_changelist"),
            reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk]),
        ):
            respuesta = self.client.get(url)
            self.assertEqual(respuesta.status_code, 302)
            self.assertIn(reverse("admin:login"), respuesta["Location"])

    def test_personal_sin_permiso_no_las_ve(self):  # CA-8.3
        self.crear_solicitud()
        personal = Usuario.objects.create_user(
            documento="1999888777", password="clave-del-personal-1", is_staff=True
        )
        self.client.force_login(personal)
        self.assertEqual(
            self.client.get(reverse("admin:bomberil_solicitudcertificado_changelist")).status_code, 403
        )
        self.assertNotContains(self.client.get(reverse("admin:index")), "solicitud de certificado pendiente")



# ---------------------------------------------------------------------------
# Clave dinámica (spec 006)
# ---------------------------------------------------------------------------


class ClaveDinamica(BaseBomberil):
    """Consulta pública con cédula y clave: CA-1.x, CA-2.x y CA-5.2/5.3."""

    MENSAJE = "No pudimos abrir sus certificados con esos datos"

    def test_seis_digitos_y_solo_la_huella_en_la_base(self):  # CA-2.5, PA-3
        registro, clave = ClaveDescarga.generar("1.121.234.567")
        self.assertRegex(clave, r"^\d{6}$")
        self.assertEqual(registro.documento, "1121234567")
        self.assertNotIn(clave, registro.huella)
        self.assertEqual(len(registro.huella), 64)
        self.assertEqual(registro.estado, ClaveDescarga.Estado.VIGENTE)
        horas = (registro.vence_en - registro.creada_en).total_seconds() / 3600
        self.assertEqual(horas, 72)  # CA-2.4

    def test_la_consulta_pide_la_clave(self):  # CA-1.1
        self.crear()
        formulario = self.client.get(reverse("bomberil:consultar"))
        self.assertContains(formulario, 'name="clave"')
        self.assertContains(formulario, 'autocomplete="one-time-code"')
        respuesta = self.client.post(reverse("bomberil:consultar"), {"documento": "1121234567"})
        self.assertContains(respuesta, "Escriba la clave que le enviamos por WhatsApp.")
        self.assertFalse(ConsultaBomberil.objects.exists())

    def test_con_clave_correcta_entra_y_admite_espacios(self):  # CA-1.2, CA-1.4
        self.crear()
        _, clave = ClaveDescarga.generar("1121234567")
        respuesta = self.consultar("1.121.234.567", clave=f"{clave[:3]} {clave[3:]}")
        self.assertRedirects(respuesta, reverse("bomberil:resultados"), fetch_redirect_response=False)
        self.assertContains(self.client.get(respuesta["Location"]), "Ana María Ruiz")
        registro = ConsultaBomberil.objects.get()
        self.assertTrue(registro.clave_valida)
        self.assertEqual(registro.resultados, 1)

    def test_mismo_mensaje_para_cualquier_fallo(self):  # CA-2.1
        self.crear()
        self.crear(documento="55667788", nombre_titular="Otra Persona")
        _, clave = ClaveDescarga.generar("1121234567")
        vencida, clave_vencida = ClaveDescarga.generar("55667788")
        ClaveDescarga.objects.filter(pk=vencida.pk).update(vence_en=timezone.now() - timedelta(minutes=1))
        otra = "000000" if clave != "000000" else "111111"

        casos = {
            "equivocada": ("1121234567", otra),
            "vencida": ("55667788", clave_vencida),
            "cedula sin clave": ("99887766", clave),
            "clave de otra cedula": ("55667788", clave),
        }
        respuestas = {}
        for nombre, (documento, intento) in casos.items():
            with self.subTest(caso=nombre):
                respuesta = self.consultar(documento, clave=intento)
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, self.MENSAJE)
                self.assertNotContains(respuesta, "Ana María Ruiz")
                self.assertNotContains(respuesta, "Otra Persona")
                html = re.sub(r'name="csrfmiddlewaretoken" value="[^"]+"', "", respuesta.content.decode())
                respuestas[nombre] = html.replace(documento, "X")
        self.assertEqual(len(set(respuestas.values())), 1)
        self.assertEqual(ConsultaBomberil.objects.filter(clave_valida=False).count(), 4)

    def test_la_clave_nueva_anula_la_anterior(self):  # CA-2.3
        self.crear()
        primera, clave_vieja = ClaveDescarga.generar("1121234567")
        _, clave_nueva = ClaveDescarga.generar("1121234567")
        primera.refresh_from_db()
        self.assertEqual(primera.estado, ClaveDescarga.Estado.ANULADA)
        if clave_vieja != clave_nueva:
            self.assertContains(self.consultar(clave=clave_vieja), self.MENSAJE)
        self.assertEqual(self.consultar(clave=clave_nueva).status_code, 302)

    @override_settings(BOMBERIL_CLAVE_INTENTOS=5)
    def test_se_bloquea_a_los_cinco_fallos(self):  # CA-2.2
        self.crear()
        registro, clave = ClaveDescarga.generar("1121234567")
        otra = "000000" if clave != "000000" else "111111"
        for _ in range(5):
            self.assertContains(self.consultar(clave=otra), self.MENSAJE)
        registro.refresh_from_db()
        self.assertEqual(registro.intentos_fallidos, 5)
        self.assertEqual(registro.estado, ClaveDescarga.Estado.BLOQUEADA)
        # Ni la correcta sirve ya.
        self.assertContains(self.consultar(clave=clave), self.MENSAJE)

    def test_varias_descargas_con_la_misma_clave(self):  # CA-1.3, CA-5.2
        certificado = self.crear()
        registro, clave = ClaveDescarga.generar("1121234567")
        for _ in range(3):
            self.client.post(reverse("bomberil:nueva"))
            self.assertEqual(self.consultar(clave=clave).status_code, 302)
            descarga = self.client.get(reverse("bomberil:descargar", args=[certificado.pk]))
            self.assertEqual(descarga.status_code, 200)
            descarga.close()
        registro.refresh_from_db()
        self.assertEqual(registro.usos, 3)
        self.assertIsNotNone(registro.ultimo_uso)
        self.assertEqual(DescargaBomberil.objects.filter(clave=registro).count(), 3)

    def test_las_claves_viejas_se_borran_solas(self):  # CA-5.3
        vieja, _ = ClaveDescarga.generar("1121234567")
        ClaveDescarga.objects.filter(pk=vieja.pk).update(vence_en=timezone.now() - timedelta(days=91))
        reciente, _ = ClaveDescarga.generar("55667788")
        ClaveDescarga.objects.filter(pk=reciente.pk).update(vence_en=timezone.now() - timedelta(days=10))
        ClaveDescarga.generar("99887766")
        self.assertFalse(ClaveDescarga.objects.filter(pk=vieja.pk).exists())
        self.assertTrue(ClaveDescarga.objects.filter(pk=reciente.pk).exists())

    def test_explica_como_pedir_la_clave(self):  # CA-6.1, HU-2
        consulta = self.client.get(reverse("bomberil:consultar"))
        self.assertContains(consulta, "¿No tiene la clave?")
        self.assertContains(consulta, "https://wa.me/573103997890?text=")
        login = self.client.get(reverse("portal:login"))
        self.assertContains(login, "la\n    clave que le enviamos por WhatsApp")


class PanelClave(BaseSolicitud):
    """Generar, ver una vez, enviar por WhatsApp y anular: CA-3.x, CA-4.1, CA-5.1."""

    def setUp(self):
        self.admin = Usuario.objects.create_superuser(
            documento="1122334455", password="clave-administrativa-larga"
        )
        self.client.force_login(self.admin)

    def generar(self, documento="1.121.234.567", whatsapp=""):
        return self.client.post(
            reverse("admin:bomberil_clavedescarga_add"),
            {"documento": documento, "whatsapp": whatsapp, "_save": "Guardar"},
        )

    def test_genera_y_muestra_la_clave_una_vez_con_whatsapp(self):  # CA-3.1, CA-3.2, CA-3.3
        self.crear()
        respuesta = self.generar(whatsapp="310 123 4567")
        registro = ClaveDescarga.objects.get()
        url = reverse("admin:bomberil_clavedescarga_generada", args=[registro.pk])
        self.assertRedirects(respuesta, url, fetch_redirect_response=False)
        self.assertEqual(registro.documento, "1121234567")
        self.assertEqual(registro.creada_por, self.admin)

        pantalla = self.client.get(url)
        clave = pantalla.context["clave"]
        self.assertTrue(ClaveDescarga.objects.filter(huella=ClaveDescarga.calcular_huella("1121234567", clave)).exists())
        self.assertContains(pantalla, clave)
        self.assertIn("no-store", pantalla["Cache-Control"])
        enlace = pantalla.context["enlace_whatsapp"]
        self.assertTrue(enlace.startswith("https://wa.me/573101234567?text="))
        texto = unquote(enlace)
        self.assertIn("Hola, Ana María Ruiz.", texto)
        self.assertIn(f"esta clave: {clave}", texto)
        self.assertIn("http://testserver" + reverse("bomberil:consultar"), texto)
        self.assertIn("No la comparta", texto)
        self.assertContains(pantalla, "+57 310 123 4567")

        # La clave no queda en la ficha ni en la lista.
        ficha = self.client.get(reverse("admin:bomberil_clavedescarga_change", args=[registro.pk]))
        self.assertNotContains(ficha, clave)
        self.assertNotContains(self.client.get(reverse("admin:bomberil_clavedescarga_changelist")), clave)

        # Pasada la media hora, ya no se ve.
        mas_tarde = timezone.now().timestamp() + 31 * 60
        with mock.patch("bomberil.admin.time.time", return_value=mas_tarde):
            tarde = self.client.get(url)
        self.assertFalse(tarde.context["visible"])
        self.assertNotContains(tarde, clave)
        self.assertContains(tarde, "Esta clave ya no se puede ver")

    def test_sin_whatsapp_deja_elegir_el_chat(self):  # CA-3.3
        self.crear()
        self.generar()
        registro = ClaveDescarga.objects.get()
        pantalla = self.client.get(reverse("admin:bomberil_clavedescarga_generada", args=[registro.pk]))
        self.assertTrue(pantalla.context["enlace_whatsapp"].startswith("https://wa.me/?text="))

    def test_otra_persona_del_personal_no_la_ve(self):  # CA-3.2
        self.crear()
        self.generar()
        registro = ClaveDescarga.objects.get()
        colega = Usuario.objects.create_superuser(documento="99887766", password="otra-clave-larga-123")
        self.client.force_login(colega)
        pantalla = self.client.get(reverse("admin:bomberil_clavedescarga_generada", args=[registro.pk]))
        self.assertFalse(pantalla.context["visible"])

    def test_no_genera_sin_certificados_publicados(self):  # CA-3.1
        self.crear(publicado=False)
        respuesta = self.generar()
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "No hay certificados publicados para este documento")
        self.assertFalse(ClaveDescarga.objects.exists())

    def test_rechaza_un_whatsapp_que_no_sirve(self):  # CA-3.1
        self.crear()
        respuesta = self.generar(whatsapp="12345")
        self.assertContains(respuesta, "Escriba su número de celular")
        self.assertFalse(ClaveDescarga.objects.exists())

    def test_boton_en_la_ficha_del_certificado(self):  # CA-3.4
        certificado = self.crear()
        ficha = self.client.get(reverse("admin:bomberil_certificadobomberil_change", args=[certificado.pk]))
        self.assertContains(ficha, "Generar clave de descarga")
        url = ficha.context["enlace_clave"]
        self.assertEqual(url, reverse("admin:bomberil_clavedescarga_add") + "?documento=1121234567")
        alta = self.client.get(url)
        self.assertEqual(alta.context["adminform"].form.initial["documento"], "1121234567")
        self.assertContains(alta, "Generar clave de descarga")

    def test_la_solicitud_atendida_ofrece_la_clave(self):  # CA-4.1
        solicitud = self.crear_solicitud()
        url = reverse("admin:bomberil_solicitudcertificado_change", args=[solicitud.pk])
        self.assertIn("enlace_whatsapp", self.client.get(url).context)

        self.crear()
        solicitud.estado = SolicitudCertificado.Estado.ATENDIDA
        solicitud.save()
        ficha = self.client.get(url)
        self.assertNotIn("enlace_whatsapp", ficha.context)
        self.assertContains(ficha, "Generar clave y avisar por WhatsApp")
        alta = self.client.get(ficha.context["enlace_clave"])
        inicial = alta.context["adminform"].form.initial
        self.assertEqual(inicial["documento"], "1121234567")
        self.assertEqual(inicial["whatsapp"], "573101234567")

    def test_lista_de_solo_lectura_y_anular(self):  # CA-5.1
        self.crear()
        registro, clave = ClaveDescarga.generar("1121234567", self.admin)
        lista = self.client.get(reverse("admin:bomberil_clavedescarga_changelist"), {"q": "1.121.234.567"})
        self.assertEqual(len(lista.context["cl"].result_list), 1)
        self.assertContains(lista, "Ana María Ruiz")
        self.assertContains(lista, "Vigente")

        ficha = self.client.get(reverse("admin:bomberil_clavedescarga_change", args=[registro.pk]))
        self.assertEqual(ficha.status_code, 200)
        self.assertNotContains(ficha, 'name="_save"')

        self.client.post(
            reverse("admin:bomberil_clavedescarga_changelist"),
            {"action": "anular", "_selected_action": [registro.pk]},
        )
        registro.refresh_from_db()
        self.assertEqual(registro.estado, ClaveDescarga.Estado.ANULADA)
        self.assertContains(self.consultar(clave=clave), "No pudimos abrir sus certificados")

    def test_el_alta_solo_ofrece_generar(self):  # CA-3.1
        self.crear()
        alta = self.client.get(reverse("admin:bomberil_clavedescarga_add"))
        self.assertNotContains(alta, 'name="_addanother"')
        self.assertNotContains(alta, 'name="_continue"')
        lista = self.client.get(reverse("admin:bomberil_clavedescarga_changelist"))
        self.assertContains(lista, "Generar clave")
