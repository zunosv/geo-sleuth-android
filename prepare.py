"""Package the complete upstream skill at a reviewed revision."""
from pathlib import Path
import hashlib, subprocess, zipfile, sys
rev = '4f62919e0df45241148ccdd681bf51521a644534'
source = Path('out/upstream.zip')
if not source.exists():
    subprocess.run(['curl','-fsSL','--retry','3',f'https://codeload.github.com/Oldcircle/geo-sleuth/zip/{rev}','-o',str(source)],check=True)
if hashlib.sha256(source.read_bytes()).hexdigest() != '6288b251f0cd956e8b9b462401e5e89f2b9c32be866bde9317c5290e6193e5ce':
    sys.exit('Revisar el archivo original. La suma SHA-256 cambió.')
root='geo-sleuth-'+rev+'/'
with zipfile.ZipFile(source) as z, zipfile.ZipFile('assets/agent.zip','w',zipfile.ZIP_DEFLATED) as bundle:
    for name in z.namelist():
        if not name.startswith(root) or name.endswith('/'): continue
        rel=name[len(root):]
        if rel.startswith('skills/'):
            bundle.writestr('.agents/'+rel,z.read(name))
        elif rel in ('LICENSE','README.md'):
            bundle.writestr('upstream/'+rel,z.read(name))
    bundle.write('analizar.sh')
    for key in ['LICENSE','skills/geo-sleuth/data/calling_codes.json','skills/geo-sleuth/data/README.md']:
        Path('assets',Path(key).name).write_bytes(z.read(root+key))
