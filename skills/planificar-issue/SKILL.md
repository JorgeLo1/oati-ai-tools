---
name: planificar-issue
description: >-
  Planifica y conduce una issue de punta a punta (spec-driven) — lee la issue de GitHub, issues relacionadas, mockups adjuntos, el contexto .claude/docs y el código; hace las preguntas de decisión con opciones y una recomendada (respuesta abierta disponible); diseña con /endpoint-oas, /crud-oas y /mid-oas dentro de la especificación (alcance, fuera de alcance, decisiones, criterios → verificación, impacto); arma el plan de tareas por repo (CRUD → MID → MF); y tras la aprobación del usuario ejecuta tarea por tarea invocando la skill de cada una, con /seguridad-oas y /commit-oas en cada commit, y cierra con /documentar-cambios y /doc-issue-oas. Nada se implementa sin aprobación. Úsala cuando el usuario diga "/planificar-issue", "planifica la issue #N", "vamos con la issue", "empecemos la issue", "analiza la issue", "retomemos la issue", o al iniciar cualquier tarea de desarrollo en un repo udistrital.
---

# Planificar issue (spec-driven)

Ninguna línea de código antes de que la especificación y el plan estén **aprobados por el usuario**. La especificación es el documento compartible de la issue: reemplaza las decisiones sueltas en el chat o en la memoria, y la reutilizan `/documentar-cambios` y `/doc-issue-oas`.

```
0 Entrada → 1 Investigar → 2 Supuestos + preguntas → 3 Especificación (diseño con skills) ⛔ → 4 Plan de tareas ⛔ → 5 Ejecución (skill por tarea) → 6 Cierre
```

## Skills que orquesta

| Fase | Skill / agente | Para qué |
|---|---|---|
| 0 | `estado_repos.py --sistema` + pull con confirmación | Dejar en `develop` y al día **todos los repos del sistema** (MF, MID, CRUD) antes de leer código; los compartidos, cuando aparezcan |
| 0 | `/commit-oas` (fase A) | Crear la rama si no existe (con confirmación) |
| 1 | agente `antecedentes-issue` | Cómo se ha trabajado antes el tema: issues relacionadas y sus avances, PR, especificaciones anteriores, `sisifo_documentacion` |
| 1 | agente `contexto-proyecto` | Generar el contexto de un repo afectado que no lo tenga |
| 3 | `/endpoint-oas` (modo diseñar) | Rutas nuevas o cambiadas, **dentro de la especificación** |
| 3 | `/crud-oas` (§1 Modelado, §3) | Colecciones/campos/índices y datos existentes, **dentro de la especificación** |
| 3 | `/mid-oas` (§1, §4, §5) | Servicios del MID: capas, concurrencia, escrituras en varios pasos |
| 3 | `/deuda-tecnica-oas` | Pantallas con listas, tablas o carga de archivos: volumen, estados y uso real; sus hallazgos aprobados van a Alcance/Plan o a Fuera de alcance |
| 3–4 | `/pruebas-funcionales-oas` (Paso 0, 4, 5) | Escenarios e2e nuevos y existentes afectados, en MF con interfaz |
| 5 | `/crud-oas`, `/mid-oas`, `/endpoint-oas`, `/pruebas-funcionales-oas` | Implementar cada tarea con las reglas de su skill |
| 5 | agente `impacto-e2e` (`ORIGEN: propio`) | Al terminar las tareas de interfaz de un MF con `e2e/`: qué page objects, escenarios y planes propios quedan rotos o sin cobertura |
| 5 | `/seguridad-oas` → `/commit-oas` (fase B) | Antes de cada commit, con confirmación del usuario |
| 6 | `/documentar-cambios`, `/doc-issue-oas` | Documentar a partir de la especificación |

"Invocar una skill" = usar la herramienta `Skill` con su nombre y seguir sus pasos; citarla no basta. Así también queda registrada para el guardián `skill-guard`, que bloquea editar código de un CRUD/MID, agregar rutas o hacer commits si la skill correspondiente no se invocó en la sesión.

## Especificación: ubicación, cabecera y aprobaciones

- Ruta: `<UDISTRITAL>/.claude/specs/<repo-issue>-<numero>.md` (p. ej. `sisifo_documentacion-906.md`), donde `<UDISTRITAL>` es la carpeta de los repos udistrital: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/oas_config.py" udistrital` (por defecto `~/go/src/github.com/udistrital`). Carpeta no versionada, común a todos los repos de la issue, compartible como archivo. Sin issue: `sin-issue-<slug>.md` e `issue: sin-issue`.
- Edítala **sólo con Edit/Write** (el guardián bloquea modificarla por Bash).
- Cabecera YAML obligatoria (el guardián la lee para permitir editar código en `rama` y `repos`):

```yaml
---
issue: udistrital/sisifo_documentacion#906
titulo: <título de la issue>
rama: feature/<nombre>
repos: [plan_anual_auditoria_mf, plan_anual_auditoria_mid]
estado: borrador        # borrador | aprobada | en-implementacion | implementada | omitida
actualizado: AAAA-MM-DD
---
```

- **Aprobaciones validadas por el guardián.** Se piden con `AskUserQuestion`; la **pregunta debe incluir el nombre del archivo sin extensión** (p. ej. `sisifo_documentacion-906`) y la opción, empezar exactamente así:

| Transición | Etiqueta de la opción (primera, recomendada) |
|---|---|
| `borrador` → `aprobada` (aprobar el plan) | `Aprobar plan y empezar (Recomendado)` o `Aprobar plan, sólo dejar planificado` |
| cualquier estado → `omitida` | `Omitir planificación (Recomendado)` |
| cambiar `rama` o `repos` de una especificación aprobada | `Aprobar cambio de alcance (Recomendado)` |

  Cada respuesta autoriza **una** transición. Si el usuario elige otra opción o responde en texto libre, no hay aprobación: ajusta y vuelve a preguntar.
- `estado: omitida` sólo si el usuario dice que la tarea no necesita plan (fix trivial): crea la especificación mínima (cabecera con `estado: borrador` + motivo), pregunta con `Omitir planificación` y luego cambia el estado.

## Fase 0 — Entrada

1. Referencia: `#N` (repo por defecto `udistrital/sisifo_documentacion`), URL o descripción.
2. Si ya existe la especificación, **retómala**: muestra estado, tareas pendientes y último Historial, y continúa desde la fase que corresponda (haz igual el paso 3 con su `rama:` y sus `repos:`).
3. **Repos al día (antes de leer código o contexto).** Planificar sobre un `develop` viejo produce planes que chocan con lo que ya hicieron otros. Todavía no sabes qué repos tocará la issue, así que no lo adivines: actualiza **el sistema completo**.
   1. Lee sólo el texto de la issue (`gh issue view <N> -R <repo> --json title,body,labels,milestone`; no es código) para saber de qué sistema y módulo es, y si nombra repos compartidos (p. ej. `plantillas_mid`, `usuario_rol_crud`).
   2. Corre, con el repo de la carpeta donde estás (o el principal de la issue) como referencia del sistema:
      ```bash
      python3 "${CLAUDE_PLUGIN_ROOT}/scripts/estado_repos.py" --sistema <repo> [--rama <rama de la issue, si ya existe>] [<repo compartido> ...]
      ```
      La línea «GitHub:» de cada repo dice qué exige para fusionar (Drone en `develop`, PR y aprobaciones en `master`) y avisa si la rama actual no se podrá subir por su nombre; si el plan depende de fusionar a tiempo, anótalo en «Riesgos». `--sistema` agrega solo los hermanos con el mismo prefijo (`plan_anual_auditoria_mf` → `_crud`, `_mid`, `_mf`, `_cliente`), estén en `Frontend/` o en `Backend/`. Al retomar, suma también los de `repos:` de la especificación. El script hace `fetch` y dice la acción de cada repo; no cambia nada.
   3. Según lo que reporte:
      - `ir-a-base` / `actualizar`: propón en **una sola** pregunta (`AskUserQuestion`) dejar esos repos en `develop` y traer los cambios (`git checkout develop && git pull --ff-only origin develop` en cada uno) y, si acepta, ejecútalo. Opciones: `Actualizar todos (Recomendado)` · `Elegir cuáles` · `Planificar con lo local` (queda como riesgo en la especificación).
      - `ir-a-rama-issue` / `rama-issue` (retomar): cámbiate a la rama de la issue y actualiza `develop` sin salir de ella (`git fetch origin develop:develop`). Si la rama va atrás de `develop`, dilo y pregunta si traes `develop` a la rama (merge); no lo hagas sin respuesta.
      - `cambios-pendientes`: **para** y pregunta qué hacer con esos archivos (commitearlos con `/commit-oas`, `stash`, o planificar sin cambiar de rama); nunca hagas stash, checkout ni descartes cambios por tu cuenta.
      - `base-divergente`, `sin-remoto`, `sin-red`, `no-existe`: avisa en una línea y sigue con lo local (o clona el repo que falta); anótalo en "Riesgos y preguntas abiertas".
      - Tras un pull, el hook de contexto puede pedir el agente `contexto-proyecto` (MODO actualizar) y `impacto-e2e`: lánzalos como indique, así el `.claude/docs` que vas a leer también queda al día.
   4. Anota el punto de partida y escríbelo en el Historial cuando crees la especificación (Fase 3), o ya mismo si la estás retomando: `Repos al día: <repo>@<hash de develop>, …` (o el motivo si alguno quedó con lo local).
4. Rama: si no existe, invoca `/commit-oas` (fase A) para proponerla y crearla con confirmación; si depende de agrupar issues, decídelo en la Fase 2 y créala antes de la Fase 5. Registra el nombre en `rama:`.

## Fase 1 — Investigar (sin preguntar todavía)

- **Issue** (el texto ya lo leíste en la Fase 0; ahora completo, con comentarios): `gh issue view <N> -R <repo> --json title,body,labels,comments,milestone` → descripción, subtareas, criterios de aceptación, DoR/DoD, comentarios (pueden traer cambios de alcance).
- **Antecedentes**: apenas leas la issue, lanza en segundo plano el agente `antecedentes-issue` (en el plugin, `subagent_type: oas:antecedentes-issue`) con el prompt `ISSUE: <owner/repo>#<N>. UDISTRITAL: <carpeta udistrital>. REPOS: <los que ya veas afectados>. PALABRAS: <términos de dominio de la issue>` y sigue con el resto de la Fase 1 mientras trabaja. Busca issues del mismo tema y del mismo hito y las referencias cruzadas, lee sus "Avances issue" (cómo se implementó), lista los archivos de los PR que las cerraron, revisa especificaciones anteriores y, si el tema lo pide, `sisifo_documentacion` (plantillas HTML de informes, guía de backend, arquitectura, migraciones). Usa su informe así:
  - "Cómo se ha hecho" y los archivos de los PR → el código de referencia que abres en el punto **Código** (el patrón a seguir).
  - "Decisiones previas" → se respetan; si la issue las contradice, es una pregunta de la Fase 2.
  - "Preguntas sugeridas" → candidatas para la Fase 2; "Verificar en el código" → compruébalo antes de convertirlo en supuesto (manda el código actual).
  - "En paralelo" → riesgo en la especificación y, si comparten archivos, pregunta de agrupación de rama/PR.
  - Las issues que la issue menciona explícitamente igual se leen: el agente las incluye, pero no esperes a él para leer las que el plan necesita de inmediato.
- **Mockups/imágenes adjuntas**: descárgalas y míralas:
  ```bash
  curl -sSL -H "Authorization: token $(gh auth token)" -o <scratchpad>/mockup-<n>.png <url de user-attachments>
  ```
  y ábrelas con Read. Si la issue menciona un zip/carpeta local o un `DESIGN.md` sin ruta, pídela en la Fase 2.
- **Contexto**: `.claude/CLAUDE.md` y `.claude/docs/` de cada repo afectado. Si un repo afectado no tiene contexto, lanza el agente `contexto-proyecto` (en el plugin: `oas:contexto-proyecto`) con `MODO: generar. REPO: <repo>. SCRIPT: ${CLAUDE_PLUGIN_ROOT}/scripts/contexto-proyecto.py` y espera.
- **Código**: componentes/servicios/endpoints a tocar, quién más los usa (compartidos), IDs en `environment`/`config`, y si el **backend ya soporta** lo que piden la issue o el mockup (busca el campo/endpoint en CRUD y MID). Esto decide qué entra y qué no.
- **Pruebas e2e** (MF con interfaz): ¿el MF tiene `e2e/playwright.config.ts`? Si sí, busca los escenarios y page objects que usan las pantallas, textos o botones que cambia la issue (`grep -rn "<texto o nombre accesible>" e2e/pages e2e/tests`) y lista los planes del módulo (`e2e/specs/`). Si no, anota que habrá que crear `e2e/` desde la plantilla del plugin.
- **Repos afectados** y orden (CRUD → MID → MF). Los del sistema ya quedaron al día en la Fase 0. Si la investigación descubre un repo **de otro nombre** (un compartido como `plantillas_mid`, `renderizado_plantillas_html` o `usuario_rol_crud`, o de otro sistema), **antes de leer su código** córrele `estado_repos.py <repo>` y actualízalo igual (misma pregunta), y agrégalo al Historial.

## Fase 2 — Supuestos y preguntas

1. En texto, lista los **supuestos** tomados del código (con `archivo:línea`) y de los antecedentes (con su issue, PR o especificación) para que el usuario corrija los falsos.
2. Pregunta **sólo lo que cambia el resultado y el código no responde**, con `AskUserQuestion`:
   - Hasta 4 preguntas por llamada; varias rondas si hace falta.
   - 2–4 opciones excluyentes. **La primera es tu recomendación** y termina en `(Recomendado)`; su descripción dice por qué, con evidencia ("el CRUD no tiene el campo `version`; implementarlo exige backend").
   - Las demás opciones, con su consecuencia real (esfuerzo, riesgo, repos).
   - `preview` para comparar layouts (mockup ASCII) o fragmentos de código.
   - No agregues "Otro": la herramienta siempre permite **respuesta abierta**; intégrala y repregunta sólo si queda ambigua.
   - `multiSelect: true` cuando no se excluyen (p. ej. qué elementos del mockup se omiten).
   - Lo obvio o con convención en el repo no se pregunta: se decide y se anota como supuesto.
3. Temas típicos (los que apliquen): elementos sin soporte en backend (omitir y reportar / simular / ampliar a CRUD-MID); componentes compartidos (modificar / aislar con input o flag / duplicar); roles y permisos; estados y transiciones; datos (campos, obligatoriedad, paginado, datos existentes); estilo visual en issues de mockups; agrupación de rama/PR; criterios de aceptación ambiguos.

## Fase 3 — Especificación ⛔

**Diseño con las skills de dominio** (sólo si la issue toca backend; aquí no se implementa nada):

- Rutas nuevas o cambiadas → invoca `/endpoint-oas` en modo **diseñar**; su tabla, consumidores y versión van a "Diseño técnico → Endpoints". Un recurso que pertenece a otro va plano con el padre como filtro (CRUD y MID); si se propone otra forma, va a "Decisiones" con la razón.
- Colecciones/tablas o campos → invoca `/crud-oas` y aplica **sólo** §1 (Modelado) y §3 (modificar existente); van a "Diseño técnico → Modelo de datos".
- Lógica en el MID → invoca `/mid-oas` y aplica §1, §4 y §5; va a "Diseño técnico → MID".
- Issue con interfaz en un MF → invoca `/pruebas-funcionales-oas` y aplica el Paso 0 y las reglas de los Pasos 4 y 5; va a "Pruebas E2E": qué criterios se automatizan (escenarios nuevos, con rol y `@lectura`/`@escritura`/`@simulado`), qué escenarios o page objects existentes se ajustan porque cambia la pantalla, los datos semilla, y si hay que crear `e2e/` en el MF. Lo que no se automatiza (p. ej. escrituras sin limpieza posible) va a "Fuera de alcance" con su motivo.
- Issue con listas, tablas o carga de archivos en un MF → invoca `/deuda-tecnica-oas` (alcance: la issue) antes de cerrar el diseño; los hallazgos que el usuario apruebe entran a Alcance y al plan, el resto a «Fuera de alcance».
- Si alguna regla de esas skills genera una decisión de negocio, pregúntala (formato de la Fase 2).

Escribe el archivo (`estado: borrador`):

```markdown
# <Título corto> — <issue>

## Objetivo
## Contexto
## Antecedentes
(del agente antecedentes-issue: issues y PR relacionados con lo que aportan, patrones reutilizados, decisiones previas que se respetan, documentos de sisifo_documentacion usados y lo descartado con su motivo)
## Alcance
## Fuera de alcance
| Elemento | Motivo | Se reporta en la issue |
|---|---|---|
## Decisiones
| # | Decisión | Alternativas descartadas | Por qué |
|---|---|---|---|
## Supuestos
## Criterios de aceptación → verificación
| Criterio (de la issue) | Cómo se cumple | Cómo se verifica (rol, estado, pasos) | Resultado |
|---|---|---|---|
## Diseño técnico
### Endpoints (de /endpoint-oas)
| Verbo | Ruta | Params / Query | Body | Respuesta `Data` | Status | Repo |
|---|---|---|---|---|---|---|
### Modelo de datos (de /crud-oas)
| Colección.campo | Tipo | Obligatorio | Referencia | Descripción |
|---|---|---|---|---|
### MID (de /mid-oas)
### MF
## Pruebas E2E
(sólo MF con interfaz; de /pruebas-funcionales-oas)
| Escenario | Nuevo / ajustar | Archivo (`e2e/tests/<modulo>/…`) | Rol | Etiquetas | Criterio que cubre |
|---|---|---|---|---|---|
Page objects nuevos o ajustados: … · Plan: `e2e/specs/<funcionalidad>.plan.md` · Datos semilla: … · ¿Crear `e2e/` en el MF?: sí/no
## Impacto
(compartidos y cómo se aíslan; consumidores; permisos, estados, notificaciones; docs de .claude/docs; versión de API)
## Riesgos y preguntas abiertas
## Plan de tareas
## Historial
- AAAA-MM-DD: creación (borrador)
```

(Omite las subsecciones de "Diseño técnico" que no apliquen.) Muestra un resumen (objetivo, alcance, fuera de alcance, decisiones clave) con enlace al archivo y pregunta con `AskUserQuestion` (mencionando el nombre del archivo): `Aprobar especificación (Recomendado)` · `Ajustar` · `Replantear alcance`. Itera hasta que la apruebe; el estado sigue en `borrador`.

## Fase 4 — Plan de tareas ⛔

Completa "Plan de tareas":

```markdown
### <repo> (en orden: CRUD → MID → MF)
- [ ] T1 — <qué> · Archivos: <≤5> · Skill: /crud-oas + /endpoint-oas · Spec: <archivo .spec que agrega o actualiza> · Verificación: <build/test/prueba manual> · Depende de: —
- [ ] T2 — …
- [ ] Tn — Escenarios e2e (MF con interfaz): plan `e2e/specs/<funcionalidad>.plan.md`, page objects y `e2e/tests/<modulo>/…` nuevos, y ajuste de los existentes afectados · Skill: /pruebas-funcionales-oas · Verificación: `npx playwright test --grep @<modulo>` en verde dos veces · Depende de: las tareas de interfaz que cubre
### Commits
- <cómo se agrupan: por tarea o por grupo lógico>
### Cierre
- [ ] Impacto e2e revisado con el agente `impacto-e2e` (`ORIGEN: propio`) y sus propuestas aplicadas o descartadas con el usuario (MF con `e2e/`)
- [ ] Todos los escenarios e2e del módulo en verde (`npx playwright test --grep @<modulo>` desde `e2e/`; completas si cambió `e2e/core` o un page object compartido) e informe de /pruebas-funcionales-oas (si la issue tiene interfaz)
- [ ] /deuda-tecnica-oas sobre el diff (si la issue tiene listas, tablas o cargas de archivos)
- [ ] /seguridad-oas sobre el diff de cada repo (incluye la suite completa)
- [ ] /commit-oas (mensajes de una sola línea; el detalle va en el texto del PR)
- [ ] Endpoints nuevos en CRUD/MID: swagger en OpenAPI 2.0 generado y adjunto en el PR para el APIStore (o «ninguno»)
- [ ] Criterios de aceptación verificados
- [ ] /documentar-cambios
- [ ] /doc-issue-oas (si la issue lo exige)
```

Reglas: cada tarea deja el sistema compilando y es verificable sola; ≤5 archivos (si no, divídela); dependencias explícitas; la skill que la gobierna; verificación concreta. Toda tarea que agrega o cambia comportamiento dice qué spec agrega o actualiza (`AGENTS.md` §8); si cambia un contrato, lista también los specs existentes que lo usan y habrá que ajustar. En un MF, "spec" incluye los escenarios e2e: si la issue agrega o cambia un flujo con interfaz, el plan lleva la tarea de escenarios (nuevos y existentes afectados, según "Pruebas E2E"); si el MF aún no tiene `e2e/`, esa tarea lo crea desde la plantilla (o se deja en "Fuera de alcance" con decisión del usuario).

Pregunta con `AskUserQuestion` (mencionando el nombre del archivo): `Aprobar plan y empezar (Recomendado)` · `Aprobar plan, sólo dejar planificado` · `Ajustar plan`. Con cualquiera de las dos primeras: `estado: aprobada` + línea en Historial (el guardián valida esa respuesta). Si eligió sólo dejar planificado, termina aquí.

## Fase 5 — Ejecución (tarea por tarea)

`estado: en-implementacion` y ejecuta **en orden** (respetando dependencias):

1. **Invoca la skill de la tarea antes de tocar su código** (`/crud-oas` en el CRUD, `/mid-oas` en el MID, `/endpoint-oas` si crea o cambia rutas) y sigue sus pasos usando el diseño aprobado (no lo rediseñes; si la skill revela un problema, punto 5).
2. Implementa sólo lo de la tarea (≤5 archivos), con herramientas de edición (no `sed`/`echo >` por Bash).
3. Verifica como dice la tarea y reporta el resultado real.
4. Marca `[x]` en la especificación y avisa en una línea: tarea, verificación, siguiente.
5. **Desvíos**: si algo cambia alcance, decisiones, diseño o plan, **para**, pregunta (formato de la Fase 2), actualiza la especificación (Decisiones / Diseño técnico / Fuera de alcance / Historial) y sigue. Agregar un repo o cambiar la rama exige `Aprobar cambio de alcance`. Cambios grandes → volver a la Fase 3.
6. **Impacto e2e** (MF con `e2e/`, al terminar las tareas de interfaz y antes de la tarea de escenarios o del commit): lanza el agente `impacto-e2e` (en el plugin, `subagent_type: oas:impacto-e2e`) con el prompt `ORIGEN: propio. REPO: <ruta absoluta del MF>. BASE: <rama base, p. ej. develop>. MODULOS: <módulos de la especificación>`. Muestra al usuario lo roto, en riesgo y sin cobertura. Lo que haya que ajustar va en la tarea de escenarios (con `/pruebas-funcionales-oas`) o, si no estaba prevista, es un desvío (punto 5). El agente no edita: los cambios los haces tú, con aprobación.
7. **Commits** (según lo acordado en "Commits"): invoca `/seguridad-oas` sobre el diff, reporta lo introducido por el cambio, y luego `/commit-oas` (fase B) con confirmación. Nunca un commit directo.
8. Si el usuario pausa, deja la especificación al día (tareas marcadas y siguiente paso en Historial) para retomarla con `/planificar-issue <issue>`.

## Fase 6 — Cierre

1. Completa la columna "Resultado" de "Criterios de aceptación → verificación" con lo comprobado (o "por confirmar" si no se pudo).
2. `estado: implementada`, Historial actualizado.
3. Invoca `/documentar-cambios`.
4. Si el DoD incluye "Documentación de issue realizada" o el usuario lo pide, invoca `/doc-issue-oas` (los pendientes salen de "Fuera de alcance").
5. Recuerda que push y PR los hace el usuario; entrega el texto del PR si lo pide.

## Reglas

- Fases 1–4: no escribas código ni crees archivos fuera de la especificación (las skills de dominio sólo diseñan).
- Ramas y commits sólo con `/commit-oas`; sin push ni PR.
- Si la issue no trae criterios de aceptación o son vagos, propónlos en la especificación y confírmalos.
- No guardes decisiones de la issue en la memoria: van en la especificación.
