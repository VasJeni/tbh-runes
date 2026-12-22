# Builds OUT/loc_uk.json: localization key -> Ukrainian text (same lookup rule the page used so far)
import sys,re,struct,json
OUT=sys.argv[1];s=open(OUT+'/shared.bin','rb').read();u=open(OUT+'/uk.bin','rb').read();o={}
for m in re.finditer(rb'[A-Za-z][A-Za-z0-9_]{2,80}',s):
    k=m[0];p=m.start()
    if p<12 or struct.unpack_from('<i',s,p-4)[0]!=len(k) or k.decode() in o:continue
    i=s[p-12:p-4];q=-1
    while (q:=u.find(i,q+1))>=0:
        l=struct.unpack_from('<i',u,q+8)[0]
        if 0<l<4000:
            try:o[k.decode()]=u[q+12:q+12+l].decode();break
            except UnicodeDecodeError:pass
json.dump(o,open(OUT+'/loc_uk.json','w'),ensure_ascii=False);print('strings',len(o))
