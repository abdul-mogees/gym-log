import re,json,glob,sys
from fractions import Fraction
from ing import I,STAPLE_AISLES,STAPLE_IDS
U={'g':1,'kg':1000,'ml':None,'l':None,'tsp':None,'tbsp':None,'cup':None,'pc':None}
def grams(iid,q,u):
    n,ur,a,e,k,p,c,f,cup,pc,pick=I[iid]
    if u=='g':return q
    if u=='kg':return q*1000
    if u in('ml','l'):return q*(1000 if u=='l' else 1)*(cup or 240)/240
    if u=='cup':return q*cup
    if u=='tbsp':return q*cup/16
    if u=='tsp':return q*cup/48
    if u=='pc':
        if pc is None:raise ValueError(f'{iid} has no piece weight')
        return q*pc
TYPES={'breakfast','main','snack','sweet','side','drink'}
EQ=['oven','airfryer','grill','blender','pressure','microwave']
import re as _re
EQRX={'oven':r'\boven\b|\bbake','airfryer':r'air[ -]?fr[iy]','grill':r'\bgrill|\bbbq\b|over (?:hot )?coals|barbecue|skewers? over','blender':r'\bblend|\bblender|chopper','pressure':r'pressure cooker','microwave':r'microwave'}
out=[];errs=[]
for fn in sorted(glob.glob('r*.txt')):
    for blk in open(fn).read().split('\n@ ')[0:]:
        blk=blk.strip()
        if not blk:continue
        if blk.startswith('@ '):blk=blk[2:]
        lines=blk.split('\n')
        h=[x.strip() for x in lines[0].split('|')]
        try:
            name,urdu,typ,mins,ease,serves,emoji=h[:7];tags=[t.strip() for t in (h[7] if len(h)>7 else '').split(',') if t.strip()];img=h[8] if len(h)>8 else ''
            assert typ in TYPES,typ; assert ease in('Easy','Medium','Hard'),ease
            ings=[];N=[0,0,0,0]
            for tok in lines[1].split(','):
                tok=tok.strip();m=re.match(r'^(\w+)\s+([\d./]+)\s*([a-z]*)$',tok)
                if not m:raise ValueError('bad token '+tok)
                iid,q,u=m.group(1),float(Fraction(m.group(2))),m.group(3) or 'pc'
                if iid not in I:raise ValueError('unknown '+iid)
                if u not in U:raise ValueError('unit '+u)
                g=grams(iid,q,u)
                d=I[iid];N=[N[0]+g*d[4]/100,N[1]+g*d[5]/100,N[2]+g*d[6]/100,N[3]+g*d[7]/100]
                ings.append([iid,q,u])
            steps=[l[1:].strip() for l in lines[2:] if l.startswith('>')]
            light=' '.join(l[1:].strip() for l in lines[2:] if l.startswith('~'))
            s=int(serves);ns=[round(x/s) for x in N]
            tags=[t for t in tags if t!='gym']
            txt=' '.join(steps).lower()
            for e,rx in EQRX.items():
                if e not in tags and _re.search(rx,txt): tags.append(e)
            tags=[t for t in tags if t!='noeq']
            if (ns[1]>=25 or (ns[1]>=20 and ns[1]*4>=0.25*max(ns[0],1))) and ns[3]*9<=0.5*max(ns[0],1): tags.append('gym')
            out.append(dict(n=name,u=urdu,t=typ,m=int(mins),e=ease,s=s,em=emoji,tg=tags,i=ings,st=steps,l=light,nu=ns,img=img))
        except Exception as ex: errs.append(f'{fn}: {lines[0][:40]} -> {ex}')
names=[r['n'] for r in out]
dups={x for x in names if names.count(x)>1}
if dups: errs.append('dups '+str(dups))
print('\n'.join(errs)); print(len(out),'recipes', {t:sum(r['t']==t for r in out) for t in TYPES})
if '-v' in sys.argv:
    for r in out: print(f"{r['nu']}  {r['n']} ({r['s']})")
ingj={k:[v[0],v[1],v[2],v[3],v[10], 1 if (v[2] in STAPLE_AISLES or k in STAPLE_IDS) else 0] for k,v in I.items()}
json.dump({'r':out,'i':ingj},open('data.json','w'),ensure_ascii=False,separators=(',',':'))
