import json,subprocess
subprocess.run(['python3','build.py'],check=True)
from ing import I
d=json.load(open('data.json'))
d['w']={k:[v[8],v[9]] for k,v in I.items()}
open('../data.js','w').write('window.D='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';')
