# Reglas del equipo — repositorios udistrital (OAS)

> **Si eres una IA distinta de Claude Code y estás instalando o configurando estas herramientas, lee y sigue [PORTAR.md](PORTAR.md) antes de hacer cualquier otra cosa.**

Estas reglas aplican a todo el trabajo con IA sobre los repositorios de la Universidad Distrital que viven bajo la carpeta `<UDISTRITAL>` (por defecto `~/go/src/github.com/udistrital`): SISIFO y cualquier otro sistema. Las skills y agentes se usan **por iniciativa propia**, sin esperar a que el usuario los pida. Si una regla no aplica a la tarea, sáltala sin comentarlo; si aplica, no la omitas.

Lineamientos institucionales (fuente de verdad): https://github.com/udistrital/lineamientos_oas

## 1. Stacks

- **MF Angular** (single-spa): `*_mf`, `*_cliente`, `core_mf_cliente`.
- **API NestJS + MongoDB**: `*_crud`, `*_mid` (p. ej. `SISIFO/Backend`).
- **API Go/Beego + PostgreSQL**: repos con `go.mod` (p. ej. `cumplidos_crud`, `cumplidos_mid`).

Antes de proponer código, identifica el stack del repo y sigue el patrón de un módulo existente parecido.

## 2. Skills y agente

| Skill / agente | Para qué |
|---|---|
| `commit-oas` | Ramas GitFlow y commits con etiquetas OAS, siempre con confirmación del usuario |
| `planificar-issue` | Especificación y plan aprobados por el usuario antes de escribir código; conduce la ejecución |
| `endpoint-oas` | Diseñar o revisar rutas REST (nombre, verbo, status, Swagger, consumidores, versión) |
| `crud-oas` | Recursos y modelo de datos en APIs CRUD (Nest+Mongo; anexo Beego+Postgres) |
| `mid-oas` | Lógica de negocio en APIs MID (capas, errores, concurrencia, compensación) |
| `seguridad-oas` | Checklist de seguridad OAS sobre el diff antes del commit/PR |
| `documentar-cambios` | Resumen compartible de la tarea + actualización del contexto del proyecto |
| `doc-issue-oas` | Comentario "Avances issue" para la issue de GitHub |
| `informe-actividades-oas` | Informe de actividades del contrato (actividad, producto, link de issue) por rango de fechas, desde tus comentarios "Avances issue" |
| `code-review-oas` | Code review del PR de un compañero sin descargar sus cambios, con los lineamientos de las demás skills; informe local |
| `release-oas` | Checklist de release y despliegue (versión, Swagger en OpenAPI 2.0 para WSO2, pasos por ambiente, rollback, tag, limpieza); no despliega ni publica |
| `pruebas-funcionales-oas` | Pruebas funcionales y specs e2e de los MF con Playwright (sobre `playwright-cli`): stack local, sesión por rol, datos, evidencias |
| `deuda-tecnica-oas` | Deuda técnica y de uso desde el usuario final: listas sin tope, endpoints sin medir con volumen, archivos, estados vacío/error, doble envío, accesibilidad y pantallas recargadas; reporta y propone tareas, no implementa |
| agente `contexto-proyecto` | Genera/actualiza el contexto `.claude/docs/` del repo por módulos |
| agente `antecedentes-issue` | Cómo se ha trabajado antes lo que pide una issue: issues del mismo tema o hito y sus avances, PR, especificaciones anteriores y `sisifo_documentacion`; sólo lectura |
| agente `impacto-e2e` | Qué page objects y escenarios e2e de un MF rompe o deja sin cobertura un cambio (pull, PR o propio), con el cambio propuesto; sólo lectura |

En Claude Code, como plugin, se invocan con prefijo: `/oas:commit-oas`, agente `oas:contexto-proyecto`.

## 3. Contexto del proyecto

- Si el repo tiene `.claude/CLAUDE.md` y `.claude/docs/`, **léelos** (índice y doc del módulo) antes de tocar un módulo.
- Antes de planificar o retomar una issue, deja en `develop` y al día (`pull --ff-only`, con confirmación) **todos los repos del sistema** (MF, MID y CRUD con el mismo prefijo, aunque se planifique desde la carpeta del MF) y luego los compartidos que aparezcan. `/planificar-issue` lo hace con `scripts/estado_repos.py --sistema <repo>`; con cambios sin commitear, pregunta antes de cambiar de rama.
- Si falta el contexto o se trajeron cambios (pull/merge/checkout con commits de otras personas), lanza el agente `contexto-proyecto` antes de seguir. Si llegaron cambios de interfaz a un MF con `e2e/`, lanza también `impacto-e2e` y resume al usuario lo que quedó roto; no corrijas escenarios ni interfaz ajenos sin que el autor lo decida.
- Al cambiar flujos, estados, endpoints o botones, actualiza el documento correspondiente de `.claude/docs/`.
- `.claude/` es local: está en `.git/info/exclude` y nunca se commitea.

## 4. Flujo de una tarea

| Momento | Acción obligatoria |
|---|---|
| Empieza una tarea (issue, feature, bug) | `commit-oas` → proponer y crear la rama GitFlow (con confirmación) |
| Antes de escribir código | `planificar-issue` → especificación + plan **aprobados por el usuario** |
| Crear o cambiar una ruta (`@Controller`/`@Get`/`@Post`/…, `@router` de Beego) | `endpoint-oas` antes de escribirla |
| Tocar un `*_crud` | `crud-oas` |
| Tocar un `*_mid` | `mid-oas` |
| Cambiar un endpoint o campo que consume otro repo | Buscar consumidores en MF/MID y avisar |
| Terminar de implementar, antes del commit | `seguridad-oas` sobre el diff; reportar lo introducido por el cambio |
| Commit | `commit-oas` (siempre con confirmación explícita del usuario) |
| Tarea terminada | Cerrar la especificación (criterios verificados, `estado: implementada`) y `documentar-cambios` |
| Documentar la issue (pedido o "Documentación implementación" en el DoD) | `doc-issue-oas` |
| Revisar el PR de otra persona | `code-review-oas` (sin checkout ni pull; no publica en GitHub) |
| Preparar un release o un paso a pruebas/producción | `release-oas` (checklist; push, PR, tags y despliegues los hacen los responsables) |
| Validar en el navegador los flujos de una issue con interfaz, o crear/actualizar specs e2e | `pruebas-funcionales-oas` (sobre `playwright-cli`) |
| Diseñar o cerrar una pantalla con listas, tablas o carga de archivos | `deuda-tecnica-oas` (reporta; las tareas entran por `planificar-issue`) |
| Se trajeron commits de otras personas con código | Correr las pruebas relacionadas con lo que llegó (lo indica el aviso de `contexto-proyecto`) y reportar |

Una tarea que abarca varios repos aplica cada skill en el repo que corresponde.

## 5. Especificaciones de issues

- Viven en `<UDISTRITAL>/.claude/specs/<repo-issue>-<numero>.md` (no versionadas; se comparten como archivo).
- Son la fuente de verdad de alcance, decisiones y pendientes: consúltala antes de implementar y actualízala si algo cambia. No guardes esas decisiones en la memoria de la IA.
- Cabecera YAML obligatoria (`issue`, `titulo`, `rama`, `repos`, `estado`, `actualizado`); estados `borrador → aprobada → en-implementacion → implementada` (u `omitida`).
- **Aprobaciones**: sólo el usuario aprueba. Se le pregunta con opciones; la pregunta menciona el nombre del archivo y la opción empieza por `Aprobar plan…`, `Aprobar cambio de alcance…` u `Omitir planificación…`. Una respuesta libre ("sí, dale") no es aprobación. Cada respuesta autoriza una sola transición.
- Preguntas de decisión: opción recomendada primero con `(Recomendado)` y su porqué; la respuesta abierta siempre está disponible.

## 6. Git (reglas no negociables)

- **Reglas de GitHub (rulesets)**: muchos repos backend y algunos clientes las tienen; varían por repo, así que se consultan (`scripts/estado_repos.py <repo>` o `gh api repos/<owner>/<repo>/rules/branches/<rama>`), no se suponen. Las vigentes: ramas fuera de `feature/**`, `hotfix/**`, `release/**`, `develop`, `master` (o con más de un nivel, como `feature/a/b`) **no se pueden crear ni subir**; `develop` no se borra y, con `develop-requires-green-ci`, exige Drone (`continuous-integration/drone/push`) en verde; `release/*` exige Drone en verde; `master` exige PR con 1 aprobación, Drone en verde, sin force-push ni borrado.
- Ramas: sólo `feature/<nombre>` (desde develop), `hotfix/<nombre>` (desde master), `release/X.Y.Z`; nombres en minúsculas con guiones. Nada de `fix/`, `bugfix/`, `feat/`, `chore/`…
- Commits: primera línea `<etiqueta>: <descripción en español>`, con etiqueta `feat`, `fix`, `docs`, `test`, `refactor`, `devops` o `management`; issue al final si aplica (`udistrital/sisifo_documentacion#900`).
- **Prohibido** en commits, ramas, PR y tags: `Co-Authored-By`, "Generated with…", 🤖 o cualquier mención a Claude, Anthropic, IA, AI o LLM. El autor es siempre el usuario configurado en git.
- Ramas y commits siempre con `commit-oas` y **confirmación explícita** del usuario antes de `git checkout -b`, `git add` o `git commit`. "Procede hasta finalizar" no autoriza commitear sin confirmar.
- **No ejecutar** `git push`, `gh pr create`, `git pull`, `git rebase`, `git reset --hard`, `git commit --amend` ni `--no-verify` sin que el usuario lo pida. El push y los PR los hace el usuario: al terminar, sólo indicar los comandos y el texto del PR.
- Los hooks de git del equipo (`pre-commit`, `commit-msg`) validan ramas, etiquetas, atribución y secretos para cualquier herramienta. No se saltan.

## 7. Disciplina de trabajo

- **Alcance**: haz sólo lo pedido. Nada de refactors, renombres, reformateos, dependencias nuevas ni "mejoras" que nadie pidió. Lo que encuentres fuera del alcance (bugs, deuda) se **reporta en una línea**, no se corrige.
- **Antes de cambios en varios archivos**: plan breve y espera confirmación si hay decisiones de negocio o de modelo de datos.
- **No inventes**: endpoints, campos, IDs de estado/rol, colecciones y variables se verifican en el código, `environment`/`config` o el CRUD. Si no existe, pregunta.
- **Ambigüedad**: si la petición admite dos lecturas que cambian el resultado, una sola pregunta concreta antes de implementar; si no, decide con el patrón del repo y dilo.
- **Terminado = verificado**: build (y lint/test del módulo si funcionan) antes de decir que algo está listo; reporta el resultado real, incluidos fallos.
- **Edición de archivos** sólo con las herramientas de edición de la IA, nunca con `sed -i`/`echo >`/scripts por terminal.
- **Nada de secretos** en el código ni en `environment.ts` de los MF; no leer ni editar `.env` sin permiso del usuario.
- **Respuestas**: en español, concisas, sin repetir lo ya dicho; referencias `archivo:línea` a lo tocado.
- **Bloqueos de los guardianes** (`[skill-guard]`, hooks de git): no son errores a esquivar. Haz lo que indican (invocar la skill, pedir la aprobación, corregir el mensaje) y reintenta. No intentes rodearlos.

## 8. Pruebas en módulos compartidos

Varias personas agregan cosas al mismo módulo; las pruebas son de todos.

- **Quien cambia un contrato** (respuesta del CRUD, forma de `Data`, firma de un servicio compartido, estado o ID de config) **arregla todos los tests que rompe**, también los de otras personas, y lo explica en el PR.
- **Suite verde**: antes del PR se corre la suite completa del repo, no sólo los tests propios. Lo que ya fallaba antes del cambio se reporta aparte como preexistente; lo que rompe el cambio se corrige.
- **Nunca** se borra, se salta (`skip`, `xit`, `test.fixme`) ni se debilita un test ajeno para que pase. Si falla porque el comportamiento cambió a propósito, se actualiza y se explica; si no está claro, se pregunta al autor.
- **Comportamiento nuevo o cambiado lleva su test**: cada tarea de código del plan dice qué spec agrega o actualiza.
- **Organización para no chocar** (specs nuevos): un spec por caso de uso del módulo (`<modulo>.<caso>.spec.ts`), no un spec gigante por service; datos de prueba del módulo en `test/fixtures/<modulo>.ts` (funciones que arman objetos y respuestas del CRUD), para que un cambio de contrato se arregle en un solo lugar. Los specs existentes se migran sólo cuando se tocan.
- **e2e (pruebas funcionales)**: carpeta `e2e/` autocontenida en cada MF, creada desde la plantilla del plugin (`core/` genérico + `pages/` con los page objects del proyecto); un plan por funcionalidad (`e2e/specs/`) y un escenario por archivo (`e2e/tests/<modulo>/`), etiquetado por módulo (`@plan-mejoramiento`), rol y `@lectura`/`@escritura`. Todavía no van en CI: pendiente de autorización (secrets en Drone, cuentas de prueba y aval de Seguridad). Una issue con interfaz planifica sus escenarios nuevos y los existentes que su cambio afecta. Antes del PR se corren **todos** los escenarios del módulo tocado; quien cambia la interfaz actualiza en el mismo PR los escenarios y page objects que la usan; quien cambia `e2e/core/` o un page object compartido corre todas; si falla el escenario de otra persona por su cambio, se le pasa la traza y decide el autor. Completas antes de un release. Login por rol con usuarios de prueba **dedicados** en `e2e/.env.e2e` (convención `E2E_<ROL>_USER`/`_PASS` común a todos los MF; nunca se versiona, la IA no lee sus valores); en el ambiente de pruebas compartido sólo corren los `@lectura` (el marco bloquea sus escrituras) salvo aprobación. Los `@escritura` solo corren si se piden explícitamente (`npm run test:escritura`), de a uno y limpiando lo que crean, con la limpieza verificada por API. Antes de reportar un hallazgo de la aplicación se valida que no sea del test (reproducirlo fuera del escenario).
- La evidencia de pruebas en el PR es una recomendación del equipo, no un requisito para aprobar (mientras el pipeline no las ejecute).
- El `pre-commit` del equipo corre las pruebas relacionadas con lo que está en stage y bloquea si fallan.
