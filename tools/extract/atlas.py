# Rune icon atlas -> OUT/page/atlas.png + icons.json (sprite rects inside the atlas)
import struct,sys,json,os
S,R=sys.argv[1:3];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from ser import *
b,O=load(S+'/sa0.bin')
ak=find(b,O,687078895,'RuneIcon');o,sz,_=O[ak];blob=b[o:o+sz]
tk=find(b,O,28,pred=lambda n:n.startswith('sactx') and 'RuneIcon' in n)
W,H,px=tex(b,O,tk,R);assert (W,H)==(256,256),(W,H)
open(S+'/page/atlas.png','wb').write(png(W,H,px))
icons={l.split(',')[-1] for l in open(S+'/tbl/RuneInfoData.csv',encoding='utf-8-sig').read().replace('\r','').split('\n')[1:] if l}
out={}
for k,(o,s,c) in O.items():
    if c!=213:continue
    n=nm(b,o)
    if n not in icons:continue
    q=o+4+(len(n.encode())+3&~3);rect=struct.unpack_from('<4f',b,q)
    q+=16+8+16+4+8+4+4;key=b[q:q+24];i=blob.find(key);assert i>=0,n
    tr=struct.unpack_from('<4f2f',blob,i+24+24)
    out[n]=[tr[0],256-tr[1]-tr[3],tr[2],tr[3],tr[4],rect[3]-tr[5]-tr[3],rect[2],rect[3]]
missing=icons-set(out);assert not missing,missing
json.dump(out,open(S+'/page/icons.json','w'));print('rune icons',len(out))
