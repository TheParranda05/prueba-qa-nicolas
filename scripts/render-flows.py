"""Create explanatory PNGs from actual test screenshots. No synthetic app screens."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/flujos'
OUT.mkdir(parents=True, exist_ok=True)
RESULTS = ROOT / 'reports/full.xml'
if not RESULTS.exists():
    RESULTS = ROOT / 'reports/all.xml'
if not RESULTS.exists():
    raise RuntimeError('Run scripts/run-tests.ps1 -Suite all successfully before regenerating execution figures. Historical figures are preserved under docs/flujos.')
if RESULTS.exists():
    verified = ET.parse(RESULTS)
    summary = verified.getroot().find('testsuite')
    cases=verified.findall('.//testcase')
    mobile_cases=[c for c in cases if c.get('classname','').startswith('mobile-tests')]
    api_cases=[c for c in cases if c.get('classname','').startswith('api-tests')]
    if summary is None or len(mobile_cases)!=4 or len(api_cases)!=6 or any(int(summary.get(k, '0')) for k in ('failures', 'errors', 'skipped')):
        raise RuntimeError('Four mobile and six API cases must pass before rendering execution figures')
FONT_DIR = Path('C:/Windows/Fonts')
BG = '#f3f6fb'
INK = '#152b48'
MUTED = '#52657b'
TEAL = '#087e80'
BLUE = '#205acc'
WHITE = '#ffffff'


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ('segoeuib.ttf' if bold else 'segoeui.ttf')), size)


def wrap(draw, text, x, y, width, size=27, fill=INK, bold=False, spacing=8):
    f = font(size, bold)
    words = text.split()
    line = ''
    for word in words:
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=f) > width and line:
            draw.text((x, y), line, font=f, fill=fill)
            y += size + spacing
            line = word
        else:
            line = trial
    if line:
        draw.text((x, y), line, font=f, fill=fill)
        y += size + spacing
    return y


def canvas(title, subtitle, tag, height=1440):
    im = Image.new('RGB', (2200, height), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 2200, 18), fill=TEAL)
    d.text((70, 52), 'QA AUTOMATION  /  GUÍA PARA LA SUSTENTACIÓN', font=font(23, True), fill=TEAL)
    d.text((70, 102), title, font=font(58, True), fill=INK)
    d.text((70, 184), subtitle, font=font(28), fill=MUTED)
    d.rounded_rectangle((70, height-102, 2130, height-38), radius=14, fill='#e3edf4')
    d.text((92, height-90), tag, font=font(25), fill=INK)
    return im, d


def arrow(d, x, y):
    d.line((x-20,y,x+20,y), fill=TEAL, width=7)
    d.polygon([(x+20,y),(x+4,y-14),(x+4,y+14)], fill=TEAL)


FLOWS = [
    ('01-login-exitoso.png', 'TC-01 · Login exitoso',
     'Objetivo: comprobar acceso válido y una señal explícita de sesión iniciada.',
     'test_tc01_valid_login', [
         ('01-catalogo-sin-sesion.png', '01 · Estado inicial', 'La prueba abre una sesión nueva. El menú debe ofrecer Log In.'),
         ('02-credenciales-validas.png', '02 · Ingresar datos', 'Usuario y contraseña públicos de prueba se cargan desde un JSON.'),
         ('03-catalogo-tras-login.png', '03 · Ver catálogo', 'La espera exige Products y la lista de productos visibles.'),
         ('04-sesion-confirmada-log-out.png', '04 · Confirmar sesión', 'Log Out visible y Log In ausente. Ver el catálogo por sí solo no basta.'),
     ], 'Qué explicar: separé la navegación del catálogo de la comprobación real de autenticación.'),
    ('02-login-rechazado.png', 'TC-02 · Contraseña vacía',
     'Objetivo: verificar el mensaje de validación y que la sesión no se inicia.',
     'test_tc02_empty_password', [
         ('01-contrasena-vacia.png', '01 · Preparar el negativo', 'Se escribe el usuario y se deja la contraseña vacía.'),
         ('02-error-enter-password.png', '02 · Comprobar el error', 'Después de Login aparece exactamente Enter Password.'),
         ('03-acceso-rechazado.png', '03 · Confirmar rechazo', 'El menú sigue ofreciendo Log In y no muestra Log Out.'),
     ], 'Qué explicar: el enunciado permite campos vacíos; las claves incorrectas se revisan además en la regresión de la app corregida.'),
    ('03-navegacion.png', 'TC-03 · Del catálogo al detalle',
     'Objetivo: comprobar la transición y la identidad del producto seleccionado.',
     'test_tc03_catalog_to_detail', [
         ('01-catalogo.png', '01 · Seleccionar producto', 'Se localiza Sauce Labs Backpack por su título y resource-id.'),
         ('02-detalle-producto-correcto.png', '02 · Verificar el detalle', 'El título coincide y se muestran la imagen de detalle y Add to cart.'),
     ], 'Qué explicar: en esta APK el título no es pulsable; el selector encuentra su imagen hermana sin índices globales.'),
    ('04-carrito.png', 'TC-04 · Cambio de estado del carrito',
     'Objetivo: demostrar el cambio de cero a una unidad y comprobar el contenido.',
     'test_tc04_add_product_to_cart', [
         ('01-carrito-cero.png', '01 · Comenzar en cero', 'La precondición exige un carrito vacío en una sesión nueva.'),
         ('02-detalle-antes-de-agregar.png', '02 · Abrir el detalle', 'Se comprueba el producto y la cantidad inicial de una unidad.'),
         ('03-contador-uno.png', '03 · Agregar una unidad', 'La espera comprueba el cambio del contador de 0 a 1.'),
         ('04-producto-en-carrito.png', '04 · Verificar contenido', 'My Cart contiene el producto correcto con cantidad 1.'),
     ], 'Qué explicar: comprobar el contador y el contenido demuestra el cambio de estado, no solo un clic exitoso.'),
]

for filename, title, subtitle, test, steps, takeaway in FLOWS:
    im, d = canvas(title, subtitle, 'CAPTURAS REALES · My Demo App modificada 2.3.0-qa.1 (28) · Android 36 · Appium + Pytest')
    n = len(steps)
    left, gap = 70, 48
    width = (2060 - (n-1)*gap) // n
    for i, (shot, label, explanation) in enumerate(steps):
        x = left + i*(width+gap)
        d.rounded_rectangle((x, 260, x+width, 1266), radius=22, fill=WHITE, outline='#d9e2ed', width=2)
        wrap(d, label, x+24, 280, width-48, 27, bold=True)
        source = Image.open(ROOT / 'reports/evidence' / test / shot).convert('RGB')
        source.thumbnail((width-56, 760), Image.Resampling.LANCZOS)
        sx = x + (width-source.width)//2
        sy = 350
        d.rounded_rectangle((sx-5,sy-5,sx+source.width+5,sy+source.height+5), radius=10, fill=INK)
        im.paste(source, (sx,sy))
        wrap(d, explanation, x+24, 1142, width-48, 26, fill=MUTED)
        if i<n-1:
            arrow(d, x+width+gap//2, 725)
    # A short verbal cue is separate from the actual screenshots.
    wrap(d, takeaway, 78, 1290, 2040, 23, fill=TEAL, bold=True)
    im.save(OUT / filename)

seconds = 'ver reporte'
api_xml = RESULTS if RESULTS.exists() else ROOT / 'reports/api.xml'
if api_xml.exists():
    tree = ET.parse(api_xml)
    for prop in tree.findall('.//property'):
        if prop.get('name') == 'response_seconds':
            seconds = prop.get('value') + ' s'

im, d = canvas('TC-05 a TC-10 · Pruebas de API',
               'Cada caso hace una petición independiente a DummyJSON. Las respuestas no están simuladas por la suite.',
               'RESULTADO LOCAL · 6 pruebas aprobadas · Sin reintentos automáticos · El POST de DummyJSON no persiste')
cards = [
    ('05', 'Consulta GET', 'GET /products/1', 'Estado 200 + Content-Type JSON + id solicitado.'),
    ('06', 'Creación dinámica', 'POST /products/add', 'Título nuevo con UUID; estado 201, id y payload devueltos.'),
    ('07', 'Recurso inexistente', 'GET /products/999999', 'Estado 404 y mensaje que identifica el recurso ausente.'),
    ('08', 'Contrato JSON', 'GET /products/1', 'JSON Schema: id entero; title y description texto; price numérico.'),
    ('09', 'Tiempo de respuesta', 'GET /products/1', f'Medición observada: {seconds}. Aserción estricta: menos de 1,5 s.'),
    ('10', 'Paginación', 'GET /products?limit=5&skip=0', 'Cinco productos, ids sin duplicados y metadatos coherentes.'),
]
for i, (num, title, endpoint, description) in enumerate(cards):
    x, y = 70+(i%3)*704, 280+(i//3)*474
    d.rounded_rectangle((x,y,x+650,y+420), radius=24, fill=WHITE, outline='#d9e2ed', width=2)
    d.rounded_rectangle((x+28,y+28,x+116,y+88), radius=14, fill=TEAL)
    d.text((x+46,y+35),num,font=font(33,True),fill=WHITE)
    d.text((x+28,y+114),title,font=font(33,True),fill=INK)
    wrap(d,endpoint,x+28,y+180,592,28,fill=BLUE,bold=True)
    wrap(d,description,x+28,y+260,592,29,fill=MUTED)
im.save(OUT/'05-api.png')

im,d=canvas('Cómo funciona la automatización',
            'Android Studio aporta el SDK y el emulador. Pytest ejecuta las pruebas y produce las evidencias.',
            'REGLAS COMUNES · Datos externos · Pruebas independientes · Esperas explícitas · Resultados comprobables')

def box(x,y,w,h,title,body,color=TEAL):
    d.rounded_rectangle((x,y,x+w,y+h),radius=22,fill=WHITE,outline='#d9e2ed',width=2)
    d.rectangle((x+20,y+22,x+28,y+h-22),fill=color)
    wrap(d,title,x+48,y+32,w-78,34,fill=color,bold=True)
    wrap(d,body,x+48,y+110,w-78,28,fill=MUTED)

box(70,285,450,275,'Pruebas móviles','Pytest + Page Objects. Acciones y aserciones legibles.')
box(607,285,450,275,'Servidor Appium','Recibe los comandos W3C en 127.0.0.1:4723.')
box(1144,285,450,275,'UiAutomator2','Localiza los elementos nativos de Android.')
box(1681,285,450,275,'Emulador QA_AVL','Android 36 ejecuta la APK oficial de SauceLabs.')
for x in (562,1099,1636): arrow(d,x,420)
box(70,715,600,280,'Pruebas API','Pytest + Requests. Peticiones HTTP y JSON Schema.',BLUE)
box(800,715,600,280,'DummyJSON','Servicio público: GET, POST, errores y paginación.',BLUE)
box(1530,715,600,280,'Reportes y evidencias','HTML + JUnit XML + capturas de cada paso.',BLUE)
arrow(d,733,850)
arrow(d,1463,850)
wrap(d,'Aislamiento: una sesión Appium nueva por test; noReset=false; cierre del driver incluso si falla.',85,1095,2010,32,fill=INK,bold=True)
wrap(d,'Selectores: accessibility id y resource-id. Sin XPath absoluto ni pausas fijas en los tests.',85,1175,2010,32,fill=MUTED)
im.save(OUT/'06-arquitectura.png')

gallery = ['<!doctype html><html lang="es"><meta charset="utf-8"><title>Flujos QA Junior</title>',
           '<style>body{font:18px Segoe UI,sans-serif;background:#f3f6fb;color:#152b48;margin:32px}img{width:100%;max-width:1500px;display:block;margin:24px auto;border-radius:12px}p,h1{max-width:1500px;margin:20px auto}a{color:#205acc}</style>',
           '<h1>Flujos para explicar la prueba técnica</h1><p>Capturas reales de la ejecución móvil. Los diagramas de API y arquitectura explican el código. Abre cada PNG para ampliar.</p>']
for p in sorted(OUT.glob('*.png')):
    gallery.append(f'<a href="{p.name}"><img src="{p.name}" alt="{p.stem}"></a>')
(OUT/'index.html').write_text('\n'.join(gallery),encoding='utf-8')
print(f'Created 6 PNGs and gallery: {OUT}')


