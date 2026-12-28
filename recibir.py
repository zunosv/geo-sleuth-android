"""Private one-use Codespaces upload, accepting a JPEG or the app's ZIP."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import os, sys, secrets, io, zipfile
from pathlib import Path
dest = Path(sys.argv[1])/'foto.jpg'
token=secrets.token_urlsafe()
page="""<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{background:#091522;color:#eaf5ff;font:18px system-ui;margin:8vw;max-width:500px}b{color:#74edc5}button,input{display:block;margin:24px 0;max-width:100%}button{background:#74edc5;border:0;border-radius:16px;font:bold 17px system-ui;padding:16px}</style>
<b>GEO SLEUTH / SV</b><h1>Analizar un lugar</h1>
Elegí el ZIP de la app o un JPEG de hasta 20 MB. La foto se enviará a tu Codespace y a Codex. El JPEG original puede contener GPS.
<input id="photo" type="file" accept=".jpg,.jpeg,.zip"><button id="go">Enviar para analizar</button><p id="msg"></p>
<script>go.onclick=async()=>{let f=photo.files[0];if(!f||f.size>20000000){msg.textContent='Elegí un archivo válido.';return}
go.disabled=true;msg.textContent='Enviando…';try{let r=await fetch('/',{method:'POST',headers:{'X-Case':'TOKEN'},body:f});if(!r.ok)throw Error();msg.textContent='Volvé a la terminal de Codespaces para ver el análisis.'}catch(e){msg.textContent='Revisá el archivo y la conexión.';go.disabled=false}}</script></html>"""
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(page.replace('TOKEN',token).encode())
    def do_POST(self):
        if self.headers.get('X-Case')!=token:
            return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=20000000: raise ValueError()
            data=self.rfile.read(size)
            if data.startswith(b'PK'):
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    if z.getinfo('foto.jpg').file_size>20000000: raise ValueError()
                    data=z.read('foto.jpg')
            if not data.startswith(b'\xff\xd8\xff'): raise ValueError()
            dest.write_bytes(data)
        except Exception:
            return self.send_error(400)
        self.send_response(200)
        self.end_headers()
with HTTPServer(('127.0.0.1',8765),Handler) as server:
    name=os.getenv('CODESPACE_NAME')
    domain=os.getenv('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app.github.dev')
    print('Abrí',f'https://{name}-8765.{domain}' if name else 'http://127.0.0.1:8765',flush=True)
    while not dest.exists(): server.handle_request()
