# Hallazgos de la aplicación y del entorno

## H-01: una contraseña incorrecta no vacía permite iniciar sesión

- SUT: SauceLabs My Demo App Android nativa 2.3.0, build 27.
- Entorno observado: emulador Android API 36, UiAutomator2 6.9.3.
- Precondición: app abierta sin autenticar; formulario de login accesible.
- Pasos: ingresar `bod@example.com` y `invalid-qa-password`; pulsar Login; esperar el catálogo; abrir el menú.
- Resultado observado: aparece `Log Out` con accessibility id `Logout Menu Item`, señal de sesión iniciada.
- Resultado esperado bajo una regla de autenticación habitual: rechazo y permanencia sin autenticar. Se trata de una limitación del SUT de demostración; no se dispone de un contrato de autenticación de producción.
- Evidencia: `evidencias/h01-menu-tras-password-incorrecta.xml` conserva el árbol observado. El caso fue exploratorio; no forma parte de los diez tests aprobados.
- Contraste: el método `loginWithEmail()` del código público de la versión 2.3.0 verifica campos vacíos y el usuario bloqueado, pero su rama de éxito no compara la contraseña con la publicada.
- Consecuencia para la suite: TC-02 usa contraseña vacía y exige `Enter Password`, además de confirmar que no hay sesión. El requisito admite credenciales inválidas o campos vacíos. El caso automatizado se centró en la validación del campo obligatorio.
- Impacto a explicar: una validación equivalente en un sistema real sería grave para el control de acceso. La finalidad de esta app es demostración y pruebas.

Fuente de contraste: [LoginFragment.java, versión 2.3.0](https://github.com/saucelabs/my-demo-app-android/blob/2.3.0/app/src/main/java/com/saucelabs/mydemoapp/android/view/fragments/LoginFragment.java).

## H-02: los alias de Python no garantizan un intérprete funcional

El doctor original devolvía FOUND por la mera presencia de `python` y `py` en WindowsApps. Ambos fallaron al ejecutarse. Se corrigió el diagnóstico para ejecutar los comandos y revisar sus códigos de salida. El setup prueba candidatos funcionales o acepta una ruta explícita. El entorno virtual final ejecuta Python 3.12.14 y las pruebas reales.

## H-03: el texto del producto no es pulsable en esta APK

La exploración inicial pulsó `titleTV` y permaneció en el catálogo. El árbol mostró que el título tiene `clickable=false`, mientras que `productIV` es pulsable. El Page Object ahora identifica el título por nombre y resource-id y localiza su imagen hermana con UiSelector. TC-03 verificó la transición y la identidad del producto.

## H-04: el arranque limpio tarda más que un emulador ya preparado

El primer boot del AVD nuevo tardó aproximadamente 130 segundos. La primera suite móvil sobre el laboratorio inicial pasó en 68,55 segundos; la ejecución conjunta desde el laboratorio final recién creado tardó aproximadamente 235 segundos. Preparar emulador y Appium antes de grabar y ensayar la duración real de la demo. El video debe durar de 3 a 5 minutos.




## H-05: reapertura Android bloqueada por WHPX

Se observó WHPX 80070005 al intentar reabrir. Una posible interferencia con un juego se planteó como hipótesis, no como diagnóstico confirmado. El cierre del juego se realizó más adelante, antes de volver a probar el emulador. start-lab.ps1 ahora informa del fallo temprano y ofrece una ruta de teléfono USB. La mejora de BasePage.text_is evita anidar esperas; su nueva ejecución móvil aprobó después de recuperar el emulador; ver la resolución final más abajo.

## H-06: metadatos del cliente Kafka

El broker inició, pero el primer cliente no obtuvo el offset de inicio. La espera ilimitada se sustituyó por una acotada y el fallo se conservó durante el diagnóstico. El cliente final es confluent-kafka 2.12.0; la prueba real comparó eventId, payload, clave, partición y offset y aprobó. El resultado actual está en reports/event.xml. La alternativa Docker no fue la utilizada en esta validación.



## Resolución final de los incidentes del laboratorio

Después de que el usuario cerró el juego, WHPX volvió a estar operativo. El primer boot presentó un aviso ANR de System UI; se documentó y recuperó con Esperar. La suite posterior aprobó once casos en la copia final y TC-04 aprobó por separado. El script configura la resolución antes del boot, evita redimensionar la interfaz en su primer arranque y detecta un ANR antes de lanzar las pruebas. El diagnóstico anterior se conserva en reports/problemas_del_emulador. Este comportamiento se observó en el equipo utilizado durante la preparación.


## Revisión para el video

Se completó la comprobación de teclado con correo, Tab y contraseña desde Windows. Después, la copia instalada en el escritorio aprobó once casos funcionales. Se añadieron accesos para preparar la grabación y una comprobación de la pantalla de Android. Kafka ahora revisa primero si el puerto ya está ocupado antes de descargar o preparar otro broker. Los avisos ANR anteriores se conservan como antecedentes en Resultados/problemas_del_emulador.

## Correcciones en 2.3.0-qa.1

La version modificada corrige los fallos detallados en CAMBIOS_APP.md. Los hallazgos sobre la APK oficial anteriores siguen siendo antecedentes; no describen necesariamente el comportamiento de esta version. La regresion adicional se guarda en correcciones.html/xml.
