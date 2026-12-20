
import os
import asyncio
import json
import edge_tts
import tempfile
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Carlos Studio 4.0</title>
<style>
*{box-sizing:border-box}
body{background:#090e1a;color:white;font-family:Arial;padding:20px;margin:0}
main{max-width:800px;margin:auto}
h1{color:#eac36a}
.panel{background:#151e30;padding:22px;border-radius:16px;margin:18px 0}
input,textarea,select,button{width:100%;padding:14px;margin:8px 0 18px;border-radius:9px;font-size:16px}
input,textarea,select{background:#222e44;color:white;border:1px solid #46536b}
button{background:#eac36a;color:#101522;border:0;font-weight:bold}
button:disabled{opacity:.5}
audio{width:100%}
a{color:#eac36a}
</style>
</head>
<body>
<main>
<h1>CARLOS STUDIO 4.0</h1>
<p>AI Video Studio Ultimate</p>
<div class="panel">
<h2>Estudio de produccion</h2>
<label>Nombre del proyecto</label>
<input id="nombre" value="Carlos Reconco">
<label>Guion del video</label>
<textarea id="guion" rows="6" maxlength="3000">Buenos dias. Soy Carlos Reconco. Tengo muchas ideas de negocios, pero lo unico que se es que tengo hambre.</textarea>
<label>Duracion</label>
<select id="duracion">
<option>10 segundos</option>
<option>30 segundos</option>
<option>60 segundos</option>
<option>180 segundos</option>
</select>
<label>Formato</label>
<select id="formato">
<option>16:9 Cinematografico</option>
<option>9:16 YouTube Shorts</option>
</select>
<label>Estilo visual</label>
<select id="estilo">
<option>Animacion 3D</option>
<option>Cinematografico</option>
<option>Caricatura</option>
</select>
<label>Voz neuronal</label>
<select id="voz">
<option value="es-MX-JorgeNeural">Carlos - Masculina</option>
<option value="es-MX-DaliaNeural">Secretaria - Femenina</option>
<option value="es-US-AlonsoNeural">Narrador - Masculina</option>
<option value="es-US-PalomaNeural">Narradora - Femenina</option>
</select>
<button onclick="guardar()">GUARDAR PROYECTO</button>
<button id="generar" onclick="generar()">GENERAR VOZ NEURONAL</button>
<p id="estado"></p>
<audio id="audio" controls></audio>
<p><a id="descarga" hidden download="CarlosStudio.mp3">DESCARGAR AUDIO MP3</a></p>
</div>
<div class="panel">
<h2>Motor de produccion</h2>
<p>Servidor: Activo</p>
<p>Motor de voz: ElevenLabs si la voz está configurada; Edge TTS en caso contrario</p>
<p>Animacion 3D: Pendiente</p>
<p>Sincronizacion labial: Pendiente</p>
<p>Exportacion de video MP4: Pendiente</p>
</div>
</main>
<script>
const ids=['nombre','guion','duracion','formato','estilo','voz'];
const el=id=>document.getElementById(id);
let audioUrl;
function guardar(){
const p={};
for(const id of ids)p[id]=el(id).value;
localStorage.setItem('carlosProyecto',JSON.stringify(p));
el('estado').textContent='Proyecto guardado.';
}
try{
const p=JSON.parse(localStorage.getItem('carlosProyecto')||'{}');
for(const id of ids)if(p[id])el(id).value=p[id];
}catch(e){}
async function generar(){
const texto=el('guion').value.trim();
if(!texto){alert('Escribe un guion');return;}
el('generar').disabled=true;
el('descarga').hidden=true;
el('estado').textContent='Generando voz neuronal...';
try{
const r=await fetch('/voz',{
method:'POST',
headers:{'Content-Type':'application/json'},
body:JSON.stringify({texto:texto,voz:el('voz').value})
});
if(!r.ok)throw new Error((await r.json()).error || 'Servicio de voz no disponible');
if(audioUrl)URL.revokeObjectURL(audioUrl);
audioUrl=URL.createObjectURL(await r.blob());
el('audio').src=audioUrl;
el('descarga').href=audioUrl;
el('descarga').hidden=false;
el('estado').textContent='Audio listo. Presiona Play.';
}catch(e){
el('estado').textContent='Error: '+e.message;
}finally{
el('generar').disabled=false;
}
}
</script>
</body>
</html>"""

VOCES = {
    "es-MX-JorgeNeural",
    "es-MX-DaliaNeural",
    "es-US-AlonsoNeural",
    "es-US-PalomaNeural"
}

async def crear_audio(texto, voz):
    import urllib.request

    clave = os.environ.get("ELEVENLABS_API_KEY")
    variables = {
        "es-MX-JorgeNeural": "ELEVENLABS_VOICE_ID",
        "es-MX-DaliaNeural": "ELEVENLABS_VOICE_ID_DALIA",
        "es-US-AlonsoNeural": "ELEVENLABS_VOICE_ID_ALONSO",
        "es-US-PalomaNeural": "ELEVENLABS_VOICE_ID_PALOMA",
    }
    voz_id = os.environ.get(variables[voz])
    if not clave or not voz_id:
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = os.path.join(carpeta, "voz.mp3")
            await edge_tts.Communicate(texto, voz).save(archivo)
            with open(archivo, "rb") as f:
                return f.read()

    url = "https://api.elevenlabs.io/v1/text-to-speech/" + voz_id

    datos = json.dumps({
        "text": texto,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.40,
            "similarity_boost": 0.80,
            "style": 0.35
        }
    }).encode("utf-8")

    solicitud = urllib.request.Request(
        url,
        data=datos,
        headers={
            "xi-api-key": clave,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg"
        },
        method="POST"
    )

    def generar():
        with urllib.request.urlopen(solicitud, timeout=25) as respuesta:
            return respuesta.read()

    return await asyncio.to_thread(generar)

class Studio(BaseHTTPRequestHandler):
    def responder(self, codigo, tipo, datos):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        self.responder(200, "text/html; charset=utf-8",
                       PAGE.encode("utf-8"))

    def do_POST(self):
        if self.path != "/voz":
            self.send_error(404)
            return
        try:
            largo = int(self.headers.get("Content-Length", 0))
            if not 0 < largo <= 20000:
                self.send_error(400)
                return
            datos = json.loads(self.rfile.read(largo))
            texto = datos.get("texto", "").strip()
            voz = datos.get("voz", "")
            if not texto or len(texto) > 3000 or voz not in VOCES:
                self.send_error(400)
                return
            audio = asyncio.run(asyncio.wait_for(
                crear_audio(texto, voz), timeout=45))
            if not audio:
                raise ValueError('Audio vacío')
            self.responder(200, "audio/mpeg", audio)
        except Exception as e:
            print("ERROR VOZ:", type(e).__name__, getattr(e, "code", ""), flush=True)
            codigo = getattr(e, "code", None)
            mensaje = {401: "ElevenLabs: credenciales inválidas.", 403: "ElevenLabs: permisos insuficientes.", 429: "ElevenLabs: límite de uso alcanzado."}.get(codigo, "No se pudo generar audio. Revisa la conexión y configuración del servidor.")
            self.responder(503, "application/json; charset=utf-8", json.dumps({"error": mensaje}).encode("utf-8"))

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Studio).serve_forever()
