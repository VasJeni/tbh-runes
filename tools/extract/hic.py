import sys,re,struct,zlib,json,csv
S,D=sys.argv[1:];sys.path.insert(0,S+'/work');from ser import *
b,O=load(S+'/sa0.bin');f=open(D+'/sharedassets0.assets.resS','rb')
def tex(k):
    o,s,c=O[k];n=nm(b,o);q=o+4+(len(n.encode())+3&~3)+4;w,h,sz,_,fm=struct.unpack_from('<5i',b,q)
    i=b.index(b'sharedassets0.assets.resS',o,o+s+32);off,size=struct.unpack_from('<qI',b,i-16);f.seek(off);d=f.read(size)
    px=bytearray(w*h*4)
    if fm in(3,4,5,14):
        B=3 if fm==3 else 4
        for y in range(h):
            for x in range(w):
                p=d[(y*w+x)*B:][:B];p=p+b'\xff' if B==3 else p[1:]+p[:1] if fm==5 else bytes((p[2],p[1],p[0],p[3])) if fm==14 else p
                z=((h-1-y)*w+x)*4;px[z:z+4]=p
    else:raise Exception(('fmt',fm,n))
    return w,h,bytes(px)
want=re.compile(r'Skill_[1-6]0[1-6]01$|Hero_[1-6]01$|Passive_[A-Za-z]+$');im={}
for k,(o,s,c) in O.items():
    if c!=213:continue
    n=nm(b,o)
    if not want.match(n) or n in im:continue
    q=o+4+(len(n.encode())+3&~3);r=[round(v) for v in struct.unpack_from('<4f',b,q)];q+=60+24
    t=struct.unpack_from('<i',b,q)[0];q+=4
    for _ in range(t):
        l=struct.unpack_from('<i',b,q)[0];q+=4+(l+3&~3)
    q+=12;fid,pid=struct.unpack_from('<iq',b,q)
    if fid or pid not in O or O[pid][2]!=28:print('skip',n,fid,pid);continue
    w,h,px=tex(pid);x0,y0,rw,rh=r;y0=h-y0-rh
    im[n]=(rw,rh,b''.join(px[((y0+y)*w+x0)*4:((y0+y)*w+x0+rw)*4] for y in range(rh)))
for n,(w,h,px) in list(im.items()):
    if not n.startswith('Hero_'):continue
    px=bytearray(px);st=[(x,y) for x in range(w) for y in (0,h-1)]+[(x,y) for y in range(h) for x in (0,w-1)];seen=set()
    while st:
        x,y=st.pop()
        if (x,y) in seen or not(0<=x<w and 0<=y<h):continue
        seen.add((x,y));z=(y*w+x)*4
        if px[z+3]>0 and min(px[z:z+3])<250:continue
        px[z:z+4]=b'\0\0\0\0';st+=[(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
    im[n]=(w,h,bytes(px))
W=384;x=y=rowh=0;pos={}
for n,(w,h,_) in sorted(im.items(),key=lambda a:-a[1][1]):
    if x+w>W:x=0;y+=rowh+1;rowh=0
    pos[n]=[x,y,w,h];x+=w+1;rowh=max(rowh,h)
H=y+rowh;A=bytearray(W*H*4)
for n,(w,h,px) in im.items():
    X,Y=pos[n][:2]
    for j in range(h):z=((Y+j)*W+X)*4;A[z:z+w*4]=px[j*w*4:(j+1)*w*4]
ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(S+'/page/hatlas.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,H,8,6,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(b'\0'+A[i*W*4:(i+1)*W*4] for i in range(H)),9))+ch(b'IEND',b''))
json.dump(dict(size=[W,H],pos=pos),open(S+'/page/hicons.json','w'));print(len(im),W,H)
