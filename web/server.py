"""Single-user Geo Sleuth, served only on the private forwarded port."""
import json, os, re, secrets, shutil, signal, subprocess, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WEB=Path(__file__).resolve().parent
ROOT=WEB.parent
OUT=ROOT/'out'
from engine import investigate
from urllib.parse import unquote
images={}
TOKEN=secrets.token_urlsafe()
lock=threading.RLock()
state=dict(stage='setup',message='Preparando el entorno',)
active=None
cancel=threading.Event()

env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','USER','TMPDIR','SSL_CERT_FILE','PLAYWRIGHT_BROWSERS_PATH','HTTPS_PROXY','HTTP_PROXY','NO_PROXY')}
env.update(GEO_DEVICE='cpu',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',UV_TORCH_BACKEND='cpu')
def update(**data):
    with lock: state.update(data)
def start(fn,*args):
    threading.Thread(target=fn,args=args,daemon=True).start()
def setup():
    try:
        with (OUT/'install.log').open('w') as log:
            proc=subprocess.Popen(['bash','instalar.sh'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            for line in proc.stdout:
                log.write(line)
                if line.startswith(('Verificando','Preparando','Comprobando')):update(message=line.strip())
            if proc.wait():raise RuntimeError()
        update(stage='ready',message='Equipo listo')
    except Exception:
        update(stage='setupError',message='No se completó la instalación. Reintentá o revisá out/install.log en tu entorno.')
def stop():
    if active and active.poll() is None:
        try:os.killpg(active.pid,signal.SIGKILL)
        except ProcessLookupError:pass
def run(cmd,folder,seconds):
    global active
    with lock:
        if cancel.is_set():raise InterruptedError()
        with (folder/"last.log").open("w") as out:
            active=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,
            stderr=subprocess.DEVNULL,text=True,errors='replace',start_new_session=True)
    p=active
    def timeout():
        if p.poll() is None:
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
    timer=threading.Timer(seconds,timeout);timer.start()
    try:
        rc=p.wait()
        with lock:state["steps"]+=1
        if cancel.is_set():raise InterruptedError()
        return rc
    finally:
        timer.cancel();timeout();active=None

def read(path,limit=9000):
    if path.is_symlink() or not path.is_file():return ''
    with path.open(errors='replace') as f:return f.read(limit)
def analyze(folder,reverse,online,deep,area):
    message='No se pudo terminar el análisis.'
    try:
        shutil.copytree(OUT/'caso'/'.agents',folder/'.agents')
        scripts='.agents/skills/geo-sleuth/scripts/'
        args=['uv','run',scripts+'intake.py','foto.jpg','--out-dir','intake']
        if not reverse:args.append('--no-rev')
        rc=run(args,folder,1100)
        intake=folder/'intake'
        if rc or not (intake/'intake.json').is_file():raise ValueError()
        meta=json.loads(read(intake/'exif.json') or '{}')
        gps=meta.get('gps_wgs84')
        raw=json.loads(read(intake/'intake.json',3000000) or '{}')
        rows=[]
        for k,name in [('model','Cámara'),('DateTimeOriginal','Fecha'),('focal_35mm','Focal equivalente (mm)'),('altitude_m','Altitud (m)'),('gps_wgs84','GPS')]:
            if k in meta:rows.append(f'{name}: {meta[k]}')
        if not gps:rows.append('La foto no contiene GPS legible.')
        if raw.get('status',{}).get('ocr')=='ok':
            rows.append('Texto detectado (puede tener errores):')
            rows.extend([str(item.get('text','')) for item in raw.get('ocr',[])[:32]] or ['Sin texto legible.'])
        else:rows.append('El lector de texto no estuvo disponible.')
        if reverse:rows.append('Resultados de búsqueda inversa: '+str(len(raw.get('rev',[]))))
        summary='\n'.join(rows)[:7000]
        update(gps=gps,summary=summary,message='Examinando evidencias')
        result=investigate(folder,raw,gps,area,online,deep,run,update)
        with lock:
            if cancel.is_set():raise InterruptedError()
            for key in ('street','sat'):
                path=folder/(key+'.jpg')
                if path.is_file() and path.stat().st_size<6000000:images[key]=path.read_bytes()
            update(images=list(images))
        update(result=result,stage='done',message='Informe listo')
    except InterruptedError:update(stage='done',message='Análisis cancelado')
    except Exception as exc:
        import traceback
        print(type(exc).__name__,[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(exc.__traceback__)],flush=True)
        update(stage='done',message=message if state.get('summary') else 'No se pudo procesar la foto. Probá con otra imagen JPEG o PNG.')
    finally:
        shutil.rmtree(folder,ignore_errors=True)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,data,kind='application/json',status=200):
        if not isinstance(data,bytes):data=json.dumps(data).encode()
        self.send_response(status)
        for k,v in {'Content-Type':kind,'Content-Length':str(len(data)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; img-src 'self' blob: data:; frame-src https://www.openstreetmap.org; style-src 'self' 'unsafe-inline'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'"}.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=='/':return self.reply((WEB/'index.html').read_bytes().replace(b'__TOKEN__',TOKEN.encode()),'text/html; charset=utf-8')
        if self.path=='/app.js':return self.reply((WEB/'app.js').read_bytes(),'text/javascript; charset=utf-8')
        if self.path in ('/street','/sat') and self.headers.get('X-Case')==TOKEN:
            data=images.get(self.path[1:])
            if data:return self.reply(data,'image/jpeg')
        if self.path=='/state'  and self.headers.get('X-Case')==TOKEN:
            with lock:return self.reply(state.copy())
        self.send_error(404)
    def do_POST(self):
        if self.headers.get('X-Case')!=TOKEN:return self.send_error(403)
        data=b''
        if self.path=='/analyze':
            try:
                n=int(self.headers['Content-Length'])
                if not 0<n<=24000000:raise ValueError()
                self.connection.settimeout(90)
                data=self.rfile.read(n)
                if len(data)!=n or not data.startswith((b'\xff\xd8\xff',b'\x89PNG\r\n\x1a\n')):raise ValueError()
            except Exception:return self.send_error(400)
        with lock:
            stage=state['stage']
            if self.path=='/retry' and stage=='setupError':
                update(stage='setup',message='Reintentando');start(setup)
            elif self.path=='/analyze' and stage=='ready':
                online=self.headers.get('X-Online')=='yes'
                deep=self.headers.get('X-Deep')=='yes'
                area=unquote(self.headers.get('X-Area',''))[:70].strip()
                if not area or not area[0].isalnum() or any(ord(x)<32 for x in area):area=''
                folder=Path(tempfile.mkdtemp(prefix='foto-',dir=OUT))
                (folder/'foto.jpg').write_bytes(data)
                cancel.clear()
                update(stage='busy',message='Leyendo metadatos, texto y recortes',steps=0,started=time.time())
                start(analyze,folder,self.headers.get('X-Reverse')=='yes',online,deep,area)
            elif self.path=='/cancel' and stage=='busy':
                cancel.set();stop()
            elif self.path=='/clear' and stage=='done':
                images.clear();state.clear();update(stage='ready',message='Listo para otra foto')
            else:return self.send_error(409)
            self.reply({'ok':True})

if __name__=='__main__':
    os.umask(0o077)
    OUT.mkdir(exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
    for old in OUT.glob('foto-*'):shutil.rmtree(old,ignore_errors=True)
    start(setup)
    server.serve_forever()
