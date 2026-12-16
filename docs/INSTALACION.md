# Instalación y ejecución

[Volver a la presentación](../README.md)

Los comandos se ejecutan desde la raíz del repositorio. La alternativa de teléfono físico y Docker se conserva como opción; las pruebas locales observadas usaron el emulador y el broker Java.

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


## Compilar la app modificada

Para reconstruir Android usa JDK 17 y consulta [CAMBIOS_APP.md](../CAMBIOS_APP.md). La APK ya compilada está incluida en `apps/my-demo-app.apk`.
