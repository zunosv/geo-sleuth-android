"""Deterministic adapter for the upstream Geo Sleuth scripts."""
import json, re, sys, time
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]/'out/caso/.agents/skills/geo-sleuth/scripts'

def point(p):
    return isinstance(p,(list,tuple)) and len(p)==2 and all(isinstance(n,(float,int)) and abs(n)<=lim for n,lim in zip(p,(90,180)))

def investigate(folder,raw,gps,area,online,deep,run,update):
    import importlib
    if str(SCRIPTS) not in sys.path:sys.path.insert(0,str(SCRIPTS))
    importlib.invalidate_caches()
    import board,clues,geo
    notes=[]
    b=dict(candidates={},evidence=[],clues={})
    pts={}
    def record(name,pos,kind,ratio):
        if not point(pos):return
        alias=next((n for n,p in pts.items() if geo.distance(pos,p)<45),None)
        if alias:name=alias
        else:
            if name in pts:name+=f' ({len(pts)+1})'
            pts[name]=pos
            b['candidates'][name]={'level':'point'}
        if any(e['candidate']==name and e['clue']==kind for e in b['evidence']):return
        b['clues'][kind]={'status':{'GPS':'read','Vista de calle':'computed'}.get(kind,'inferred')}
        b['evidence'].append({'candidate':name,'clue':kind,'lr':ratio})
    def rank():
        return board._scores(b,'point','uniform')
    def load(f,default):
        try:return json.loads((folder/f).read_text())
        except (OSError,ValueError):return default
    def call(script,args,seconds=45):
        return run(['uv','run',str(SCRIPTS/(script+'.py')),*args],folder,seconds)==0
    if point(gps):
        record('GPS de la foto',gps,'GPS',25)
        notes.append('El GPS procede del archivo y puede estar alterado.')
    countries=set()
    texts=[]
    for line in raw.get('ocr',[]):
        if float(line.get('conf') or 0)<0.70:continue
        text=line['text'].strip()
        for num in re.findall(r'\+\d[\d ()-]{2,18}',text):
            countries.update(x['country'] for x in clues.lookup_calling_code(num)['matches'])
        if 5<=len(text)<=75 and not re.search(r'[@:/]|\d{4}',text) and len(text.split())>=2:
            texts.append(text)
    if countries:notes.append('Prefijo telefónico compatible con '+', '.join(sorted(countries)[:5])+'. No prueba dónde se tomó la foto.')
    queries={}
    def add(value,source):
        value=' '.join(value.split()).strip()
        if 3<=len(value)<=85 and value[0].isalnum() and not re.search(r'[@:/]|\d{5}',value):
            queries.setdefault(value,source)
    for cat in ('place','city'):
        votes=raw.get('votes',{}).get(cat,{})
        for name in sorted(votes,key=lambda k:-len(votes[k]))[:2]:add(name,'Búsqueda inversa')
    for entry in raw.get('rev',[]):
        if entry.get('error') or entry.get('refused'):continue
        for guess in entry.get('guess',[])[:1]:
            if isinstance(guess,str):add(re.sub('^Image appears to contain:?','',guess),'Búsqueda inversa')
    for value in texts:add(value,'Texto de la foto')
    if online and not point(gps):
        batch=list(queries.items())[:3]
        if area:batch.append((area,'Zona indicada'))
        for i,(keyword,kind) in enumerate(batch):
            if i:time.sleep(1.2)
            update(message='Buscando lugares en OpenStreetMap')
            out=f'poi{i}.json'
            args=[keyword,'--sources','osm','--limit','4','--out',out]
            if area and keyword!=area:args+=['--city',area]
            if not call('poi',args,30):
                notes.append('Falló una consulta de lugares.');continue
            for name,p in load(out,{}).items():
                record(re.sub(r'^\d+ ','',name),p,kind,1.05 if kind=='Zona indicada' else 2)
        if batch and not pts:notes.append('OpenStreetMap no devolvió ubicaciones útiles para estas pistas.')
    if queries:notes.append('Pistas de búsqueda: '+' · '.join(list(queries)[:5]))
    ranked=rank()
    if ranked and deep and online:
        shortlist={str(i):pts[row['name']] for i,row in enumerate(ranked[:6])}
        (folder/'targets.json').write_text(json.dumps(shortlist))
        update(message='Buscando vistas de calle cercanas')
        items='views.index.json'
        usable=call('gsv',['targets','--points','targets.json','--per','2','--out',items],130) and load(items,[])
        if usable:
            update(message='Comparando la escena con DINOv2 y SIFT')
            ok=call('match',['rank','--query','foto.jpg','--items',items,'--render','gsv','--refine','sift','--out','matches.json','--sheet','street.jpg'],1200)
            matches=load('matches.json',[]) if ok else []
            if matches:
                best=matches[0]
                hit=next((v for v in usable if v['id']==best.get('id') and v['heading']==best.get('heading')),None)
                count=best.get('inliers') or 0
                if hit and count>=15:
                    record('Vista de calle',hit['target'],'Vista de calle',5)
                    notes.append(f'La mejor vista aporta {count} coincidencias geométricas. Compará las estructuras antes de confirmar.')
                    ranked=rank()
                else:notes.append('La comparación de calle no confirmó una coincidencia geométrica.')
            else:notes.append('No se completó la comparación de imágenes de calle.')
        else:notes.append('No se obtuvieron vistas de calle para estos puntos.')
        pos=pts[ranked[0]['name']]
        xy=','.join(map(str,pos))
        update(message='Preparando referencia satelital')
        downloaded=call('tiles',['fetch',xy,'--zoom','17','--radius','1','--out','sat.jpg'],90)
        missing=load('sat.json',{}).get('failed_tiles',9)
        if not downloaded or missing>=9:
            (folder/'sat.jpg').unlink(missing_ok=True)
            notes.append('No se obtuvo la imagen satelital.')
        elif missing:notes.append('Imagen satelital parcial. Faltan secciones del mapa.')
        update(message='Consultando la elevación del terreno')
        if call('terrain',['elev','--at',xy],90):
            elev=(folder/'last.log').read_text().strip().splitlines()
            if elev and re.fullmatch(r'-?\d+ m',elev[-1]):notes.append('Elevación estimada del terreno: '+elev[-1]+'.')
        else:notes.append("No se pudo consultar la elevación.")
    update(message='Clasificando las pistas con Geo Sleuth')
    label='Sin ubicación confirmada'
    lat=lon=None
    confidence='Insuficiente'
    if ranked:
        notes.append('Lugares para revisar:')
        for r in ranked[:6]:
            n=r['name']
            notes.append('• '+n+' · '+', '.join(map(str,pts[n]))+' ('+', '.join(e['clue'] for e in r['ev'])+')')
        top=ranked[0]
        evidence={e['clue'] for e in top['ev']}
        if point(gps) or ('Vista de calle' in evidence) or (len(ranked)==1 and evidence!={'Zona indicada'}) or (len(ranked)>1 and top['share']>ranked[1]['share'] and evidence!={'Zona indicada'}):
            label=top['name']
            lat,lon=pts[label]
            confidence='Media' if point(gps) or 'Vista de calle' in evidence else 'Baja'
        if not point(gps):notes.append('Las coordenadas pertenecen a lugares candidatos. La posición de la cámara sigue sin verificar.')
    if lat is None:notes.append('No hay suficientes pistas para elegir un punto. Probá con la foto original, un rótulo legible o una zona más específica.')
    return dict(lugar=label,lat=lat,lon=lon,confianza=confidence,informe='\n\n'.join(notes))
