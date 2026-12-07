# Especificaciones (SDD) — Sitio web Bomberos Restrepo

Este directorio guarda las especificaciones de los cambios grandes del proyecto, siguiendo
*spec-driven development*: primero se acuerda **qué** se quiere y **cómo se va a comprobar**, después
**cómo** se construye, y solo entonces se toca código.

Los documentos operativos siguen siendo los de siempre: `CONTEXTO-DESARROLLO.md` (lo que ya está
construido y las reglas que no se negocian) y `PLAN-DE-ACCION.md` (la estrategia original). Una spec
**no** los reemplaza: describe un cambio concreto, y cuando se termina, lo aprendido se pasa a
`CONTEXTO-DESARROLLO.md`.

---

## Flujo

```
spec  →  plan  →  tasks  →  implementar  →  verificar  →  actualizar docs
```

1. **Spec** (`spec.md`): el problema, con evidencia; el objetivo; qué entra y qué no; historias de
   usuario con criterios de aceptación *Dado / Cuando / Entonces*; requisitos no funcionales; criterios
   de éxito **medibles**; preguntas abiertas. No habla de clases CSS ni de archivos, salvo para citar
   evidencia.
2. **Plan** (`plan.md`): el cómo técnico. Estrategia, decisiones con su porqué, cambios por componente,
   archivos afectados, riesgos y método de verificación. Cada decisión debe poder rastrearse a algo de
   la spec.
3. **Tasks** (`tasks.md`): lista ordenada de tareas pequeñas y chequeables (`- [ ]`), agrupadas por
   fase, cada una con prioridad, archivo(s) afectado(s) y paso de verificación.
4. **Implementar**: se trabaja tarea por tarea, marcando `- [x]` al terminar cada una. Si al implementar
   aparece algo que contradice la spec o el plan, **se para y se corrige el documento** antes de seguir;
   el código no se adelanta a la spec.
5. **Verificar**: se repite la medición que sirvió de línea base (mismo arnés, mismos viewports) y se
   comparan los criterios de éxito uno a uno. Lo que no se pudo verificar se anota como tal, no se da
   por bueno.
6. **Actualizar docs**: lo que cambie el sistema de diseño, las reglas de implementación o los gotchas
   se pasa a `CONTEXTO-DESARROLLO.md` (y a la memoria del proyecto si aplica). La spec queda como
   registro histórico.

### Prioridades en `tasks.md`

| Prioridad | Significado |
|---|---|
| **P0** | Imprescindible para el hito inmediato (p. ej. una demo). Debe caber en el tiempo disponible. |
| **P1** | Deseable; mejora clara, pero el hito no depende de ella. |
| **P2** | Después; se registra para no perderla. |

---

## Numeración y estructura

Cada spec vive en su carpeta `specs/NNN-nombre-corto/`:

- `NNN`: número correlativo de tres dígitos (`001`, `002`, …). No se reutilizan números, ni siquiera
  de specs descartadas.
- `nombre-corto`: kebab-case, en español, sin tildes ni eñes (`rediseno-mobile-first`,
  `backend-formularios`).

```
specs/
├── README.md                       ← este archivo (la convención)
└── 001-rediseno-mobile-first/
    ├── spec.md                     ← qué y cómo se comprueba
    ├── plan.md                     ← cómo se construye
    ├── tasks.md                    ← tareas chequeables
    └── (anexos opcionales: investigación, capturas de referencia, notas)
```

Los anexos (investigaciones, resultados de auditoría) pueden vivir en la misma carpeta. Las capturas
pesadas **no** se versionan: se citan por ruta y se regeneran con el arnés descrito en el plan.

---

## Estados

Cada `spec.md` declara su estado en la cabecera:

| Estado | Qué significa | Quién lo cambia |
|---|---|---|
| **Borrador** | Escrita, pendiente de revisión. Puede cambiar entera. | Quien la redacta. |
| **Aprobada** | El usuario la revisó y dio el visto bueno; se puede empezar a implementar. | **El usuario.** |
| **En curso** | Hay tareas en implementación. | Quien implementa. |
| **Hecha** | Todas las tareas del alcance acordado están cerradas, verificadas y documentadas. | Quien implementa, con conformidad del usuario. |

Una spec también puede quedar **Descartada** (se deja la carpeta y se explica por qué en la cabecera).

## Quién aprueba

**El usuario (dueño del proyecto) es el único que aprueba una spec** y quien responde las preguntas
abiertas. Ningún agente ni colaborador puede marcar una spec como *Aprobada* por su cuenta, ni dar por
respondida una pregunta abierta con una suposición. Si el tiempo apremia (p. ej. una demo al día
siguiente), lo correcto es pedir la aprobación de las tareas **P0** y dejar el resto en Borrador.

---

## Reglas que aplican a todas las specs

- No se inventan datos de la entidad (NIT, teléfonos, cifras, nombres) ni contenido nuevo: la fuente de
  verdad es `CONTEXTO-DESARROLLO.md` §5. Lo que falte va a *Preguntas abiertas*.
- Los gotchas documentados en `CONTEXTO-DESARROLLO.md` §7 se citan en la sección de riesgos del plan
  cuando el cambio toca esa zona.
- Si un cambio toca `styles.css` o `main.js`, la spec/plan debe incluir el **cache busting** (`?v=N` en
  las 11 páginas).
- Los nombres de componentes nuevos siguen el catálogo (`bloque__elemento--modificador`) para que el
  paso a plantillas Django sea 1:1.
