---
name: deuda-tecnica-oas
description: Revisa una pantalla, issue o diff de un MF/MID/CRUD udistrital pensando en el usuario final que la usará durante meses — listas sin tope (paginación, búsqueda, filtros), endpoints no medidos con volumen, cargas de archivos (formatos, tamaños, progreso, reintento), acciones que sólo sirven para algunos casos, estados vacío/cargando/error, doble envío, accesibilidad y pantallas recargadas. Entrega hallazgos con escenario, severidad, cuándo duele y tarea propuesta para la especificación de /planificar-issue; no implementa. Úsala cuando el usuario diga "/deuda-tecnica-oas", "qué deuda técnica tiene esto", "piensa como usuario final", "qué pasa con muchos datos", "revisa la experiencia de usuario", "qué le falta a esta pantalla", o al diseñar o cerrar una pantalla con listas, tablas o carga de archivos.
---

# Deuda técnica y de uso (OAS)

Piensa como **la persona que usará la pantalla durante meses**, no como quien la acaba de construir. Una pantalla que funciona con 3 datos de prueba puede romperse (o volverse inusable) con 300. Esta skill busca esos huecos **antes** de que los encuentre el usuario, los clasifica y los convierte en tareas.

**Revisa y reporta; no corrige por su cuenta.** Lo que el usuario apruebe entra como tareas de la especificación (`/planificar-issue`) y se implementa con las skills de dominio (`/mid-oas`, `/crud-oas`, `/endpoint-oas`, `/pruebas-funcionales-oas`). Lo que ya cubren otras skills se **delega** y no se redefine aquí (cada pregunta termina con «→ se verifica con…»).

Origen: en #980 (carga múltiple de evidencias) la tabla de evidencias se diseñó con 3 archivos de prueba; el usuario preguntó qué pasaba con 100 documentos, si el endpoint aguantaba y por qué «Ver» sólo servía para PDF. Esta skill hace esas preguntas **al diseñar y al cerrar**, no después.

## Paso 0 — Alcance y contexto

1. Define qué se revisa: una pantalla/componente, una issue (su especificación en `<UDISTRITAL>/.claude/specs/`) o el diff de la rama (`git diff <base>...HEAD`). `<UDISTRITAL>` = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/oas_config.py" udistrital`.
2. Lee `.claude/docs/` del repo del módulo: el documento de botones por rol/estado (en `plan_anual_auditoria_mf`, `09-ui-condiciones.md`) y la sección de deuda técnica del contexto (en el mismo repo, `00-arquitectura.md`). Para datos existentes lee el modelo del CRUD (`database/Diccionario.md` en `plan_anual_auditoria_crud`) antes de proponer campos o colecciones.
3. Identifica **quién** usa la pantalla (rol), **cuántas veces al día/mes** y **qué volumen** tendrá. Si no se sabe, pregúntalo (`AskUserQuestion`) o toma un supuesto explícito: «una acción acumula ~100 documentos en 3 meses». **Volumen realista = ese supuesto llevado a 12 meses.**
4. Mira la pantalla **en funcionamiento** si el stack local está arriba (`/pruebas-funcionales-oas`, Paso 2), **sin crear archivos en el repo** (crear un `.ts` de e2e es código y exige especificación aprobada): reutiliza un escenario `@simulado` del módulo si existe o, con `playwright-cli`, simula el volumen interceptando el GET de la lista (`route` con un cuerpo de N elementos y `MetaData.Count`; ver su `references/request-mocking.md`) y toma capturas con 1, 10 y 100+ elementos en el scratchpad. Si no se puede levantar el stack, revisa el código y marca la evidencia como «código, sin verificar en pantalla». Las capturas traen la sesión y datos reales del ambiente: no se pegan en una issue pública sin revisarlas. El escenario e2e con volumen, si hace falta, es una **tarea propuesta**.

## Skills de apoyo (opcionales, de terceros)

Si están instaladas, úsalas **para la categoría E (presentación y accesibilidad)** y cita sus hallazgos en la tabla; si no, aplica las preguntas de esta skill y menciónalo. No las instales sin que el usuario lo pida (`npx skills add <paquete> -g -y`) y léelas antes: son código de terceros.

| Skill | Paquete | Para qué | Cómo se usa aquí |
|---|---|---|---|
| `web-design-guidelines` | `vercel-labs/agent-skills@web-design-guidelines` | Revisa archivos de interfaz contra las Web Interface Guidelines (reglas fijadas en un commit, sin red) y devuelve hallazgos `archivo:línea` | Sobre el `.html`/`.css` de la pantalla; sus hallazgos de interfaz pasan a la tabla (categoría E) |
| `accessibility` | `addyosmani/web-quality-skills@accessibility` (MIT) | Auditoría WCAG 2.2 con Lighthouse/axe, árbol de accesibilidad y recorrido con teclado | Sólo con una página renderizada (stack local); una puntuación alta no equivale a conformidad: se complementa con el recorrido manual |

Lo que **no** cubren (queda en esta skill): volumen y rendimiento de listas y endpoints, archivos, estados vacío/error según el rol, reglas que sólo se hacen cumplir en la interfaz y la conversión a tareas. No hay una skill pública de calidad para paginación de tablas.

## Paso 1 — Preguntas por categoría

Cada pregunta es un hallazgo si la respuesta es «no», «no sé» o «no se probó».

### A. Volumen y rendimiento
- ¿La lista/tabla tiene **tope**? Si trae todo (`limit=0`, `findAll`, sin `limit/offset`) y crece con el uso → **paginar en el servidor** (`limit/offset`, orden estable `sortby=<campo de fecha>,_id`, total en `MetaData.Count`), no recortar en el cliente. `limit=0` es válido si el conjunto está acotado (lista `__in` de ids conocidos, catálogos); es hallazgo cuando crece con el uso.
- ¿Hay **búsqueda y filtros** para encontrar algo entre cientos, aplicados en el servidor? Si el filtro usa `__icontains` en un CRUD NestJS, el valor se convierte en `RegExp` sin escapar: el MF escapa lo que envía → se verifica con `/seguridad-oas` §3.
- ¿El endpoint se **midió con volumen real** y tiene índice para el filtro y el orden usados (`IXSCAN`, no `COLLSCAN`)? → ver «Cómo medir» y `/crud-oas` §1 (índices).
- ¿Cuántas peticiones dispara la pantalla al abrir? ¿Hay N+1 (una por fila)? ¿Los archivos/base64 se descargan sólo cuando el usuario los pide, nunca al listar? → `/mid-oas` §4.
- ¿Las acciones masivas (subir 10 archivos, aprobar 50 filas) son **secuenciales o con concurrencia limitada**, con progreso visible?
- ¿La lista larga se desplaza **dentro de su propia caja** (altura máxima) para no alargar toda la página?
- ¿Las **exportaciones e informes** (Excel/PDF) aguantan 1000 filas?
- ¿Hay **límites de body y de gateway**? Nest acepta 100 kB de JSON por defecto si no se configura; el base64 pesa ~33 % más; el gateway (WSO2) tiene timeout en operaciones largas.

### B. Archivos y documentos
- ¿Están definidos y validados **formatos, tamaño máximo y mínimo, cantidad y longitud del nombre**, en el cliente **y** en el servidor? ¿El mensaje dice cuál archivo falló y por qué?
- ¿Hay **progreso**, **continuación** y **reintento** sólo de lo fallido sin duplicar lo ya subido?
- ¿«Ver» funciona para **todos los formatos que el navegador puede mostrar** (PDF, imágenes) y los demás explican **por qué** no (tooltip visible, «use Descargar»)? Un botón deshabilitado sin razón es deuda.
- ¿Hay metadatos para **agrupar, ordenar y auditar** (quién, cuándo, en qué carga)? Los registros **anteriores** al campo nuevo se muestran como «sin dato» y no rompen la pantalla (aplica a cualquier campo nuevo, no sólo a archivos).
- ¿Qué pasa con el archivo si el registro falla (huérfanos en el gestor)? ¿Se informa?
- ¿Qué pasa si la **sesión expira** a mitad de una operación larga (el token dura ~60 min)? Debe quedar claro qué se guardó y qué falta.

### C. Estados de la interfaz
- **Cargando** (sin saltos de diseño), **vacío** (qué es esto y qué hacer ahora, según el rol), **vacío por filtro** («ninguna coincide» + «Limpiar»), **error** (mensaje útil + «Reintentar», sin perder lo que ya estaba en pantalla), **sin permiso** (qué rol puede hacerlo).
- ¿Cada acción da **confirmación** o resultado visible, y las destructivas piden confirmar?
- ¿Hay protección contra el **doble envío** (doble clic en Guardar/Subir duplica registros)? Botón deshabilitado mientras corre; la operación repetida no duplica (`/mid-oas` §5, idempotencia).
- ¿Se advierte al salir con una operación en curso (`beforeunload`/`canDeactivate`)?
- ¿Filtros, página y búsqueda **se conservan** al volver o recargar, o conviene reiniciarlos a propósito?

### D. Reglas de negocio y seguridad
- Ocultar un botón **no es control de acceso**: ¿el servidor hace cumplir el bloqueo, el rol y el estado? → `/seguridad-oas` §4. Si no, repórtalo al líder.
- **Edición simultánea y pantalla desactualizada**: si otro usuario bloqueó, cerró o editó el mismo registro, ¿se relee el estado antes de la acción irreversible y se avisa, o el último pisa sin aviso?
- ¿Los datos nuevos nacen con un valor por defecto coherente (p. ej. acciones nuevas frente a un bloqueo masivo)? Si es decisión de negocio, pregúntala.
- ¿Notifica por correo lo que el usuario espera, y no lo que sería ruido? ¿Los logs sirven para investigar un reclamo (usuario, rol, conteos) sin datos sensibles? → `/seguridad-oas` §6, `/mid-oas` §7.

### E. Presentación
- ¿La pantalla se ve **cargada**? Filtros, tabla, avisos y botones del mismo peso visual cansan: jerarquía (qué es lo principal), **una** barra de filtros, color de la app (`--md-primary-*`) sólo en acentos, íconos con tooltip donde el texto repite. Compárala con las **tablas y tarjetas de otros módulos** del mismo MF antes de inventar estilos.
- Responsive (celular), foco por teclado, `aria-label` en botones de ícono, contraste, zonas con scroll enfocables; tablas con encabezados `th`, orden anunciado y paginador en español.
- **Contenido largo** (nombres de archivo, textos) truncado con tooltip sin romper la tabla; **fechas** en hora local con formato es-CO (el CRUD guarda UTC).
- Textos en español claro para quien no es técnico: sin códigos internos, con la acción siguiente.
- Apóyate en las skills de la sección anterior si están instaladas.

### F. Pruebas y operación
- ¿Hay un escenario e2e **con volumen** (simulado con `page.route`, sin escribir) y otro de escritura real con limpieza? → `/pruebas-funcionales-oas`.
- ¿Se documentó lo que **no** se pudo probar o borrar (documentos de prueba en el gestor)?

## Cómo medir

1. **Primero en solo lectura y contra local**: tiempo y tamaño con `curl -s -o /dev/null -w '%{http_code} %{time_total}s %{size_download}B' '<CRUD local>/<recurso>?query=…&limit=0'`. El token, si hace falta, va en una variable y nunca se imprime.
2. **Índice**: `explain("executionStats")` de la consulta real en la base local (`/crud-oas` §1): `IXSCAN`, no `COLLSCAN`.
3. **Sembrar volumen** sólo en la base local por defecto. En el ambiente compartido, **sólo con autorización explícita del usuario** para esa medición, con marcador `E2E-<AAAAMMDD-HHmm>`, limpieza lógica y verificación por API (`/pruebas-funcionales-oas` Paso 5). Contra producción, nunca.
4. **Umbrales por defecto** (ajustables por el usuario) con el volumen de 12 meses: lista > 1 s o > 1 MB = Alta; > 300 ms o > 200 kB = Media.

## Paso 2 — Clasificar

| Severidad | Criterio |
|---|---|
| **Alta** | Se rompe o se vuelve inusable con el volumen de 12 meses (lista sin tope que crece, regla sólo en la interfaz sobre datos críticos, umbral de «Cómo medir» superado) |
| **Media** | Funciona pero cuesta: sin búsqueda/filtro, botón sin explicación, falta un estado de error/vacío, pantalla recargada |
| **Baja** | Pulido: textos, tooltips, orden, accesibilidad menor |

- **«Por medir»**: un endpoint sin medición entra con severidad **provisional** según su forma (sin tope y crece con el uso → Alta provisional) y su medición es la primera tarea. No se afirma «aguanta» ni «no aguanta» sin medir.
- Marca **cuándo duele** («ya», «en ~N meses», «sólo bajo ciertas condiciones») y si es **introducido por el cambio** o **preexistente** (igual que `/seguridad-oas`).

## Paso 3 — Salida

Escribe el informe en el chat y en `.claude/docs/deuda-tecnica/<rama-sin-prefijo>.md` del repo de la pantalla (crea la carpeta si no existe; local, no versionado; sin rama de feature, `<pantalla-slug>.md`):

```markdown
# Deuda técnica y de uso — <pantalla/issue> · <repo> · <AAAA-MM-DD>
Alcance: <pantalla | issue | diff> · Usuario: <rol> · Volumen supuesto: <p. ej. 100 documentos/acción en 3 meses, a 12 meses ~400>

## Resumen
<3 líneas: lo más grave y lo que ya está bien>

## Hallazgos
| # | Sev. | Cat. | Qué ve el usuario | Cuándo duele | Introducido / preexistente | Evidencia (captura, archivo:línea, medición o «código, sin verificar») | Tarea propuesta |
|---|---|---|---|---|---|---|---|

## Ya cubierto
<lo que sí se resolvió y cómo, para no repetirlo>

## Por medir
<endpoints y volúmenes; método de «Cómo medir»; qué necesita autorización>

## Decisiones del usuario
<preguntas con opciones y una recomendada>
```

Después:
1. Pregunta con `AskUserQuestion` (mencionando el nombre de la especificación si existe) qué hallazgos entran, con `multiSelect: true` para elegirlos y estas opciones: `Agregar al plan los hallazgos elegidos (Recomendado)` · `Dejar todo fuera de alcance` · `Ajustar`.
2. Entran al plan **sólo** hallazgos de la pantalla o flujo que toca la issue y que el usuario apruebe; el resto va a «Fuera de alcance» de la especificación y a la sección de deuda técnica del contexto del repo (`AGENTS.md` §7: la deuda fuera del alcance se reporta, no se corrige). Agregar tareas a una especificación aprobada es un **desvío** (`/planificar-issue` Fase 5, punto 5): se pregunta mencionando el nombre del archivo; si suma un repo que no está en `repos:`, la opción es `Aprobar cambio de alcance (Recomendado)` (la valida `skill-guard`).
3. Las mediciones que **escriben** en un ambiente compartido requieren autorización explícita y limpieza lógica al final.
4. Los hallazgos en repos fuera de `repos:` o de otro equipo (índice faltante en el CRUD, regla sin validar en el servidor) se reportan al líder; no se mezclan en la rama.

## Reglas

- Mira primero lo que **ya existe**: componentes compartidos (`MaterialModule`, paginador en español `custom-paginador.service.ts`, chips de estado) y mecanismos del backend (`FilterDto`: `limit/offset/sortby/order`, `MetaData.Count`). No inventes colecciones ni endpoints si basta un parámetro.
- No recortes el catálogo de lo que el usuario necesita (formatos, filtros) para simplificar el trabajo: pregunta.
- Mide antes de afirmar que algo «aguanta» o «no aguanta».
- Sin push, sin PR, sin commits: al terminar sugiere `/commit-oas` para lo que se implemente.
