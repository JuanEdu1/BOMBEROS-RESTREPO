# 006 · Clave dinámica — Tareas

| | |
|---|---|
| **Estado** | **Construida el 21 de diciembre de 2026** (T600 a T605), sin commit. Falta el OK del usuario para fusionarla y desplegarla (T610). |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `clave-dinamica` |

- Las órdenes se corren desde `portal/` con `DEBUG=1 <python del .venv del checkout principal> manage.py …`.
- Si algo contradice la spec o el plan, se para y se corrige el documento primero.
- Nada se fusiona en `portal-certificados` (que despliega el portal) sin OK del usuario.

## Construcción

- [x] **T600** — Modelo `ClaveDescarga`, campos nuevos en `ConsultaBomberil` y `DescargaBomberil`,
  ajustes en `settings.py` y migración `0003`.
  - Verificación: `makemigrations --check` limpio.
  - Resultado: `0003_clave_descarga`. La huella es HMAC-SHA256 con la cédula dentro.
- [x] **T601** — Consulta pública con cédula y clave (`forms.py`, `views.py`, `utils.py`).
  - Verificación: CA-1.1 a CA-2.5 con pruebas.
- [x] **T602** — Panel: `ClaveDescargaAdmin`, pantalla de la clave generada y botones en la ficha del
  certificado y en la solicitud.
  - Verificación: CA-3.1 a CA-5.3 con pruebas.
- [x] **T603** — Textos: `consulta.html`, `resultados.html`, `portal/login.html`, `web/` (bloque
  `#consulta-cedula` y la política de datos).
  - Verificación: CA-6.1.
- [x] **T604** — Pruebas de la 002 y la 004 adaptadas, y las nuevas (`ClaveDinamica`, `PanelClave`).
  - Verificación: `manage.py test` en verde.
  - Resultado: **136 pruebas en verde** (118 de antes, sin cambios gracias a la ayuda `consultar`,
    más 18 nuevas en `ClaveDinamica` y `PanelClave`).
- [x] **T605** — Recorrido en el navegador: generar la clave en el panel, abrir el enlace de WhatsApp,
  consultar y descargar a 390 px y a 1280 px.
  - Resultado (Chrome real por CDP, base de prueba): la solicitud atendida ofrece «Generar clave y
    avisar por WhatsApp»; el alta llega con la cédula y el WhatsApp; la pantalla muestra la clave y el
    enlace `wa.me/573101234567?text=…` con el mensaje completo; con una clave equivocada sale el aviso
    general; con la correcta, escrita con espacio, salen los resultados, y la descarga da 200,
    `application/pdf`, como adjunto. Sin desborde a 390 px. Se corrigió el contraste del botón
    secundario en el tema oscuro, y el alta solo ofrece «Grabar».

## Salida

- [ ] **T610** — Con OK del usuario: fusionar en `portal-certificados` y verificar el despliegue
  (`/salud/` en 200 y una consulta con clave).
- [ ] **T611** — Avisar a la sesión de la 003 para que lo traiga a `unificacion-django` y porte los
  textos de `web/`.
- [ ] **T612** — Actualizar `docs/04`, `docs/09` (R22 mitigado, PA-2 de la 002 respondida) y
  `portal/README.md` (cómo generar y mandar la clave).
