<p align="center">
  <img src="docs/imagenes/portada.svg" alt="Automatización QA: Android, API y Kafka. Nicolás Parra." width="100%">
</p>

<p align="center">
  <a href="https://github.com/TheParranda05/prueba-qa-nicolas/actions/workflows/api.yml"><img src="https://github.com/TheParranda05/prueba-qa-nicolas/actions/workflows/api.yml/badge.svg" alt="Estado de las pruebas API y Kafka en GitHub Actions"></a>
</p>

<p align="center">
  <a href="#el-proyecto">Proyecto</a> ·
  <a href="#la-app-en-funcionamiento">Capturas</a> ·
  <a href="#resultados-comprobados">Resultados</a> ·
  <a href="#ejecutarlo-en-tu-equipo">Instalación</a> ·
  <a href="https://drive.google.com/file/d/1iJPO5tOK9zAjS_1pYfCC-lcIBqFA6oIO/view">Video</a>
</p>

# Pruebas Android, API y Kafka

Proyecto de automatización para una prueba técnica de QA Junior. Comprueba el acceso, la navegación y el carrito de una app Android; valida respuestas y contratos de DummyJSON; y añade un caso de envío y recepción de telemetría con Kafka.

**Python y Pytest** ejecutan las pruebas. **Appium y UiAutomator2** controlan Android, **Requests** consulta la API y **confluent-kafka** verifica los eventos.

## El proyecto

| Capa | Qué se comprueba | Herramientas |
| :--- | :--- | :--- |
| Android | Acceso válido, contraseña vacía, detalle del producto y carrito | Appium, UiAutomator2, Page Object Model |
| API | GET, POST con datos nuevos, 404, JSON Schema, latencia y paginación | Requests, Pytest, JSON Schema |
| Eventos | Mensaje completo, estructura e identificador de la ejecución | Apache Kafka, confluent-kafka |
| Integración continua | Ejecución de API y Kafka en cada push | GitHub Actions |

Se priorizaron el acceso y el carrito por su impacto directo en el usuario. La matriz completa y las prioridades están en [TEST_CASES.md](TEST_CASES.md).

## La app en funcionamiento

Capturas reales tomadas durante las pruebas de la versión corregida. Puedes abrir cada imagen para verla completa.

<table>
  <tr>
    <th>1. Catálogo</th>
    <th>2. Selección de color</th>
    <th>3. Producto en el carrito</th>
  </tr>
  <tr>
    <td><a href="docs/imagenes/catalogo.png"><img src="docs/imagenes/catalogo.png" width="235" alt="Catálogo de productos de la aplicación Android"></a></td>
    <td><a href="docs/imagenes/detalle-azul.png"><img src="docs/imagenes/detalle-azul.png" width="235" alt="Maleta azul tras elegir el selector azul"></a></td>
    <td><a href="docs/imagenes/carrito-azul.png"><img src="docs/imagenes/carrito-azul.png" width="235" alt="Carrito con una unidad de la maleta y su foto azul"></a></td>
  </tr>
  <tr>
    <td>Seleccionar el producto por su nombre.</td>
    <td>Comprobar que la foto cambie con el color.</td>
    <td>Verificar nombre, color y cantidad.</td>
  </tr>
</table>

Un fallo encontrado durante el recorrido fue que elegir azul solo cambiaba el selector y dejaba la foto negra. La corrección actualiza la foto y conserva el color en el carrito. Este comportamiento tiene una prueba adicional.

> **Versión evaluada:** esta entrega usa una app modificada, **2.3.0-qa.1**, basada en SauceLabs My Demo App 2.3.0. El origen, las correcciones y la compilación están documentados en [CAMBIOS_APP.md](CAMBIOS_APP.md). Las fotos azul y gris se prepararon con asistencia de IA, descrita en [AI_USAGE.md](AI_USAGE.md).

## Resultados comprobados

| Ejecución local | Android | API | Kafka | Resultado |
| :--- | ---: | ---: | ---: | :--- |
| Suite principal | 4 | 6 | 1 | **11 aprobadas** |
| Regresión de correcciones | 9 | — | — | **9 aprobadas** |

Son **20 comprobaciones aprobadas en dos ejecuciones separadas**, realizadas el 14 de diciembre de 2026. La suite principal tardó 62,353 s. TC-09 midió **0,3179 s**, con un límite estricto de menos de 1,5 s. Estas cifras corresponden a esa ejecución; dependen del entorno y de la conexión.

- [Carpeta de entrega y reportes](https://drive.google.com/drive/folders/1P1h0CUso4pMzS4ITrLEyAjGR9F45YppH): XML, HTML y evidencias en `Documentos_y_resultados.zip`.
- [Video de sustentación](https://drive.google.com/file/d/1iJPO5tOK9zAjS_1pYfCC-lcIBqFA6oIO/view): recorrido de la app y explicación del proyecto.
- [GitHub Actions](https://github.com/TheParranda05/prueba-qa-nicolas/actions): resultados de API y Kafka, con sus reportes descargables.

<details>
<summary><strong>Ver un flujo de prueba paso a paso</strong></summary>

### Agregar una unidad al carrito

![Flujo real de TC-04: carrito vacío, detalle, agregar una unidad y comprobar el contenido](docs/flujos/04-carrito.png)

La prueba comprueba el estado inicial, la acción y el resultado. Cada caso móvil crea su propia sesión para ejecutarse de forma independiente.

[Acceso válido](docs/flujos/01-login-exitoso.png) · [Contraseña vacía](docs/flujos/02-login-rechazado.png) · [Navegación](docs/flujos/03-navegacion.png) · [Casos API](docs/flujos/05-api.png) · [Kafka](docs/flujos/07-kafka.png)

</details>

## Cómo está organizado

```mermaid
flowchart LR
    P[Pytest] --> M[Page Objects]
    M --> A[Appium / UiAutomator2]
    A --> E[App Android]
    P --> R[Requests / JSON Schema]
    R --> D[DummyJSON]
    P --> K[Productor y consumidor]
    K --> B[Kafka]
    P --> H[Reportes HTML y XML]
```

```text
mobile-tests/    Pantallas, datos y pruebas Android
api-tests/       Pruebas HTTP, datos y contratos JSON
event-tests/     Prueba de telemetría con Kafka
config/          Configuración y variables de entorno
scripts/         Instalación, entorno y ejecución
docs/            Selectores, hallazgos, flujos y capturas
app-android/     Código de la app modificada
apps/            APK verificada y su SHA256
```

Las pruebas usan datos externos, selectores por `accessibilityId` o `resource-id` y esperas explícitas. El acceso se confirma con `Log Out`, porque el catálogo también puede abrirse sin iniciar sesión. En DummyJSON se valida la respuesta de creación: el servicio simula el POST y no guarda el producto para consultas posteriores.

## Ejecutarlo en tu equipo

**Requisitos:** Windows, Python 3.12+, Node compatible con Appium 3, JDK 17+ y Android Studio con SDK e imagen API 36. Para reconstruir la app Android se necesita **JDK 17**.

```powershell
git clone https://github.com/TheParranda05/prueba-qa-nicolas.git
cd prueba-qa-nicolas

# Instalar dependencias y comprobar el entorno
.\scripts\setup.ps1
.\scripts\doctor.ps1

# Ejecutar API
.\scripts\run-tests.ps1 -Suite api

# Preparar Android y ejecutar los cuatro flujos principales
.\scripts\start-lab.ps1
.\scripts\run-tests.ps1 -Suite mobile
```

Para ejecutar las tres capas y después las correcciones:

```powershell
.\scripts\start-kafka.ps1
.\scripts\run-tests.ps1 -Suite full
.\scripts\run-tests.ps1 -Suite correcciones
```

Los reportes nuevos se generan en `reports/`. Cierra la sesión de Appium Inspector antes de ejecutar los casos móviles.

[Guía de instalación completa](docs/INSTALACION.md) — versiones usadas, variables, comandos de PowerShell, teléfono físico y alternativa Docker.

## Documentación

| Archivo | Contenido |
| :--- | :--- |
| [TEST_CASES.md](TEST_CASES.md) | Casos, resultados esperados y prioridades |
| [AI_USAGE.md](AI_USAGE.md) | Participación, apoyo de IA, prompts y una propuesta que hubo que corregir |
| [CAMBIOS_APP.md](CAMBIOS_APP.md) | Correcciones de la app y cómo reconstruirla |
| [SELECTORES.md](docs/SELECTORES.md) | Mapeo de elementos con Appium Inspector |
| [HALLAZGOS.md](docs/HALLAZGOS.md) | Fallos encontrados y contexto de las revisiones |
| [ENLACES.md](ENLACES.md) | Video, carpeta compartida y CI |

---

Proyecto presentado por **Nicolás Parra** como parte de una prueba técnica de QA Junior. El uso de ChatGPT y Codex está documentado en la bitácora.
