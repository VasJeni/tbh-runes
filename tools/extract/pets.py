# Pet sprites (PetSlot_<Name>_Arranged textures) -> OUT/page/patlas.png + picons.json
import sys,json,os
S,R=sys.argv[1:3];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from ser import *
b,O=load(S+'/sa0.bin');im={}
for k,(o,s,c) in O.items():
    if c!=28:continue
    try:n=nm(b,o)
    except Exception:continue
    if n.startswith('PetSlot_') and n.endswith('_Arranged') and n not in im:
        W,H,px=tex(b,O,k,R);px=bytearray(b''.join(px[(H-1-y)*W*4:(H-y)*W*4] for y in range(H)))
        # the slot art has a white card behind the pet: clear white connected to the border
        st=[(x,y) for x in range(W) for y in (0,H-1)]+[(x,y) for y in range(H) for x in (0,W-1)];seen=set()
        while st:
            x,y=st.pop()
            if (x,y) in seen or not(0<=x<W and 0<=y<H):continue
            seen.add((x,y));i=(y*W+x)*4
            if px[i+3]<20 or min(px[i:i+3])>=225:
                px[i+3]=0;st+=[(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
        im[n]=(W,H,bytes(px))
x=0;pos={};AH=max(h for w,h,_ in im.values())
for n,(w,h,_) in sorted(im.items()):pos[n[8:-9].lower()]=[x,0,w,h];x+=w+1
AW=x;A=bytearray(AW*AH*4)
for n,(w,h,px) in im.items():
    X=pos[n[8:-9].lower()][0]
    for j in range(h):z=(j*AW+X)*4;A[z:z+w*4]=px[j*w*4:(j+1)*w*4]
open(S+'/page/patlas.png','wb').write(png(AW,AH,bytes(A)))
json.dump(dict(size=[AW,AH],pos=pos),open(S+'/page/picons.json','w'));print('pets',len(pos),AW,AH)
