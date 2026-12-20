
import os
import json
import urllib.error
import urllib.request
import urllib.parse
import re
import hmac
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
<select id="voz" disabled><option>Cargando voces...</option></select>
<label>Clave privada del estudio (si está configurada)</label><input id="acceso" type="password" autocomplete="off"><button onclick="cargar()">CARGAR VOCES ELEVENLABS</button><button id="muestra" disabled onclick="generar(true)">PROBAR VOZ EN ESPAÑOL</button>
<button onclick="guardar()">GUARDAR PROYECTO</button>
<button id="generar" disabled onclick="generar(false)">GENERAR VOZ NEURONAL</button>
<p id="estado"></p>
<audio id="audio" controls></audio>
<p><a id="descarga" hidden download="CarlosStudio.mp3">DESCARGAR AUDIO MP3</a></p>
</div>
<div class="panel">
<h2>Motor de produccion</h2>
<p>Servidor: Activo</p>
<p>Motor de voz: ElevenLabs exclusivo</p>
<p>Animación facial: requiere FAL_KEY</p>
<p>Sincronización labial: integración fal</p>
<p>Exportación MP4: prueba pendiente</p>
</div>
<div class="panel"><h2>Animación de personaje</h2><p>Prueba de rostro animado, 5–60 segundos, Duración según audio. Consulta el precio en fal antes de generar. La imagen y el audio se envían a fal.</p><label>Imagen del personaje (JPG/PNG)</label><input id="retrato" type="file" accept="image/jpeg,image/png"><label>Audio MP3 aprobado (5–60 segundos), o usa el audio recién generado</label><input id="pista" type="file" accept="audio/mpeg,.mp3"><button id="animar" onclick="animar()">GENERAR VIDEO MP4</button><p id="videoestado"></p><video id="video" controls style="width:100%"></video><p><a id="videolink" hidden target="_blank" rel="noopener">ABRIR / DESCARGAR MP4</a></p></div><div class="panel"><h2>Cine automático — Happy Wan</h2><p>Escena con movimiento corporal y cámara. Usa una imagen de referencia. Coste orientativo sin descuento: $0.10 por segundo a 720p.</p><input id="cineimg" type="file" accept="image/jpeg,image/png"><textarea id="cineprompt" rows="4">El Ferrari rojo avanza por Miami. Cámara siguiendo el vehículo, movimiento natural, conservar los personajes.</textarea><select id="cinesec"><option>10</option><option>20</option><option>30</option><option>45</option></select><button id="cinebtn" onclick="cine()">GENERAR ESCENA CINEMATOGRÁFICA</button><p id="cinestatus"></p><video id="cinevideo" controls style="width:100%"></video><a id="cinelink" hidden target="_blank" rel="noopener">ABRIR / DESCARGAR MP4</a></div></main>
<script>
const ids=['nombre','guion','duracion','formato','estilo','voz'];
const el=id=>document.getElementById(id);
let audioUrl;
function headers(){return {'Content-Type':'application/json','X-Studio-Access':el('acceso').value};}
async function cargar(){
 el('generar').disabled=true;el('muestra').disabled=true;el('voz').disabled=true;
 try{
 const r=await fetch('/voces',{headers:headers()});const d=await r.json();
 if(!r.ok)throw Error(d.error);
 el('voz').replaceChildren();
 for(const v of d.voces){const o=document.createElement('option');o.value=v.id;o.textContent=v.nombre;el('voz').append(o);}
 if(!d.voces.length)throw Error('No hay voces disponibles en tu cuenta.');
 const saved=JSON.parse(localStorage.getItem('carlosProyecto')||'{}').voz;
 if(d.voces.some(v=>v.id===saved))el('voz').value=saved;
 el('voz').disabled=false;el('generar').disabled=false;el('muestra').disabled=false;
 el('estado').textContent='ElevenLabs conectado. Selecciona una voz.';
 }catch(e){el('estado').textContent='Error: '+e.message;}
}
window.addEventListener('DOMContentLoaded',cargar);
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
async function generar(prueba){
const texto=prueba?'Hola, soy Carlos Reconco. Hoy tengo una gran idea de negocios. ¿Me acompañas?':el('guion').value.trim();
if(!texto){alert('Escribe un guion');return;}
el('generar').disabled=true;el('muestra').disabled=true;el('voz').disabled=true;
el('audio').pause();el('audio').removeAttribute('src');el('audio').load();
el('descarga').hidden=true;
el('estado').textContent='Generando voz neuronal...';
try{
const r=await fetch('/voz',{
method:'POST',
headers:headers(),
body:JSON.stringify({texto:texto,voz:el('voz').value})
});
if(!r.ok)throw new Error((await r.json()).error || 'Servicio de voz no disponible');
if(audioUrl)URL.revokeObjectURL(audioUrl);
audioUrl=URL.createObjectURL(await r.blob());
el('audio').src=audioUrl;
el('descarga').href=audioUrl;
el('descarga').hidden=false;
el('estado').textContent='ElevenLabs · '+el('voz').selectedOptions[0].textContent+' · Audio listo. Presiona Play.';
}catch(e){
el('estado').textContent='Error: '+e.message;
}finally{
el('generar').disabled=false;el('muestra').disabled=false;el('voz').disabled=false;
}
}
async function animar(){
 const b=el('animar'), st=el('videoestado'); b.disabled=true;el('videolink').hidden=true;
 try{
 const img=el('retrato').files[0], aud=el('pista').files[0]||(audioUrl?await (await fetch(audioUrl)).blob():null);
 if(!img||!aud)throw Error('Selecciona una imagen y un audio MP3.');
 if(img.size>4000000||aud.size>2000000)throw Error('Archivos demasiado grandes.');
 const ctx=new AudioContext();let dur;try{dur=(await ctx.decodeAudioData(await aud.arrayBuffer())).duration;}finally{await ctx.close();}
 if(dur<5||dur>60)throw Error('El audio debe durar entre 5 y 60 segundos.');
 if(!confirm('Enviar imagen y audio a fal para generar video de '+dur.toFixed(1)+' segundos?'))return;
 const encode=blob=>new Promise((ok,no)=>{const f=new FileReader();f.onload=()=>ok(f.result.split(',')[1]);f.onerror=no;f.readAsDataURL(blob);});
 st.textContent='Enviando solicitud...';
 const call=async(path,data)=>{const r=await fetch(path,{method:'POST',headers:headers(),body:JSON.stringify(data)});const raw=await r.text();let d;try{d=JSON.parse(raw);}catch(e){throw Error('Servidor HTTP '+r.status+'; respuesta no JSON. Revisa historial fal.');}if(!r.ok)throw Error(d.error||d.message||('Servidor HTTP '+r.status));return d;};
 const job=await call('/video-iniciar',{imagen:await encode(img),audio:await encode(aud),tipo:img.type});
 for(let i=0;i<360;i++){st.textContent='Procesando video... '+job.id;await new Promise(r=>setTimeout(r,5000));const d=await call('/video-estado',{id:job.id});if(d.url){el('video').src=d.url;el('videolink').href=d.url;el('videolink').hidden=false;st.textContent='Video listo.';return;}}
 throw Error('Tiempo de espera agotado. No repitas la generación sin revisar el trabajo en fal.');
 }catch(e){st.textContent='Error: '+e.message;}finally{b.disabled=false;}
}
async function cine(){
const b=el('cinebtn'), st=el('cinestatus'); b.disabled=true;
try{
const f=el('cineimg').files[0], prompt=el('cineprompt').value.trim(), sec=Number(el('cinesec').value);
if(!f||!prompt||f.size>4000000)throw Error('Selecciona imagen JPG/PNG de hasta 4 MB y escribe la escena.');
if(!confirm('Generar '+sec+' segundos. Estimación sin descuento 
</body>
</html>"""

def eleven(path, payload=None):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise ValueError("Falta ELEVENLABS_API_KEY en Render.")
    req = urllib.request.Request("https://api.elevenlabs.io/v1/" + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json",
                 "Accept": "application/json" if payload is None else "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=40) as res:
        return res.read(), res.headers.get_content_type()

def voces():
    raw, _ = eleven("voices")
    return [{"id": v["voice_id"], "nombre": v["name"]} for v in json.loads(raw)["voices"]]

class Studio(BaseHTTPRequestHandler):
    def responder(self, code, tipo, datos):
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def json(self, code, data):
        self.responder(code, "application/json; charset=utf-8", json.dumps(data).encode())

    def autorizado(self):
        secret = os.environ.get("STUDIO_ACCESS_TOKEN", "")
        if not secret:
            self.json(503, {"error": "Configura STUDIO_ACCESS_TOKEN en Render para proteger tus créditos."})
            return False
        if not hmac.compare_digest(secret.encode(), self.headers.get("X-Studio-Access", "").encode()):
            self.json(401, {"error": "Introduce la clave privada del estudio y pulsa CARGAR VOCES."})
            return False
        return True

    def fallo(self, e):
        code = getattr(e, "code", None)
        msg = {401:"ElevenLabs: clave inválida o permisos insuficientes.",403:"ElevenLabs: acceso denegado.",429:"ElevenLabs: límite de uso.",402:"ElevenLabs: revisa créditos o plan.",422:"ElevenLabs: solicitud no válida."}.get(code)
        if not msg:
            msg = str(e) if isinstance(e, ValueError) else "ElevenLabs no respondió correctamente."
        self.json(502, {"error": msg})

    def do_GET(self):
        if urllib.parse.urlsplit(self.path).path in ("", "/", "/index.html"):
            self.responder(200, "text/html; charset=utf-8", PAGE.encode())
        elif urllib.parse.urlsplit(self.path).path == "/voces":
            if not self.autorizado(): return
            try: self.json(200, {"voces": voces(), "proveedor": "ElevenLabs"})
            except Exception as e: self.fallo(e)
        else: self.json(404, {"error": "Ruta no encontrada"})

    def video_api(self, path):
        if not self.autorizado(): return
        if not os.environ.get("FAL_KEY"):
            self.json(503, {"error":"Falta configurar FAL_KEY en Render."}); return
        stage = "preparación"
        try:
            import fal_client
            import base64
            import tempfile
            import subprocess
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 7500000: raise ValueError("Solicitud demasiado grande.")
            d = json.loads(self.rfile.read(n))
            model = "alibaba/happy-wan/image-to-video" if path.startswith("/cine-") else "heygen/avatar-6/image-to-video"
            if path == "/cine-iniciar":
                img = base64.b64decode(d["imagen"], validate=True)
                tipo = d.get("tipo")
                sec = d.get("sec")
                prompt = d.get("prompt")
                if tipo not in ("image/png","image/jpeg") or not 0 < len(img) <= 4000000 or sec not in (10,20,30,45) or not isinstance(prompt,str) or not 0 < len(prompt) <= 3000: raise ValueError("Entrada cinematográfica inválida.")
                if not (img.startswith(bytes.fromhex("89504e470d0a1a0a")) if tipo=="image/png" else img.startswith(bytes.fromhex("ffd8ff"))): raise ValueError("Imagen inválida.")
                stage = "subida de imagen cinematográfica"
                url = fal_client.upload(img,tipo)
                stage = "inicio cinematográfico"
                job = fal_client.submit(model,arguments={"start_image_url":url,"prompt":prompt,"duration":sec,"resolution":"720p","aspect_ratio":"16:9","audio":False,"enable_safety_checker":True})
                self.json(200,{"id":job.request_id}); return
            if path == "/video-iniciar":
                img = base64.b64decode(d["imagen"], validate=True)
                aud = base64.b64decode(d["audio"], validate=True)
                tipo = d.get("tipo")
                if len(img)>4000000 or len(aud)>2000000 or tipo not in ("image/png","image/jpeg"): raise ValueError("Archivos inválidos.")
                if not (img.startswith(b"\x89PNG\r\n\x1a\n") if tipo=="image/png" else img.startswith(b"\xff\xd8\xff")): raise ValueError("Imagen inválida.")
                with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
                    f.write(aud); f.flush()
                    import mutagen.mp3
                    duration = mutagen.mp3.MP3(f.name).info.length
                if not 5 <= duration <= 60: raise ValueError("Audio fuera del límite de 5–60 segundos.")
                stage = "subida de imagen"
                image_url = fal_client.upload(img, tipo)
                stage = "subida de audio"
                audio_url = fal_client.upload(aud, "audio/mpeg")
                stage = "inicio de animación"
                job = fal_client.submit(model, arguments={"image_url":image_url,"audio_url":audio_url})
                self.json(200, {"id":job.request_id})
            else:
                rid = d.get("id","")
                if not isinstance(rid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",rid): raise ValueError("ID inválido.")
                stage = "consulta de estado"
                status = fal_client.status(model,rid,with_logs=False)
                if isinstance(status,fal_client.Completed):
                    stage = "descarga de resultado"
                    result = fal_client.result(model,rid)
                    url = result["video"]["url"]
                    if urllib.parse.urlsplit(url).scheme != "https": raise ValueError("URL inválida.")
                    self.json(200, {"url":url})
                else: self.json(200, {"pendiente":True})
        except ValueError as e: self.json(400, {"error":str(e)})
        except Exception as e:
            response = getattr(e, "response", None)
            code = getattr(response, "status_code", None) or getattr(e, "status_code", None) or getattr(e, "code", None)
            code = code if isinstance(code, int) and 100 <= code <= 599 else None
            hint = {401:"Revisa FAL_KEY.",403:"Revisa permisos y saldo.",402:"Revisa saldo.",429:"Revisa límites y saldo.",404:"Revisa disponibilidad del modelo.",422:"Revisa parámetros del modelo."}.get(code, "Revisa configuración del proveedor.")
            print("Video error:", stage, type(e).__name__, "HTTP", code, flush=True)
            self.json(502, {"error": "fal: "+stage+"; HTTP "+str(code or "desconocido")+". "+hint})

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path in ("/video-iniciar","/video-estado","/cine-iniciar","/cine-estado"):
            self.video_api(urllib.parse.urlsplit(self.path).path); return
        if urllib.parse.urlsplit(self.path).path != "/voz":
            self.json(404, {"error": "Ruta no encontrada"})
            return
        if not self.autorizado(): return
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 20000: raise ValueError("Solicitud inválida.")
            d = json.loads(self.rfile.read(n))
            texto, voz = d.get("texto", ""), d.get("voz", "")
            if not isinstance(texto, str) or not texto.strip() or len(texto)>3000 or not isinstance(voz,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",voz):
                raise ValueError("Texto o voz inválidos.")
            if voz not in {v["id"] for v in voces()}: raise ValueError("Voz no disponible.")
            audio, tipo = eleven("text-to-speech/"+urllib.parse.quote(voz,safe="")+"?output_format=mp3_44100_128", {"text":texto,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.45,"similarity_boost":0.75}})
            if not audio or not tipo.startswith("audio/"): raise ValueError("ElevenLabs no devolvió audio.")
            self.responder(200,"audio/mpeg",audio)
        except Exception as e: self.fallo(e)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT",10000))), Studio).serve_forever()+(sec*0.1).toFixed(2)+'; confirma el precio vigente en fal.'))return;
const call=async(path,data)=>{const r=await fetch(path,{method:'POST',headers:headers(),body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw Error(d.error||'HTTP '+r.status);return d;};
const imagen=await new Promise((ok,no)=>{const fr=new FileReader();fr.onload=()=>ok(fr.result.split(',')[1]);fr.onerror=no;fr.readAsDataURL(f);});
st.textContent='Enviando escena...';
const job=await call('/cine-iniciar',{imagen,tipo:f.type,prompt,sec});
for(let i=0;i<360;i++){st.textContent='Procesando '+job.id;await new Promise(r=>setTimeout(r,5000));const d=await call('/cine-estado',{id:job.id});if(d.url){el('cinevideo').src=d.url;el('cinelink').href=d.url;el('cinelink').hidden=false;st.textContent='Escena lista';return;}}
throw Error('Tiempo agotado. Revisa historial fal antes de repetir.');
}catch(e){st.textContent='Error: '+e.message;}finally{b.disabled=false;}
}
</script>
</body>
</html>"""

def eleven(path, payload=None):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise ValueError("Falta ELEVENLABS_API_KEY en Render.")
    req = urllib.request.Request("https://api.elevenlabs.io/v1/" + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json",
                 "Accept": "application/json" if payload is None else "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=40) as res:
        return res.read(), res.headers.get_content_type()

def voces():
    raw, _ = eleven("voices")
    return [{"id": v["voice_id"], "nombre": v["name"]} for v in json.loads(raw)["voices"]]

class Studio(BaseHTTPRequestHandler):
    def responder(self, code, tipo, datos):
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def json(self, code, data):
        self.responder(code, "application/json; charset=utf-8", json.dumps(data).encode())

    def autorizado(self):
        secret = os.environ.get("STUDIO_ACCESS_TOKEN", "")
        if not secret:
            self.json(503, {"error": "Configura STUDIO_ACCESS_TOKEN en Render para proteger tus créditos."})
            return False
        if not hmac.compare_digest(secret.encode(), self.headers.get("X-Studio-Access", "").encode()):
            self.json(401, {"error": "Introduce la clave privada del estudio y pulsa CARGAR VOCES."})
            return False
        return True

    def fallo(self, e):
        code = getattr(e, "code", None)
        msg = {401:"ElevenLabs: clave inválida o permisos insuficientes.",403:"ElevenLabs: acceso denegado.",429:"ElevenLabs: límite de uso.",402:"ElevenLabs: revisa créditos o plan.",422:"ElevenLabs: solicitud no válida."}.get(code)
        if not msg:
            msg = str(e) if isinstance(e, ValueError) else "ElevenLabs no respondió correctamente."
        self.json(502, {"error": msg})

    def do_GET(self):
        if urllib.parse.urlsplit(self.path).path in ("", "/", "/index.html"):
            self.responder(200, "text/html; charset=utf-8", PAGE.encode())
        elif urllib.parse.urlsplit(self.path).path == "/voces":
            if not self.autorizado(): return
            try: self.json(200, {"voces": voces(), "proveedor": "ElevenLabs"})
            except Exception as e: self.fallo(e)
        else: self.json(404, {"error": "Ruta no encontrada"})

    def video_api(self, path):
        if not self.autorizado(): return
        if not os.environ.get("FAL_KEY"):
            self.json(503, {"error":"Falta configurar FAL_KEY en Render."}); return
        stage = "preparación"
        try:
            import fal_client
            import base64
            import tempfile
            import subprocess
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 7500000: raise ValueError("Solicitud demasiado grande.")
            d = json.loads(self.rfile.read(n))
            model = "heygen/avatar-6/image-to-video"
            if path == "/video-iniciar":
                img = base64.b64decode(d["imagen"], validate=True)
                aud = base64.b64decode(d["audio"], validate=True)
                tipo = d.get("tipo")
                if len(img)>4000000 or len(aud)>2000000 or tipo not in ("image/png","image/jpeg"): raise ValueError("Archivos inválidos.")
                if not (img.startswith(b"\x89PNG\r\n\x1a\n") if tipo=="image/png" else img.startswith(b"\xff\xd8\xff")): raise ValueError("Imagen inválida.")
                with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
                    f.write(aud); f.flush()
                    import mutagen.mp3
                    duration = mutagen.mp3.MP3(f.name).info.length
                if not 5 <= duration <= 60: raise ValueError("Audio fuera del límite de 5–60 segundos.")
                stage = "subida de imagen"
                image_url = fal_client.upload(img, tipo)
                stage = "subida de audio"
                audio_url = fal_client.upload(aud, "audio/mpeg")
                stage = "inicio de animación"
                job = fal_client.submit(model, arguments={"image_url":image_url,"audio_url":audio_url})
                self.json(200, {"id":job.request_id})
            else:
                rid = d.get("id","")
                if not isinstance(rid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",rid): raise ValueError("ID inválido.")
                stage = "consulta de estado"
                status = fal_client.status(model,rid,with_logs=False)
                if isinstance(status,fal_client.Completed):
                    stage = "descarga de resultado"
                    result = fal_client.result(model,rid)
                    url = result["video"]["url"]
                    if urllib.parse.urlsplit(url).scheme != "https": raise ValueError("URL inválida.")
                    self.json(200, {"url":url})
                else: self.json(200, {"pendiente":True})
        except ValueError as e: self.json(400, {"error":str(e)})
        except Exception as e:
            response = getattr(e, "response", None)
            code = getattr(response, "status_code", None) or getattr(e, "status_code", None) or getattr(e, "code", None)
            code = code if isinstance(code, int) and 100 <= code <= 599 else None
            hint = {401:"Revisa FAL_KEY.",403:"Revisa permisos y saldo.",402:"Revisa saldo.",429:"Revisa límites y saldo.",404:"Revisa disponibilidad del modelo.",422:"Revisa parámetros del modelo."}.get(code, "Revisa configuración del proveedor.")
            print("Video error:", stage, type(e).__name__, "HTTP", code, flush=True)
            self.json(502, {"error": "fal: "+stage+"; HTTP "+str(code or "desconocido")+". "+hint})

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path in ("/video-iniciar","/video-estado"):
            self.video_api(urllib.parse.urlsplit(self.path).path); return
        if urllib.parse.urlsplit(self.path).path != "/voz":
            self.json(404, {"error": "Ruta no encontrada"})
            return
        if not self.autorizado(): return
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 20000: raise ValueError("Solicitud inválida.")
            d = json.loads(self.rfile.read(n))
            texto, voz = d.get("texto", ""), d.get("voz", "")
            if not isinstance(texto, str) or not texto.strip() or len(texto)>3000 or not isinstance(voz,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",voz):
                raise ValueError("Texto o voz inválidos.")
            if voz not in {v["id"] for v in voces()}: raise ValueError("Voz no disponible.")
            audio, tipo = eleven("text-to-speech/"+urllib.parse.quote(voz,safe="")+"?output_format=mp3_44100_128", {"text":texto,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.45,"similarity_boost":0.75}})
            if not audio or not tipo.startswith("audio/"): raise ValueError("ElevenLabs no devolvió audio.")
            self.responder(200,"audio/mpeg",audio)
        except Exception as e: self.fallo(e)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT",10000))), Studio).serve_forever()