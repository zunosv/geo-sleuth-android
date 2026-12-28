"""Test the deployed web entrypoint without personal photos."""
import json,re,time,zipfile
from urllib.request import Request,urlopen
from urllib.error import URLError
base='http://127.0.0.1:8765'
for _ in range(40):
    try:
        page=urlopen(base).read().decode()
        break
    except URLError:time.sleep(1)
token=re.search('name="case" content="([^"]+)"',page)[1]
def request(path,data=None):
    return json.load(urlopen(Request(base+path,headers={'X-Case':token},data=data),timeout=20))
def wait(stage):
    last=''
    for _ in range(250):
        state=request('/state')
        if state['message']!=last:
            last=state['message']
            print(last,flush=True)
        if state['stage']==stage:return state
        assert state['stage']!='setupError'
        time.sleep(2)
    raise TimeoutError()
wait('ready')
with zipfile.ZipFile('out/upstream.zip') as archive:
    filename=next(i for i in archive.namelist() if i.endswith('/docs/case/01-photo.jpg'))
    request('/analyze',archive.read(filename))
result=wait('done')
assert result.get("result",{}).get("informe"),result["message"]
assert result.get('summary'),result['message']
assert 'GPS' in result['summary']
request('/clear',b'')
assert not request('/state').get('summary')
print('OK')
