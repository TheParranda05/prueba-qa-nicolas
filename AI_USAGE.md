# Uso de IA durante el proyecto

Recorrí la aplicación, señalé problemas como el de la maleta que no cambiaba a azul y grabé la sustentación mostrando el funcionamiento de la app y la explicación del proyecto.

Usé ChatGPT y Codex para generar y ajustar código de pruebas, configurar el entorno, revisar errores y preparar la documentación. También recibí ayuda para modificar la app y preparar las fotos azul y gris de la maleta. Las propuestas se comprobaron con ejecuciones de las pruebas. Esta bitácora distingue ese apoyo de mi recorrido de la app y de la sustentación que grabé.

## Dos ejemplos de las consultas utilizadas

### Revisar el punto de partida

> revisalo todo quiero que me vaya bien en todo para presentar esa prueba

Con esta consulta se revisaron el enunciado y el ZIP inicial. La revisión permitió identificar partes sin implementar y ajustes necesarios en la configuración.

### Preparar Android y explicar los flujos

> listo quiero que hagas que funciones con android estudios como quieras y quiero los flujos en imagenes para expliucarlos es algo enserio es una entrevista importante

El apoyo sirvió para preparar las cuatro pruebas Android, las seis pruebas API, los archivos de arranque y las imágenes de los flujos. Después se añadió el caso de Kafka. Los reportes de ejecución están en la carpeta Resultados de la entrega.

## Una propuesta que necesitó corrección

Al principio se intentó abrir un producto pulsando su título. El clic se ejecutaba, pero la app seguía en el catálogo.

Al revisar el árbol de elementos se encontró que el título, titleTV, tenía clickable=false. La imagen del mismo producto, productIV, sí era pulsable. Se cambió la selección para buscar la imagen asociada al nombre del producto.

La prueba TC-03 comprueba que se abra el detalle y que el nombre coincida. Ese caso pasó en la ejecución conjunta guardada en resultado_general.xml.

## Otros ajustes realizados

- La revisión de Python se cambió para ejecutar el intérprete, porque encontrar un alias en Windows no garantizaba que funcionara.
- El caso negativo de acceso usa contraseña vacía. Durante la exploración de la APK oficial, se aceptó la contraseña incorrecta no vacía probada; ese comportamiento quedó documentado en HALLAZGOS.md. La versión corregida 2.3.0-qa.1 la rechaza y tiene una comprobación adicional para ese caso.
- En Kafka se cambió el cliente por confluent-kafka y se limitó el tiempo de espera. La prueba comprobó el mensaje mediante su identificador y contenido.

## Resultados de la revisión para el video

La ejecución nueva desde el proyecto instalado en el escritorio aprobó once pruebas. Se comprobó además la escritura del correo y la contraseña, junto con el cambio de campo con Tab. La evidencia está en Resultados/resultado_general.xml y Resultados/teclado.

Para preparar la grabación se añadieron accesos de preparación, ejecución y reporte, y un guion con capturas. También se ajustó el arranque de Kafka para comprobar el puerto antes de preparar otro broker.

El repositorio ya está publicado y las pruebas API y Kafka aprobaron en GitHub Actions. El video grabado está en la carpeta compartida; los enlaces están en ENLACES.md del repositorio y Enlaces.txt de la entrega.

## Correcciones posteriores de la app

Se uso Codex para modificar el codigo Android y preparar pruebas adicionales de regresion. Tambien se uso generacion de imagenes para las fotos azul y gris de la maleta. La version modificada se identifica como 2.3.0-qa.1; CAMBIOS_APP.md describe el alcance. La ayuda abarco implementacion, configuracion y documentacion. Los resultados se verificaron ejecutando la app y las pruebas, sin asumir que generar codigo prueba que funciona.
