# Mapa de selectores y comprobación con Inspector

Mapa obtenido de los árboles reales de la APK nativa 2.3.0 durante la exploración y confirmado por la ejecución histórica de los cuatro tests móviles. Prefijo de IDs: `com.saucelabs.mydemoapp.android:id/`.

| Pantalla | Elemento | Estrategia y valor |
|---|---|---|
| Compartido | Menú | accessibility id: View menu |
| Menú | Acceso | accessibility id: Login Menu Item |
| Menú | Sesión iniciada | accessibility id: Logout Menu Item |
| Login | Usuario | resource-id: nameET |
| Login | Contraseña | resource-id: passwordET |
| Login | Enviar | resource-id: loginBtn |
| Login | Error | resource-id: passwordErrorTV; texto Enter Password |
| Catálogo | Lista | resource-id: productRV |
| Catálogo | Producto | titleTV + texto del JSON; imagen hermana productIV mediante UiSelector |
| Detalle | Nombre | resource-id: productTV |
| Detalle | Agregar | accessibility id: Tap to add product to cart |
| Compartido | Carrito | accessibility id: View cart |
| Compartido | Contador | resource-id: cartTV; ausente significa cero |
| Carrito | Producto | resource-id: titleTV + nombre |
| Carrito | Cantidad | resource-id: noTV |

## Verificación visual completada

Se conectó Appium Inspector 2026.12.1 al emulador QA_AVL y al servidor local Appium 3.9.1. Se revisaron catálogo, login, detalle y carrito mediante su captura, árbol y propiedades. El registro estructurado está en `evidencias/inspector-verificado.json` y las cuatro capturas se guardaron junto a él.

Para repetir: arrancar el laboratorio; configurar host 127.0.0.1, puerto 4723 y ruta `/`; pegar config/inspector-capabilities.json en Edit Raw JSON y guardar; iniciar sesión; elegir un elemento y revisar sus propiedades. Cerrar la sesión de Inspector antes de ejecutar Pytest, porque comparten el dispositivo.

- Catálogo: titleTV (texto no pulsable), productIV (imagen pulsable). Captura: `evidencias/inspector-catalogo.jpg`.

- Acceso: nameET, passwordET, loginBtn. Captura: `evidencias/inspector-login.jpg`.

- Detalle del producto: productTV, cartBt, noTV. Captura: `evidencias/inspector-detalle.jpg`.

- Carrito: cartTV, noTV, removeBt. Captura: `evidencias/inspector-carrito.jpg`.
