const $=id=>document.getElementById(id), show=(id,yes)=>$(id).hidden=!yes, put=(id,v)=>$(id).textContent=v||'';
const token=document.querySelector('meta[name=case]').content;
let last='', busy=false, pic, src, before, timer;
function error(msg){put('error',msg);show('error',!!msg)}
function options(){
 const full=$('full').checked;
 put('privacy',full?'La foto se procesa en tu Codespace y se comparte con Codex. Se consultan servicios de mapas. Aplican los límites de tu cuenta.':'Se procesa en tu Codespace con GPS, recortes y reconocimiento de texto. No se envía a Codex.');
 put('analyze',full?'Investigar ubicación':'Leer GPS y texto');
 $('analyze').disabled=!pic||busy;
}
$('full').onchange=options;
$('file').onchange=()=>{
 const f=$('file').files[0];if(!f)return;
 if(f.size>24000000||!['image/jpeg','image/png'].includes(f.type)){error('Elegí un JPEG o PNG de hasta 24 MB.');return}
 error('');pic=f;if(src)URL.revokeObjectURL(src);
 src=URL.createObjectURL(f);$('preview').src=src;show('preview',true);show('art',false);
 put('size',(f.size/1e6).toFixed(2)+' MB');put('choose','Cambiar foto');options();
};
function result(s){
 const r=s.result||{}, pt=(lat,lon)=>Number.isFinite(lat)&&Number.isFinite(lon)&&Math.abs(lat)<=90&&Math.abs(lon)<=180;
 const pair=pt(r.lat,r.lon)?[r.lat,r.lon]:s.gps;
 const valid=Array.isArray(pair)&&pt(...pair);
 put('confidence',r.confianza?'Confianza estimada · '+r.confianza:'Lectura inicial');
 put('place',r.lugar||(valid?'GPS de la imagen':'Sin ubicación confirmada'));
 put('report',r.informe||'');put('details',s.summary||'Sin datos');$('evidence').open=!r.informe;
 show('mapBox',valid);show('osm',false);show('map',true);$('osm').removeAttribute('src');
 put('coords',valid?((pt(r.lat,r.lon)?'Estimación':'GPS')+' · '+pair.join(', ')):'');
 if(valid){
  const [a,b]=pair;
  $('maps').href='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(pair.join(','));
  $('map').onclick=()=>{let d=r.confianza==='Baja'?0.25:0.012;
   $('osm').src='https://www.openstreetmap.org/export/embed.html?bbox='+[b-d,a-d,b+d,a+d].join('%2C')+'&layer=mapnik&marker='+a+'%2C'+b;
   show('map',false);show('osm',true)};
 }
 $('save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([['confidence','place','coords','report','details'].map(k=>$(k).textContent).join('\n\n')],{type:'text/plain;charset=utf-8'}));a.download='GeoSleuth.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};
}
function render(s){
 const t=s.stage, ready=t==='ready', active=t==='busy', login=t==='login', done=t==='done';
 if(active)put('hint','Comandos completados: '+s.steps+' · '+Math.max(0,Math.floor((Date.now()/1000-s.started)/60))+' min. Podés volver a esta página mientras el entorno siga activo.');
 const signature=JSON.stringify(s);
 if(signature===last)return;last=signature;
 put('title',done?'Resultado':active?'Investigando…':'¿Dónde se tomó?');
 show('status',!ready||!['Equipo listo','Listo para otra foto','Cuenta conectada','Sesión actualizada'].includes(s.message));
 put('tag',active?'En curso':done?'Análisis':login?'Acceso privado':ready?'Cuenta':'Entorno privado');
 put('message',s.message);show('progress',active||login||t==='setup');
 if(!active)put('hint',login?'Autorizá solo tu propio Codespace en OpenAI. No compartas el código. Volvé a esta pantalla al terminar.':t==='setup'?'El primer inicio puede tardar varios minutos.':'');
 show('device',login&&s.code&&s.authurl);if(login&&s.code&&s.authurl){put('code',s.code);$('signin').href=s.authurl}
 show('retry',t==='setupError');show('cancel',active);show('upload',ready);show('account',ready);show('results',done&&!!(s.summary||s.result));
 if(done&&!s.summary&&!s.result){show('results',true);result(s);show('save',false);show('evidence',false)}
 if(done&&(s.summary||s.result)){show('save',true);show('evidence',true);result(s)}
 if(ready){
  if(before!==s.signed){$('full').checked=s.signed;before=s.signed}
  $('full').disabled=!s.signed;show('connect',!s.signed);show('logout',s.signed);show('intro',!s.signed);
  put('connection',s.signed?'Codex conectado':'Activá el análisis completo');
  put('desc',s.signed?'Geo Sleuth compara pistas y elige qué herramientas usar.':'Conectá Codex para comparar mapas, relieve y vistas de calle.');
  options();
 }
}
async function sync(){
 clearTimeout(timer);
 try{
  const response=await fetch('/state',{headers:{'X-Case':token},cache:'no-store'});
  if(!response.ok)throw Error();const s=await response.json();if(!busy)render(s);
  if($('error').textContent.startsWith('Sin conexión'))error('');
 }catch{error('Sin conexión. Si reiniciaste Codespaces, recargá la página.')}
 timer=setTimeout(sync,2400)
}
async function action(id){
 if(busy)return;busy=true;error('');options();
 try{
  let r=await fetch('/'+id,{method:'POST',headers:{'X-Case':token,'X-Reverse':$('reverse').checked?'yes':'no','X-Full':$('full').checked?'yes':'no'},body:id==='analyze'?pic:null});
  if(!r.ok)throw Error();
  if(id==='clear'){location.reload();return}
  if(id==='analyze')window.scrollTo(0,0);
 }catch{error('No se pudo completar la solicitud. Revisá la conexión y el archivo.')}
 finally{busy=false;options();await sync()}
}
for(const id of ['analyze','clear','cancel','logout','retry'])$(id).onclick=()=>action(id);
$('connect').onclick=()=>action('login');
sync();
