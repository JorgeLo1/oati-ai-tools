---
name: pruebas-funcionales-oas
description: >-
  Pruebas funcionales y e2e de los MF udistrital (Angular + single-spa) con Playwright, TypeScript y Page Object Model, sobre la skill playwright-cli — instala en el MF la carpeta e2e/ desde la plantilla del plugin (login OIDC/WSO2 por rol, bloqueo de escrituras en @lectura), levanta el stack local, usa usuarios de prueba de e2e/.env.e2e sin leer sus valores, convierte los criterios de aceptación en planes y escenarios etiquetados por módulo, rol y @lectura/@escritura, actualiza los escenarios de pantallas que cambiaron, corre y repara los specs y deja evidencias para doc-issue-oas. Úsala cuando el usuario diga "/pruebas-funcionales-oas", "prueba el flujo", "pruebas funcionales", "pruebas e2e", "valida en el navegador", "genera los tests de Playwright", "toma las capturas de la issue", o al cerrar una issue con interfaz.
---

# Pruebas funcionales OAS (Playwright en los MF)

La mecánica de Playwright (snapshot, refs, generación de código, plan → generar → reparar, depuración con `--debug=cli`) es de la skill **`playwright-cli`**: cárgala y sigue su `references/test-generation.md` y `references/playwright-tests.md`. Esta skill agrega lo propio de los MF udistrital: la estructura `e2e/`, el stack local, el login institucional, los datos y las evidencias.

- Plantilla del marco: `${CLAUDE_PLUGIN_ROOT}/plantillas/e2e/`.
- Implementación de referencia: `plan_anual_auditoria_mf/e2e/` (SISIFO, udistrital/sisifo_documentacion#939).
- Reglas de equipo para pruebas en módulos compartidos: `AGENTS.md` §8.

## Paso 0 — Alcance y prerrequisitos

1. Issue y especificación (`<UDISTRITAL>/.claude/specs/<repo>-<n>.md`): de su sección **Pruebas E2E** y de la tabla "Criterios de aceptación → verificación" salen los escenarios nuevos y los existentes que hay que ajustar. Sin especificación, pide los criterios al usuario.
2. MF afectados (por la especificación o el diff) y su módulo: la etiqueta `@<modulo>` y la carpeta `e2e/tests/<modulo>/` usan el **nombre de la carpeta** del módulo en `src/app/modules/` (p. ej. `@plan-mejoramiento`), para que el aviso tras un pull sugiera los escenarios correctos. Los recorridos transversales (menú, login) van en `@navegacion`.
3. Escenarios existentes afectados: si el MF ya tiene `e2e/`, busca los que usan las pantallas o textos que cambian (`grep -rn "<texto o nombre accesible>" e2e/pages e2e/tests`) o, si el cambio ya está hecho, lanza el agente `impacto-e2e` (`ORIGEN: propio`). Se actualizan en el mismo PR.
4. Herramienta: `playwright-cli --version`. Si no está: `npm install -g @playwright/cli@latest` (con confirmación).
5. Usuarios de prueba: comprueba que `e2e/.env.e2e` tenga los roles que necesitan los escenarios, **solo los nombres**: `grep -oE '^E2E_[A-Z_]+=' e2e/.env.e2e`. Si falta un rol, usa el login manual del Paso 3.

## Paso 1 — `e2e/` en el MF (solo la primera vez)

Si el MF no tiene `e2e/playwright.config.ts`, propón (con confirmación y en la rama de la issue, como una tarea más del plan) copiar la plantilla:

```bash
cp -r "${CLAUDE_PLUGIN_ROOT}/plantillas/e2e" <repo>/e2e
cd <repo>/e2e && npm install && npx playwright install chromium   # genera e2e/package-lock.json (se versiona)
```

Estructura resultante:

```
e2e/
  package.json · package-lock.json · tsconfig.json   # autocontenido: solo @playwright/test y TypeScript (npm)
  playwright.config.ts      # ROLES del proyecto y opciones de ejecución
  .env.e2e.example          # nombres de las variables (versionado)
  README.md                 # guía para el equipo y para funcionamiento
  core/                     # genérico, NO se modifica por proyecto (mejoras → plantilla del plugin)
    config.ts               # lee .env.e2e, roles con usuario, un proyecto por rol con grep @<rol>; seguro de escritura (@escritura solo con --grep @escritura o E2E_ESCRITURA=1)
    global-setup.ts         # sesión por rol al inicio: reutiliza si el core-mf la aceptaría, si no login nuevo
    sesion.ts               # reglas de la sesión (vencimiento, inactividad) y renovación
    login.mjs               # login WSO2 en un proceso de Node aparte (sin traza ni config de proyecto)
    navegador.ts            # CORS del core-mf de CloudFront y overlay del dev-server
    fixtures.ts             # test extendido: vigilancia de la sesión, bloqueo de escrituras en @lectura, errores, simularGet, limpieza (al final aunque falle) y comoRol (sesión de otro rol en el mismo escenario)
    base.page.ts            # clase base del POM (rutas, alertas SweetAlert, ancho de pantalla)
  pages/                    # page objects del proyecto (incluidos: shell.page.ts = menú del root; alertas.ts = resolverAlertas para flujos que escriben)
  specs/<funcionalidad>.plan.md   # planes de prueba (versionados)
  tests/<modulo>/<escenario>.spec.ts   # un escenario por archivo
  .env.e2e · .auth/ · playwright-report/ · test-results/ · node_modules/   # NUNCA se versionan
```

Ajustes al copiar:

- `package.json`: `name` = `<repo>-e2e`. `README.md` y `specs/navegacion.plan.md`: reemplaza los marcadores `<…>`.
- `playwright.config.ts`: `ROLES` con los roles reales del MF (servicio de roles, `environment`), en minúsculas con `-`. No los inventes.
- `.env.e2e.example`: un par `E2E_<ROL>_USER` / `E2E_<ROL>_PASS` por rol. **Convención común a todos los MF**, en el `.env.e2e` local y en los secrets de Drone: `<ROL>` es el proyecto en mayúsculas con `_` (`jefe-dependencia` ↔ `E2E_JEFE_DEPENDENCIA_*`). La variable dice el rol **real** de la cuenta, no el que se esperaba.
- `.gitignore` del MF:
  ```
  !/e2e/package-lock.json        # si la raíz ignora package-lock.json
  /e2e/.env.e2e
  /e2e/.auth/
  /e2e/node_modules/
  /e2e/playwright-report/
  /e2e/test-results/
  /e2e/blob-report/
  .playwright-cli/
  ```
- Que el MF no tome `e2e/`: `testPathIgnorePatterns: ['/node_modules/', '<rootDir>/e2e/']` en `jest.config.ts` (o `exclude` en Karma) y `"exclude": ["node_modules", "e2e"]` en el `tsconfig.json` raíz. Verifica `sonar.sources`, `lintFilePatterns` y `tsconfig.app.json`: si ya se limitan a `src/`, no hace falta tocarlos.
- El `.env.e2e` lo crea y llena **el usuario** (los guardianes no dejan a la IA escribirlo). Si ya tenía las variables en otra ruta (p. ej. `.claude/.env`), dale el comando para que él lo mueva y renombre.
- Verificación: `npx tsc --noEmit` en `e2e/`, `npx playwright test --list` (solo proyectos de roles con usuario), build del MF y que Jest no liste nada de `e2e/`.

## Paso 2 — Stack local

Los MF se prueban dentro del **root** (`auditoria_plan_mejoramiento_root_mf` en SISIFO, puerto `4200`), que carga los MF locales según `parcels` de su `environment` y el `core-mf` remoto.

1. Lee los puertos reales en el `environment.ts` del root y en los `package.json` de los MF.
2. Comprueba qué está arriba (`curl -s -o /dev/null -w '%{http_code}' <url>`). Lo que falte, pídeselo al usuario o levántalo en segundo plano con su confirmación (`pnpm start` en cada repo, con el Node del repo).
3. Revisa a qué APIs apunta el `environment.ts` local del MF. Si apunta a `localhost` y no hay CRUD/MID locales, el usuario decide: levantarlos o apuntar a las APIs de pruebas (VPN). Un cambio local del `environment` **no entra en ningún commit**. Si apunta a pruebas compartido, aplica la regla de datos del Paso 5.

**Receta contra el CRUD de la intranet (VPN), validada en SISIFO #971.** Los escenarios con mocks y esperas (`page.route`, `waitForResponse`) y los helpers de API asumen las rutas del gateway (`…/plan_anual_auditoria_mid/v1/…`, `…/plan_anual_auditoria_crud/v1/…`), que en local no existen. Para correr MID y MF locales sin tocar el ambiente desplegado:
- MID local sin editar su `.env`: `PORT=8081 PLAN_AUDITORIA_CRUD_SERVICE=https://pruebasapi.intranetoas.udistrital.edu.co/plan_anual_auditoria_crud/ npx nest start` (Node del repo).
- Un proxy de Node en el puerto `8082` (en el scratchpad, no en el repo) que quite el prefijo `/plan_anual_auditoria_mid/v1` hacia `127.0.0.1:8081`, reenvíe `/plan_anual_auditoria_crud/v1` al CRUD de la intranet (sin `/v1`) y responda CORS.
- `environment.ts` del MF (solo en la copia local; al terminar, `git checkout -- src/environments/environment.ts`): el MID y el CRUD apuntan a `http://localhost:8082/plan_anual_auditoria_mid/v1/` y `…/plan_anual_auditoria_crud/v1/`.
- Los helpers que llaman al CRUD directo (`foro-api.ts`, semillas, limpieza) leen `E2E_CRUD_URL` (por defecto `http://localhost:8080`): exportarla con la URL del proxy.
- Para ver qué rutas usó un escenario que pasó, corre con `--trace on` y cuenta las llamadas en `trace.zip` → `*.network`: el MID no registra las peticiones exitosas.

## Paso 3 — Sesión del login institucional (OIDC)

El login es OIDC implícito contra WSO2 (`autenticacion.portaloas.udistrital.edu.co`). El `core-mf` guarda `access_token`, `id_token`, `expires_at`, `menu` y `persona_id` en el `localStorage` del root.

**Login automático por rol (preferido)** — `core/login.mjs`, en un proceso de Node aparte (fuera de Playwright Test: ni traza ni el `storageState` del proyecto alcanzan al navegador donde se escribe la contraseña), con los usuarios de `E2E_<ROL>_USER/_PASS`: abre el root, pulsa **"Iniciar Sesión"**, llena `input[name=username], #usernameUserInput` y `input[name=password], #password`, envía, espera volver al root con las claves de sesión (`clavesSesion` en `playwright.config.ts`) y guarda `e2e/.auth/<rol>.json`.

**Ciclo de vida de la sesión** (todo en `core/`, sin intervención):
- El core-mf cierra la sesión al cargar si el token venció (`expires_at`) o si pasaron **15 min 30 s sin actividad** (`core_last_activity`, que solo se actualiza con teclado o mouse). El `global-setup` reutiliza la sesión guardada solo si pasaría esas dos reglas con margen; si no, login nuevo. Validar abriendo el root no sirve: el core-mf no renueva la actividad al cargar.
- Cada escenario que pasa guarda el estado del navegador (la app ya actualizó su actividad con los clics): la sesión sigue fresca para el siguiente.
- Si a mitad de corrida la página navega hacia WSO2 (logout o login, aunque sea solo una redirección `/oidc/logout`), el fixture `vigilarSesion` cierra la página (falla rápido), renueva la sesión con `login.mjs`, deja la marca `.auth/<rol>.renovada` y el escenario se reintenta **una vez** (`retries: 1` por proyecto). Sin la marca, el reintento falla de inmediato: una falla real nunca se repite. Las llamadas a las APIs por el gateway (mismo host) no cuentan: solo las navegaciones.

**Casos de login que ya se han visto:**
- **Rol sin `persona_id`** (p. ej. la cuenta `secretario` de SISIFO, sin tercero): el login se queda esperando y el proyecto de ese rol falla por timeout. No crees el tercero por tu cuenta: corre sin ese rol vaciando sus variables solo en ese comando (`E2E_SECRETARIO_USER= E2E_SECRETARIO_PASS= npx playwright test …`; el marco lo omite con «sin usuario de prueba») y avisa al usuario.
- **Cierre de sesión por inactividad en escenarios con `comoRol`**: mientras otro rol siembra datos, la página del rol principal queda inactiva y el core-mf avisa «Su sesión se cerrará…». El marco solo repite el escenario si el proyecto tiene reintentos: con `retries: 0` en `playwright.config.ts`, corre estos escenarios con `--retries=1`. Una falla que no fue de sesión no se repite.

Reglas:
1. **Los valores de `.env.e2e` nunca se leen, muestran ni copian** (ni en el chat, ni en logs, ni en el informe). Nunca los pases por `playwright-cli fill` ni los escribas en un spec.
2. Si WSO2 **rechaza las credenciales** (`authFailure`, salida 2 de `login.mjs`), **no se reintenta**: la cuenta se bloquea o pide captcha tras varios intentos. La corrida se detiene con el rol; pide al usuario revisar la contraseña o el estado de la cuenta. Solo una falla transitoria (red, tiempo agotado) se reintenta, una vez. No agregues reintentos de login en otro lugar.
3. Solo cuentas de prueba **dedicadas** del ambiente de pruebas, con el rol mínimo que necesita el escenario. Nunca cuentas personales ni de producción.
4. `e2e/.auth/*.json` contiene tokens: no lo leas completo, no lo pegues en el chat, no lo commitees (`git check-ignore e2e/.auth/<rol>.json e2e/.env.e2e`).
5. No alteres `menu`, roles ni tokens en `localStorage` para simular otro rol: eso no prueba la aplicación y salta el control de acceso. Cada rol, su usuario de prueba.
6. Si el login cambia en el core-mf o WSO2, ajusta `core/global-setup.ts` **en la plantilla del plugin** y en los MF que la usan.

**Login manual (alternativa)** — si no hay usuario de prueba para un rol, **el usuario** inicia sesión a mano y guarda la sesión; nunca escribas sus credenciales:
```bash
playwright-cli open --headed http://localhost:4200
# el usuario completa el login en la ventana; luego:
playwright-cli state-save e2e/.auth/<rol>.json
playwright-cli close
```
Con login manual no hay renovación automática: si el escenario termina en WSO2, el usuario repite el login manual.

## Paso 4 — Plan, page objects y escenarios

1. **Plan versionado** en `e2e/specs/<funcionalidad>.plan.md` (formato de `playwright-cli`, `references/test-generation.md` §1.4): contexto, **datos semilla**, y una sección por escenario con su rol, etiquetas, pasos y resultado esperado. Cubre camino feliz, validaciones, vacíos y **permisos por rol** (un rol que no debe ver o hacer algo).
2. **Explora antes de fijar selectores**: menú y pantallas reales por rol (snapshot de `playwright-cli` o un script de exploración en el scratchpad, con escrituras bloqueadas). Así salen las opciones, títulos y datos reales.
3. **Page objects** en `e2e/pages/<pantalla>.page.ts`, extendiendo `BasePage`: los locators y las acciones viven aquí, con nombres de negocio (`registro.abrirFicha()`). Los escenarios **no** usan selectores.
   - Locators por rol y nombre accesible (`getByRole`, `getByLabel`). Donde no haya nombre accesible, el selector CSS queda **dentro** del page object; si es frágil, propón `aria-label` o `data-testid` en el componente como cambio del MF, dentro del alcance aprobado.
   - Material: el `mat-select` vacío lo tapa su etiqueta (se hace clic en el `mat-form-field`); las opciones deshabilitadas (`--Seleccionar--`) no se eligen. El touch-target del paginador tapa su selector (clic en `.mat-mdc-paginator-touch-target`). La caja "Buscar…" de `ngx-mat-select-search` se reporta deshabilitada: escribe con el teclado.
   - **`aria-hidden` en el `<main>` del root**: cuando un `MatDialog` se cierra mientras hay una alerta SweetAlert2 abierta, el contenedor queda con `aria-hidden="true"` y `getByRole` deja de encontrar botones y filas de la pantalla. En esas pantallas, los locators van por CSS o por texto **dentro del page object**, con un comentario que lo explique. Repórtalo como hallazgo de accesibilidad (la corrección es abrir la alerta en `afterClosed()`).
   - **Alertas**: en los flujos que escriben usa `resolverAlertas` (`pages/alertas.ts`). Confirma las preguntas, espera las alertas de carga, falla con el texto si es un error, vuelve a leer si la aplicación reemplaza la alerta antes del clic y, con `hasta`, sigue avisos encadenados. En SweetAlert2 v11 la clase de error está en el popup (`.swal2-popup.swal2-icon-error`), no en un hijo.
   - **Contenido que llega tarde**: diálogos con pestañas o documentos (Ver Documentos, historiales) muestran primero lo fijo (botón "Regresar", pestañas obligatorias) y el resto cuando termina la descarga. Espera lo que vas a verificar (`expect.poll` sobre las pestañas, `waitForResponse` de la descarga), nunca el primer elemento estático: leer antes produce **falsos hallazgos**.
   - **Tablas que cambian con un filtro** (vigencia, tipo): la tabla anterior sigue en pantalla hasta que llega la respuesta nueva. El page object espera la respuesta del listado (`waitForResponse`) y después la cantidad de filas que trae, no "hay filas o el aviso de vacío".
   - **Menús que dependen del rol y del estado**: no tomes "la primera fila". Busca la fila cuya opción principal es la que necesita el escenario, en orden de preferencia y, si hace falta, en otras vigencias, con un mensaje claro si no hay dato.
4. **Escenarios** en `e2e/tests/<modulo>/<escenario>.spec.ts`, **uno por archivo**, importando `test` y `expect` de `../../core/fixtures`, con cabecera `// spec: e2e/specs/<funcionalidad>.plan.md` y etiquetas:
   ```ts
   test('<escenario>', { tag: ['@plan-mejoramiento', '@auditor', '@lectura'] }, async ({ page, escriturasBloqueadas }, testInfo) => {
     await test.step('<criterio en lenguaje de negocio>', async () => { … });
     expect(escriturasBloqueadas).toEqual([]);
   });
   ```
   - `test.step` con el texto del criterio: es lo que se lee en el modo UI y en el reporte.
   - Datos compartidos del módulo (vigencia, cómo abrir una entidad, opciones esperadas) en `e2e/tests/<modulo>/datos.ts`.
5. Nada de `waitForTimeout` ni `networkidle`: espera por lo observable (`toBeVisible`, `toHaveURL`, `expect.poll`, `page.waitForResponse`).
6. Generar con `playwright-cli` (seed → `--debug=cli` → `attach` → acciones → aserciones), de a un escenario: `tests/navegacion/menu.spec.ts` de la plantilla sirve de seed.

## Paso 5 — Datos de prueba

- Cada escenario lleva **`@lectura`** (solo consulta) o **`@escritura`** (crea, edita o cambia estados). En `@lectura`, `core/fixtures.ts` **aborta** cualquier `POST/PUT/PATCH/DELETE` fuera del root y lo adjunta al reporte (`escriturasBloqueadas`): una corrida de lectura nunca modifica el ambiente. Conviene un escenario que lo demuestre (intentar una escritura y verificar que se bloqueó y que el dato no cambió).
- En el ambiente de pruebas compartido (funcionamiento, Drone) corren solo los `@lectura`. Un `@escritura` corre contra el CRUD local, o en compartido solo con aprobación explícita del usuario para ese escenario y limpiando lo que crea. Contra producción, nunca.
- Lo que crea un `@escritura` lleva un marcador único (`E2E-<AAAAMMDD-HHmm>`) y se limpia al final (borrado lógico vía API en un fixture). Si no se puede limpiar, dilo en el informe.
- **Seguro de escritura**: `core/config.ts` excluye los `@escritura` salvo que se pidan con `--grep @escritura` (`npm run test:escritura`, o `npx playwright test <archivo> --grep @escritura`) o `E2E_ESCRITURA=1`. `npm test` nunca escribe. El guardián pide confirmación antes de correr escenarios de escritura.
- **Patrón `@escritura`** (referencia: `tests/programacion/` de `plan_anual_auditoria_mf`):
  1. **Datos dedicados**: una entidad o vigencia reservada para E2E. Si otra persona la ocupa, el escenario **falla sin tocarla**.
  2. **Pre-limpieza** al empezar: borra solo lo que es de E2E, por marcador o porque lo creó la misma cuenta y quedó sin marcador (corrida interrumpida). Lo ajeno no se toca.
  3. **`limpieza.registrar(descripción, fn)`** apenas se crea algo, con su `_id` (no al final). Corre aunque el escenario falle, en orden inverso, y queda en el reporte.
  4. **Token de la API de limpieza**: el de la página del rol (`localStorage.access_token`), guardando el último leído. Si el root cierra la sesión a mitad del escenario, la limpieza sigue funcionando (el token dura ~60 min).
  5. **Correos**: interceptados (responder OK y adjuntar el payload). Firma y gestor documental reales si el usuario lo decide.
  6. **Después de cada corrida, verifica por API** que no quedó nada activo (script de solo lectura) y reporta el resultado. Lo que no se pudo borrar (documentos en Nuxeo, registros sin borrado lógico) se informa.
  7. **De a un `@escritura` a la vez**: comparten datos. Si detienes una corrida a mitad, la limpieza no corre: verifica y limpia a mano (con confirmación).
- **Limpieza física de una vigencia de E2E (opcional, con confirmación explícita).** La limpieza de los escenarios es lógica (`activo:false`): con las corridas la vigencia dedicada se llena de registros inactivos, y escenarios que buscan su fila en una tabla paginada (p. ej. «Sin Titulo») dejan de encontrarla. Para vaciarla, `scripts/limpiar_vigencia_e2e.py` lanza `scripts/eliminar_auditorias_mongo.py` con la conexión tomada del `.env` del CRUD (nunca se imprime):
  1. **Simulación primero** (no modifica nada): `python3 scripts/limpiar_vigencia_e2e.py --vigencias <vigencia_id>`. Requiere `pymongo` en un venv del scratchpad.
  2. **Verifica el alcance en solo lectura**: que todas las auditorías hijas y los planes tengan esa `vigencia_id`, qué padres no llevan el marcador y qué datos activos de otros (semillas `SEMILLA-E2E`, regenerables con su spec) caerían. El script borra por vigencia sin distinguir marcador, y deja fuera lo que no cuelga de un padre de la vigencia (auditorías con `auditoria_padre_id` nulo) y las colecciones que no lista (p. ej. `hallazgo`).
  3. **Muestra los conteos y espera la confirmación del usuario**; luego `--ejecutar`, sin escenarios corriendo en esa vigencia. Si el sistema de permisos bloquea el borrado, no lo rodees: que lo corra el usuario.
  4. Vuelve a correr la simulación (debe dar 0) y lista lo que queda en otras vigencias. La vigencia de E2E de SISIFO es el año 2010 (`vigencia_id` 6619, base `auditoria`).
- **Ciclos entre roles** (aprobaciones): un solo escenario con un `test.step` por rol, usando `comoRol('<rol>')`, que abre otra página con la sesión de ese rol. Los pasos comunes (crear, enviar, aprobar, rechazar) van en un helper del módulo (`tests/<modulo>/ciclo.ts`) que reutilizan varios escenarios, con una página por rol.
- **`@simulado`**: para un estado de pantalla que no existe en los datos (p. ej. "sin calificaciones"), `simularGet('<patrón>', (data) => …)` reescribe el `Data` de la respuesta GET sin escribir en el backend. No prueba el backend: el escenario lo dice con la etiqueta.
- Los escenarios no dependen del orden ni de datos creados por otro. Los datos semilla (vigencia, entidad) van en el plan y se pueden cambiar por variable (`E2E_<DATO>`), con un mensaje claro si no existen.

## Paso 6 — Ejecutar, ver y reparar

Desde `e2e/` (con el stack arriba):

```bash
npm test                                   # todo, salvo @escritura
npx playwright test --grep @<modulo>       # antes del PR: TODOS los escenarios del módulo (sin @escritura)
npm run test:lectura                       # solo lectura
npm run test:escritura                     # solo con autorización, de a uno, verificando la limpieza
npx playwright test --ui                   # modo UI: escenario por escenario, pasos, Before/After, red
npx playwright test --headed               # el navegador haciendo el flujo
npx playwright test <archivo> --debug      # paso a paso
npm run report                             # reporte HTML de la última corrida
npm run test:pruebas                       # lo mismo contra el ambiente de pruebas desplegado (E2E_AMBIENTE=pruebas)
```

- **Ambientes sin editar `.env.e2e`**: `E2E_AMBIENTE=<nombre>` toma `E2E_BASE_URL_<NOMBRE>` (p. ej. `pruebas` → `E2E_BASE_URL_PRUEBAS`) y guarda las sesiones en `.auth/<nombre>/`; sin la variable se usa `E2E_BASE_URL` como siempre. Antepónla a cualquier comando (`E2E_AMBIENTE=pruebas npx playwright test --grep @<modulo>`). Al correr contra lo desplegado, verifica antes **qué versión está desplegada** (el `main.js` y los chunks del MF desde su CloudFront, las ramas `release/*` y el estado de Drone del commit) y corre solo lo que aplica; un escenario de un PR sin desplegar se corre como control y se reporta aparte.
- **WSL**: `--ui`, `--headed` y `--debug` necesitan la interfaz gráfica (`guiApplications=true` en `C:\Users\<usuario>\.wslconfig` + `wsl --shutdown`; `ls /tmp/.X11-unix/` muestra `X0`). Sin ella, `npx playwright test --ui-port=9323` y abrir `http://localhost:9323` en el navegador de Windows (se ven los pasos, no en vivo). No cambies el `.wslconfig` sin confirmación: reiniciar WSL apaga todo el stack.
- **Resultados**: consola (✓/✘), `e2e/playwright-report/` (pasos, capturas adjuntas, errores; solo la última corrida) y `e2e/test-results/` (traza `trace.zip` de los que fallan: `npx playwright show-trace …`).
- **Corridas largas** (ciclos con escritura, suite completa): en segundo plano, una a la vez, con `--reporter=line` a un archivo y un aviso por resultado. Antes de relanzar tras un reinicio, comprueba que el stack responde (`curl` a root y MF).
- Estable = la suite en verde **dos veces seguidas**, y una falla provocada sale con código distinto de 0.
- Fallos: flujo de reparación de `playwright-cli` (`references/test-generation.md` §3), de a uno. Para saber qué respondió la API, revisa la red de la traza (`trace.zip` → `*.network`, cuerpos en `resources/`).
- **Clasifica cada falla antes de tocar nada**:
  - **Red local**: `net::ERR_NETWORK_CHANGED`, `ERR_INTERNET_DISCONNECTED`. No repares la prueba: avisa al usuario. Registra los cambios de red mientras corre (`ip -timestamp monitor link address route`).
  - **Ambiente**: 502/503/504 del gateway, APIs lentas. No agregues reintentos que lo oculten; repite solo ese escenario y repórtalo si sigue.
  - **Test**: espera, locator o dato del propio escenario. Se corrige.
  - **Aplicación**: el MF no hace lo que dice el criterio.
- **Cambios de rutas del MID**: al renombrar rutas, busca en `e2e/` los mocks y filtros escritos con regex (`page.route(/\/ejecutor-dependencia\/…/)`, `waitForResponse`, constantes `GET_*`): con las barras escapadas el análisis de impacto no los detecta y el escenario falla por una ruta vieja. Revisa también los page objects.
- **Procesos y carpetas de la corrida**:
  - No uses `pkill -f "playwright test …"` desde la misma shell (el patrón coincide con tu propio comando y la mata, código 144): usa `pgrep -f "[p]laywright test …"` o mata por PID.
  - Una carpeta sin versionar dentro de `e2e/tests/` (capturas sueltas) rompe `playwright test --list`: sácala a otro lado.
  - Un `@escritura` puede fallar solo en la limpieza (timeout de 60 s del CRUD) aunque el cuerpo haya pasado: repite ese escenario y comprueba que no queden datos activos con el marcador `E2E-AAAAMMDD-*`.
- **Antes de reportar un hallazgo de la aplicación, valida que no es del test**:
  1. Revisa el código del MF, y del CRUD/MID si aplica.
  2. Reprodúcelo fuera del escenario: un escenario temporal `@lectura` con esperas largas (luego bórralo), o lecturas por API.
  3. Busca el mismo efecto en datos reales.
  4. Clasifícalo: defecto real, error del test o no concluyente.

  Un dato que llega tarde (sección del Paso 4) es la causa típica de un falso hallazgo.
- Si el MF no hace lo que dice el criterio (validado): **para y pregunta** si es un bug o si el criterio cambió (no ajustes el test para que pase). Las opciones típicas son: verificar por API y reportarlo, sacar el paso y reportarlo, o dejarlo en rojo.
- **WSL con VPN**: si aparece `net::ERR_NETWORK_CHANGED` en ráfagas (sobre todo en subidas o descargas de archivos), revisa `networkingMode` en `.wslconfig`. Con `mirrored` y una VPN como GlobalProtect, Hyper-V reconecta la NIC virtual de WSL cada pocos segundos (evento "Conexión NIC"), sin que Windows muestre nada. La solución es `networkingMode=NAT`; el cambio lo hace el usuario, porque reinicia WSL, apaga el stack y borra `/tmp`.
- Nunca `test.skip`/`test.fixme` sin decisión del usuario.

## Trabajo en equipo en el mismo módulo

| Situación | Qué se hace |
|---|---|
| Issue nueva en un módulo | Plan propio `e2e/specs/<funcionalidad>.plan.md` (no se edita el plan de otra funcionalidad) y escenarios en archivos propios con `@<modulo>`. Dos issues en paralelo no chocan |
| Tu cambio toca la interfaz (texto, botón, etiqueta, paso del flujo) | Busca en `e2e/pages` y `e2e/tests` lo que lo usa y actualízalo en el mismo PR. Casi siempre basta con el page object. Si el comportamiento cambió a propósito, dilo en el PR |
| Lo compartido: `core/` y `pages/` usados por varios módulos | Quien los cambia corre **todas** las e2e del MF. `core/` no se cambia por proyecto: la mejora va a la plantilla del plugin |
| Antes del PR | Corre **todos** los escenarios del módulo (`--grep @<modulo>`), no solo los tuyos. Lo que ya fallaba en la base se reporta aparte |
| Después de traer cambios de otra persona al módulo | El aviso de `contexto-proyecto` lanza el agente `impacto-e2e`, que cruza lo que llegó con `e2e/pages` y `e2e/tests` y dice qué quedó roto, con el comando `--grep @<modulo>` para comprobarlo. Correrlo es sugerencia, no obligación |
| Antes de cerrar tus propias tareas de interfaz | Agente `impacto-e2e` con `ORIGEN: propio` (lo lanza `/planificar-issue`): page objects y escenarios a ajustar en el mismo PR |
| Falla un escenario por el cambio de otra persona | No corrijas su interfaz ni su escenario por tu cuenta: pásale el escenario y la traza, y decide el autor |
| Roles | Los nombres de `ROLES` son los mismos para todo el equipo; cada persona tiene su `.env.e2e` y sus sesiones en `e2e/.auth/` |

## Paso 7 — Evidencias e informe

- En cada escenario que verifica un criterio, adjunta la captura: `await testInfo.attach('<criterio>', { body: await page.screenshot(), contentType: 'image/png' })`. Quedan en el reporte HTML.
- **Cuidado**: trazas, reporte y capturas contienen la sesión de la cuenta de prueba y datos reales del ambiente. Solo dentro del equipo; nunca en sitios abiertos ni en la issue pública sin revisar las capturas.
- Escribe el informe en el chat y en `.claude/docs/pruebas/<rama-sin-prefijo>.md` (local, no versionado):
  ```markdown
  # Pruebas funcionales — <repo> · <rama> · <AAAA-MM-DD>
  Stack: root <url> · MF <url> · APIs <local|pruebas> · Roles: <lista>

  | Criterio | Escenario (archivo) | Rol | Resultado | Evidencia |
  |---|---|---|---|---|

  ## Escenarios existentes ajustados
  ## Fallos y decisiones
  ## Datos creados y limpieza (o "solo lectura: 0 escrituras"; con @escritura, la verificación por API tras cada corrida)
  ## Hallazgos (clasificados: defecto real / error del test / no concluyente, con evidencia)
  ## Pendientes (sesión vencida, criterios no automatizables, por confirmar)
  ```
- Ese informe lo usan `/doc-issue-oas` (sección "Pruebas realizadas") y `/seguridad-oas` (ítem "Pruebas funcionales realizadas").

## Paso 8 — Funcionamiento y Drone (propuesta, pendiente de autorización)

Las mismas pruebas sirven para que funcionamiento verifique el sistema antes y después de un cambio, y para el pipeline cuando se autorice. Corren contra el **ambiente de pruebas desplegado**, solo `@lectura`.

- **Funcionamiento**: clona el MF, `cd e2e && npm ci && npx playwright install chromium`, crea `.env.e2e` con las cuentas que le entrega el responsable, y corre `npm run test:lectura:pruebas` (con `E2E_BASE_URL_PRUEBAS` en su `.env.e2e`). No necesita Angular ni levantar el stack. El `e2e/README.md` está escrito para quien no desarrolla.
- **Drone (no edites `.drone.yml` sin autorización)**: deja el borrador en el informe. Paso posterior al despliegue a pruebas (en SISIFO, `publish_s3_release` en `release/*`):
  ```yaml
  - name: e2e_pruebas
    image: mcr.microsoft.com/playwright:v<misma versión que @playwright/test>-noble
    environment:
      E2E_BASE_URL: <url del root en pruebas>
      E2E_<ROL>_USER:
        from_secret: e2e_<rol>_user
      E2E_<ROL>_PASS:
        from_secret: e2e_<rol>_pass
      # … un par de secrets por rol, con los mismos nombres en todos los MF
    commands:
      - cd e2e && npm ci && npm run test:lectura
    depends_on: [<paso que despliega a pruebas>]
  ```
  La solicitud debe decir: los secrets los registra Infraestructura (nunca valores en el `.drone.yml`); solo `@lectura`; si falla, el pipeline se detiene; el reporte HTML solo en almacenamiento restringido (contiene la sesión); alguien es responsable de rotar las contraseñas de las cuentas de prueba; validar antes el login y el CORS contra la URL desplegada y la caché de CloudFront tras el despliegue; y avisar a Seguridad que hay credenciales de prueba en el pipeline.

- **Contra lo desplegado, ya comprobado en SISIFO** (#940): las rutas profundas del root responden 200 (fallback del SPA); el CORS del core-mf y de los MF responde para el origen desplegado; el bloqueo de escrituras sigue funcionando porque las APIs van por el gateway de WSO2, un host distinto del root (confírmalo en el `environment` del build).
- **Gestor documental en semillas**: `document/uploadAnyFormat` responde 400 `invalid pdf file` a **cualquier** archivo cuyo base64 tenga menos de 1000 caracteres, sea del formato que sea. Para una imagen de prueba usa píxeles incompresibles y un tamaño poco común (p. ej. 37×23), que además permite reconocerla en un PDF generado (diccionario `/Subtype /Image` con `/Width` y `/Height`) sin confundirla con los logos de la plantilla.
- **Documentos generados por el MID** (preinformes, PDF): si el MF los pide con GET, se validan en `@lectura` capturando la respuesta (`waitForResponse`) y adjuntando el PDF al reporte. Un 500 genérico del MID suele ser un dato incompleto de la semilla (p. ej. un campo que el usuario llena en otro paso): compáralo con otras entidades antes de reportarlo.

## Pruebas de API sin interfaz

Para criterios que solo tocan el MID o el CRUD, prueba el endpoint local con `curl` (o el `request` de Playwright) desde lo que documenta el Swagger: status esperado, envoltura `{ Success, Status, Message, Data }`, caso vacío (`200` con `Data: []`), errores (`400`, `404`, `409`). Registra comando y respuesta resumida en el mismo informe, sin tokens ni datos personales.

No hagas commits: al terminar sugiere `/commit-oas` con los archivos de `e2e/` (planes, page objects, escenarios, `package-lock.json`) y los ajustes del MF (`.gitignore`, `jest.config.ts`, `tsconfig.json`). Nunca `e2e/.env.e2e`, `e2e/.auth/` ni un cambio local del `environment`.
