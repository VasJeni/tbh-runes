import struct
def load(path):
    b=open(path,'rb').read();doff=struct.unpack('>q',b[32:40])[0];p=b.index(b'\0',48)+1
    _,_,n=struct.unpack_from('<i?i',b,p);p+=9;ty=[]
    for _ in range(n):
        c,st,si=struct.unpack_from('<iBh',b,p);p+=7
        if c==114 or si>=0:p+=16
        p+=16;ty.append(c)
    cnt=struct.unpack_from('<i',b,p)[0];p+=4;O={}
    for _ in range(cnt):
        p=(p+3)&~3;pid,bs,sz,ti=struct.unpack_from('<qqIi',b,p);p+=24;O[pid]=(doff+bs,sz,ty[ti])
    return b,O
def nm(b,o):
    l=struct.unpack_from('<i',b,o)[0];return b[o+4:o+4+l].decode('utf8','replace') if 0<l<200 else ''

import zlib
def png(w,h,pix):
    ch=lambda t,x:struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(b'\0'+pix[i*w*4:(i+1)*w*4] for i in range(h)),9))+ch(b'IEND',b'')
def find(b,O,cls,name=None,pred=None):
    for k,(o,s,c) in O.items():
        if c==cls:
            n=nm(b,o)
            if (name is None or n==name) and (pred is None or pred(n)):return k
def _dxt(d,w,h,alpha):
    px=bytearray(w*h*4);bs=16 if alpha else 8;i=0
    for by in range(h//4):
        for bx in range(w//4):
            k=d[i:i+bs];i+=bs
            if alpha:
                a0,a1=k[0],k[1];ab=int.from_bytes(k[2:8],'little');k=k[8:]
                A=[a0,a1]+([((7-j)*a0+j*a1)//7 for j in range(1,7)] if a0>a1 else [((5-j)*a0+j*a1)//5 for j in range(1,5)]+[0,255])
            c0,c1,ci=struct.unpack('<HHI',k);ex=lambda c:((c>>11)*255//31,(c>>5&63)*255//63,(c&31)*255//31)
            C=[ex(c0),ex(c1)]
            C+=[tuple((2*x+y)//3 for x,y in zip(*C)),tuple((x+2*y)//3 for x,y in zip(*C))] if alpha or c0>c1 else [tuple((x+y)//2 for x,y in zip(*C)),(0,0,0)]
            for j in range(16):
                x=bx*4+j%4;y=h-1-(by*4+j//4);q=(y*w+x)*4;ci_=ci>>2*j&3
                a=A[ab>>3*j&7] if alpha else (0 if (c0<=c1 and ci_==3) else 255)
                px[q:q+4]=bytes(C[ci_])+bytes([a])
    return bytes(px)
def tex(b,O,pid,resS):
    """Texture2D -> (w,h,RGBA rows top-down)"""
    o,s,c=O[pid];n=nm(b,o);q=o+4+(len(n.encode())+3&~3)+4;w,h,sz,_,fm=struct.unpack_from('<5i',b,q)
    i=b.index(b'.assets.resS',o,o+s+64);i=b.rindex(b'\0\0\0',o,i)  # path string is preceded by its length
    j=b.index(b'sharedassets',o,o+s+64);off,size=struct.unpack_from('<qI',b,j-16)
    with open(resS,'rb') as f:f.seek(off);d=f.read(size)
    if fm==12:return w,h,_dxt(d,w,h,True)
    if fm==10:return w,h,_dxt(d,w,h,False)
    B={3:3,4:4,5:4,14:4}[fm];px=bytearray(w*h*4)
    for y in range(h):
        row=d[(h-1-y)*w*B:(h-y)*w*B]
        for x in range(w):
            p=row[x*B:x*B+B]
            p=p+b'\xff' if B==3 else p[1:]+p[:1] if fm==5 else bytes((p[2],p[1],p[0],p[3])) if fm==14 else p
            px[(y*w+x)*4:(y*w+x)*4+4]=p
    return w,h,bytes(px)
