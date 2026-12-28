const $=id=>document.getElementById(id), show=(id,yes)=>$(id).hidden=!yes, put=(id,v)=>$(id).textContent=v||'';
const token=document.querySelector('meta[name=case]').content;
let last='', busy=false, pic, src, before, timer;
function error(msg){put('error',msg);show('error',!!msg)}
function options(){
 put('privacy','Geo Sleuth procesa la foto en tu entorno privado de GitHub. La búsqueda inversa es opcional.');
 $('deep').disabled=!$('online').checked;
 if(!$('online').checked)$('deep').checked=false;
 $('analyze').disabled=!pic||busy;
}
$('online').onchange=options;
$('file').onchange=()=>{
 const f=$('file').files[0];if(!f)return;
 if(f.size>24000000||!['image/jpeg','image/png'].includes(f.type)){error('Elegí un JPEG o PNG de hasta 24 MB.');return}
 error('');pic=f;if(src)URL.revokeObjectURL(src);
 src=URL.createObjectURL(f);$('preview').src=src;show('preview',true);show('art',false);
 put('size',(f.size/1e6).toFixed(2)+' MB');put('choose','Cambiar foto');options();
};
function result(s){
 const gallery=$('images');gallery.replaceChildren();
 for(const id of s.images||[]){
  const fig=document.createElement('details'),cap=document.createElement('summary'),img=new Image();
  cap.textContent=id==='sat'?'Referencia satelital · Google':'Vistas de calle · Google';
  img.style.width='100%';img.alt=cap.textContent;fig.append(cap,img);gallery.append(fig);
  fetch('/'+id,{headers:{'X-Case':token}}).then(r=>r.blob()).then(data=>img.src=URL.createObjectURL(data));
 }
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
 const t=s.stage, ready=t==='ready', active=t==='busy', done=t==='done';
 if(active)put('hint','Comandos completados: '+s.steps+' · '+Math.max(0,Math.floor((Date.now()/1000-s.started)/60))+' min. Podés volver a esta página mientras el entorno siga activo.');
 const signature=JSON.stringify(s);
 if(signature===last)return;last=signature;
 put('title',done?'Resultado':active?'Investigando…':'¿Dónde se tomó?');
 show('status',!ready);
 put('tag',active?'En curso':done?'Análisis':'Entorno privado');
 put('message',s.message);show('progress',active||t==='setup');
 if(!active)put('hint',t==='setup'?'El primer inicio puede tardar varios minutos.':'');
 show('retry',t==='setupError');show('cancel',active);show('upload',ready);show('results',done&&!!(s.summary||s.result));
 if(done&&!s.summary&&!s.result){show('results',true);result(s);show('save',false);show('evidence',false)}
 if(done&&(s.summary||s.result)){show('save',true);show('evidence',true);result(s)}
 if(ready)options();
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
  let r=await fetch('/'+id,{method:'POST',headers:{'X-Case':token,'X-Reverse':$('reverse').checked?'yes':'no','X-Online':$('online').checked?'yes':'no','X-Deep':$('deep').checked?'yes':'no','X-Area':encodeURIComponent($('area').value.trim())},body:id==='analyze'?pic:null});
  if(!r.ok)throw Error();
  if(id==='clear'){location.reload();return}
  if(id==='analyze')window.scrollTo(0,0);
 }catch{error('No se pudo completar la solicitud. Revisá la conexión y el archivo.')}
 finally{busy=false;options();await sync()}
}
for(const id of ['analyze','clear','cancel','retry'])$(id).onclick=()=>action(id);

sync();
