import struct,sys,json,re,collections
b=open(sys.argv[1],'rb').read()
doff=struct.unpack('>q',b[32:40])[0]; p=48
e=b.index(b'\0',p); print(b[p:e]); p=e+1
plat,tt,n=struct.unpack_from('<i?i',b,p); p+=9; print(plat,tt,n)
types=[]
for _ in range(n):
    cid,st,si=struct.unpack_from('<iBh',b,p); p+=7
    if cid==114 or si>=0: p+=16
    p+=16; types.append((cid,si))
    assert not tt
cnt=struct.unpack_from('<i',b,p)[0]; p+=4
O={}
for _ in range(cnt):
    p=(p+3)&~3; pid,bs,sz,ti=struct.unpack_from('<qqIi',b,p); p+=24; O[pid]=(doff+bs,sz,types[ti])
print(cnt,collections.Counter(v[2][0] for v in O.values()).most_common(6))
name={};comps={}
for k,(o,s,t) in O.items():
    if t[0]==1:
        c=struct.unpack_from('<i',b,o)[0]; comps[k]=[struct.unpack_from('<q',b,o+4+12*i+4)[0] for i in range(c)]
        q=o+4+12*c+4; l=struct.unpack_from('<i',b,q)[0]; name[k]=b[q+4:q+4+l].decode('utf8','replace')
T={}
for k,(o,s,t) in O.items():
    if t[0] in(224,4):
        go=struct.unpack_from('<q',b,o+4)[0]; r=struct.unpack_from('<10f',b,o+12); c=struct.unpack_from('<i',b,o+52)[0]
        ch=[struct.unpack_from('<q',b,o+60+12*i)[0] for i in range(c)]; q=o+56+12*c; fa=struct.unpack_from('<q',b,q+4)[0]
        T[k]=dict(go=go,rot=r[:4],scale=r[7:],ch=ch,fa=fa,rt=struct.unpack_from('<10f',b,q+12) if t[0]==224 else None)
nodes={}
for k,t in T.items():
    m=re.fullmatch(r'RuneNode_(\d+)(.*)',name.get(t['go'],''))
    if m:
        path=[];f=t['fa']
        while f in T: path.append(name[T[f]['go']]); f=T[f]['fa']
        nodes.setdefault(m[1],[]).append((m[2],t['rt'],t['scale'],path,t['go']))
print(len(nodes),[ (k,len(v)) for k,v in nodes.items() if len(v)>1][:5])
for k in list(nodes)[:4]: print(k,nodes[k])
print(collections.Counter(str(x[3]) for v in nodes.values() for x in v))
print(collections.Counter(tuple(x[1][:4])+tuple(x[1][6:]) for v in nodes.values() for x in v).most_common(6))
def tree(k,d):
    print('  '*d,name[T[k]['go']],[round(x,1) for x in T[k]['rt'] or ()],[round(x,2) for x in T[k]['scale']],[O[c][2] for c in comps[T[k]['go']]])
    if d<3:
        for c in T[k]['ch'][:6]: tree(c,d+1)
one=next(k for k,t in T.items() if name.get(t['go'])=='RuneNode_1'); tree(one,0)
ln=[(k,t) for k,t in T.items() if name.get(t['go'],'').startswith('RunePageNodeLine')]
for k,t in ln[:3]:
    print(name[t['go']],t['rt'],t['rot'])
    for c in comps[t['go']]: o,s,ty=O[c]; print(ty,s,b[o:o+min(s,200)].hex())
json.dump({k:[v[0][1][4],v[0][1][5]] for k,v in nodes.items()},open(sys.argv[2],'w'))
P={k:v[0][1][4:6] for k,v in nodes.items()}
print('x',min(p[0] for p in P.values()),max(p[0] for p in P.values()),'y',min(p[1] for p in P.values()),max(p[1] for p in P.values()))
