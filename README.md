# Prueba técnica QA Junior

Esta copia usa la app modificada 2.3.0-qa.1. Consulta CAMBIOS_APP.md para conocer las correcciones, el origen y como reconstruirla. La APK verificada se incluye en apps/my-demo-app.apk. No corresponde al binario oficial sin cambios.

Proyecto para comprobar una version corregida de SauceLabs My Demo App Android 2.3.0-qa.1 (28) y DummyJSON. La API elegida es un servicio de demostración independiente de la app móvil.

Se usa Python con Pytest para ejecutar ambas capas. Appium y UiAutomator2 controlan Android; Requests realiza las peticiones API. Se eligieron porque permiten trabajar con una app nativa, separar las pantallas y compartir la ejecución y los reportes.

## Qué comprueba

- Android: acceso válido, contraseña vacía, abrir un producto y agregar una unidad al carrito.
- API: consulta y cabecera, creación con datos nuevos, recurso inexistente, estructura JSON, respuesta menor de 1,5 segundos y paginación.
- Extra Kafka: enviar una ubicación ficticia y comprobar el mensaje recibido.

Los diez casos obligatorios y su prioridad están en TEST_CASES.md. AI_USAGE.md registra el apoyo de IA y las correcciones realizadas.

## Requisitos

Windows, Python 3.12+, Node.js compatible con Appium 3, JDK 17+ y Android Studio con SDK Platform-Tools, Command-line Tools, Emulator e imagen API 36 Google Play x86_64.

Versiones usadas en este PC: Python 3.12.14, Pytest 9.2.0, Node 24.18.1, npm 11.16.0, JDK 25.0.3, Appium 3.9.1, UiAutomator2 6.9.3 y cliente Appium Python 5.3.1. Las dependencias están fijadas en requirements-lock.txt y package-lock.json.

ANDROID_HOME debe apuntar al SDK. Si está vacío, scripts/environment.ps1 usa %LOCALAPPDATA%\Android\Sdk. Si JAVA_HOME está vacío, usa el JDK incluido en Android Studio. Solo cambia las variables del proceso, no las de Windows de forma permanente.

## Instalar

Abrir PowerShell en esta carpeta, donde están README.md y scripts:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\doctor.ps1
```

Si Python está fuera de PATH, añadir `-Python 'C:\ruta\python.exe'` al comando de setup. El script crea una .venv propia, instala las dependencias, prepara .env y verifica el SHA256 de la APK corregida incluida. No se transportan entornos virtuales ni node_modules entre equipos.

## Android

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-lab.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-tests.ps1 -Suite mobile
```

Esperar Ready antes de ejecutar. Se crea un AVD aislado llamado QA_AVL en .android/avd. Se configura el teclado físico para poder escribir desde el computador después de enfocar un campo. Cerrar la sesión de Appium Inspector antes de ejecutar Pytest.

Alternativa preparada para un teléfono Android con depuración USB autorizada:

```powershell
.\scripts\start-lab.ps1 -PhysicalDevice -Udid ID_REAL_DEL_TELEFONO
.\scripts\run-tests.ps1 -Suite mobile
```

La validación realizada fue con emulador; la alternativa de teléfono no se ha ejecutado aquí.

## API y suites combinadas

```powershell
.\scripts\run-tests.ps1 -Suite api
.\scripts\run-tests.ps1 -Suite all
.\scripts\run-tests.ps1 -Suite checks
```

all ejecuta los diez casos obligatorios. checks ejecuta tres controles auxiliares y no cuenta como prueba funcional. Un caso se puede ejecutar solo:

```powershell
.\.venv\Scripts\python.exe -m pytest mobile-tests/specs -k tc04 -v
```

## Kafka opcional

```powershell
.\scripts\start-kafka.ps1
.\scripts\run-tests.ps1 -Suite event
.\scripts\run-tests.ps1 -Suite full
```

full ejecuta once casos. El broker local usa Apache Kafka 4.1.2 y Java; el cliente es confluent-kafka 2.12.0. La descarga verifica SHA512 y abre los puertos 19092 y 19093 solo en localhost.

También se incluye docker-compose.yml:

```powershell
docker compose up -d --wait
.\scripts\run-tests.ps1 -Suite event
docker compose down
```

La prueba observada usó el broker Java. Compose se revisó sintácticamente, pero no se ejecutó con Docker. No iniciar dos brokers en el mismo puerto.

## Resultados y estado de esta entrega

La version modificada 2.3.0-qa.1 aprobo 11 casos principales (4 Android, 6 API y 1 Kafka) en 62.353 segundos. Inicio registrado: 2026-12-14T15:36:23.198457-05:00. TC-09: 0.3179 segundos, limite menor de 1,5 s. Ademas aprobaron nueve comprobaciones de regresion en una ejecucion separada. Los reportes estan en Resultados/resultado_general y Resultados/correcciones.

Los resultados anteriores de la app oficial y la comprobacion previa del teclado se conservan como antecedentes. CAMBIOS_APP.md identifica cada cambio. Para la app modificada se incluye APK y fuente; requiere JDK 17 para reconstruir Android. El JDK 25 del entorno anterior sigue utilizandose para Kafka.

El video con rostro se incluye en Video/Sustentacion_QA_Nicolas.mp4 dentro de la entrega ZIP. Repositorio publico: https://github.com/TheParranda05/prueba-qa-nicolas . Carpeta de entrega: https://drive.google.com/drive/folders/1P1h0CUso4pMzS4ITrLEyAjGR9F45YppH . Video: https://drive.google.com/file/d/1iJPO5tOK9zAjS_1pYfCC-lcIBqFA6oIO/view .

## Organización y decisiones

- mobile-tests/specs contiene los escenarios; page-objects concentra los controles de cada pantalla.
- Los datos están en JSON y la configuración en config/settings.py y .env.example.
- Cada prueba móvil tiene una sesión independiente, con cierre en finally.
- Se usan accessibility id, resource-id y esperas explícitas. No hay XPath absoluto ni pausas fijas en los tests.
- El catálogo puede verse sin sesión: el acceso válido exige además Log Out visible.
- La contraseña incorrecta no vacía explorada fue aceptada por la app. Se documenta el hallazgo y se usa el negativo de contraseña vacía permitido por el enunciado.
- DummyJSON simula la creación sin persistencia: se comprueba la respuesta POST, no un GET posterior.
- El tiempo se mide durante la petición completa y se exige estrictamente menos de 1,5 segundos.
- Kafka usa un identificador único para reconocer el mensaje de esta ejecución.

El mapeo de Inspector y sus cuatro capturas están en docs/SELECTORES.md y docs/evidencias. Los flujos explicativos están en docs/flujos.

## CI y publicación

.github/workflows/api.yml prepara las pruebas API y Kafka en GitHub Actions. El codigo esta publicado en https://github.com/TheParranda05/prueba-qa-nicolas . La ejecucion remota de Actions se consulta en la pestana Actions del repositorio.

## Referencias

- APK oficial: https://github.com/saucelabs/my-demo-app-android/releases/tag/2.3.0
- Appium: https://appium.io/docs/en/3.0/quickstart/requirements/
- DummyJSON: https://dummyjson.com/docs/products
- Kafka: https://kafka.apache.org/41/getting-started/quickstart/

