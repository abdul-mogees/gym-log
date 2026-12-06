import glob,re,sys
D={}
for fn in sorted(glob.glob('./detail_*.txt')):
    cur=None
    for line in open(fn):
        line=line.rstrip('\n')
        if line.startswith('# '): cur=line[2:].strip(); D[cur]=[]
        elif line.startswith('>') and cur: D[cur].append(line)
done=set()
for fn in sorted(glob.glob('./r*_*.txt')):
    blocks=open(fn).read().split('\n@ ')
    out=[]
    for i,b in enumerate(blocks):
        pre='' if i==0 else '@ '
        body=b if i else b
        lines=(b[2:] if i==0 and b.startswith('@ ') else b).split('\n')
        name=lines[0].split('|')[0].strip()
        if name in D:
            new=[lines[0],lines[1]]+D[name]+[l for l in lines[2:] if not l.startswith('>')]
            lines=new; done.add(name)
        txt='\n'.join(lines)
        out.append(('@ ' if i==0 and b.startswith('@ ') else '')+txt)
    open(fn,'w').write('\n@ '.join(out))
miss=set(D)-done
print('applied',len(done),'unknown',miss)
