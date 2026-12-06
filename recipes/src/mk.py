import json,subprocess,hashlib,os
from urllib.parse import quote
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
subprocess.run(['python3','build.py'],check=True)
from ing import I
from wikimap import M
from imgfiles import T,SIMILAR
OUT=os.environ.get('OUT',os.path.join(HERE,'..','data.js') if os.path.basename(HERE)=='src' else '/home/user/gym-log/recipes/data.js')
def paths(fn):
    h=hashlib.md5(fn.encode('utf-8')).hexdigest()
    q=quote(fn,safe="(),'!-_.")
    return h[0]+'/'+h[:2]+'/'+q
d=json.load(open('data.json'))
for r in d['r']:
    k=r.pop('img','') or ''
    exact=k.startswith('=');k=k.lstrip('=')
    if k:
        fn=T.get(k,k if '.' in k else None); sim=0 if exact else 1
    elif r['n'] in M:
        t=M[r['n']]; fn=T[t]; sim=1 if t in SIMILAR else 0
    else: fn=None
    if fn: r['im']=[paths(fn), sim, fn]
d['w']={k:[v[8],v[9]] for k,v in I.items()}
open(OUT,'w').write('window.D='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';')
print('wrote',OUT,len(d['r']))
