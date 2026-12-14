"""Generar una guía local con el código real y resultados leídos de JUnit XML."""
from pathlib import Path
from datetime import datetime, timezone
from html import escape
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

CASES = [
    ('TC-01','Login válido','App nueva, sin sesión. Abrir menú y login, ingresar el usuario válido del JSON y enviar.',
     'Products y lista visibles; Log Out presente y Log In ausente. El catálogo solo no demuestra autenticación.',
     'mobile-tests/specs/test_mobile_flows.py','01-login-exitoso.png'),
    ('TC-02','Contraseña vacía','App nueva. Informar usuario, dejar contraseña vacía y pulsar Login.',
     'Mensaje Enter Password y permanencia sin autenticar. La APK acepta la contraseña incorrecta no vacía probada; el hallazgo se conserva.',
     'mobile-tests/specs/test_mobile_flows.py','02-login-rechazado.png'),
    ('TC-03','Catálogo a detalle','Identificar Sauce Labs Backpack por nombre y resource-id, y pulsar su imagen hermana.',
     'Mismo producto en el detalle, imagen de detalle y botón para agregar. El título no es pulsable en esta APK.',
     'mobile-tests/specs/test_mobile_flows.py','03-navegacion.png'),
    ('TC-04','Cambio de estado del carrito','Exigir cero unidades, abrir detalle, agregar una y abrir My Cart.',
     'Contador 0 → 1 y contenido con el nombre y la cantidad correctos. No se está probando el pago.',
     'mobile-tests/specs/test_mobile_flows.py','04-carrito.png'),
    ('TC-05','GET de producto','Solicitar /products/1 mediante Requests.',
     '200, Content-Type JSON e id correcto.', 'api-tests/specs/test_products.py',None),
    ('TC-06','POST dinámico','Generar título con UUID y enviar JSON a /products/add.',
     '201, id positivo y título/precio iguales al payload. DummyJSON simula la creación sin persistencia.', 'api-tests/specs/test_products.py',None),
    ('TC-07','Recurso inexistente','Solicitar /products/999999.',
     '404 y mensaje que identifica el recurso ausente. Un error esperado es un test aprobado.', 'api-tests/specs/test_products.py',None),
    ('TC-08','Contrato JSON','Cargar el esquema separado y validar el GET.',
     'Campos requeridos y tipos correctos; id positivo, título no vacío y precio no negativo.', 'api-tests/specs/test_products.py',None),
    ('TC-09','Rendimiento','Medir la petición completa con perf_counter.',
     '200 y menos de 1,5 s. El timeout de 10 s tiene otro propósito. No se sube el umbral para conseguir un verde.', 'api-tests/specs/test_products.py',None),
    ('TC-10','Paginación','Pedir cinco productos desde skip=0.',
     'Cinco elementos, ids únicos y metadatos coherentes.', 'api-tests/specs/test_products.py',None),
    ('EV-01','Telemetría con Kafka, extra','Publicar un evento JSON en gps-raw-events y consumir el evento de esta ejecución.',
     'Mismo eventId, payload completo, clave, partición y offset; esquema válido. No basta recibir cualquier mensaje antiguo.', 'event-tests/specs/test_telemetry.py',None),
]

MODULES = [
    ('mobile-tests/specs/test_mobile_flows.py','Empieza aquí: los cuatro escenarios se leen como preparación, acciones y resultado esperado.'),
    ('mobile-tests/page-objects/base_page.py','Comparte localizadores, esperas y acciones. text_is exige texto exacto y evita esperas anidadas.'),
    ('mobile-tests/page-objects/login_page.py','Completa el formulario desde JSON, envía y espera el mensaje de error.'),
    ('mobile-tests/page-objects/catalog_page.py','Selecciona el producto por nombre y pulsa la imagen hermana sin un índice global.'),
    ('mobile-tests/page-objects/detail_page.py','Confirma producto, añade una unidad y espera el cambio del contador.'),
    ('mobile-tests/page-objects/cart_page.py','Verifica nombre del producto, cantidad y contador dentro del carrito.'),
    ('mobile-tests/page-objects/menu_page.py','Distingue el estado autenticado mediante Log In y Log Out.'),
    ('mobile-tests/conftest.py','Prepara datos y driver por test; el finally cierra Appium. Captura evidencia de pasos y fallos.'),
    ('api-tests/conftest.py','Una Session HTTP por caso; URL y timeout de configuración; mide la petición completa.'),
    ('api-tests/specs/test_products.py','Los seis requisitos API, con aserciones concretas y datos dinámicos.'),
    ('api-tests/schemas/product.json','Contrato externo, con campos y restricciones que complementan las aserciones de valores.'),
    ('event-tests/specs/test_telemetry.py','Extra asíncrono real: correlación por eventId y comprobación de entrega y contenido.'),
    ('config/settings.py','Lee .env y variables del proceso. El entorno tiene prioridad; el límite de rendimiento no puede superar 1,5 s.'),
    ('scripts/start-lab.ps1','Arranca Android y Appium con timeout, diagnóstico de WHPX y alternativa de teléfono USB.'),
    ('scripts/start-kafka.ps1','Descarga Apache Kafka con checksum y ejecuta un broker local sin Docker.'),
    ('.github/workflows/api.yml','CI preparada: su presencia no demuestra una ejecución remota aprobada.'),
]

QUIZ = [
    ('¿Ver Products basta para aprobar el login?', ['Sí, significa que existe sesión','No, el catálogo también puede verse sin sesión','Sí, si no hay mensaje de error'],1,
     'TC-01 también exige Log Out visible y Log In ausente.'),
    ('Una respuesta tarda 2 segundos y el timeout es 10. ¿Pasa TC-09?', ['Sí, no agotó el timeout','No, excede 1,5 segundos','Depende de que el JSON sea válido'],1,
     'El timeout evita esperas ilimitadas; el requisito de rendimiento es más estricto.'),
    ('¿Por qué el POST lleva un UUID?', ['Para hacer el título distinto por ejecución','Para autenticar contra DummyJSON','Para que el producto persista'],0,
     'UUID aporta datos dinámicos; no cambia el comportamiento del servidor.'),
    ('¿Qué prueba el JSON Schema?', ['Que el negocio funciona por completo','Estructura, campos, tipos y restricciones','Que la API es rápida'],1,
     'Se complementa con aserciones de valores y comportamiento.'),
    ('¿Por qué cerrar el driver en finally?', ['Para que otro test reutilice la misma sesión','Para que se cierre incluso si el test falla','Para borrar todos los emuladores'],1,
     'Es limpieza por test; no depende de que la aserción apruebe.'),
    ('El clic de un elemento termina sin error. ¿Terminó el flujo?', ['Siempre','Solo si una condición posterior demuestra el resultado','Solo si se usó XPath'],1,
     'El título del producto no navegaba; esperar el detalle permitió detectarlo.'),
    ('¿Debe GET leer después el producto creado en DummyJSON?', ['Sí, la creación siempre persiste','No como requisito: el POST es simulado por ese servicio','Solo con un UUID'],1,
     'El contrato del servicio elegido determina las aserciones válidas.'),
    ('¿Qué evita confundir un evento Kafka antiguo con el nuevo?', ['Usar siempre VEH-99','Correlacionar eventId y verificar offset y payload','Esperar dos segundos fijos'],1,
     'La correlación permite identificar el evento que publicó esta ejecución.'),
    ('El workflow existe en .github. ¿Ya pasó CI?', ['Sí','No; hay que publicarlo y observar la ejecución remota','Sí, si Pytest está instalado'],1,
     'Preparado y ejecutado son estados distintos.'),
    ('¿Qué significa WHPX 80070005 en este contexto?', ['Falló una aserción de login','Windows denegó crear la partición del emulador; investigar el entorno','La API devolvió 404'],1,
     'No demuestra un fallo funcional de la app. La causa específica se debe verificar.'),
]

def report(path, label, prefix=None):
    p = ROOT / path
    if not p.exists(): return {'label':label,'state':'Sin ejecución nueva','path':path,'cases':[], 'exists':False}
    tree=ET.parse(p)
    cases=tree.findall('.//testcase')
    if prefix:
        cases=[case for case in cases if case.get('classname','').startswith(prefix)]
    if not cases:
        return {'label':label,'state':'Sin casos ejecutados en este reporte','path':path,'cases':[], 'exists':True}
    failures=[c for c in cases if c.find('failure') is not None or c.find('error') is not None]
    skipped=[c for c in cases if c.find('skipped') is not None]
    passed=len(cases)-len(failures)-len(skipped)
    return {'label':label,'state':f'{passed}/{len(cases)} aprobados; {len(failures)} fallos; {len(skipped)} omitidos',
            'path':path,'cases':[c.get('name') for c in cases], 'exists':True,
            'verified': bool(cases) and not failures and not skipped}

mobile_report = report('reports/full.xml','Android dentro de la suite completa','mobile-tests') if (ROOT/'reports/full.xml').exists() else report('reports/mobile.xml','Android, nueva copia')
reports=[report('reports/full.xml','Las tres capas, verificación conjunta'),
         report('reports/services.xml','API y Kafka, verificación conjunta de servicios'),
         report('reports/api-y-checks.xml','API y checks auxiliares, ejecución separada'),
         report('reports/event.xml','Kafka, nueva copia'),
         mobile_report]
status_note=('Android: existe una ejecución histórica de cuatro flujos aprobados el 12 de diciembre. '
             'La copia actual incluye una mejora de esperas y requiere otra ejecución móvil. '
             'El emulador fue bloqueado por WHPX 80070005 y el usuario prefirió mantener Apex Legends abierto. '
             'No se cerró el juego ni se modificaron servicios de seguridad.')
if (ROOT/'reports/mobile.xml').exists() or (ROOT/'reports/full.xml').exists():
    status_note='Android: consultar el estado de la ejecución nueva indicado arriba. Las capturas históricas siguen identificadas con su fecha.'

case_html=[]
for ident,title,action,assertions,source,img in CASES:
    capture_label='Capturas reales de la copia final verificada; ampliar para leer.' if mobile_report.get('verified') else 'Capturas históricas reales del 12 de diciembre; ampliar para leer.'
    picture=f'<img loading="lazy" src="docs/flujos/{img}" alt="Flujo {ident}"><p class="caption">{capture_label}</p>' if img else ''
    if ident=='EV-01' and (ROOT/'docs/flujos/07-kafka.png').exists():
        picture='<img loading="lazy" src="docs/flujos/07-kafka.png" alt="Entrega real de telemetría Kafka"><p class="caption">Diagrama generado a partir de event-evidence.json.</p>'
    case_html.append(f'<article class="card" id="{ident}"><p class="tag">{ident}</p><h3>{escape(title)}</h3><p><b>Acción:</b> {escape(action)}</p><p><b>Qué demuestra éxito:</b> {escape(assertions)}</p><p class="caption">Archivo: {escape(source)}</p>{picture}</article>')

code_html=[]
for filename,explanation in MODULES:
    source=(ROOT/filename).read_text(encoding='utf-8-sig')
    lines='\n'.join(f'{i:03d}  {line}' for i,line in enumerate(source.splitlines(),1))
    code_html.append(f'<details><summary>{escape(filename)}</summary><p>{escape(explanation)}</p><pre><code>{escape(lines)}</code></pre></details>')

quiz_html=[]
for i,(question,options,answer,explanation) in enumerate(QUIZ):
    options_html=''.join(f'<label><input type="radio" name="q{i}" value="{j}"> {escape(option)}</label>' for j,option in enumerate(options))
    quiz_html.append(f'<fieldset><legend>{i+1}. {escape(question)}</legend>{options_html}<button type="button" onclick="check({i})">Comprobar</button><p id="a{i}" class="answer" aria-live="polite"></p></fieldset>')

report_html=''
for result in reports:
    report_link = f'<a href="{result["path"].replace(".xml",".html")}">Ver reporte</a>' if result['exists'] else 'Pendiente de ejecutar.'
    report_html += f'<li><strong>{escape(result["label"])}:</strong> {escape(result["state"])} {report_link}</li>'
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Estudio del proyecto QA Junior</title>
<style>
:root{color-scheme:light;--ink:#17324d;--teal:#087f83;--paper:#f4f7fb}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 system-ui,Segoe UI,sans-serif}header{background:#17324d;color:white;padding:46px max(6vw,22px)}header h1{font-size:clamp(28px,4vw,46px);margin:0 0 14px}header p{max-width:1000px}nav{position:sticky;top:0;background:white;padding:14px 6vw;display:flex;gap:24px;flex-wrap:wrap;border-bottom:1px solid #d5dfe7;z-index:3}a{color:#0b69a7}nav a{font-weight:700;text-decoration:none}main{max-width:1200px;margin:auto;padding:24px}section{scroll-margin-top:95px;margin-bottom:45px}h2{font-size:30px;margin:35px 0 18px}h3{margin:0 0 12px}.card,details,fieldset,.notice{background:white;border:1px solid #d5dfe7;border-radius:14px;padding:25px;margin:20px 0}.notice{border-left:6px solid #c38020}.tag{font-weight:750;color:var(--teal);letter-spacing:.06em;margin:0 0 4px}.caption{font-size:14px;color:#536b7e}img{display:block;width:100%;height:auto;margin-top:22px;border:1px solid #e2e8ed}summary{cursor:pointer;font-weight:700;overflow-wrap:anywhere}pre{background:#102a40;color:#e8f3fa;padding:20px;overflow:auto;font:14px/1.65 Consolas,monospace;border-radius:9px}table{width:100%;border-collapse:collapse;background:white}th,td{padding:12px 15px;text-align:left;border:1px solid #d5dfe7}label{display:block;margin:8px 0}button{background:var(--teal);color:white;border:0;border-radius:7px;padding:10px 17px;margin-top:10px;font:inherit;cursor:pointer}.answer{font-weight:600}legend{font-weight:750;padding:0 8px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}.grid .card{margin:0}.route li{margin-bottom:12px}code{overflow-wrap:anywhere}footer{padding:24px;color:#536b7e;text-align:center}@media print{nav,button{display:none}details{display:block}section{break-before:page}header{background:white;color:black}pre{white-space:pre-wrap;color:black;background:#eee}.card{break-inside:avoid}body{font-size:11pt}}
</style></head><body>
<header><p>QA AUTOMATION JUNIOR</p><h1>Entiende, ejecuta y explica el proyecto</h1><p>Cuatro flujos Android, seis pruebas API y un reto Kafka. Esta guía contiene el código de esta copia y distingue las evidencias actuales de las históricas.</p></header>
<nav><a href="#estado">Estado</a><a href="#ruta">Ruta de estudio</a><a href="#flujos">Casos</a><a href="#codigo">Código explicado</a><a href="#ejecutar">Ejecutar</a><a href="#practica">Autoevaluación</a></nav><main>
<section id="estado"><h2>Qué está verificado</h2><ul>REPORTS</ul><div class="notice">STATUS</div><p>Publicación, CI remota y video con rostro visible requieren sus evidencias propias. Un archivo de workflow no equivale a una ejecución remota.</p></section>
<section id="ruta"><h2>Ruta de estudio</h2><ol class="route"><li><b>Herramientas.</b> Pytest ejecuta, Appium controla Android, UiAutomator2 encuentra controles, Requests hace HTTP y Kafka transporta eventos. Android Studio proporciona SDK y emulador.</li><li><b>Una prueba móvil.</b> Lee TC-04, sigue CatalogPage → DetailPage → CartPage y explica cada aserción. Revisa cómo la fixture crea y cierra el driver.</li><li><b>Una prueba API.</b> Lee TC-05 y después TC-08/TC-09. Distingue código HTTP, cabecera, cuerpo, contrato, timeout y rendimiento.</li><li><b>Asincronía.</b> Lee EV-01 y explica por qué se compara el eventId del mensaje y no basta con consumir cualquier evento.</li><li><b>Práctica.</b> Responde el cuestionario, ejecuta una suite y explica un fallo real antes de modificar nada.</li></ol><img src="docs/flujos/06-arquitectura.png" alt="Arquitectura de la automatización"></section>
<section id="flujos"><h2>Los once escenarios implementados</h2>CASES</section>
<section id="codigo"><h2>Código real y responsabilidades</h2><p>Abre cada archivo. Los números de línea son una ayuda de lectura; este visor no ejecuta ni modifica Python.</p>CODES</section>
<section id="ejecutar"><h2>Comandos desde la raíz del proyecto</h2><p>Primera instalación: Python 3.12+, Node compatible y SDK Android. El setup admite -Python con una ruta explícita.</p><pre>.\\scripts\\setup.ps1\n.\\scripts\\doctor.ps1\n.\\scripts\\run-tests.ps1 -Suite api\n.\\scripts\\start-lab.ps1\n.\\scripts\\run-tests.ps1 -Suite all</pre><p>Kafka local, sin Docker:</p><pre>.\\scripts\\start-kafka.ps1\n.\\scripts\\run-tests.ps1 -Suite event</pre><p>Para las tres capas: iniciar Android y Kafka y ejecutar -Suite full. Para teléfono USB, usar start-lab.ps1 -PhysicalDevice -Udid ID_REAL y configurar el mismo ANDROID_UDID para el proceso que ejecuta Pytest. Revisar README para comandos completos.</p><p>Los reportes se generan bajo reports. La entrega incluye la APK corregida y su SHA256. El repositorio contiene la fuente Android; para reconstruirla usa scripts/build-app.ps1 con JDK 17. Dependencias, .env y binarios quedan fuera de Git. Las nueve pruebas adicionales se ejecutan con -Suite correcciones.</p></section>
<section id="practica"><h2>Autoevaluación con respuestas explicadas</h2><p>Primero responde sin leer el código. No se guarda ni envía ninguna respuesta.</p>QUIZ</section>
<section><h2>Ejercicios para comprenderlo</h2><ol><li>Explica qué aserción fallaría si el carrito empieza con una unidad. Respuesta: la precondición cart_count() == 0.</li><li>En una copia de práctica, cambia el id existente por uno ausente. Describe el 404 obtenido y restaura el dato; no cambies el assert a 404 para ocultar el incumplimiento de TC-05.</li><li>Agrega un caso adicional de usuario vacío en una copia. Debe verificar el mensaje observado y seguir siendo independiente. No adivines el selector.</li><li>Identifica en EV-01 dónde se valida el contrato y dónde se comprueba que llegó el evento propio.</li><li>Ensaya una explicación de cuatro minutos y revisa el uso de IA declarado en AI_USAGE.md.</li></ol></section>
</main><footer>Material local de estudio. Generado a partir del código y los XML de esta copia. Los resultados se actualizan ejecutando scripts/generate-study.py.</footer>
<script>const quiz=QUIZDATA;function check(i){const selected=document.querySelector('input[name="q'+i+'"]:checked');const a=document.getElementById('a'+i);if(!selected){a.textContent='Elige una respuesta primero.';return;}const ok=Number(selected.value)===quiz[i][2];a.textContent=(ok?'Correcto. ':'Revisa tu respuesta. ')+quiz[i][3];a.style.color=ok?'#087350':'#a34619';}</script></body></html>'''
html=html.replace('REPORTS',report_html).replace('STATUS',escape(status_note)).replace('CASES',''.join(case_html)).replace('CODES',''.join(code_html)).replace('QUIZDATA',json.dumps(QUIZ,ensure_ascii=False).replace('</','<\\/')).replace('QUIZ',''.join(quiz_html))
(ROOT/'ESTUDIAR.html').write_text(html,encoding='utf-8')

guide=['# Ruta de estudio del proyecto QA','', 'Abrir ESTUDIAR.html para consultar los casos, el código y el cuestionario con respuestas.', '',
       '## Orden de lectura','', *[f'- `{path}`: {desc}' for path,desc in MODULES], '',
       '## Qué debes poder explicar','',
       '1. Por qué ver el catálogo no demuestra autenticación.',
       '2. Cómo cada test prepara su estado sin depender de otro.',
       '3. Qué hace una espera explícita y por qué evita un sleep fijo.',
       '4. Qué valida un JSON Schema y qué requiere aserciones adicionales.',
       '5. Por qué el POST de DummyJSON no se verifica por persistencia.',
       '6. La diferencia entre timeout de 10 s y rendimiento menor de 1,5 s.',
       '7. Cómo identificar un evento Kafka de esta ejecución mediante eventId y offset.',
       '8. Qué resultados son actuales, cuáles históricos y qué falta de la entrega externa.','',
       '## Práctica','', *[f'### {q}\n\nRespuesta: {opts[a]}. {exp}\n' for q,opts,a,exp in QUIZ]]
(ROOT/'docs/RUTA_ESTUDIO.md').write_text('\n'.join(guide),encoding='utf-8')
walkthrough=['# Código explicado por archivo','']
for path,desc in MODULES:
    walkthrough.extend([f'## {path}','',desc,'','```', (ROOT/path).read_text(encoding='utf-8-sig').strip(),'```',''])
(ROOT/'docs/CODIGO_EXPLICADO.md').write_text('\n'.join(walkthrough),encoding='utf-8')
current=['# Estado de la copia final','', 'Resultados calculados leyendo XML, no declarados manualmente.', '']
current.extend(f'- **{r["label"]}:** {r["state"]}. Archivo: `{r["path"]}`.' for r in reports)
current.extend(['',status_note,'',
 'El workflow se prepara localmente; todavía no hay una ejecución remota observada. El video y la carpeta compartida requieren completarse antes de enviar.'])
(ROOT/'docs/RESULTADOS_ACTUALES.md').write_text('\n'.join(current)+'\n',encoding='utf-8')
print('Generated ESTUDIAR.html and study documentation from actual project files.')

