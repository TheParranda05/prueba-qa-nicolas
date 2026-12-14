# Casos de prueba y priorización

Los diez casos obligatorios y EV-01 Kafka están implementados. La nueva ejecución desde el escritorio aprobó los once; ver Resultados/resultado_general.xml. También se comprobó la escritura con el teclado. El caso del carrito cuenta con una ejecución independiente anterior. El README explica cómo repetir cada suite.

| ID | Título | Precondiciones | Pasos | Resultado esperado | Prioridad | ¿Automatizado? |
|---|---|---|---|---|---|---|
| TC-01 | Login válido | App instalada; sesión nueva, sin autenticar; usuario público válido | Abrir menú; comprobar Log In; ingresar bod@example.com / 10203040; Login; revisar catálogo y menú | Products y lista visibles; Log Out visible y Log In ausente | Alta | Sí; aprobado localmente |
| TC-02 | Contraseña vacía | App instalada; sesión nueva, sin autenticar | Abrir login; ingresar usuario; dejar contraseña vacía; Login; revisar error y menú | Enter Password visible; permanece en login; Log In disponible y Log Out ausente | Alta | Sí; aprobado localmente |
| TC-03 | Catálogo a detalle | App abierta; Sauce Labs Backpack visible | Localizar título; pulsar su imagen; revisar detalle | Título coincide; imagen de detalle y Add to cart visibles | Media | Sí; aprobado localmente |
| TC-04 | Agregar producto al carrito | App abierta; carrito vacío; producto disponible | Comprobar cero; abrir detalle; agregar una unidad; abrir carrito | Contador cambia 0 a 1; My Cart contiene producto correcto y cantidad 1 | Alta | Sí; aprobado localmente |
| TC-05 | Consultar producto | API accesible; id 1 existente | GET /products/1; comprobar estado, cabecera y JSON | 200; Content-Type incluye application/json; id igual a 1 | Alta | Sí; aprobado localmente |
| TC-06 | Crear producto dinámico | API accesible | Generar título con UUID y precio de JSON; POST /products/add | 201; id entero positivo; título y precio iguales al payload; persistencia fuera del alcance del servicio | Alta | Sí; aprobado localmente |
| TC-07 | Recurso inexistente | API accesible; id 999999 ausente | GET /products/999999; revisar estado y mensaje | 404; mensaje identifica el recurso inexistente | Alta | Sí; aprobado localmente |
| TC-08 | Contrato JSON | API accesible; id 1 existente | GET producto; cargar esquema separado; validar respuesta | Campos id, title, description y price requeridos; tipos y restricciones válidos | Alta | Sí; aprobado localmente |
| TC-09 | Tiempo de respuesta | API y conexión disponibles | Medir petición completa de GET /products/1 | 200 y tiempo estrictamente menor de 1,5 s | Media | Sí; aprobado localmente |
| TC-10 | Paginación | API accesible; catálogo con al menos cinco productos | GET listado con limit=5 y skip=0 | Cinco productos; ids únicos; limit y skip coinciden; total coherente | Media | Sí; aprobado localmente |

Se prioriza el acceso porque un fallo puede bloquear el uso o permitir un acceso indebido.
El carrito altera el estado de una compra: un error afecta directamente la intención del usuario.
Estados HTTP y contratos protegen las integraciones frente a respuestas incompatibles o errores mal tratados.
Navegación, paginación y latencia completan la experiencia; su prioridad media no elimina su validación obligatoria.

TC-02 se concretó con contraseña vacía después de inspeccionar la APK: en la APK oficial se observó que la contraseña incorrecta no vacía se aceptaba. La versión corregida 2.3.0-qa.1 la rechaza; ese cambio se comprueba en la regresión adicional. El hallazgo se conserva en `docs/HALLAZGOS.md`. Las funciones `test_tc01_*` a `test_tc10_*` proporcionan trazabilidad directa entre esta matriz y la ejecución.

## Regresion de la app corregida

La matriz principal mantiene sus diez casos. EV-01 es el extra Kafka. En mobile-tests/regresion hay nueve comprobaciones adicionales de la version 2.3.0-qa.1: cuatro colores de maleta, foto azul en carrito, cantidad de camisetas, apertura del segundo producto, rechazo de clave incorrecta y eliminacion sin bloqueo. Se ejecutan con scripts/run-tests.ps1 -Suite correcciones. El reporte separado evita confundirlas con los casos obligatorios del enunciado.
