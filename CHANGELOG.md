# Changelog

Formato: versión (SemVer, la de `.claude-plugin/plugin.json`) · fecha · cambios.

## 1.16.0 · 2026-12-17

- **Nueva skill `/deuda-tecnica-oas`**: revisa una pantalla, issue o diff pensando en el usuario final que la usará durante meses. Categorías: volumen y rendimiento (listas sin tope, búsqueda y filtros en el servidor, endpoints medidos con volumen, índices), archivos, estados de la interfaz, reglas y edición simultánea, presentación y accesibilidad, pruebas. Incluye cómo medir (solo lectura y local por defecto; sembrar solo con autorización), severidad con el estado «Por medir» y salida en `.claude/docs/deuda-tecnica/`. Reporta y propone tareas para la especificación; no implementa. Se apoya, de forma opcional, en `web-design-guidelines` (Vercel) y `accessibility` (Addy Osmani). Origen: SISIFO #980 (tabla de evidencias sin paginación, endpoint sin medir y «Ver» solo para PDF).
- **`/planificar-issue`** la invoca en la Fase 3 (issues con listas, tablas o cargas) y la lista en el cierre.

## 1.15.3 · 2026-12-09

- **`/pruebas-funcionales-oas` recoge lo aprendido validando SISIFO #971.**
  - Receta para correr MID y MF locales contra el CRUD de la intranet con un proxy que reproduce los prefijos del gateway, `E2E_CRUD_URL` para los helpers y `--trace on` para contar las rutas usadas.
  - Casos de login: rol sin `persona_id` (correr sin él) y cierre de sesión por inactividad en escenarios con `comoRol` (`--retries=1`).
  - Clasificación de fallas: mocks y filtros con la ruta vieja tras renombrar rutas, `pkill` que mata la propia shell, carpetas sueltas en `e2e/tests/` y fallos solo de limpieza.
  - Limpieza física opcional de la vigencia de E2E, con simulación, verificación del alcance y confirmación.
- **Scripts nuevos:** `scripts/eliminar_auditorias_mongo.py` (borra por vigencia; simula por defecto) y `scripts/limpiar_vigencia_e2e.py` (lo lanza con la conexión del `.env` del CRUD, sin imprimirla).

## 1.15.2 · 2026-11-23

- **`/doc-issue-oas` publica el comentario con las capturas.** Las guarda en `~/docs-issues/capturas-<N>/`, las referencia en el Markdown con `![alt](./capturas-<N>/archivo.png)` y publica desde `~/docs-issues` con `gh issue comment <N> --body-file … --attach <imagen>` (una vez por imagen, hasta 50). `gh` (2.100 o superior) sube cada imagen y reescribe la referencia a su URL. La skill avisa que las capturas pueden traer datos reales del ambiente de pruebas.

## 1.15.1 · 2026-11-20

- **`/crud-oas` y `/mid-oas` repiten la regla de rutas sin variables en medio.** Un recurso que pertenece a otro va plano, con el padre como filtro. En el CRUD el filtro va con `query=`; en el MID es obligatorio y su ausencia responde `400`. En el `POST`, el id del padre va en el body. Nunca `/padre/:id/hijo`. Así se ve aunque solo se lea la skill del repo; el detalle sigue en `/endpoint-oas`.

## 1.15.0 · 2026-11-20

Las reglas de GitHub (rulesets) que tienen los repos udistrital ya entran en el flujo. Las validé con `rules/branches` sobre `plan_anual_auditoria_mid` (variante `develop-protection`) y `gestion_contractual_crud` (variante `develop-requires-green-ci`):
- `branch-naming` bloquea crear o subir ramas fuera de `feature/**`, `hotfix/**`, `release/**`, `develop` y `master`. También bloquea las de más de un nivel, como `feature/a/b` y `dependabot/npm_and_yarn/…`.
- `develop` no se puede borrar y, en la variante nueva, exige Drone en verde.
- `release/*` exige Drone en verde.
- `master` exige PR con 1 aprobación y Drone en verde, sin force-push ni borrado.

Cambios:
- **`estado_repos.py`** consulta con `gh` las reglas efectivas de `develop`, `master` y la rama actual. Muestra una línea «GitHub:» y avisa si la rama actual no se podrá subir por su nombre. `--sin-github` la omite y, sin red o sin sesión de `gh`, lo dice. Agrega 5 pruebas (19 en total), con las reglas reales de las dos variantes.
- **`/commit-oas`:** si la rama tiene un nombre inválido, explica que GitHub rechaza el push y propone `git branch -m`. Al cerrar, dice qué exigirá GitHub para fusionar y da el comando para ver el estado de Drone.
- **`/release-oas`:** checklist de Drone en verde en `release/X.Y.Z` y PR a `master` con aprobación. Lo mismo para `hotfix/`.
- **`/code-review-oas`:** el estado de Drone del commit revisado y las reglas de la base. Si el CI está en rojo y la base lo exige, va como hallazgo.
- **`/planificar-issue`:** la línea «GitHub:» de cada repo, y riesgos si el plan depende de fusionar a tiempo.
- **AGENTS.md:** las reglas vigentes, que se consultan por repo en lugar de suponerse.

## 1.14.2 · 2026-11-19

- **`endpoint-oas`: la forma plana con filtro es lineamiento para CRUD y MID, no una preferencia del MID.** En 1.14.1 la regla se limitó al MID y se presentaba como opción. Ahora es regla para los dos: un recurso que pertenece a otro va plano con el padre como filtro (`GET /comentario-accion?accion_mejora_id=…`), el id del padre va en el body del `POST`, y `/padre/{id}/hijo` no se usa para listar ni crear (solo las acciones de negocio sobre un padre se anidan). Si el usuario pide la forma anidada, la skill avisa que contradice el lineamiento; al revisar, una ruta anidada así se reporta con severidad Media. `planificar-issue` lleva cualquier otra forma a «Decisiones».

## 1.14.1 · 2026-11-19

- **`endpoint-oas`: en un MID, las lecturas van planas con filtro.** Un revisor objetó `GET /accion-mejora/{accionId}/comentario` (issue #948): el id en medio de la ruta y un recurso (`comentario`) que aparecía después. El lineamiento permite la jerarquía, pero los MID de SISIFO leen con rutas planas (`responsable-accion?…accion_mejora_id…`) y el CRUD de comentarios ya era plano. Ahora la skill: (1) pide mirar cómo lee el MID antes de proponer la ruta; (2) anida sólo acciones de negocio sobre un padre; (3) para listar o crear un recurso que pertenece a otro usa el recurso plano con el padre como filtro obligatorio (`400` si falta) y con nombre completo (`/comentario-accion`, no `/comentario`); (4) pide un solo estilo de nombres de query en la URL; (5) en modo diseñar presenta las dos formas y pregunta al usuario. `planificar-issue` lleva esa elección a «Decisiones». No cambia nada en los CRUD.

## 1.14.0 · 2026-11-16

- **Nueva skill `informe-actividades-oas`.** Arma el informe de actividades del contrato para un rango de fechas. Toma solo las issues de `sisifo_documentacion` donde la persona dejó comentarios "Avances issue" en el rango (una issue solo asignada o con cambio de estado no cuenta). Las clasifica en las actividades específicas del contrato únicamente cuando encajan de forma directa, y entrega por actividad la actividad realizada, el producto asociado y el link de la issue. Es de solo lectura: no comenta ni modifica issues. Las actividades del contrato las pasa el usuario y quedan guardadas en `~/docs-issues/actividades-contrato.md`.

## 1.13.1 · 2026-11-11

- **Repos al día por sistema, no adivinados.** En la Fase 0 todavía no se sabe qué repos tocará la issue. Por eso `estado_repos.py --sistema <repo>` agrega todos los hermanos con el mismo prefijo dentro de la carpeta del sistema: `plan_anual_auditoria_mf`, `_mid`, `_crud` y `_cliente`, en `Frontend/` y en `Backend/`, sin repetidos. `/planificar-issue` lee primero solo el texto de la issue (no es código), después actualiza el sistema completo, y recién entonces lee el código y el contexto. Antes, el paso 3 pedía identificar los repos sin haber leído la issue. Los repos compartidos con otro nombre (`plantillas_mid`, `usuario_rol_crud`…) se agregan cuando aparecen. 4 pruebas nuevas, 14 en total.

## 1.13.0 · 2026-11-11

- **`/planificar-issue` deja al día todos los repos de la issue antes de leer código** (nuevo paso 3 de la Fase 0). Antes podía planificarse con un `develop` viejo, sobre todo en el MID o el CRUD cuando se planificaba desde la carpeta del MF.
  - El script nuevo `scripts/estado_repos.py` hace `fetch` y dice la acción de cada repo: ir a `develop`, actualizar, ir a la rama de la issue, cambios pendientes, base divergente, sin remoto o sin red. No cambia nada por su cuenta.
  - La skill propone en una sola pregunta `checkout develop` + `pull --ff-only` para todos. Si hay cambios sin commitear, se detiene.
  - Al retomar una issue, se cambia a su rama y actualiza `develop` sin salir de ella, y pregunta antes de hacer merge.
  - Un repo que aparece a mitad de la investigación se actualiza antes de leer su código.
  - El Historial de la especificación registra `Repos al día: <repo>@<hash>`.
- AGENTS.md §3 lo incluye como regla para cualquier herramienta. Pruebas en `scripts/tests/test_estado_repos.py`, con un remoto local y 10 casos, que también corren en `instalar.sh`.

## 1.12.0 · 2026-11-11

- **Commits de una sola línea** (`commit-oas`): el mensaje es solo `<etiqueta>: <descripción> <org/repo#N>`, sin cuerpo ni viñetas, y la validación lo exige. El detalle va en el texto del PR. Antes la skill pedía un cuerpo con viñetas, que no es la convención de los equipos, y en #947 hubo que reescribir 6 commits ya subidos.
- **Endpoints nuevos → OpenAPI 2.0 adjunto en el PR**, a pedido de Arquitectura para registrarlos en el APIStore (WSO2) sin abrir otro canal:
  - `commit-oas`: el texto del PR gana la sección «Endpoints nuevos (APIStore / WSO2)». Si el diff agrega rutas, se genera el OpenAPI 2.0 en el scratchpad (no en el repo) y el usuario lo adjunta al PR.
  - `endpoint-oas`, `mid-oas` y `crud-oas` lo recuerdan al terminar. Un campo nuevo en un endpoint existente no requiere registro.
  - `planificar-issue`: el cierre incluye el adjunto (o «ninguno»).
  - `release-oas`: el Paso 3 verifica que los PR con rutas nuevas lo traen, en vez de generarlo solo al final.

## 1.11.0 · 2026-11-06

- **Nuevo agente `antecedentes-issue`** (A5), de solo lectura. Antes de planificar reúne cómo se ha trabajado lo que pide la issue:
  - las referencias cruzadas;
  - las issues del mismo tema y del mismo hito, con sus comentarios "Avances issue";
  - los archivos (sin el diff) de los PR que cerraron las más cercanas;
  - las especificaciones anteriores;
  - y, solo si el tema lo pide, `sisifo_documentacion`: plantillas HTML de informes, guía de backend, arquitectura y migraciones.

  Lo probé con #942 y de esa prueba salieron estos ajustes:
  - revisa primero si la issue ya tiene PR propios;
  - filtra los avances aunque no se titulen igual;
  - si `sisifo_documentacion` está atrasado, lee `origin/main` con `git show`, sin hacer pull;
  - avisa cuando un clon local está desactualizado.

  Lee hasta 15 candidatas y a fondo solo 5. Cuando las fuentes se contradicen, manda primero el lineamiento OAS y después el código actual. Devuelve el bloque "Antecedentes", lo que corre en paralelo y las contradicciones como preguntas.
- **`/planificar-issue`:** la Fase 1 lanza el agente en segundo plano y usa su informe para elegir el código de referencia, respetar las decisiones previas y armar las preguntas de la Fase 2. La especificación suma la sección `## Antecedentes`, y los supuestos citan su fuente: issue, PR o especificación.

## 1.10.1 · 2026-11-06

Ajustes al agente `impacto-e2e` tras probarlo con un pull real en `plan_anual_auditoria_mf` (19 commits, 2 de otras personas).

- **Evalúa contra `HEAD`.** Un roto que ya corrigió un commit posterior del rango se reporta con el estado nuevo **Corregido en `<hash>`**, sin fragmento de corrección. En la prueba, el agente dio por pendiente un ajuste que ya estaba hecho.
- **No afirma que un commit "falta subir"** sin comprobarlo con `git branch -r --contains`. En la prueba lo afirmó de un commit que ya estaba en `origin/develop`.
- **Revisa la resolución de los merges del rango** (`git show --remerge-diff`, o `--cc` en git anterior a 2.36). Con `--no-merges` se perdía lo que cambia al resolver un conflicto. En la prueba, ahí estaba un hallazgo real: el mensaje de falla del gestor documental en los subtemas.
- **Comando `--grep`:** aclara que el seguro de escritura del núcleo ya excluye los `@escritura`. Solo sugiere `--grep-invert` si el `core/` del MF no tiene ese seguro.
- **`.claude/docs`:** lo lee solo si el diff no basta para ubicar la pantalla o el flujo.
- La tabla del informe identifica el commit de cada causa y admite métodos en la columna de la prueba.

## 1.10.0 · 2026-11-06

- **Nuevo agente `impacto-e2e`** (A4). Dice qué page objects, escenarios y planes e2e de un MF rompe o deja en riesgo un cambio, qué pantallas nuevas quedan sin cobertura y cómo ajustarlos, con archivo:línea de la prueba y del cambio. Cruza el diff (plantillas `.html`, componentes, rutas, textos, `aria-label`, `formControlName`, columnas, URLs, i18n) con `e2e/pages`, `e2e/tests` y `e2e/specs`, compila con `tsc --noEmit` y `playwright test --list` y da el comando `--grep`. Es de solo lectura: no edita, no corre escenarios ni lee `.env*` ni `e2e/.auth/`. Tiene tres orígenes:
  - `pull`: lo pide el aviso de `contexto-proyecto` (A2) en paralelo con el MODO actualizar cuando llegan cambios de otras personas a la interfaz de un MF con `e2e/`. Antes, el aviso solo sugería `--grep` si se tocaba `src/app/modules/<x>/`, y no veía cambios en `pages/`, rutas ni textos de i18n. Indica a qué autores avisar.
  - `pr`: `/code-review-oas` lo usa para ver si el PR actualizó sus e2e (diff con `gh`, sin checkout) y redacta los hallazgos como comentarios.
  - `propio`: `/planificar-issue` lo lanza al terminar las tareas de interfaz (paso 6 de la Fase 5 y el cierre del plan). `/pruebas-funcionales-oas` lo cita en el Paso 0 y en la tabla de trabajo en equipo.
- **R9: `/seguridad-oas` por commit.** Un commit con código exige `/seguridad-oas` después del último commit real en ese mismo repo. Antes, una sola revisión valía para toda la sesión. Un commit en otro repo no la invalida. `crud-oas`, `mid-oas` y `endpoint-oas` siguen valiendo para toda la sesión. Casos C09–C11.
- **R11/H2: las rutas no son atribución.** `.claude/…` y `CLAUDE.md` se quitan del mensaje antes de buscar `claude`, en `git-guard.py`, en el hook `commit-msg` y en la regla 0.8 de `/commit-oas`. Antes, `docs: actualiza .claude/docs/x.md` quedaba bloqueado. Casos G12b y G12c, y dos pruebas de hooks.
- **Descripciones de skills que YAML cortaba.** En `planificar-issue`, `doc-issue-oas` y `code-review-oas` el ` #N` sin comillas se leía como comentario y se perdía el final de la descripción, con disparadores como "o al iniciar cualquier tarea de desarrollo". En `code-review-oas` y `release-oas` el `: ` volvía inválido el YAML. Ahora usan `description: >-`, y la de `pruebas-funcionales-oas` baja de 1,3 KB a 0,8 KB.
- **`/commit-oas`: primera línea de 72 caracteres o menos** (sin la referencia al issue) y el detalle en el cuerpo. Solo en la skill; el hook no lo exige.
- **Contrato:** R8 lista los límites conocidos del guardián (scripts en archivo, formateadores y generadores, `git apply`, `git checkout --`, gestores de paquetes). A2 y A4 describen el agente nuevo.
- **Pruebas nuevas:** `scripts/tests/test_frontmatter.py` (descripciones con ` #` o `: ` sin comillas, campos, nombre y carpeta, largo) y `scripts/tests/test_contexto_proyecto.py` (cuándo el aviso pide MODO actualizar e `impacto-e2e`). Las dos corren en `instalar.sh`.

## 1.9.1 · 2026-11-05

- **`instalar.sh` activa la actualización automática del plugin**: declara el marketplace en `~/.claude/settings.json` (`extraKnownMarketplaces.oas-udistrital.autoUpdate: true`, el mismo ajuste que guarda `/plugin` → Marketplaces → Enable auto-update). Respalda el archivo antes y conserva el origen si el marketplace ya estaba declarado. Si ya está activa no lo toca, y si el JSON no es válido lo informa sin tocarlo. Con `--solo-verificar` solo informa. Antes había que activarla a mano en cada equipo. Para probarlo sobre una copia: `OAS_CLAUDE_SETTINGS=<ruta>`.
- README y avisos del instalador: la actualización automática queda a cargo del instalador; `/plugin` queda como alternativa.

## 1.9.0 · 2026-11-05

Las pruebas e2e corren contra el ambiente de pruebas desplegado sin editar `.env.e2e`. Es lo aprendido al validar `plan_anual_auditoria_mf` antes de producción (udistrital/sisifo_documentacion#940).

- **Plantilla e2e, `core/`** (idéntico al de la implementación de referencia):
  - `E2E_AMBIENTE=<nombre>` toma `E2E_BASE_URL_<NOMBRE>` (p. ej. `pruebas` → `E2E_BASE_URL_PRUEBAS`). Si falta, la corrida falla con un mensaje claro. Sin la variable todo sigue igual (`E2E_BASE_URL`, Drone).
  - Sesiones por ambiente en `.auth/<nombre>/`: cambiar de local a pruebas no pisa las sesiones ni repite los logins.
  - El global-setup imprime `[e2e] ambiente: … → <url>`.
- **Plantilla e2e**: scripts `test:pruebas` y `test:lectura:pruebas`; `E2E_BASE_URL_PRUEBAS` en `.env.e2e.example`; README con "Local o pruebas sin editar `.env.e2e`".
- **`pruebas-funcionales-oas`**:
  - Ambientes con `E2E_AMBIENTE`. Antes de correr contra lo desplegado, verificar qué versión está desplegada (bundle del MF, `release/*`, Drone) y correr como control lo que aún no esté.
  - Lo ya comprobado contra lo desplegado: rutas profundas, CORS y bloqueo de escrituras por el gateway.
  - Tablas que cambian con un filtro (esperar la respuesta nueva y sus filas) y menús por rol y estado (buscar la fila por opción, no la primera).
  - Gestor documental: 400 `invalid pdf file` con base64 de menos de 1000 caracteres. Imagen de prueba incompresible y de tamaño reconocible en el PDF.
  - Documentos generados por el MID validados en `@lectura`, capturando el GET. Un 500 genérico suele ser un dato incompleto de la semilla.

## 1.8.0 · 2026-10-29

Lo aprendido en los escenarios de escritura de Programación de `plan_anual_auditoria_mf` (udistrital/sisifo_documentacion#939, etapa 2).

- **Plantilla e2e, `core/`** (idéntico al de la implementación de referencia):
  - Fixture `limpieza`: `limpieza.registrar(descripción, fn)` corre al final del escenario aunque falle, en orden inverso, deja en el reporte lo limpiado y falla si algo no se pudo limpiar.
  - Fixture `comoRol(rol)`: abre una página con la sesión de otro rol, para que un ciclo entre roles (aprobaciones) sea un solo escenario. Renueva la sesión del otro rol si quedó inactiva.
  - Fixture `bloquearEscrituras`, extraído: lo comparten los escenarios `@lectura` y `comoRol`.
  - **Seguro de escritura** en `core/config.ts`: los `@escritura` solo corren con `--grep @escritura` (`npm run test:escritura`) o `E2E_ESCRITURA=1`. Antes, `npm test` los corría y escribía en el ambiente compartido.
- **Plantilla e2e, `pages/`**:
  - Nuevo `alertas.ts` (`resolverAlertas`): confirma preguntas, espera las alertas de carga, falla con el texto si es un error, vuelve a leer si la aplicación reemplaza la alerta y, con `hasta`, sigue avisos encadenados.
  - `shell.page.ts` detecta una alerta de error de SweetAlert2 v11 antes de usar el menú. La clase `swal2-icon-error` está en el popup, no en un hijo, y la detección anterior nunca encontraba nada.
  - `package.json`: script `test:escritura`. README: el seguro de escritura.
- **`pruebas-funcionales-oas`**:
  - Patrón `@escritura`: datos dedicados, pre-limpieza solo de lo propio (marcador o misma cuenta), `limpieza.registrar` al crear, token de respaldo para limpiar aunque se cierre la sesión, verificación por API tras cada corrida y de a uno.
  - Ciclos entre roles con `comoRol` y un helper `tests/<modulo>/ciclo.ts`.
  - Trampas: `aria-hidden` en el `<main>` del root tras `MatDialog` y SweetAlert2 (locators por CSS en el page object), contenido que llega tarde (esperar lo que se verifica, no el primer elemento estático) y detalles de Material.
  - **Clasificar cada falla** (red local, ambiente, test, aplicación) y **validar un hallazgo antes de reportarlo**: reproducirlo fuera del escenario y clasificarlo como defecto real, error del test o no concluyente.
  - WSL con VPN: `ERR_NETWORK_CHANGED` en ráfagas con `networkingMode=mirrored` y GlobalProtect; se resuelve con NAT y se diagnostica con `ip -timestamp monitor`. Además: corridas largas en segundo plano y no reintentar los 5xx.
  - El informe agrega una sección de hallazgos clasificados.
- **Guardianes (`skill-guard`, contratos R4 y R14 nueva, 11 casos nuevos: 104/104)**:
  - Leer o usar un archivo de `e2e/.auth/` (sesiones con tokens) pide confirmación; escribirlo con las herramientas de edición se bloquea. Borrarlo por terminal, para forzar un login nuevo, sigue permitido.
  - Editar `<MF>/e2e/core/` pide confirmación y recuerda que el núcleo debe quedar idéntico a la plantilla.
  - Correr Playwright pidiendo `@escritura` pide confirmación: escribe en un ambiente compartido.

## 1.7.1 · 2026-10-28

- Plantilla e2e (`plantillas/e2e/core/`) y `pruebas-funcionales-oas`: la sesión de los usuarios de prueba se cuida sola. Corrige la falla en que una sesión guardada vigente por fecha era rechazada por el core-mf (cierre por 15 min de inactividad o desde WSO2) y llevaba a "Petición Inválida".
  - `core/sesion.ts`: reutiliza la sesión solo si pasaría las reglas del core-mf (`expires_at` y `core_last_activity`, con margen).
  - `core/login.mjs`: el login corre en un proceso de Node aparte, sin traza ni `storageState` del proyecto. Con credenciales rechazadas no reintenta; con una falla transitoria reintenta una vez.
  - `core/fixtures.ts` (`vigilarSesion`): si la página navega a WSO2 a mitad de corrida, falla rápido, renueva la sesión y reintenta el escenario una vez (`retries: 1`, condicionado a la marca `.auth/<rol>.renovada`; una falla real no se repite). Cada escenario que pasa guarda el estado para que la sesión siga fresca.
  - Validado en `plan_anual_auditoria_mf` con sesiones viejas, logout real a mitad de corrida y usuario inexistente.

## 1.7.0 · 2026-10-27

Marco de pruebas E2E validado en `plan_anual_auditoria_mf` (udistrital/sisifo_documentacion#939).

- Nueva plantilla `plantillas/e2e/`: carpeta `e2e/` autocontenida para cualquier MF.
  - `package.json` propio (solo `@playwright/test` 1.64.1 y TypeScript, con npm) y `tsconfig.json`.
  - `playwright.config.ts` con `ROLES`, `.env.e2e.example`, `README.md` para el equipo y funcionamiento.
  - `core/` genérico: un proyecto por rol con `grep @<rol>`, que omite los roles sin usuario; login WSO2 real (botón "Iniciar Sesión", `#usernameUserInput`, `#password`) que reutiliza la sesión vigente; parche CORS del core-mf y overlay del dev-server; fixtures con **bloqueo automático de escrituras en `@lectura`**, errores de la página y `simularGet` para `@simulado`; clase base del Page Object Model.
  - `pages/shell.page.ts` (menú del root) y un escenario semilla por rol.
- `pruebas-funcionales-oas` reescrita sobre esa estructura.
  - Instalación desde la plantilla, con ajustes del MF: `.gitignore` con `!/e2e/package-lock.json`, y exclusión en Jest y `tsconfig`.
  - Exploración antes de fijar selectores, page objects y `test.step` con lenguaje de negocio.
  - `@simulado`.
  - Cómo verlo en vivo (`--ui`, `--headed`, WSL con `guiApplications`, `--ui-port`), dónde quedan reporte y trazas, y el cuidado al compartirlos (contienen la sesión).
  - Borrador de Drone con `cd e2e && npm ci && npm run test:lectura`.
  - Corrige la plantilla de login anterior, que no coincidía con el login real, y el error por el que cada escenario corría con todos los roles.
- `planificar-issue`: la planificación incluye las pruebas e2e.
  - Fase 1: busca los escenarios y page objects que usan las pantallas que cambia la issue.
  - Fase 3: sección **Pruebas E2E** en la especificación (escenarios nuevos y existentes a ajustar, datos, crear `e2e/`).
  - Fase 4: tarea de escenarios.
  - Cierre: todos los escenarios del módulo en verde.
- `AGENTS.md` §8: estructura `e2e/` desde la plantilla; las e2e "todavía no van en CI: pendiente de autorización" (antes decía que dependían del login institucional); planificar escenarios nuevos y afectados; `e2e/.env.e2e`.
- `contexto-proyecto.py`: el aviso tras un pull detecta `e2e/playwright.config.*` y los módulos en `e2e/tests/<modulo>/` y sugiere `cd e2e && npx playwright test --grep …`. Con la estructura nueva, antes nunca se disparaba. Contrato actualizado.
- `code-review-oas`: revisa page objects y escenarios afectados, selectores fuera de page objects, `waitForTimeout`, escrituras sin `@escritura`, cambios en `e2e/core/` y credenciales en el diff.
- Casos E07d (escribir `e2e/.env.e2e` → bloquear) y E07e (`e2e/.env.e2e.example` → permitir).
- README: sección de pruebas funcionales actualizada.

## 1.6.1 · 2026-10-26

- `instalar.sh`: avisa si el plugin instalado en Claude Code está atrás de la versión del repo y recuerda activar la actualización automática del marketplace `oas-udistrital` (Claude Code la trae apagada para marketplaces de terceros).
- README: cómo activar la actualización automática, y que las reglas (`AGENTS.md`) y los hooks de git son copias que sólo se actualizan volviendo a correr `instalar.sh`.

## 1.6.0 · 2026-10-26

- `pruebas-funcionales-oas`: login automático por rol en `e2e/global-setup.ts` con usuarios de prueba dedicados desde variables de entorno (`.env.e2e` local, no versionado, con `.env.e2e.example` versionado; secrets en Drone). Convención común a todos los MF: `E2E_BASE_URL`, `E2E_<ROL>_USER`, `E2E_<ROL>_PASS`. La IA nunca lee ni muestra los valores; el setup no graba traza ni video (grabarían la contraseña) y no reintenta logins fallidos (bloqueo de cuenta en WSO2). El login manual queda como alternativa.
- Escenarios etiquetados `@lectura` / `@escritura`: en el ambiente de pruebas compartido sólo `@lectura`, salvo aprobación y limpieza.
- Paso 8: ejecución contra el ambiente de pruebas desplegado para funcionamiento (`e2e:pruebas`), guía `e2e/README.md` para quien no desarrolla, y borrador del paso `e2e_pruebas` para Drone (imagen de Playwright, secrets por rol, sólo con autorización).
- Casos E07b (escribir `.env.e2e` → bloquear) y E07c (`.env.e2e.example` → permitir).

## 1.5.0 · 2026-10-26

- Pruebas funcionales con varias personas en el mismo módulo (`pruebas-funcionales-oas`, sección "Trabajo en equipo en el mismo módulo"; `AGENTS.md` §8): plan propio por funcionalidad; `e2e/fixtures.ts` compartido (quien lo cambia corre todas las e2e); quien cambia la interfaz actualiza en el mismo PR los escenarios que la usan; antes del PR se corren todos los escenarios del módulo (`--grep @<modulo>`); si falla el escenario de otra persona por su cambio, se le pasa la traza y decide el autor; nombres de rol comunes y sesiones propias. La etiqueta `@<modulo>` es el nombre de la carpeta en `src/app/modules/`.
- Aviso de `contexto-proyecto`: si llegan cambios de otras personas a módulos de un MF con Playwright, sugiere correr sus escenarios (`--grep "@<modulo>"`), sin ejecutarlos.
- `code-review-oas`: revisa que los cambios de interfaz actualicen los escenarios e2e afectados y que los flujos nuevos traigan escenario.
- La evidencia de pruebas en el PR pasa a ser una **recomendación** (`commit-oas` la propone; `code-review-oas` la sugiere sin exigirla). Las pruebas unitarias del `pre-commit` quedan como herramienta de uso local.

## 1.4.1 · 2026-10-26

- Recordatorio `[reglas-udistrital]`: la suite completa va en `/seguridad-oas` y los tests que rompe un cambio son de quien lo hace; `/release-oas` para releases; en MF, `/pruebas-funcionales-oas` antes de cerrar issues con interfaz.
- `commit-oas`: texto del PR con sección **Pruebas** (resultado real de la suite, preexistentes, specs agregados o ajustados, pruebas funcionales). Mientras el pipeline no ejecute las pruebas, es la evidencia del PR; `code-review-oas` la exige como ajuste requerido.
- Caso G20 (escape `OAS_PRUEBAS_OMITIR` desde la IA → bloquear) y contratos A1, A2 y R12 actualizados.

## 1.4.0 · 2026-10-26

- Pruebas compartidas (`AGENTS.md` §8): quien cambia un contrato arregla los tests que rompe; suite completa antes del PR; nunca borrar, saltar ni debilitar un test ajeno; comportamiento nuevo con su test; specs nuevos por caso de uso con datos en `test/fixtures/<modulo>.ts`.
- `git-hooks/oas_pruebas.py`: corre las pruebas relacionadas con los archivos cambiados (Jest con `--findRelatedTests` desde `scripts.test`; `go test` de los paquetes tocados; `ng test` se omite con aviso). Salida 0 pasan, 1 fallan, 2 no se pudo evaluar.
  - `pre-commit`: bloquea si fallan las relacionadas con lo que está en stage; si la suite no arranca, falta `node_modules` o se agota el tiempo, sólo avisa. Escape para personas `OAS_PRUEBAS_OMITIR=1` (bloqueado para la IA en `git-guard`). Nuevos casos en `test_git_hooks.sh`.
  - Aviso de `contexto-proyecto` tras traer commits de otras personas con código: indica correr las relacionadas con lo que llegó y reportar qué falla y de qué autor, sin corregir código ajeno.
- Nueva skill `pruebas-funcionales-oas` sobre la skill oficial `playwright-cli`: Playwright en el repo del MF (`e2e/`, planes versionados, un escenario por archivo etiquetado por módulo), stack local root/MF/MID/CRUD, sesión OIDC por rol guardada tras el login manual (sin credenciales; `.auth/` ignorado), datos marcados y limpiados, evidencias en `.claude/docs/pruebas/` para `doc-issue-oas` y `seguridad-oas`.
- `mid-oas`, `crud-oas`: reglas de equipo para specs y suite completa en la verificación. `seguridad-oas`: suite completa separando lo introducido de lo preexistente. `code-review-oas`: capa 4.6 de pruebas. `planificar-issue`: cada tarea indica su spec y el cierre incluye pruebas funcionales. `release-oas` y `doc-issue-oas`: usan las e2e y su informe.

## 1.3.0 · 2026-10-26

- Precedencia explícita en las skills: manda `udistrital/lineamientos_oas`; la guía del proyecto `udistrital/sisifo_documentacion` (`docs/backend/backend_guide.md`, `utils/sonar`) sólo tapa huecos. Lo que la contradice no se aplica (rama `fix/`, ramas desde `release/*`, `master` sin tag, `X.Y.Z.prod`, plural obligatorio, `DELETE` `204` sin envoltura, paginación `pagina`/`limite`).
- Nueva skill `release-oas`: checklist de release según el lineamiento de despliegues (versión SemVer, `release/X.Y.Z`, Swagger y su conversión a OpenAPI 2.0 para el registro en WSO2, pasos y responsables por ambiente, pruebas, BD), plan de rollback con N y N−1, tag en `master` y limpieza. No despliega ni publica.
- `endpoint-oas`: `409` por conflicto con el estado actual, `202` para tareas asíncronas, `Location` opcional en `201`, aviso de registro en WSO2 con OpenAPI 2.0 para endpoints nuevos.
- `mid-oas`: timeouts en las llamadas a otras APIs, reintentos acotados sólo en lecturas o en operaciones idempotentes, idempotencia en escrituras repetibles y logs con identificador de petición, servicio dependiente y duración.
- `crud-oas`: evidencia con `explain("executionStats")` para índices nuevos y agregaciones costosas.
- `seguridad-oas`: análisis con el SonarQube local de `utils/sonar` (sólo con confirmación y servidor en `127.0.0.1`), exclusiones de `dist`/`coverage`, reporte de cobertura (`lcov.reportPaths`), `.scannerwork/` en `.gitignore` y exportación de issues y hotspots.
- `commit-oas`: aclara que las guías del proyecto no cambian las reglas de ramas, etiquetas y tags.

## 1.2.0 · 2026-10-12

- Nueva skill `code-review-oas`: revisa el PR de un compañero sin descargar sus cambios al repo local (todo con `gh`; sin checkout, fetch, pull ni stash).
  - Entiende la implementación de punta a punta (flujos, contratos con el backend, código eliminado, equivalencia en refactors, variantes paralelas) y la valida contra los repos de los que depende: si un repo involucrado no está local lo clona, y si no tiene contexto lo genera con el agente `contexto-proyecto`. Busca PRs hermanos de la misma issue en otros repos.
  - Mide el PR contra la issue y sus criterios de aceptación (y la especificación si existe en la carpeta local), las reglas de `endpoint-oas`, `crud-oas` y `mid-oas` en modo revisar, el checklist de `seguridad-oas` sobre el diff del PR, las reglas de ramas y commits de `commit-oas`, la disciplina de `AGENTS.md` y las reglas clave del repo.
  - Tono de compañeros: reconoce lo bueno, sólo los bugs con escenario concreto piden ajustes, los detalles de forma se agrupan y son opcionales. Verifica cada hallazgo antes de reportarlo y soporta re-revisión.
  - Nada llega al comentario sin comprobar: filtro de precedentes (diseño ya aprobado en variantes o PRs anteriores), explicaciones del autor y alcance real del escenario; verificación independiente con un subagente que intenta refutar cada observación; repaso frase por frase con evidencia `archivo:línea`. Lo descartado queda en el informe con su motivo.
  - Los comentarios se redactan con el estilo de `doc-issue-oas` calibrado con los comentarios previos del usuario, sin tono de IA.
  - El informe es local (`.claude/docs/revisiones/pr-<n>.md`) con comentarios listos para copiar; nunca publica en GitHub.

## 1.1.0 · 2026-10-09

- Agente `contexto-proyecto`: el contexto se organiza por **dominios funcionales comunes entre repos** (MF, MID y CRUD con los mismos nombres y números; adopta la numeración de un repo hermano que ya tenga contexto), con documentos transversales según el tipo de repo, plantilla fija por dominio con "En otros repos" (enlaces reales MF → MID → CRUD) y "Trampas", tablas generadas por script entre marcadores, índice orientado a tareas y límites de tamaño.
- Nuevo MODO `reorganizar` para llevar un contexto existente a esa estructura sin perder contenido.
- Nuevo `scripts/verificar_contexto.py`: tamaños, enlaces (también entre repos), índice completo, bloques generados y secretos; el agente debe dejarlo en verde.

## 1.0.2 · 2026-10-09

- `instalar.sh --migrar-desde-manual`: deja sustitutos vacíos (`oas-shim`) en `~/.claude/scripts` para las sesiones de Claude Code abiertas antes de migrar, que siguen llamando a los hooks anteriores (sin ellos, el hook fallaba y podía bloquear la sesión). Los sustitutos no cuentan como instalación manual en ejecuciones posteriores.

## 1.0.1 · 2026-10-09

- Guardián (R13): el aviso de cerrar con `documentar-cambios` sólo cuenta commits hechos en repos udistrital. El repo de cada commit se determina por el directorio donde se ejecutó el comando, sus `cd` y `git -C`. Antes, un commit en un repo ajeno disparaba el aviso si la sesión estaba abierta en la carpeta udistrital.
- Casos F06–F08 en `spec/casos.json`; el ejecutor de casos acepta el directorio de cada comando de la sesión.

## 1.0.0 · 2026-10-09

Primera versión compartible.

- Plugin `oas` para Claude Code con marketplace `oas-udistrital`.
- Skills: `planificar-issue` (spec-driven: especificación + plan aprobados por el usuario, ejecución tarea por tarea orquestando las demás skills), `commit-oas`, `endpoint-oas`, `crud-oas`, `mid-oas`, `seguridad-oas`, `documentar-cambios`, `doc-issue-oas`.
- Agente `contexto-proyecto` (modos generar, actualizar, documentar) y aviso automático al faltar contexto o traer cambios de otros autores.
- Guardianes: especificación aprobada antes del código (aprobación validada contra la respuesta del usuario), skill de dominio por tipo de repo, rutas con `endpoint-oas`, commits con `commit-oas` + `seguridad-oas`, escrituras por terminal analizadas, protección de `.env`/lockfiles/configuración, `git-guard` (push/PR, `--no-verify`, atribución a IA en el mensaje).
- Hooks de git universales (`pre-commit`, `commit-msg`): rama GitFlow, etiqueta OAS, atribución a IA y secretos; encadenan el hook propio del repo.
- `AGENTS.md` como fuente única de reglas; `PORTAR.md`, `spec/contratos.md` y `spec/casos.json` para portar a otras IAs.
- `instalar.sh` (verificación, migración desde instalación manual, pruebas) y `desinstalar.sh`.
