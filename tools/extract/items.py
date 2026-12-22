# Item icons (unique gear, socket materials, relics, reliquaries, one base icon per gear type) -> OUT/page/iatlas.png + iicons.json
import struct,sys,json,os,csv,collections
S,R=sys.argv[1:3];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from ser import *
rd=lambda n:list(csv.DictReader(open(f'{S}/tbl/{n}.csv',encoding='utf-8-sig')))
b,O=load(S+'/sa0.bin')
I=[i for i in rd('ItemInfoData') if not i['IsDeletedInServer']];G={g['GearKey']:g for g in rd('GearInfoData')}
want=set()
for i in I:
    g=G.get(i['GearKey'],{})
    if i['ITEMTYPE']=='MATERIAL' or i['PARTS'] in('RELIC','RELIQUARY') or g.get('UniqueModKey'):want.add(i['IconPath'])
first={}
for i in I:
    if i['ITEMTYPE']=='GEAR' and i['GRADE']=='LEGENDARY':first.setdefault(i['GEARTYPE'],i['IconPath'])
want|=set(first.values())
# atlases: renderDataKey -> (texture pid, rect, settings)
atl={}
for k,(o,s,c) in O.items():
    if c!=687078895:continue
    blob=b[o:o+s];atl[nm(b,o)]=(o,blob)
spr={}
for k,(o,s,c) in O.items():
    if c==213:
        n=nm(b,o)
        if n in want and n not in spr:spr[n]=(k,o)
tcache={};im={}
def T(pid):
    if pid not in tcache:tcache[pid]=tex(b,O,pid,R)
    return tcache[pid]
for n,(k,o) in spr.items():
    q=o+4+(len(n.encode())+3&~3);rect=struct.unpack_from('<4f',b,q);key=b[q+60:q+84];hit=None
    for an,(ao,blob) in atl.items():
        i=blob.find(key)
        if i>=0:
            fid,pid=struct.unpack_from('<iq',blob,i+24);tr=struct.unpack_from('<4f',blob,i+48);st=struct.unpack_from('<I',blob,i+24+24+16+8+8+16+4)[0]
            hit=(pid,tr,st);break
    if hit is None:  # standalone texture: m_RD.texture after atlas tags + atlas pptr
        q2=q+84;t=struct.unpack_from('<i',b,q2)[0];q2+=4
        for _ in range(t):
            l=struct.unpack_from('<i',b,q2)[0];q2+=4+(l+3&~3)
        q2+=12;fid,pid=struct.unpack_from('<iq',b,q2);hit=(pid,rect,0)
    pid,(x0,y0,w,h),st=hit;rot=(st>>2)&15
    if O.get(pid,(0,0,0))[2]!=28 or rot:print('skip',n,pid,rot);continue
    W,H,px=T(pid);x0,y0,w,h=round(x0),round(y0),round(w),round(h);y0=H-y0-h
    im[n]=(w,h,b''.join(px[((y0+y)*W+x0)*4:((y0+y)*W+x0+w)*4] for y in range(h)))
miss=want-set(im);print('icons',len(im),'missing',len(miss),sorted(miss)[:12])
AW=512;x=y=rowh=0;pos={}
for n,(w,h,_) in sorted(im.items(),key=lambda a:(-a[1][1],a[0])):
    if x+w>AW:x=0;y+=rowh+1;rowh=0
    pos[n]=[x,y,w,h];x+=w+1;rowh=max(rowh,h)
AH=y+rowh;A=bytearray(AW*AH*4)
for n,(w,h,px) in im.items():
    X,Y=pos[n][:2]
    for j in range(h):z=((Y+j)*AW+X)*4;A[z:z+w*4]=px[j*w*4:(j+1)*w*4]
open(S+'/page/iatlas.png','wb').write(png(AW,AH,bytes(A)))
json.dump(dict(size=[AW,AH],pos=pos,base=first),open(S+'/page/iicons.json','w'));print('atlas',AW,AH)
