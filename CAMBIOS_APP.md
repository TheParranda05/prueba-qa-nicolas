# Cambios en la app

Esta entrega usa una APK modificada, version 2.3.0-qa.1 (28), del mismo paquete com.saucelabs.mydemoapp.android. Reemplaza la app en el emulador. No es el binario oficial sin cambios.

Origen: https://github.com/saucelabs/my-demo-app-android, etiqueta 2.3.0, commit 3e514167ec715abf6ab93e148ef6f97b86752c05. Se conserva la documentacion de origen en app-android. El enunciado plantea evaluar la app oficial; estas correcciones son una ampliacion solicitada para estudiar y mostrar los fallos resueltos. Los resultados oficiales anteriores se conservan como antecedentes.

Cambios realizados:

- La maleta cambia de foto al elegir negro, azul, gris o verde. El carrito conserva la foto y el color seleccionado.
- Los circulos y el borde de seleccion corresponden al color. Se retiraron opciones sin fotos disponibles en Onesie y Bike Light.
- Agregar tres camisetas conserva tres unidades; se elimino el cambio forzado a diez.
- El catalogo usa la posicion real y evita el acceso a metadatos nulos o fuera del arreglo.
- La pantalla del catalogo tiene constructor vacio para poder recrearse.
- El acceso de demostracion comprueba usuario y clave; mantiene el usuario bloqueado y rechaza claves incorrectas. No representa autenticacion de produccion.
- Eliminar productos no ejecuta una espera activa de cinco segundos.
- Se desactivo el generador intencional de estres y el menu de provocar cierres paso a un dialogo de diagnostico.

Compilacion: JDK 17, Gradle 7.6.4, Android Gradle Plugin 7.3.1, SDK 34, Build Tools 35.0.0. Desde Proyecto: powershell -ExecutionPolicy Bypass -File scripts/build-app.ps1 -Jdk17 RUTA_JDK17. Necesita Internet para dependencias. Tambien puede abrirse app-android en Android Studio, usando JDK 17. La reconstruccion puede cambiar firma y hash.

APK incluida: apps/my-demo-app.apk
SHA256: 4618A756CBD27173DA8273449091CFF7451D51282154B7083AC266850A01CA9F

Pruebas principales: scripts/run-tests.ps1 -Suite full (4 Android, 6 API y 1 Kafka).
Regresion de correcciones: scripts/run-tests.ps1 -Suite correcciones (9 comprobaciones adicionales). Son ejecuciones separadas y sus reportes se identifican por nombre.

Las fotos azul y gris se prepararon con asistencia de IA a partir de una foto del mismo producto. Se revisa el color visible, no solo el estado del boton. No se afirma que toda la aplicacion este libre de errores: la evidencia cubre los escenarios ejecutados.
