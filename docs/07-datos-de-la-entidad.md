# 07 · Datos de la entidad

> Corte: 6 de diciembre de 2026. Fuente de verdad: datos confirmados por la entidad en agosto de 2026
> (material impreso y flyers), recogidos en `CONTEXTO-DESARROLLO.md` §5 y aplicados en el código
> (commit `55e02a2`). Verificado que el sitio y el portal usan estos valores.
>
> **Regla:** antes de publicar cualquier dato de contacto, compararlo con esta ficha. Si difiere,
> preguntar en vez de asumir. El material impreso de la entidad es mejor fuente que una búsqueda en
> internet.

## Ficha oficial

| Dato | Valor |
|---|---|
| Nombre legal (razón social) | **Cuerpo de Bomberos Voluntarios Restrepo Meta** |
| Nombre de uso | Cuerpo de Bomberos Voluntarios de Restrepo |
| Nombre corto (JSON-LD `alternateName`) | Bomberos Restrepo Meta |
| NIT | **822006554-8** |
| Naturaleza | Entidad sin ánimo de lucro conformada por voluntarios; parte del Sistema Nacional de Bomberos de Colombia (Ley 1575 de 2012) |
| Fundación | **2003** (el logo lleva la banda «2003») |
| Dirección | **Calle 10 #2A, barrio La Plazuela, Restrepo (Meta)** |
| Coordenadas | lat **4.256225**, lng **-73.571052** (verificadas contra el mapa de Google) |
| Teléfono y WhatsApp | **310 399 7890** |
| Correo | **bomberosrestrepo@hotmail.es** |
| Emergencias | **119** (Bomberos) · **123** (línea única de emergencias) |
| Facebook | `bomberos.restrepometa` |
| Instagram | `bomberosrestrepometa` |
| Área de servicio | Restrepo, Meta, Colombia, y su área de influencia |
| Horario de atención administrativa | **Por confirmar** |
| Representante legal | **Por confirmar** (pregunta 1.1 del cuestionario legal) |
| Personería jurídica o resolución | **Por confirmar** (pregunta 1.2) |

### Formatos listos para usar

| Uso | Valor |
|---|---|
| Enlace de llamada | `tel:+573103997890` |
| WhatsApp | `https://wa.me/573103997890` (en los formularios: `data-whatsapp="573103997890"`) |
| Teléfono en formato internacional (JSON-LD) | `+573103997890` |
| Correo | `mailto:bomberosrestrepo@hotmail.es` |
| Emergencias | `tel:119`, `tel:123` |
| Mapa | `https://www.google.com/maps?q=4.256225,-73.571052` |
| Facebook | `https://www.facebook.com/bomberos.restrepometa` |
| Instagram | `https://www.instagram.com/bomberosrestrepometa` |
| Franja legal del pie | `© <año> Cuerpo de Bomberos Voluntarios Restrepo Meta · NIT 822006554-8` |

## Textos institucionales

### Lema

> Estuviésemos muertos si solo sirviéramos a nosotros mismos, pero vivimos para servir a los demás.

`PLAN-DE-ACCION.md` pedía reconfirmar la redacción exacta y la puntuación; no consta que se haya
reconfirmado: **Por confirmar**.

### Misión (texto oficial, igual en `quienes-somos.html#mision`)

> El Cuerpo de Bomberos Voluntarios de Restrepo, Meta, es una institución de servicio público, integrada
> por personal voluntario capacitado y comprometido con la protección de la vida, los bienes y el medio
> ambiente. Nuestra misión es prevenir, atender y mitigar situaciones de emergencia, incendios, rescates,
> incidentes con materiales peligrosos, desastres naturales y demás eventos que representen riesgo para
> la comunidad, actuando con oportunidad, eficiencia, profesionalismo y vocación de servicio, en
> cumplimiento de los principios de Honor, Abnegación y Disciplina, contribuyendo al bienestar y la
> seguridad de los habitantes del municipio de Restrepo y su área de influencia.

### Visión 2030 (texto oficial, igual en `quienes-somos.html#vision`)

> Para el año 2030, el Cuerpo de Bomberos Voluntarios de Restrepo, Meta, será una institución líder a
> nivel regional en la gestión integral del riesgo, la atención de emergencias y la formación bomberil,
> reconocida por sus altos estándares de calidad, excelencia operativa y compromiso con la comunidad.
>
> Nos consolidaremos como un referente en educación y capacitación, promoviendo el desarrollo permanente
> de competencias técnicas, tácticas y humanas de nuestro personal y de la comunidad, mediante procesos
> formativos innovadores, certificables y alineados con las necesidades del servicio y las exigencias del
> Sistema Nacional de Bomberos de Colombia.
>
> Con infraestructura adecuada, talento humano altamente calificado y una cultura institucional basada en
> el Honor, la Abnegación y la Disciplina, contribuiremos al fortalecimiento de la seguridad, la
> prevención y la resiliencia de nuestro municipio y la región.

En la captura original una palabra del último párrafo quedaba tapada por un botón; se transcribió como
«la **prevención**». **Por confirmar con la entidad.**

### Principios

**Honor · Abnegación · Disciplina.** Reemplazan la lista de cinco valores que había en el borrador del
plan.

### Cifras publicadas

| Cifra | Valor | Nota |
|---|---|---|
| Fundación | 2003 | Confirmada. |
| Años de servicio | Calculados en el navegador desde 2003 (`data-years-since`) | El HTML trae 23 como respaldo. |
| Voluntarios | 100 % | Naturaleza de la entidad, no un conteo. |
| Disponibilidad | 24/7 | Se refiere a las líneas de emergencia. |

**No inventar** número de voluntarios activos ni de emergencias atendidas: la entidad aún no los ha
entregado.

## Servicios

### Servicios técnicos de pago (confirmados por los flyers de la entidad)

Son los que **sostienen económicamente** al cuerpo de bomberos. Viven en `web/certificado-y-ventas.html`.

**Certificado de seguridad humana y prevención contra incendios** (Ley 1575 de 2012, artículo 42).

- Trámite: acercarse a la estación → radicar por escrito la solicitud de visita e inspección → recibir
  la visita técnica con acompañamiento del personal → obtener el certificado.
- Se verifica: extintores operativos, salidas de emergencia, rutas de evacuación, sistema contra
  incendios, botiquines, señalización, instalaciones eléctricas y condiciones generales.
- Tarifa, vigencia, plazo de entrega y medio de pago: **Por confirmar** (preguntas 2.1–2.5). El portal
  asume un año de vigencia por defecto cuando no se indica la fecha de vencimiento.

**Venta y recarga de equipos**, con asesoría: extintores, recarga de extintores, camillas y tabla FEL,
señalización, botiquines, flotadores para piscinas y kit de carreteras.

- **Sin precios publicados**: todo se cotiza por WhatsApp o correo.
- Garantía, facturación, entrega a domicilio y devoluciones: **Por confirmar** (preguntas 3.1–3.7).

### Servicios operativos (borrador, pendiente de la lista oficial)

Incendios estructurales · incendios forestales · atención prehospitalaria y primeros auxilios · rescate
vehicular · rescate en alturas y espacios confinados · materiales peligrosos (MatPel) · control de
enjambres y fauna · prevención y capacitación comunitaria · inspecciones técnicas de seguridad.

Están publicados en `servicios.html` (9 tiles) y 6 de ellos en Inicio. **Atender una emergencia nunca
tiene costo** para la comunidad (art. 29 de la Ley 1575 de 2012, citado en `PREGUNTAS-LEGALES-CLIENTE.md`
6.6); el sitio lo dice en Quiénes somos.

## Dónde vive cada dato en el código

Los datos están **repetidos a mano** en muchas páginas (no hay plantilla común en el sitio estático).
Conteo de apariciones en `web/*.html` al 2026-12-06:

| Dato | Apariciones en `web/` | Dónde más |
|---|---|---|
| Teléfono `3103997890` (enlaces) | 54 | `portal/config/settings.py` (`ENTIDAD`) |
| Teléfono `310 399 7890` (texto) | 45 | `portal/config/settings.py` |
| Correo | 43 | `portal/config/settings.py` |
| Dirección `Calle 10 #2A` | 28 | `portal/config/settings.py` |
| NIT `822006554-8` | 24 | `portal/config/settings.py`; el formulario de login del portal usa `822006554` como ejemplo |
| Coordenadas `4.256225` | 22 | JSON-LD (`geo`, `hasMap`) y los `iframe` de mapa de Inicio y Contacto |
| Facebook / Instagram | 24 / 23 | — |

Al cambiar un dato:

1. Actualizar esta ficha.
2. Buscar y reemplazar en `web/*.html` (cabecera, panel móvil, pie, JSON-LD, cuerpo de las páginas,
   metadescripciones, formularios `data-whatsapp`).
3. Actualizar el diccionario `ENTIDAD` de `portal/config/settings.py`.
4. Revisar `web/politica-de-datos.html` (identifica al responsable del tratamiento).
5. Si cambia la ubicación, regenerar los `iframe` de Google Maps.
6. Subir el `?v=` solo si se tocó CSS o JS (cambiar HTML no lo requiere).

## Datos incorrectos que no deben reaparecer

El sitio se construyó primero con datos de una investigación en internet que resultaron falsos:

| Dato incorrecto | Problema | Reemplazo |
|---|---|---|
| Dirección `Cl. 10 #250 a 2-56` | Nomenclatura colombiana inválida; la entidad no la reconoce. | Calle 10 #2A, barrio La Plazuela |
| Teléfono `310 311 8280` | La entidad no reconoce a quién pertenece. | 310 399 7890 |
| Sobretasa bomberil del 7 % | Cifra no confirmada. Se retiró del sitio (commit `c6a94db`). | Sin cifra; ver la pregunta 8.1 del cuestionario |

**Dónde siguen apareciendo hoy** (fuera del sitio publicado; `web/` está limpio):

| Archivo | Líneas | Qué contiene |
|---|---|---|
| `PLAN-DE-ACCION.md` | 44, 220, 313, 369 | Dirección y teléfono incorrectos. Documento histórico. |
| `PLAN-DE-ACCION.md` | 47, 222, 233, 243, 284, 288, 307 | Sobretasa del 7 %. |
| `design/paleta-de-colores.html` | 139 | Teléfono incorrecto en la vista previa de la barra de emergencias. |
| `scripts/build_pages.mjs` | 20, 91–92, 118, 120, 193–194 | Dirección y teléfono incorrectos en la plantilla de páginas. Script obsoleto: si alguien lo ejecutara, reintroduciría los datos falsos. |
| `CONTEXTO-DESARROLLO.md` | 154, 163, 279 | Los menciona solo para advertir que son incorrectos. Correcto. |

Otros teléfonos no verificados: el flyer de MatPel muestra **310 575 0493** y **320 834 0595**. No se
publican como texto; la imagen sí se publica en Prevención y Servicios.

## Afirmaciones publicadas que no están en la ficha confirmada

El sitio publica afirmaciones que no figuran entre los datos confirmados y que el cuestionario legal
pregunta. Conviene validarlas con la entidad o suavizarlas:

| Afirmación | Página | Pregunta relacionada |
|---|---|---|
| Financiación con «recaudo municipal», sobretasa bomberil y «convenio con la administración municipal» | `quienes-somos.html#financiacion` | 8.1 (¿reciben recursos del municipio?) |
| «Puedes solicitar la constancia de tu aporte» | `donaciones.html` | 4.1 (certificado de donación, Régimen Tributario Especial) |
| «Equipos certificados que cumplen la normatividad colombiana vigente» | `certificado-y-ventas.html` | 3.7 (no afirmar certificaciones sin confirmarlas) |
| «Formación gratuita y continua» | `voluntariado.html` | No está en el cuestionario; confirmar junto con los requisitos oficiales |
| «Cubrimos el casco urbano y la zona rural», «la estación opera todos los días del año con personal de turno», «el ingreso está abierto a cualquier persona del municipio» | `quienes-somos.html#naturaleza` | Lista oficial de servicios, 5.1 |
| Requisitos de voluntariado (mayor de edad, sin antecedentes, residir en Restrepo o cercanías, etc.) | `voluntariado.html` | 5.1, 5.2 (requisitos oficiales pendientes) |

## Datos pendientes de la entidad

Cifras de impacto · lista oficial de servicios operativos · requisitos y proceso oficiales de
voluntariado · datos bancarios para donaciones · horario de atención · estructura del equipo (nombres,
cargos, fotos) · historia o línea de tiempo · logo SVG · palabra tapada en la visión · redacción exacta
del lema · respuestas del cuestionario legal. Detalle y prioridad en [09](09-pendientes-y-riesgos.md).
