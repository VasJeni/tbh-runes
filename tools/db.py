# Item database: every item, its description, where it drops, recipes and uses.
# Executed inside build.py (shares rd, LOC, tx, sfmt, umod, K, GR, GEAR, IT, GI, SMI, collections, re).
# Drop chances are kept at "unit" level (an item, or an item group = one of N equally likely items);
# the page expands groups itself, which keeps the data ~6x smaller.
DIK={i['ItemKey']:i for i in IT}
GRI={g:i for i,g in enumerate(GR)}
MTY={r['ItemKey']:r['MATERIALTYPE'] for r in rd('MaterialInfoData')}
MCAT={'OFFERING':'O','DECORATION':'D','ENGRAVING':'E','SOULSTONE':'S','CRAFTING':'C','ETC':'M','INSCRIPTION':'I','HIDDEN':'M','EVENTTICKET':'T'}
GCAT={'WEAPON':'W','ARMOR':'A','ACCESSORY':'J','RELIC':'R','RELIQUARY':'Q'}
GTI={g['GearType']:g for g in rd('GearTypeInfoData')}
SPOOL=collections.defaultdict(list)
for r in rd('StatPoolInfoData'):SPOOL[r['StatPoolKey']].append(r)
RLI={r['ItemKey']:r for r in rd('RelicInfoData')};RQI={r['ItemKey']:r for r in rd('ReliquaryInfoData')}
HWT={t:h for h,ws in GEAR['hw'].items() for t in ws}
def icat(i):
    if i['ITEMTYPE']=='GEAR':return GCAT[i['GearGroup']]
    if i['ITEMTYPE']=='MATERIAL':return MCAT.get(MTY.get(i['ItemKey']),'M')
    return {'STAGEBOX':'B','BADGE':'X'}[i['ITEMTYPE']]
def nz(v):return v not in('',None,'0','NONE')
def gdesc(i):
    out=[];g=GI.get(i['GearKey'])
    if g:
        gt=GTI.get(i['GEARTYPE'])
        if gt:
            for n in(1,2):
                st=gt[f'BaseStat{n}_STATTYPE']
                if nz(st) and nz(g[f'BaseStat{n}_Value']):out.append(sfmt(st,gt[f'BaseStat{n}_MODTYPE'],g[f'BaseStat{n}_Value']))
        for n in(1,2,3):
            st=g[f'InherentStat{n}_STATTYPE']
            if nz(st):out.append('+ '+sfmt(st,g[f'InherentStat{n}_MODTYPE'],g[f'InherentStat{n}_Value']))
        if g['UniqueModKey'] in UMI:
            x,lost,_=umod(g['UniqueModKey'])
            if x:out.append('★ '+x)
        if nz(g['InherentPoolKey']):
            out.append('Випадкові властивості з набору:')
            out+=['· '+sfmt(r['STATTYPE'],r['MODTYPE'],r['MinValue'],r['MaxValue']) for r in SPOOL[g['InherentPoolKey']]]
    if i['ItemKey'] in RLI:
        r=RLI[i['ItemKey']];t=[x for x in SMI[r['InherentStatModKey']] if x['Tier']==r['InherentStatTier']] or SMI[r['InherentStatModKey']]
        if t:out.append(sfmt(t[0]['STATTYPE'],t[0]['MODTYPE'],t[0]['MinValue'],t[0]['MaxValue']))
        out.append(LOC.get('Relic_'+r['RelicType'],r['RelicType'])+'. '+LOC.get('UI_ItemTooltip_Relic_ApplyStatsAllPartyMembers',''))
        if r['RelicType']=='White':out.append(LOC.get('Relic_ResonanceDoubleCount',''))
    if i['ItemKey'] in RQI:
        r=RQI[i['ItemKey']]
        if nz(r['InherentPoolKey']):
            out.append(f"Випадкові властивості ({r['InherentStatCount']}), з:")
            out+=['· '+sfmt(x['STATTYPE'],x['MODTYPE'],x['MinValue'],x['MaxValue']) for x in SPOOL[r['InherentPoolKey']]]
    return out
items={};desc={};rq={}
for i in IT:
    k=i['ItemKey'];c=icat(i)
    sub=i['GEARTYPE'] if i['ITEMTYPE']=='GEAR' else ''
    items[k]=[tx(i['NameKey']) if i['NameKey'] in LOC else i['NameKey'],c,GRI.get(i['GRADE'],0),int(i['Level'] or 0),i['IconPath'],sub]
    d=gdesc(i) if i['ITEMTYPE']=='GEAR' else []
    if i['DescriptionKey'] and i['DescriptionKey'] in LOC:d.append(re.sub(r'<[^>]+>','',LOC[i['DescriptionKey']]).replace('\\n',' '))
    if i['CanExchangeMarketable']=='True':d.append('Можна продати іншим гравцям')
    if d:desc[k]=d
    if k in RQI and RQI[k]['ResonanceKeys']:rq[k]=RQI[k]['ResonanceKeys'].split()
# --- drop tables at unit level
DR=collections.defaultdict(list)
for r in rd('DropInfoData'):DR[r['DropKey']].append(r)
IGR=collections.defaultdict(list)
for r in rd('ItemGroupInfoData'):
    if r['ItemKey'] in DIK:IGR[r['ItemGroupKey']].append(r['ItemKey'])
UM={}
def ud(dk,dh):
    if (dk,dh) in UM:return UM[dk,dh]
    UM[dk,dh]={};rows=DR[dk];out={}
    def ex(r):
        t,k=r['REWARDTYPE'],r['RewardKey']
        if t=='ITEM':return {'i'+k:(1.0,'')} if k in DIK else {}
        if t=='ITEMGROUP':return {'g'+k:(1.0,'')} if IGR[k] else {}
        return ud(k,dh)
    def put(u,p,tg):
        if u not in out or p>out[u][0]:out[u]=(p,tg)
    if any(r['DropType']=='SelectOneByClass' for r in rows):
        for r in rows:
            for u,(p,tg) in ex(r).items():put(u,p,'h'+r['HeroKeyCondition'])
    else:
        ok=[r for r in rows if r['HeroKeyCondition'] in('','0') or r['HeroKeyCondition']==dh]
        for c in sorted({r['DropCondition'] for r in ok}):
            pool=[r for r in ok if r['DropCondition'] in('',c)];tot=sum(int(r['Weight']) for r in pool)
            if not tot:continue
            sc=collections.defaultdict(float);tg={}
            for r in pool:
                for u,(p,t) in ex(r).items():sc[u]+=int(r['Weight'])/tot*p;tg[u]=t or c
            for u,p in sc.items():put(u,p,tg[u])
    UM[dk,dh]=out;return out
def units(dk):
    a=ud(dk,None);b={u:v for u,v in a.items()}
    for h in('501','601'):
        for u,(p,t) in ud(dk,h).items():
            if u not in a:b[u]=(p,t or 'dlc'+h)
    return [[u,float('%.2g'%p),t] for u,(p,t) in sorted(b.items(),key=lambda x:-x[1][0]) if p>0]
used_groups=set()
def U(dk):
    r=units(dk)
    for u,_,_ in r:
        if u[0]=='g':used_groups.add(u[1:])
    return r
ST={s['StageKey']:s for s in rd('StageInfoData')}
DIFF=['NORMAL','NIGHTMARE','HELL','TORMENT']
stages={k:[tx(s['StageNameKey']) if s['StageNameKey'] in LOC else k,DIFF.index(s['STAGEDIFFICULITY']) if s['STAGEDIFFICULITY'] in DIFF else 0,s['STAGETYPE'],int(s['Act'] or 0),int(s['StageNo'] or 0),int(s['StageLevel'] or 0)] for k,s in ST.items()}
src=[]   # [kind, ref, units]   kinds: b box, c craft, o offering, y synthesis, f first clear, s boss item drop
for k,i in DIK.items():
    if i['ITEMTYPE']=='STAGEBOX' and i['DropKey']:src.append(['b',k,U(i['DropKey'])])
CUB={r['CubeSubRecipeKey']:r for r in rd('CubeSubRecipeInfoData')}
CTIER={r['RecipeTier']:r for r in CUB.values() if r['RECIPETYPE']=='CRAFTING'}
CT={'MainWeapon':'MAIN_WEAPON','SubWeapon':'SUB_WEAPON','Helmet':'HELMET','Armor':'ARMOR','Gloves':'GLOVES','Boots':'BOOTS','Accessory':'AMULET'}
recipes={}
def mats(s):return [[a.split('_')[0],int(a.split('_')[1])] for a in s.split() if a.split('_')[0] in DIK]
for r in rd('CraftingRecipeInfoData'):
    cu=CTIER.get(r['RecipeTier'],{})
    ct=r['ItemCraftingType'];t=GEAR['parts'][CT[ct]] if ct in CT and ct!='Accessory' else 'Прикраса' if ct=='Accessory' else LOC.get({'MaterialDungeonSoulstone':'Tooltip_Cube_MaterialDungeonSoulstoneCrafting','GoldDungeonSoulstone':'Tooltip_Cube_GoldDungeonSoulstoneCrafting','GuildSoulstone':'Tooltip_Cube_GuildSoulstoneCrafting'}.get(ct,''),ct)
    recipes['c'+r['CraftingRecipeKey']]=['c',t,LOC.get(cu.get('SubRecipeNameStringKey',''),''),int(cu.get('UnlockCubeLevel') or 0),0,mats(r['Material'])]
    src.append(['c','c'+r['CraftingRecipeKey'],U(r['DropKey'])])
for k,r in CUB.items():
    if r['RECIPETYPE']=='OFFERING' and r['DropKey']:
        m=mats(r['Material'])
        recipes['o'+k]=['o',items[m[0][0]][0] if m else k,'',int(r['UnlockCubeLevel'] or 0),int(r['TriggerGoldCost'] or 0),m]
        src.append(['o','o'+k,U(r['DropKey'])])
for r in rd('SynthesisDropInfoData'):
    recipes['y'+r['SynthesisDropKey']]=['y',r['ItemSynthesisType'],r['GRADE'],int(r['ItemLevel'] or 0),int(r['RecipeTier'] or 0),[]]
    src.append(['y','y'+r['SynthesisDropKey'],U(r['DropKey'])])
for k,s in ST.items():
    if nz(s['FirstClearDropKey']):src.append(['f',k,U(s['FirstClearDropKey'])])
    if nz(s['BossItemDropKey']):src.append(['s',k,[[u,float('%.2g'%(p*int(s['BossItemDropRateM'] or 0)/1e6)),t] for u,p,t in U(s['BossItemDropKey'])]])
DG={d['StageKey']:d for d in rd('DungeonInfoData')}
for k,d in DG.items():
    if nz(d['ClearRewardDropKey']):src.append(['f',k,U(d['ClearRewardDropKey'])])
# direct box/item drops from stages: [stage, kind, rate(0..1) or count]
bsrc=collections.defaultdict(list)
for k,s in ST.items():
    if s['MonsterDropItemKey'] in DIK:bsrc[s['MonsterDropItemKey']].append([k,'m',int(s['MonsterDropItemRateM'] or 0)/1e6])
    if s['BossDropItemKey'] in DIK:bsrc[s['BossDropItemKey']].append([k,'B',int(s['BossDropItemRateM'] or 0)/1e6])
for r in rd('StageFirstClearInfoData'):
    if r['BoxItemKey'] in DIK:bsrc[r['BoxItemKey']].append([r['StageKey'],'F',int(r['Amount'] or 1)])
BUN=collections.defaultdict(list)
for r in rd('BundleInfoData'):BUN[r['BundleKey']].append(r)
for k,d in DG.items():
    if d['BoxItemKey'] in DIK:bsrc[d['BoxItemKey']].append([k,'D',0])
    for b in d['RewardBundleKeys'].split():
        for r in BUN[b]:
            if r['RewardKey'] in DIK:bsrc[r['RewardKey']].append([k,'U',int(r['Count'] or 1)])
for k in list(bsrc):
    seen=set();l=[]
    for e in bsrc[k]:
        if (e[0],e[1]) not in seen:seen.add((e[0],e[1]));l.append(e)
    bsrc[k]=l
# uses: stages/dungeons that consume the item
uses=collections.defaultdict(list)
for k,s in ST.items():
    for x in s['SoulstoneItemKey'].split():
        if x in DIK:uses[x].append(k)
for r in rd('EventStageInfoData'):
    if r['EntryTicketItemKey'] in DIK:uses[r['EntryTicketItemKey']].append(r['StageKey'])
for k in uses:uses[k]=sorted(set(uses[k]),key=lambda s:(ST[s]['STAGEDIFFICULITY'],int(ST[s]['StageLevel'] or 0)))
FCL=collections.defaultdict(list)   # box -> stages whose first clear gives it
for kd,ref,us in src:
    if kd=='f':
        for u,p_,tg in us:
            if u[0]=='i':FCL[u[1:]].append(ref)
# --- compact encoding
STR=[];SI={}
def si(s):
    if s not in SI:SI[s]=len(STR);STR.append(s)
    return SI[s]
desc={k:[si(x) for x in v] for k,v in desc.items()}
for k,v in items.items():
    if v[4]==f"{v[5]}_{k}":v[4]=0
GL=sorted(used_groups);GX={g:n for n,g in enumerate(GL)}
def enc(us):
    f=[];tg={}
    for n,(u,p,tag) in enumerate(us):
        f+=[int(u[1:]) if u[0]=='i' else -GX[u[1:]]-1,p]
        if tag:tg[n]=tag
    return [f,tg] if tg else [f]
LS=[];LI={}
def lid(c):
    e=enc(c);k=json.dumps(e)
    if k not in LI:LI[k]=len(LS);LS.append(e)
    return LI[k]
src=[[a,b,lid(c)] for a,b,c in src]
# box names: the game leaves these untranslated
DE={'Normal':'Звичайний','Nightmare':'Кошмар','Hell':'Пекло','Torment':'Муки'}
def sname(s):x=stages[s];return f"{x[0]}, етап {x[4]}" if x[2]=='PLAGUE' else f"{x[0]} ({DB_DIFF[x[1]]})"
DB_DIFF=[LOC.get('Difficulty_'+d,d) for d in DIFF]
BX=[(r'Normal Monster Box Lv(\d+)',r'Скриня монстрів, рів. \1'),(r'Normal Monster Box (\d+)',r'Скриня монстрів \1'),(r'Stage Boss Box Lv(\d+)',r'Скриня боса етапу, рів. \1'),(r'Stage Boss Box (\d+)',r'Скриня боса етапу \1'),
 (r'Act Boss Box Lv(\d+)',r'Скриня боса акту, рів. \1'),(r'Act Boss Box (\d+)',r'Скриня боса акту \1'),(r'Contaminated Stage Box \((\w+)\) - (\d+)',r'Заражена скриня боса етапу (\1) \2'),
 (r'Contaminated Normal Box \((\w+)\) - (.+)',r'Заражена скриня монстрів (\1) \2'),(r'Contaminated ActBoss Box \((\w+)\) - (\d+)',r'Заражена скриня боса акту (\1) \2'),
 (r'Crack Shiny Treasure Box Lv(\d+)',r'Сяюча скарбниця Розламу, рів. \1'),(r'Crack Treasure Box Lv(\d+)',r'Скарбниця Розламу, рів. \1'),(r'Crack Shiny Treasure Box',r'Сяюча скарбниця Розламу'),(r'Crack Treasure Box',r'Скарбниця Розламу'),
 (r'Material Dungeon Box - (\w+) ?(\d*)',r'Скриня Святилища ресурсів (\1) \2'),(r'Gold Dungeon Box - (\w+) ?(\d*)',r'Скриня золотого підземелля (\1) \2'),
 (r'Halloween Normal Box \((\w+)\)',r'Гелловінська скриня монстрів (\1)'),(r'Halloween Stage Box \((\w+)\)',r'Гелловінська скриня боса етапу (\1)')]
for k,v in items.items():
    if v[1]!='B' or v[0] in LOC.values():continue
    n=v[0]
    if n.startswith('First Clear Box'):
        f=[e[0] for e in bsrc.get(k,[]) if e[1]=='F']+FCL.get(k,[])
        n='Скриня першого проходження'+(': '+sname(f[0])+(f' і ще {len(f)-1}' if len(f)>1 else '') if f else ' ('+re.sub(r'.*- ','',n).replace(' (Gold)',', золоте підземелля').replace(' (Material)',', Святилище ресурсів').replace('Normal',DE['Normal']).replace('Nightmare',DE['Nightmare']).replace('Hell',DE['Hell']).replace('Torment',DE['Torment'])+')')
    else:
        for a_,b_ in BX:
            if re.fullmatch(a_,n):n=re.sub(a_,b_,n).strip();break
        for e,u in DE.items():n=n.replace('('+e+')','('+u+')')
    v[0]=n
DB=dict(lists=LS,items=items,desc=desc,str=STR,rq=rq,groups=[[int(x) for x in IGR[g]] for g in GL],src=src,bsrc=bsrc,uses=uses,stages=stages,recipes=recipes,
        diff=[LOC.get('Difficulty_'+d,d) for d in DIFF])
print('db items',len(items),'src',len(src),'lists',len(LS),'groups',len(used_groups),'bytes',len(json.dumps(DB,ensure_ascii=False,separators=(',',':'))))
# --- pets
PSPR={'1001':'bat','1002':'beholder','1003':'flyingskull','1004':'bluegolem','1005':'blackspirit','6001':'flyingsword','6002':'butterfly','6003':'dragon','2001':'halloweencandy','2002':'halloweenpumpkin'}
MON={m['MonsterKey']:m for m in rd('MonsterInfoData')}
PST=collections.defaultdict(list)
for r in rd('PetStatInfoData'):PST[r['PetStatKey']].append(r)
EVP={e['EventKey']:e for e in rd('EventPeriodInfoData')}
def astat(st,v):
    tp=LOC.get('AccountStat_'+st) or (LOC.get('AccountStatName_'+st,st)+' +{0}')
    return tp.replace('{0}',('%g'%(int(v)/10)).replace('.',','))
pets=[]
for p in rd('PetInfoData'):
    e=dict(k=p['PetKey'],n=tx(p['NameKey']),d=LOC.get(p['DescriptionKey'],''),s=PSPR.get(p['PetKey'],''),b=[astat(r['STATTYPE'],r['Value']) for r in PST[p['StatDataKey']]],u=p['UnlockCondition'])
    if p['UnlockCondition']=='KillMonster':
        mk=p['Param1'];m=MON[mk];e['m']=tx(m['MonsterNameStringKey']);e['c']=int(p['Param2']);loc=[]
        for s in ST.values():
            ms={x.split('_')[0]:int(x.split('_')[1]) for x in s['Monsters'].split()}
            boss=s['BossMonsterKey']==mk
            if mk not in ms and not boss:continue
            tot=sum(ms.values()) or 1;share=ms.get(mk,0)/tot
            per=int(s['WaveAmount'] or 0)*int(s['WaveMonsterAmount'] or 0)*share
            loc.append([s['StageKey'],round(share*100),round(per),int(boss)])
        e['l']=sorted(loc,key=lambda x:(stages[x[0]][2]!='NORMAL',stages[x[0]][1],stages[x[0]][5]))
    if p['UnlockCondition']=='DLC':e['dlc']=p['Param1']
    if p['EventKey']:ev=EVP.get(p['EventKey'],{});e['ev']=[ev.get('StartDateUtc','')[:10],ev.get('EndDateUtc','')[:10]]
    pets.append(e)
DB['pets']=pets
print('pets',len(pets),[ (e['n'],len(e.get('l',[]))) for e in pets])
# --- raw gear stats for the hero gear picker: key -> [partIdx, baseCount, hasPool, uniqueKey, statIdx, value, ...]
GPARTS=['MAIN_WEAPON','SUB_WEAPON','HELMET','ARMOR','GLOVES','BOOTS','BRACER','AMULET','RING','EARING']
GST=[];GSI={}
def gsi(st,mod):
    k=st+' '+mod
    if k not in GSI:GSI[k]=len(GST);GST.append(k)
    return GSI[k]
gs={}
for i in IT:
    if i['ITEMTYPE']!='GEAR' or i['PARTS'] not in GPARTS:continue
    g=GI.get(i['GearKey'])
    if not g:continue
    st=[];nb=0;gt=GTI.get(i['GEARTYPE'])
    if gt:
        for n in(1,2):
            s=gt[f'BaseStat{n}_STATTYPE']
            if nz(s) and nz(g[f'BaseStat{n}_Value']):st+=[gsi(s,gt[f'BaseStat{n}_MODTYPE']),int(g[f'BaseStat{n}_Value'])];nb+=1
    for n in(1,2,3):
        s=g[f'InherentStat{n}_STATTYPE']
        if nz(s):st+=[gsi(s,g[f'InherentStat{n}_MODTYPE']),int(g[f'InherentStat{n}_Value'])]
    gs[i['ItemKey']]=[GPARTS.index(i['PARTS']),nb,int(nz(g['InherentPoolKey'])),int(g['UniqueModKey']) if g['UniqueModKey'] in UMI else 0]+st
DB['gs']=gs;DB['gst']=GST;DB['gstp']=[int('%' in (LOC.get('Stat_'+x.replace(' ','_'),'') or '%')) if x.split()[1]=='FLAT' else 1 for x in GST]
print('gear stats',len(gs),'stat kinds',len(GST))
# --- farm guide: per-run rewards of every NORMAL / PLAGUE stage (base values, no player bonuses)
SLV={r['StageLevel']:r for r in rd('StageLevelInfoData')}
farm=[];fmiss=set()
for s in rd('StageInfoData'):
    if s['STAGETYPE'] not in('NORMAL','PLAGUE'):continue
    ms=[x.rsplit('_',1) for x in s['Monsters'].split()];fmiss|={k for k,_ in ms if k not in MON};ms=[(k,int(w)) for k,w in ms if k in MON]
    if not ms:continue
    tw=sum(w for _,w in ms);n=int(s['WaveAmount'])*int(s['WaveMonsterAmount']);sl=SLV[s['StageLevel']]
    me,mg=int(sl['MonsterExpMultiplier'])/100,int(sl['MonsterGoldMultiplier'])/100
    exp=n*sum(int(MON[k]['RewardExp'])*w for k,w in ms)/tw*me;gold=n*sum(int(MON[k]['RewardGold'])*w for k,w in ms)/tw*mg
    b=MON.get(s['BossMonsterKey'])
    if b:exp+=int(b['RewardExp'])*me*int(s['BossExpMultiplier'] or 100)/100;gold+=int(b['RewardGold'])*mg*int(s['BossGoldMultiplier'] or 100)/100
    farm.append([s['StageKey'],n,round(exp),round(gold),round(n*int(s['MonsterDropItemRateM'] or 0)/1e6,2),s['MonsterDropItemKey'] if s['MonsterDropItemKey'] in items else '',
                 round(int(s['BossDropItemRateM'] or 0)/1e4,1),s['BossDropItemKey'] if s['BossDropItemKey'] in items else ''])
DB['farm']=farm
print('farm stages',len(farm),'unknown monsters skipped',sorted(fmiss))
