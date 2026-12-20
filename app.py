
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Carlos Studio 4.0</title>
<style>
*{box-sizing:border-box}
body{background:#090e1a;color:white;font-family:Arial;margin:0;padding:20px}
main{max-width:800px;margin:auto}
h1{color:#eac36a}
.panel{background:#151e30;padding:22px;border-radius:16px;margin:18px 0}
input,textarea,select,button{width:100%;padding:14px;margin:8px 0 18px;border-radius:9px;font-size:16px}
input,textarea,select{background:#222e44;color:white;border:1px solid #46536b}
button{background:#eac36a;color:#101522;border:0;font-weight:bold;cursor:pointer}
small{color:#aab8cc}
pre{white-space:pre-wrap}
</style>
</head>
<body>
<main>
<h1>CARLOS STUDIO 4.0</h1>
<p>AI Video Studio Ultimate</p>
<div class="panel">
<h2>Nuevo proyecto</h2>
<label>Nombre del proyecto</label>
<input id="nombre" value="Carlos Reconco">
<label>Guion del video</label>
<textarea id="guion" rows="6" placeholder="Escribe tu historia"></textarea>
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
<button onclick="guardar()">GUARDAR PROYECTO</button>
<button onclick="voz()">PROBAR NARRACION</button>
<pre id="estado"></pre>
</div>
<div class="panel">
<h2>Motor de produccion</h2>
<p>Servidor: Activo</p>
<p>Animacion IA: Pendiente de conectar</p>
<p>Sincronizacion labial: Pendiente</p>
<p>Exportacion MP4: Pendiente</p>
<small>Version inicial de la interfaz.</small>
</div>
</main>
<script>
function guardar(){
const p={};
for(const id of ['nombre','guion','duracion','formato','estilo']){
p[id]=document.getElementById(id).value;
}
localStorage.setItem('carlosProyecto',JSON.stringify(p));
document.getElementById('estado').textContent='Proyecto guardado en este navegador.';
}
function voz(){
if(!('speechSynthesis' in window)){
document.getElementById('estado').textContent='Narracion no disponible en este navegador.';
return;
}
const texto=document.getElementById('guion').value;
if(!texto){alert('Escribe primero tu guion');return;}
speechSynthesis.cancel();
const v=new SpeechSynthesisUtterance(texto);
v.lang='es-US';
speechSynthesis.speak(v);
}
try{
const p=JSON.parse(localStorage.getItem('carlosProyecto')||'{}');
for(const id of Object.keys(p)){
const e=document.getElementById(id);
if(e)e.value=p[id];
}
}catch(e){}
</script>
</body>
</html>"""

class Studio(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

HTTPServer(
    ("0.0.0.0", int(os.environ.get("PORT", 10000))),
    Studio
).serve_forever()
