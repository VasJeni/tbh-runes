# Builds ../index.html from src/page.html + data extracted by extract.sh (.data/)
import csv,json,sys,base64,re,collections,os
H0=os.path.dirname(os.path.abspath(__file__));S=H0+'/.data';out=sys.argv[1] if len(sys.argv)>1 else H0+'/../index.html'
rd=lambda n:list(csv.DictReader(open(f'{S}/tbl/{n}.csv',encoding='utf-8-sig')))
LOC=json.load(open(S+'/loc_uk.json',encoding='utf8'))
def tx(k):
    if k not in LOC:raise KeyError(k)
    return LOC[k]
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
b64=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
# --- runes
L=collections.defaultdict(list)
for l in rd('RuneLevelInfoData'):L[l['LevelKey']].append(l)
pos=json.load(open(S+'/page/pos.json'));D=[]
for r in rd('RuneInfoData'):
    v=sorted(L[r['LevelDataKey']],key=lambda l:int(l['Level']));x,y=pos[r['RuneKey']]
    D.append(dict(id=int(r['RuneKey']),name=tx(r['NameKey']),icon=r['IconPath'],stat=v[0]['STATTYPE'],req=int(r['PrevNodeRequiredLevel'] or 0),next=[int(k) for k in r['NextRuneKey'].split()],x=round(x),y=-round(y),l=[[int(l['CostValue']),int(l['Value'])] for l in v]))
ic={k:[round(a) for a in v[:4]] for k,v in json.load(open(S+'/page/icons.json')).items()}
# --- heroes
P={p['PassiveSkillKey']:p for p in rd('PassiveSkillInfoData')};K={k['SkillKey']:k for k in rd('SkillInfoData')};SL={}
for l in rd('SkillLevelInfoData'):SL.setdefault(l['SkillLevelKey'],[]).append(int(l['Value']))
hi=json.load(open(S+'/page/hicons.json'));HE={}
for h in rd('HeroInfoData'):
    k=h['HeroKey'];ns=[]
    for a in rd('AttributeInfoData'):
        if a['HeroKey']!=k:continue
        v=a['Value'];n=dict(k=int(v),req=(int(a['GroupKey'])-10001)*10,max=int(a['MaxLevel']))
        if a['ATTRIBUTETYPE']=='ACTIVESKILL':
            q=K[v];n.update(act=1,name=tx(q['SkillNameKey']),desc=re.sub(r'\s+',' ',re.sub('<[^>]+>','',tx(q['SkillDescriptionKey']))),trig=q['ACTIVATIONTYPE'],tv=q['ActivationValue'],l=SL[q['SkillLevelKey']][:5])
        else:
            q=P[v];icn={'Passive_IncreaseProjectileDamage':'Passive_ProjectileDamage','Passive_SkillHealIncrease':'Passive_SkillHealAmount'}.get(q['SkillNameKey'],q['SkillNameKey']);assert icn in hi['pos'],icn
            n.update(stat=q['STATTYPE'],mod=q['MODTYPE'],v=int(q['Value']),icon=icn)
        ns.append(n)
    HE[k]=dict(name=tx(h['HeroNameKey']),nodes=ns,base={x:int(h[x] or 0) for x in ('AttackDamage','AttackSpeed','CastSpeed','CriticalChance','CriticalDamage','MaxHp','Armor','CooldownReduction')})

# --- gear, sockets, relics
GRC={'COMMON':'#b4b4b4','UNCOMMON':'#62c23c','RARE':'#4f9bea','LEGENDARY':'#e47a22','IMMORTAL':'#ec3d36','ARCANA':'#b463e6','BEYOND':'#ec4f82','CELESTIAL':'#8fdaf5','DIVINE':'#f4dc96','COSMIC':'#ffad4a'}
# icon tile backgrounds sampled from the game's ItemSlot_GradeBg_<GRADE> sprites
GBG={'COMMON':'#303030','UNCOMMON':'#306818','RARE':'#184070','LEGENDARY':'#904000','IMMORTAL':'#881010','ARCANA':'#581878','BEYOND':'#701838','CELESTIAL':'#68c0e0','DIVINE':'#f0d888','COSMIC':'#1c1030'}
GR=[g['GRADE'] for g in rd('GradeInfoData')]
grades=[[g['GRADE'],tx('Grade_'+g['GRADE']),GRC[g['GRADE']],int(g['InherentSlotAmount']),int(g['ExtraSlotAmount_Decoration']),int(g['ExtraSlotAmount_Engraving']),int(g['ExtraSlotAmount_Inscription']),int(g['SlotAmount_Reliquary']),GBG[g['GRADE']]] for g in rd('GradeInfoData')]
IT=[i for i in rd('ItemInfoData') if not i['IsDeletedInServer']];GI={g['GearKey']:g for g in rd('GearInfoData')}
SMI=collections.defaultdict(list)
for r in rd('StatModInfoData'):SMI[r['StatModKey']].append(r)
SGI=collections.defaultdict(list)
for r in rd('StatModGroupInfoData'):SGI[r['StatModGroupKey']].append(r)
def sfmt(stat,mod,lo,hi=None):
    k=f'Stat_{stat}_{mod}';tp=LOC.get(k) or (LOC.get('StatName_'+stat,stat)+' +{0}')
    sc=10 if '%' in tp else 1
    f=lambda v:('%g'%(int(v)/sc)).replace('.',',')
    v=f(lo) if hi in(None,'',lo) else f(lo)+'~'+f(hi)
    return re.sub(r'<[^>]+>','',tp.replace('{0}',v))
ELEM={'Fire':'вогонь','Cold':'холод','Lightning':'блискавку','Physical':'фізичну','Chaos':'хаос'}
UMI={u['UniqueModKey']:u for u in rd('UniqueModInfoData')};CSM={c['CommonStatModKey']:c for c in rd('CommonStatModInfoData')}
HN={h['HeroKey']:tx(h['HeroNameKey']) for h in rd('HeroInfoData')}
def fill(tp,params):
    tp=re.sub(r'<[^>]+>','',tp);lost=False
    def rep(m):
        nonlocal lost
        i=int(m[1]);pc=m[2] or ''
        if i>=len(params) or params[i][0] in('',None):lost=True;return 'X'+pc
        v,mx=params[i]
        if v in K:return tx(K[v]['SkillNameKey'])+pc
        if v in ELEM:return ELEM[v]+pc
        if v in HN:return HN[v]+pc
        if v in CSM:c=CSM[v];return sfmt(c['STATTYPE'],c['MODTYPE'],c['Value'],c['MaxValue'])+pc
        try:x=float(v)
        except ValueError:return v+pc
        sc=10 if pc else 1;s=('%g'%(x/sc)).replace('.',',')
        if mx and mx!=v:s+='~'+('%g'%(float(mx)/sc)).replace('.',',')
        return s+pc
    s=re.sub(r'\{(\d)\}(%?)',rep,tp)
    for x,y in {'Snowstorm': 30501, 'Axe Spin': 60501, 'Arrow Rain': 20301, 'Skewer Shot': 20601, 'Shield Charge': 10201, 'Crossbow Turret': 50501, 'Explosive Bolt': 50101, 'Ice Orb': 30201, 'Charge Trap': 50401, 'Wrath of Heaven': 40301, 'Heal': 40101}.items():s=re.sub(r'\b'+x+r'\b','«'+tx(K[str(y)]['SkillNameKey'])+'»',s)
    for x,y in (('«X»','«випадкова навичка»'),('Шкода вогонь','Шкода вогнем'),('Шкода холод ','Шкода холодом '),('Шкода блискавку','Шкода блискавкою')):s=s.replace(x,y)
    return s,lost
def umod(key):
    u=UMI[key];tp=LOC.get('UniqueMod_'+u['UniqueMod'])
    if tp is None:return None,True,[]
    ps=[(u.get(f'Param{n}',''),u.get(f'Param{n}_Max','')) for n in range(1,6)]
    s,lost=fill(tp,ps);return s,lost,[v for v,_ in ps if v in K]
uq={}
for i in IT:
    g=GI.get(i['GearKey'],{});uk=g.get('UniqueModKey')
    if not uk or uk not in UMI:continue
    x,lost,sk=umod(uk)
    if not x:continue
    e=uq.setdefault(uk,dict(k=i['ItemKey'],u=uk,n=tx(i['NameKey']),i=i['IconPath'],g=[],l=999,p=i['PARTS'],t=i['GEARTYPE'],x=x,sk=sk,lost=int(lost)))
    if i['GRADE'] not in e['g']:e['g'].append(i['GRADE'])
    e['l']=min(e['l'],int(i['Level'] or 0))
for e in uq.values():e['g'].sort(key=GR.index)
mats=[]
for m in rd('MaterialInfoData'):
    if m['MATERIALTYPE'] not in('DECORATION','ENGRAVING','INSCRIPTION'):continue
    i=next(x for x in IT if x['ItemKey']==m['ItemKey']);e=collections.defaultdict(list)
    for g in SGI[m['StatModGroupKey']]:
        ts=[r for r in SMI[g['StatModKey']] if int(g['MinTier'])<=int(r['Tier'])<=int(g['MaxTier'])];top=max(ts,key=lambda r:int(r['Tier']))
        e[{'WEAPON':'W','ARMOR':'A','ACCESSORY':'J','COMMON':'C'}[g['GearGroup']]].append([top['STATTYPE'],sfmt(top['STATTYPE'],top['MODTYPE'],top['MinValue'],top['MaxValue'])])
    mats.append(dict(k=m['ItemKey'],n=tx(i['NameKey']),i=i['IconPath'],g=i['GRADE'],t=m['MATERIALTYPE'][0],e=e))
PMI={p['PartyModKey']:p for p in rd('PartyModInfoData')}
rq=collections.defaultdict(list)
for r in rd('ReliquaryInfoData'):
    it=next((x for x in IT if x['ItemKey']==r['ItemKey']),None)
    if it:
        for k in r['ResonanceKeys'].split():rq[k].append(it['GRADE'])
res=[]
for r in rd('ResonanceInfoData'):
    p=PMI[r['PartyModKey']]
    if p['PartyModType']=='UniqueMod':x,_,_=umod(p['Param1'])
    else:x,_=fill(LOC.get('PartyMod_'+p['PartyMod'],p['PartyMod']),[(p.get(f'Param{n}',''),p.get(f'Param{n}_Max','')) for n in range(1,5)])
    c={a.split('_')[0]:int(a.split('_')[1]) for a in r['Condition'].split()}
    res.append(dict(k=r['ResonanceKey'],c=c,x=x,g=sorted(set(rq.get(r['ResonanceKey'],[])),key=GR.index)))
ii=json.load(open(S+'/page/iicons.json'))
GTN={t:(LOC.get('GearType_'+t) or t) for t in {i['GEARTYPE'] for i in IT if i['ITEMTYPE']=='GEAR'}}
PG={p:g for p,g in {(i['PARTS'],i['GearGroup']) for i in IT if i['ITEMTYPE']=='GEAR'}}
SN={k[9:]:v for k,v in LOC.items() if k.startswith('StatName_')}
GEAR=dict(rc={c:LOC.get('Relic_'+c) for c in ['Red','Blue','Yellow','Purple','White']},grades=grades,pg=PG,sn=SN,parts={p:(LOC.get('ItemParts_'+p) or LOC.get('GearType_'+p) or p) for p in ['MAIN_WEAPON','SUB_WEAPON','HELMET','ARMOR','GLOVES','BOOTS','BRACER','AMULET','RING','EARING']},gt=GTN,
 hw={h['HeroKey']:[h['MainWeaponGearType'],h['SubWeaponGearType']] for h in rd('HeroInfoData')},base=ii['base'],uq=sorted(uq.values(),key=lambda e:(e['l'],e['u'])),mats=mats,res=res,
 relic=dict(collections.Counter(r['RelicType'] for r in rd('RelicInfoData'))))
print('uniques',len(uq),'lost',sum(e['lost'] for e in uq.values()),'mats',len(mats),'res',len(res),'res w/o reliquary',sum(1 for r in res if not r['g']))
exec(open(H0+'/db.py',encoding='utf8').read())
t=open(H0+'/src/page.html',encoding='utf8').read()
for a,b in (('__ATLAS__',b64(S+'/page/atlas.png')),('__HATLAS__',b64(S+'/page/hatlas.png')),('__HW__',str(hi['size'][0])),('__HH__',str(hi['size'][1])),('__DATA__',j(D)),('__ICONS__',j(ic)),('__HEROES__',j(HE)),('__HICONS__',j(hi)),('__GEAR__',j(GEAR)),('__DB__',j(DB)),('__PATLAS__',b64(S+'/page/patlas.png')),('__PW__',str(json.load(open(S+'/page/picons.json'))['size'][0])),('__PH__',str(json.load(open(S+'/page/picons.json'))['size'][1])),('__PICONS__',j(json.load(open(S+'/page/picons.json'))['pos'])),('__IATLAS__',b64(S+'/page/iatlas.png')),('__IW__',str(ii['size'][0])),('__IH__',str(ii['size'][1])),('__IICONS__',j(ii['pos']))):
    assert t.count(a)==1,a;t=t.replace(a,b)
open(out,'w',encoding='utf8').write(t);print('runes',len(D),'heroes',len(HE),'bytes',len(t.encode()))
