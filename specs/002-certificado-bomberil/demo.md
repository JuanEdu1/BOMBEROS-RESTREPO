# 002 · Demo de la consulta por cédula

| | |
|---|---|
| **Para qué** | Mostrar a la entidad cómo una persona descarga el certificado de su curso solo con la cédula, y cómo lo sube el personal desde el panel. |
| **Cuándo** | 8 de diciembre de 2026. Preparada el 7 de diciembre (tareas T-16 y T-18 de [tasks.md](tasks.md)). |
| **Dónde** | El portal desplegado en Railway, en su URL provisional. |
| **Datos** | De muestra, cargados en producción el 7 de diciembre. **Ya borrados** el 15 de diciembre, con el límite de consultas de vuelta en 20 (T-18). |

---

## Direcciones

| Qué | URL |
|---|---|
| Consulta por cédula | <https://portal-certificados-production.up.railway.app/consulta/> |
| Inicio del portal (tiene una tarjeta que lleva a la consulta) | <https://portal-certificados-production.up.railway.app/> |
| Panel del personal | <https://portal-certificados-production.up.railway.app/gestion/> |

El usuario y la contraseña del panel no se escriben en el repositorio.

Desde `3cc5977` (en `main` y en línea desde el 7 de diciembre), el menú del sitio público tiene un
grupo **«Accesos»** que lleva al inicio del portal y al panel, y desde el inicio del portal se llega a
la consulta con su tarjeta. El botón «Consultar mi certificado» de `certificado-y-ventas.html` sigue
solo en la rama `portal-certificados`, apuntando a `certificados.bomberosrestrepo.org`, que aún no
existe.

## Datos de muestra

| Dato | Valor |
|---|---|
| Cédula | **1.234.567.890** (cédula de ciudadanía) |
| Titular | Ana María Ejemplo, **persona ficticia** |
| Cursos creados | «Curso básico de primeros auxilios» (vigencia 24 meses) y «Manejo y uso de extintores portátiles» (vigencia 12 meses) |
| Certificados | `DEMO-2026-001`, primeros auxilios, expedido el 7 de diciembre de 2026 (id 1). `DEMO-2026-002`, extintores, expedido el 20 de noviembre de 2026 (id 2). Los dos publicados y vigentes. |
| Autorización del titular | Marcada: el panel no publica sin ella (supuesto de PA-3). |

Los PDF llevan el logo, la marca de agua «MUESTRA · SIN VALIDEZ» y un pie que dice que es un documento
de demostración con una persona ficticia. Los cursos, las horas y las fechas son inventados, y las
firmas solo llevan el cargo. No representan los cursos reales de la entidad: cuáles son depende de la
respuesta a PA-1.

Verificado el 7 de diciembre de 2026, también después del redespliegue de `64afdf8`. La consulta de
la cédula de muestra lleva a `/consulta/resultados/` con los dos certificados, y las dos descargas
devuelven `application/pdf`.

## Guion (unos 5 minutos)

1. **Lo que ve la persona.** Abrir la consulta en el celular o en el proyector, directo por su URL o
   desde el sitio: menú → **Accesos** → portal → tarjeta de la consulta. Señalar que no pide cuenta ni
   contraseña, solo la cédula, y que debajo está el aviso de tratamiento de datos.
2. Escribir **1.234.567.890**, con o sin puntos, y pulsar **Consultar**.
3. **Resultados:** los dos certificados, cada uno con el curso, el número, las fechas y el estado. La
   cédula no queda en la dirección del navegador.
4. Pulsar **Descargar** en uno y abrir el PDF.
5. Pulsar **Nueva consulta** y probar con una cédula sin certificados, por ejemplo **1.000.000.001**:
   sale «No encontramos certificados» y a quién acudir.
6. **Lo que hace el personal.** Entrar al panel → **Certificados bomberiles** → **Añadir**. Mostrar los
   campos (documento, nombre, curso, fecha y archivo) y la casilla de autorización. **Grabar y añadir
   otro** conserva el curso y la fecha, para cargar seguido todo un curso.
7. Cerrar con las preguntas abiertas PA-1 a PA-8 ([reunion.html](reunion.html)).

## Qué puede fallar

- **Límite de consultas por conexión.** Son 20 cada 15 minutos (`BOMBERIL_MAX_CONSULTAS`). Si el
  público prueba desde el mismo wifi, desde la consulta 21 verá un aviso de esperar. Para la demo se
  puede subir esa variable en Railway, lo que reinicia el portal unos 2 minutos, y devolverla después.
  **Para esta demo se subió a 200** el 7 de diciembre (T-17).
- **Los resultados duran 15 minutos.** Pasado ese tiempo, «Descargar» pide consultar de nuevo.
- **Bloqueo del panel.** Desde `64afdf8`, 8 intentos fallidos en 15 minutos desde la misma conexión
  bloquean el panel y el portal durante 15 minutos. Escribir la clave con calma; si pasa, esperar.
- **Conexión.** Si la página no carga, recargarla, y tener datos móviles de respaldo.

## Después de la demo

1. En el panel, borrar los dos certificados **uno por uno**, desde la ficha de cada uno (botón
   **Eliminar**). No usar la acción «Eliminar … seleccionados» del listado: borra el registro pero
   deja el PDF en el disco (T-19).
2. Borrar los dos cursos. El panel no deja borrar un curso que todavía tenga certificados.
3. Las descargas de la demo se borran junto con los certificados. Las consultas quedan en el registro
   y se purgan solas a los 90 días (`BOMBERIL_RETENCION_DIAS`).
4. Devolver `BOMBERIL_MAX_CONSULTAS` a 20, o borrar la variable: para la demo quedó en 200.
5. Marcar T-18 en [tasks.md](tasks.md) y quitar la fila «Datos de muestra» de
   [`docs/04`](../../docs/04-portal-certificados.md#servicio-desplegado-7-de-diciembre-de-2026).

## Cómo rehacerla

Los scripts están en [`demo/`](demo/). Necesitan Python 3.13 con `requests`, y Chrome para hacer los
PDF. Se corren con `python -I`, nunca con `py`.

| Script | Qué hace |
|---|---|
| `generar_certificados.py` | Crea los PDF de muestra en la misma carpeta. Los `.pdf` y `.html` no se versionan. |
| `cargar_demo.py <URL> <usuario> <clave>` | Entra al panel, crea los cursos que falten y sube los dos certificados. Si ya existen, el panel los rechaza por duplicados. |
| `probar_demo.py <URL>` | Hace lo mismo que la persona: consulta la cédula de muestra y descarga los PDF. Cuenta como una consulta para el límite por conexión. |
