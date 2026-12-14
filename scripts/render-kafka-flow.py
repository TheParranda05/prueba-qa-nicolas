from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
evidence_file=ROOT/'reports/event-evidence.json'
if evidence_file.exists():
    evidence=json.loads(evidence_file.read_text())
    assert evidence['payload_sent']==evidence['payload_received']
    im=Image.new('RGB',(2200,1200),'#f3f6fb');d=ImageDraw.Draw(im)
    def f(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)
    def wrapped(text,x,y,width,size=29,color='#17324d'):
        line=''
        for word in text.split():
            trial=(line+' '+word).strip()
            if d.textlength(trial,font=f(size))>width and line:d.text((x,y),line,font=f(size),fill=color);y+=size+10;line=word
            else:line=trial
        if line:d.text((x,y),line,font=f(size),fill=color)
    d.rectangle((0,0,2200,18),fill='#087f83')
    d.text((70,65),'EV-01: telemetría con Kafka',font=f(58,True),fill='#17324d')
    wrapped('Prueba de integración real: el mensaje recibido debe ser exactamente el enviado por esta ejecución.',70,160,2060,30)
    boxes=[('Datos externos','JSON con vehículo, latitud, longitud y velocidad ficticios.'),('Productor','Añade eventId y timestamp UTC; publica y espera confirmación.'),('Broker Kafka','Tópico gps-raw-events; conserva el mensaje en una partición.'),('Consumidor','Lee desde el offset inicial y encuentra el eventId de esta ejecución.')]
    for i,(title,body) in enumerate(boxes):
        x=70+i*530
        d.rounded_rectangle((x,280,x+470,605),radius=22,fill='white',outline='#ccd9e5',width=2)
        d.text((x+25,310),title,font=f(34,True),fill='#087f83')
        wrapped(body,x+25,390,420,30)
        if i<3:
            d.line((x+480,440,x+520,440),fill='#087f83',width=7)
            d.polygon([(x+520,440),(x+504,426),(x+504,454)],fill='#087f83')
    d.rounded_rectangle((70,665,2130,1090),radius=20,fill='white',outline='#ccd9e5',width=2)
    d.text((100,695),'Aserciones y evidencia observada',font=f(36,True),fill='#17324d')
    wrapped('Contrato válido + mismo eventId + payload completo + misma clave + misma partición y offset.',100,770,1960,32)
    d.text((100,850),'eventId: '+evidence['payload_sent']['eventId'],font=f(30),fill='#17324d')
    d.text((100,910),f'Tópico: {evidence["topic"]}; partición: {evidence["partition"]}; offset: {evidence["offset"]}',font=f(30),fill='#17324d')
    report_name=str(evidence.get('junit_report') or 'reports/event.xml').replace('\\','/')
    d.text((100,970),'Fuentes: '+report_name+' y reports/event-evidence.json',font=f(28),fill='#536b7e')
    im.save(ROOT/'docs/flujos/07-kafka.png')

