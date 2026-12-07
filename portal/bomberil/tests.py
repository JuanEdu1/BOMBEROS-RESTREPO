"""Pruebas del certificado bomberil: modelo, panel, consulta, descarga y privacidad.

Los grupos siguen plan.md §15; cada prueba nombra el criterio de spec.md que cubre.
"""

import re
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from certificados.tests import PDF_MINIMO

from . import utils
from .models import CertificadoBomberil, ConsultaBomberil, DescargaBomberil, TipoCertificado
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

    def consultar(self, documento="1121234567", **extra):
        return self.client.post(reverse("bomberil:consultar"), {"documento": documento, **extra})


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
