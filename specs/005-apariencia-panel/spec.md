# 005 · Apariencia del panel administrativo — Spec

| | |
|---|---|
| **Estado** | **Aprobada por pedido directo — construida y verificada en local el 17 de diciembre de 2026; falta publicarla** ([tasks.md](tasks.md), T510). El 16 de diciembre de 2026 el usuario mandó una captura de la entrada a `/gestion/` y pidió: «mejoremos este panel admin, ya que está muy feo». Mismo criterio que la 004: se construye enseguida y el usuario revisa después; si algo no le cuadra se corrige aquí primero. |
| **Fecha** | 16 de diciembre de 2026 |
| **Pieza** | Portal (`portal/`): plantillas y estilos del panel (`/gestion/`) |
| **Rama** | `portal-certificados` |
| **Documentos** | [plan.md](plan.md) · [tasks.md](tasks.md) |
| **Relación** | Va antes de la spec 003: los modelos de contenido de la web unificada se editarán en este mismo panel y heredan su apariencia. |

---

## 1. Problema

El panel es el admin de Django con los colores de la marca encima. Evidencia (capturas del 16 de diciembre de
2026, 1280 px, en el scratchpad de la sesión):

- **La entrada** es una caja gris con el título «Bomberos Restrepo · Certificados» en letra fina: no lleva el
  logo, no dice para qué sirve el panel y con el navegador en modo oscuro se ve todavía más plana.
- **La portada** es la lista de modelos de Django («Autenticación y autorización», «Grupos», «Añadir /
  Modificar»): no dice cuántas solicitudes esperan ni cuántos certificados hay, y las tareas de todos los días
  (cargar un certificado, atender una solicitud) no tienen un botón directo.
- **Los listados** pierden espacio: a 1280 px la columna de navegación (276 px) y el filtro (240 px) dejan la
  tabla en unos 630 px, y los nombres de los titulares se parten en tres o cuatro renglones.
- **Los títulos** son los de Django: «Escoja certificado bomberil a modificar».
- **La letra** es la del sistema, no la del sitio y el portal (Archivo + Inter).

## 2. Objetivo

Que el personal de la estación entre a un panel con la identidad de Bomberos Restrepo, vea de un vistazo lo
que hay que hacer y llegue a cada tarea en uno o dos clics, **sin cambiar lo que el panel hace**: mismos
permisos, mismos formularios, mismas reglas y el mismo freno de intentos fallidos.

## 3. Alcance

**Entra**

- Entrada (`/gestion/login/`) con logo, nombre del panel, para qué sirve y enlace a la consulta pública.
- Cabecera y navegación propias, por secciones, en lugar de la columna izquierda de Django.
- Portada con: saludo, aviso de solicitudes pendientes, cifras (solicitudes pendientes, certificados
  bomberiles publicados, certificados de establecimientos, consultas de los últimos 30 días), accesos rápidos
  y las secciones del panel.
- Estilo de listados, filtros, formularios, botones, mensajes y paginación.
- Títulos de los listados con el nombre de la sección («Certificados bomberiles»).
- Tema claro y oscuro, según el selector del panel o el del sistema.

**No entra**

- Cambios de permisos, modelos, migraciones o reglas de negocio.
- Paquetes de temas (jazzmin, unfold, grappelli): ver la decisión D1 del plan.
- Las pantallas públicas del portal (`/`, `/consulta/`), que ya tienen su diseño.

## 4. Historias de usuario

**HU-1 · Entrar al panel**
- *Dado* que abro `/gestion/` sin sesión, *cuando* carga la entrada, *entonces* veo el logo, «Panel de
  gestión», una línea de para qué sirve, los campos Documento y Contraseña y un botón grande para entrar.
- *Dado* que me equivoco de clave, *cuando* envío, *entonces* el error se lee arriba del formulario en rojo y
  los datos que escribí siguen ahí (salvo la clave).
- *Dado* que estoy en el celular (390 px), *entonces* el formulario cabe sin desplazamiento horizontal.

**HU-2 · Saber qué hay pendiente**
- *Dado* que entro y hay solicitudes pendientes, *entonces* la portada lo dice arriba, con el número y un
  botón que abre la lista filtrada por «Pendiente».
- *Dado* que tengo permiso de ver cada cosa, *entonces* veo sus cifras; *si no* tengo permiso, esa cifra no
  aparece.

**HU-3 · Ir a una tarea**
- *Dado* que estoy en cualquier página del panel, *entonces* la navegación de arriba me lleva a cualquier
  sección en dos clics como máximo, y la sección en la que estoy se distingue.
- *Dado* que tengo permiso de añadir, *entonces* la portada me ofrece «Cargar certificado bomberil», «Cargar
  certificado de establecimiento» y «Crear cuenta»; sin permiso, el botón no aparece.

**HU-4 · Trabajar en los listados y formularios**
- *Dado* que abro el listado de certificados bomberiles a 1280 px, *entonces* el nombre del titular no se
  parte en más de dos renglones.
- *Dado* que lleno un formulario largo, *entonces* los botones de guardar se quedan a la vista al bajar.

## 5. Requisitos no funcionales

- **Accesibilidad**: contraste AA en los dos temas; foco visible en todo control; la navegación funciona con
  teclado (Tab, Enter, Escape cierra el menú abierto); se respeta `prefers-reduced-motion`.
- **Sin dependencias nuevas** de Python. Las fuentes salen de Google Fonts, como en el portal.
- **Sin cambios de comportamiento**: las 112 pruebas siguen pasando sin tocarlas, salvo las que se añadan.
- **Peso**: la hoja de estilos del panel por debajo de 60 KB sin comprimir; WhiteNoise la sirve comprimida y con
  caché larga. *(Corregido al construir: el límite inicial de 40 KB no alcanzaba para los dos temas y las reglas
  de celular; quedó en unos 50 KB.)*

## 6. Criterios de éxito

| # | Criterio | Cómo se mide |
|---|---|---|
| CE-1 | La entrada muestra el logo y «Panel de gestión» en 1280 y 390 px, claro y oscuro, sin desborde horizontal | Capturas por CDP + `scrollWidth - innerWidth = 0` |
| CE-2 | La portada muestra el aviso y las cuatro cifras a un superusuario, y oculta las que un usuario sin permiso no puede ver | Prueba automática |
| CE-3 | A 1280 px el titular más largo de la muestra ocupa como máximo dos renglones en el listado | CDP: alto de la celda ÷ alto de línea |
| CE-4 | Ninguna página del recorrido tiene desborde horizontal a 390 px | CDP |
| CE-5 | Suite completa en verde y `makemigrations --check` sin cambios | `manage.py test` |
| CE-6 | Contraste AA de texto y botones en los dos temas | Cálculo de contraste sobre los tokens |

## 7. Preguntas abiertas

Ninguna que bloquee. Si el usuario prefiere otro estilo (por ejemplo, la columna de navegación a la izquierda),
se cambia en el plan.
