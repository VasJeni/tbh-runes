import struct,sys,lzma
def lz4(s,n):
    o=bytearray();i=0
    while i<len(s):
        t=s[i];i+=1;l=t>>4
        if l==15:
            while 1:
                c=s[i];i+=1;l+=c
                if c!=255:break
        o+=s[i:i+l];i+=l
        if i>=len(s):break
        d=s[i]|s[i+1]<<8;i+=2;l=t&15
        if l==15:
            while 1:
                c=s[i];i+=1;l+=c
                if c!=255:break
        l+=4;st=len(o)-d
        for k in range(l):o.append(o[st+k])
    assert len(o)==n,(len(o),n);return bytes(o)
def dec(s,n,f):
    f&=63
    if f in(2,3):return lz4(s,n)
    if f==1:
        p=s[0];d=struct.unpack('<I',s[1:5])[0]
        return lzma.decompress(s[5:],lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=d,lc=p%9,lp=p//9%5,pb=p//45)])
    return s
b=open(sys.argv[1],'rb').read();p=12
for _ in range(2):p=b.index(b'\0',p)+1
sz,c,u,f=struct.unpack_from('>qIII',b,p);p+=20;p=(p+15)&~15
bi=dec(b[p:p+c],u,f);p+=c
if f&0x200:p=(p+15)&~15
n=struct.unpack_from('>i',bi,16)[0];q=20;out=b''
for _ in range(n):
    U,C,F=struct.unpack_from('>IIH',bi,q);q+=10;out+=dec(b[p:p+C],U,F);p+=C
open(sys.argv[2],'wb').write(out);print(len(out))
