# 002 · Certificado bomberil por cédula — Spec

| | |
|---|---|
| **Estado** | **Aprobada — En curso.** El 6 de diciembre de 2026 el usuario pidió construir con los supuestos del borrador (§7). Las respuestas de la reunión con la entidad se aplicarán como ajustes. |
| **Fecha** | 6 de diciembre de 2026 |
| **Pieza** | Portal de certificados (`portal/`, Django) |
| **Rama base** | `portal-certificados` (el portal todavía no está en `main`) |
| **Documentos** | [plan.md](plan.md) · [tasks.md](tasks.md) |

---

## 1. Problema

El Cuerpo de Bomberos expide certificados a personas y hoy la única forma de entregarlos es en la
estación. Se pide que la persona escriba su número de cédula en la web, vea sus certificados y los
descargue, y que el personal administrativo suba los archivos desde el panel.

**Evidencia y contexto**

- El portal de `portal/` ya entrega el **certificado de seguridad humana** a establecimientos, pero exige
  una **cuenta con contraseña** que crea el personal (`portal/README.md`, «Cómo funciona»). Lo pedido
  ahora es distinto: **sin cuenta**, solo con la cédula.
- El sitio estático no puede resolverlo solo: lo sirve Caddy sin backend, así que no puede recibir
  archivos ni decidir quién descarga qué (`CONTEXTO-DESARROLLO.md` §8).
- **El término es ambiguo.** En el sitio, «certificación bomberil» nombra el **servicio de inspección de
  establecimientos** (`web/certificado-y-ventas.html`, `serviceType: "Inspección técnica y certificación
  bomberil"`, y la campaña del video de inicio). La entidad también dicta cursos («curso básico
  bomberil», `web/voluntariado.html`). Ver la pregunta abierta **PA-1**.

## 2. Objetivo

Que cualquier persona con un certificado expedido por la entidad lo descargue desde el celular en menos
de un minuto, escribiendo solo su número de documento. Que el personal lo publique desde el panel que ya
usa, sin crear cuentas ni entregar contraseñas.

## 3. Alcance

**Dentro**
- Carga de certificados de personas desde el panel, uno a uno, y su gestión (buscar, ocultar,
  reemplazar, eliminar).
- Lista administrada de tipos de certificado (cursos), con su vigencia.
- Página pública de consulta por documento, resultados y descarga.
- Registro de consultas y de descargas como evidencia.
- Freno al abuso: límite de consultas y trampa para bots.
- Accesos a la consulta desde la entrada del portal y desde la página «Certificado y ventas» del sitio.

**Dentro, prioridad baja (PA-4):** carga masiva de un curso completo en un solo paso.

**Fuera**
- Que terceros verifiquen la autenticidad de un certificado con un código o un QR.
- Generar el PDF del certificado: la entidad lo produce como hoy y aquí solo se publica.
- Avisos por correo o WhatsApp.
- Cambios en el acceso con contraseña de los establecimientos (salvo que PA-1 diga lo contrario).

---

## 4. Historias de usuario y criterios de aceptación

### HU-1 · La persona consulta y descarga su certificado
> Como **persona certificada**, quiero escribir mi cédula y descargar mi certificado, sin crear una cuenta.

- **CA-1.1** Dado que tengo certificados publicados, cuando escribo mi cédula y pulso «Consultar»,
  entonces veo mi nombre y, por cada certificado, el curso, la fecha de expedición, si está vigente, por
  vencer, vencido o no vence, el número (si lo tiene), el formato, el tamaño y un botón «Descargar». El
  más reciente va primero.
- **CA-1.2** Dado que escribo la cédula con puntos, espacios o guiones (`1.121.234.567`), cuando consulto,
  entonces obtengo los mismos resultados que sin ellos.
- **CA-1.3** Dado que estoy viendo mis resultados, cuando pulso «Descargar», entonces el navegador guarda
  el archivo con un nombre legible que incluye mi nombre y el año.
- **CA-1.4** Dado que consulté, cuando miro la barra de direcciones o el historial del navegador,
  entonces mi número de documento no aparece en ninguna dirección.
- **CA-1.5** Dado que estoy viendo mis resultados, cuando recargo la página, entonces no se me pide
  reenviar el formulario.
- **CA-1.6** Dado que pasaron 15 minutos desde mi consulta, o que pulsé «Nueva consulta», cuando intento
  ver los resultados o descargar, entonces vuelvo al formulario de consulta.

### HU-2 · La persona no encuentra nada
- **CA-2.1** Dado un documento sin certificados publicados, cuando consulto, entonces veo «No encontramos
  certificados para el documento …» con el número que escribí, las causas posibles (error al escribirlo,
  certificado aún no cargado) y los canales de contacto de la entidad.
- **CA-2.2** Dado un documento cuyos certificados están ocultos, cuando consulto, entonces veo
  exactamente el mismo mensaje que para un documento inexistente.
- **CA-2.3** Dado que dejo el campo vacío o escribo menos de 5 o más de 20 caracteres, cuando consulto,
  entonces veo el error junto al campo y no se hace ninguna búsqueda.

### HU-3 · El personal publica un certificado
> Como **personal administrativo**, quiero subir el certificado de una persona indicando su documento,
> para que ella lo descargue sola.

- **CA-3.1** Dado que lleno documento, nombre del titular, curso, fecha de expedición y archivo, cuando
  guardo, entonces el certificado queda disponible en la consulta y el archivo no es accesible por
  ninguna dirección pública.
- **CA-3.2** Dado que escribo el documento con puntos, cuando guardo, entonces queda guardado sin ellos.
- **CA-3.3** Dado un archivo que no es PDF, JPG o PNG, que pesa más del máximo permitido, o cuyo contenido
  no corresponde a su extensión (por ejemplo, una página web renombrada a `.pdf`), cuando guardo,
  entonces veo un mensaje con el motivo y no se guarda.
- **CA-3.4** Dado que ya existe un certificado del mismo curso, para el mismo documento y con la misma
  fecha, cuando intento guardar otro igual, entonces se me impide y se me indica que edite el existente.
- **CA-3.5** Dado un curso con vigencia definida y la fecha de vencimiento vacía, cuando guardo, entonces
  el vencimiento se calcula desde la fecha de expedición. Dado un curso sin vigencia, el certificado
  queda como «No vence».
- **CA-3.6** Dado que pulso «Guardar y añadir otro», cuando se abre el formulario nuevo, entonces ya
  tiene el mismo curso y la misma fecha de expedición.
- **CA-3.7** Dado un certificado guardado, cuando lo reviso en el panel, entonces veo quién lo subió y
  cuándo.

### HU-4 · El personal publica un curso completo de una vez *(prioridad baja, PA-4)*
- **CA-4.1** Dado un lote de PDF nombrados `<cédula>_<Nombre Apellido>.pdf`, un curso y una fecha,
  cuando subo el lote, entonces se crea un certificado por archivo y veo un resumen.
- **CA-4.2** Dado un lote en el que un archivo tiene un error, cuando lo subo, entonces no se crea
  ninguno y veo qué archivo falló y por qué.

### HU-5 · El personal gestiona los certificados
- **CA-5.1** Dado el listado del panel, cuando busco una cédula con o sin puntos, un nombre o un número de
  certificado, entonces encuentro el certificado.
- **CA-5.2** Dado el listado, cuando filtro por curso, por publicación o por año, entonces solo veo los
  que cumplen el filtro.
- **CA-5.3** Dado uno o varios certificados, cuando los marco como ocultos, entonces dejan de aparecer
  en la consulta pero siguen en el panel. Cuando los vuelvo a publicar, reaparecen.
- **CA-5.4** Dado un certificado, cuando reemplazo su archivo o lo elimino, entonces el archivo anterior
  desaparece del disco.
- **CA-5.5** Dado un certificado, cuando lo abro desde el panel, entonces lo veo sin haber consultado, y
  esa apertura no cuenta como descarga del titular.
- **CA-5.6** Dado un curso que ya no se dicta, cuando lo desactivo, entonces no aparece al cargar
  certificados nuevos, pero los existentes lo conservan.
- **CA-5.7** Dados los registros de consultas y de descargas, cuando los abro, entonces puedo verlos pero
  no modificarlos.

### HU-6 · La entidad queda protegida contra el abuso
- **CA-6.1** Dado que desde una misma conexión se hicieron 20 consultas en 15 minutos, cuando se intenta
  la siguiente, entonces se muestra un aviso para esperar unos minutos con los canales de contacto, y no
  se busca nada.
- **CA-6.2** Dado que pido descargar un certificado que no salió en mi consulta (por ejemplo, cambiando
  el número en la dirección), cuando lo intento, entonces recibo «no encontrado», igual que si no
  existiera.
- **CA-6.3** Dado un certificado ocultado después de mi consulta, cuando intento descargarlo, entonces
  recibo «no encontrado».
- **CA-6.4** Dado un programa automático que llena el campo invisible del formulario, cuando envía una
  consulta, entonces recibe «sin resultados» aunque el documento tenga certificados.
- **CA-6.5** Dada cualquier consulta, entonces queda registrado el documento consultado, la conexión de
  origen, el momento y cuántos resultados hubo. Los registros con más de 90 días se borran solos.
- **CA-6.6** Dada cualquier descarga del público, entonces queda registrado el certificado, el momento,
  la conexión de origen y el navegador.

### HU-7 · El visitante encuentra la consulta
- **CA-7.1** Dado que entro a la página de acceso del portal, entonces veo cómo ir a la consulta por
  cédula y entiendo la diferencia: los establecimientos entran con contraseña y las personas consultan
  con su cédula.
- **CA-7.2** Dado que estoy en la consulta y represento un establecimiento, entonces tengo un enlace al
  acceso con contraseña.
- **CA-7.3** Dado que estoy en la página «Certificado y ventas» del sitio, entonces encuentro un enlace a
  la consulta por cédula.

### HU-8 · Los datos personales se tratan con cuidado (Ley 1581 de 2012)
- **CA-8.1** Dada la página de consulta, entonces muestra un aviso breve de para qué se usa el documento,
  con enlace a la política de datos del sitio.
- **CA-8.2** Dados los resultados, entonces solo muestran el nombre del titular, el curso, las fechas, el
  número y las observaciones del certificado. Nunca teléfono, correo ni dirección.
- **CA-8.3** Dado que la entidad confirma la autorización del titular (PA-3), cuando el personal carga un
  certificado, entonces debe marcar que el titular autorizó la consulta en línea; sin esa marca no se
  guarda.

---

## 5. Requisitos no funcionales

| ID | Requisito |
|---|---|
| **RNF-1** | Accesibilidad AA con las reglas de `CONTEXTO-DESARROLLO.md` §7: etiqueta visible, error asociado al campo, foco visible, objetivos táctiles de 44 px o más, un solo `h1` y estado con texto, no solo con color. |
| **RNF-2** | Sin scroll horizontal de 390 px a 1280 px. En el celular, el campo de cédula abre el teclado numérico. |
| **RNF-3** | La consulta responde en menos de 300 ms con 10 000 certificados cargados. |
| **RNF-4** | Ninguna dependencia nueva. |
| **RNF-5** | Ninguna configuración obligatoria nueva para desplegar: mismo servicio y mismo almacenamiento persistente del portal. |
| **RNF-6** | Las páginas de consulta y resultados no se indexan y no quedan en la caché del navegador. |
| **RNF-7** | Textos en español de Colombia: *usted* en el portal (como el resto del portal) y *tú* en el bloque del sitio (como el resto del sitio). |

## 6. Criterios de éxito (medibles)

| # | Criterio | Cómo se mide |
|---|---|---|
| CE-1 | Cada criterio de aceptación de las HU-1 a HU-3 y HU-5 a HU-8 tiene al menos una prueba automática, y toda la suite del portal pasa (hoy son 27 pruebas). | Salida de `manage.py test` pegada en el informe de cierre. |
| CE-2 | Ningún certificado se puede descargar sin una consulta previa que lo incluya. | Pruebas de CA-6.2 y CA-6.3. |
| CE-3 | Una persona va de la página de consulta al archivo descargado en 3 acciones (escribir, consultar, descargar). | Recorrido en el navegador a 390 px. |
| CE-4 | El personal publica un certificado en menos de 1 minuto, y un curso de 30 personas en menos de 15 minutos con «Guardar y añadir otro». | Recorrido cronometrado en local con PDF de prueba. |
| CE-5 | La consulta tarda menos de 300 ms con 10 000 certificados. | Medición en local con datos sintéticos. |
| CE-6 | Cero defectos de la lista de accesibilidad de `CONTEXTO-DESARROLLO.md` §7 y cero scroll horizontal, a 1280 px y a 390 px. | Capturas en Chrome sin interfaz y revisión de teclado. |

---

## 7. Preguntas abiertas

Solo el usuario las responde. Cada una trae el **supuesto del borrador**, que es como está escrito este
documento. **PA-1 es bloqueante**: cambia la forma del plan.

**Decisión del 6 de diciembre de 2026:** el usuario pidió empezar con todos los supuestos del borrador.
Las preguntas se llevan, en lenguaje sencillo, a una reunión con la entidad. Si alguna respuesta difiere
del supuesto, se corrige aquí primero y después el código. La que más cambiaría el trabajo es PA-1 = B o
C (`plan.md` §12). PA-2 tiene preparado el punto donde se añadiría el segundo dato.

### PA-1 · ¿Qué es exactamente el «certificado bomberil»? (bloqueante)

| Opción | Qué significa | Efecto |
|---|---|---|
| **A · Certificados de personas** (cursos, capacitaciones, brigadistas) | Certificados nuevos, distintos del de seguridad humana. | Esta spec tal como está. |
| **B · El de seguridad humana, consultado por cédula** | El mismo certificado que ya entrega el portal, pero buscado con el documento y **sin contraseña**. | No hay cursos ni tipos. Las cuentas y contraseñas de establecimientos pierden sentido y hay que decidir si se retiran. Ver plan.md §12. |
| **C · Ambos en la misma consulta** | Una búsqueda por documento devuelve los dos tipos. | Esta spec más la búsqueda de B. Mismo efecto de B sobre las contraseñas. |

**Supuesto del borrador: A.**

### PA-2 · ¿Basta la cédula sola?

Fue lo pedido, pero implica que **quien conozca la cédula de otra persona puede descargar su certificado**
(nombre completo y curso). En Colombia hay consultas oficiales que funcionan solo con la cédula
(Procuraduría, Contraloría), así que es una práctica aceptada, pero el riesgo existe.
**Supuesto:** solo la cédula, con freno por conexión, trampa para bots y registro de cada consulta.
**Alternativa:** pedir además un segundo dato (la fecha de expedición del certificado o un código impreso
en él). El plan deja preparado el punto donde se añadiría.

### PA-3 · ¿La entidad recoge la autorización del titular para publicar su certificado en línea?

**Supuesto:** sí, con una casilla obligatoria en el panel (CA-8.3). Se recomienda a la entidad añadir esa
autorización al formato de inscripción de los cursos. Conviene sumar la pregunta a
`PREGUNTAS-LEGALES-CLIENTE.md`.

### PA-4 · ¿Cuántas personas certifica un curso? ¿Hace falta la carga masiva?

**Supuesto:** se construye después del núcleo, con prioridad P2. Antes se valida con el personal si
«Guardar y añadir otro» basta.

### PA-5 · ¿Los certificados de curso vencen?

**Supuesto:** cada curso define su vigencia en meses, o ninguna («No vence»). No se asume un año como en
el de seguridad humana.

### PA-6 · ¿Lista fija de cursos o texto libre?

**Supuesto:** lista administrada desde el panel. Mantiene los nombres consistentes y permite filtrar.

### PA-7 · ¿Cómo lo llama la entidad?

**Supuesto:** «Certificado bomberil». Si usan «certificado de capacitación» o «constancia de curso», se
cambia en los textos.

### PA-8 · ¿Cuánto tiempo se guardan los registros de consultas?

Guardan cédulas consultadas y conexiones de origen: son evidencia ante abusos, pero también datos
personales. **Supuesto:** 90 días, configurable.
