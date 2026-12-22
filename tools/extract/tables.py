# Dumps every TextAsset (the game's CSV data tables) from sharedassets0.assets into OUT/tbl/
import sys,re,os,struct
OUT=sys.argv[1];b=open(OUT+'/sa0.bin','rb').read();doff=struct.unpack('>q',b[32:40])[0];p=b.index(b'\0',48)+1
_,_,n=struct.unpack_from('<i?i',b,p);p+=9;ty=[]
for _ in range(n):
    c,st,si=struct.unpack_from('<iBh',b,p);p+=7
    if c==114 or si>=0:p+=16
    p+=16;ty.append(c)
cnt=struct.unpack_from('<i',b,p)[0];p+=4;os.makedirs(OUT+'/tbl',exist_ok=True);k=0
for _ in range(cnt):
    p=(p+3)&~3;pid,bs,sz,ti=struct.unpack_from('<qqIi',b,p);p+=24
    if ty[ti]!=49:continue
    o=doff+bs;l=struct.unpack_from('<i',b,o)[0];nm=b[o+4:o+4+l].decode('utf8','replace');q=o+4+(l+3&~3);m=struct.unpack_from('<i',b,q)[0]
    open(OUT+'/tbl/'+re.sub(r'\W','_',nm)+'.csv','wb').write(b[q+4:q+4+m]);k+=1
print('tables',k)
