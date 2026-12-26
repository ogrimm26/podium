"""Clair de lune, scored for this page's players from Debussy's own piano piece (Mutopia, CC0): muted strings, harp, winds, horns."""
from here import ROOT
import json,collections
from pieces import P
F=dict(stac=1,leg=2,pizz=4,trem=8,trill=16,ferm=32,acc=64,ten=128,gr=256,marc=512); PZ=4
C=P['clair']; K=[]; R=[l.rstrip('\n').split('\t') for l in open(ROOT+'events/clair.txt')]
for c in R:
    if c[0]=='#key': K.append((float(c[1])*4,int(float(c[3]))))
tie=set((c[0],c[5],c[6]) for c in R if c[0][0]!='#' and c[10]=='tie'); held={}; src=[]
for c in R:
    if c[0][0]=='#' or c[10]!='note' or float(c[1])!=0: continue
    t,b,x,st,v,p,d=float(c[0])*4,int(c[2]),round(float(c[3])*8,3),'RH' if c[5]=='1' else 'LH',int(c[6]),int(float(c[11])),float(c[12])*4
    tied='tie-event' in (c[13] if len(c)>13 else '') or (c[0],c[5],c[6]) in tie; k=(st,v,p); h=held.pop(k,None)
    if h and abs(h['t']+h['d']-t)<.01: h['d']+=d; q=h
    else: q=dict(t=t,b=b,x=x,st=st,v=v,p=p,d=d); src.append(q)
    if tied: held[k]=q
B=collections.defaultdict(list)
for q in src: B[q['b']].append(q)
N=collections.defaultdict(list); T0=lambda b:(b-1)*4.5
def put(ids,t,d,p,f=F['leg']):
    for i in ids.split():
        k,o=i,0
        for s in '+-':
            if s in i: k,o=i.split(s); o=int(s+o)
        N[k].append([round(t,3),round(d,3),p+o,f])
def sel(b,st,*vs): return [q for q in B[b] if q['st']==st and q['v'] in vs]
def groups(L):
    g=collections.defaultdict(list)
    for q in L: g[q['t']].append(q)
    return [sorted(g[t],key=lambda q:q['p']) for t in sorted(g)]
def spread(L,ids,f=F['leg'],lo=None):
    """a chord handed out from the top: ids[0] the highest note, the last one takes what is left"""
    for g in groups(L):
        for i,q in enumerate(reversed(g)):
            for a in ids[min(i,len(ids)-1)].split(): put(a,q['t'],q['d'],q['p'],f)
def harp(L,d=None): 
    for q in L: put('hp',q['t'],q['d'],q['p'],0)
def roll(b,x,ps,st=.07):
    for i,p in enumerate(sorted(ps)): put('hp',T0(b)+x*.5+i*st,1,p,0)
def pad(b,ids,rng=(55,70),n=2,parts=((0,3),(3,6),(6,9)),src_=None):
    """what the pianist's pedal holds, held by quiet strings"""
    prev=None
    for a,z in parts:
        S=sorted({q['p'] for q in (src_ or (sel(b,'LH',4,5)+sel(b,'RH',4,6))) if a<=q['x']<z and q['d']<=.8 and rng[0]<=q['p']<=rng[1]})
        if not S: S=prev or []
        if not S: continue
        S=S[-n:] if len(S)>=n else S
        prev=S
        for i,p in enumerate(reversed(S)): put(ids[min(i,len(ids)-1)],T0(b)+a*.5,(z-a)*.5,p)
def bass(b,ids,**k):
    for g in groups(sel(b,'LH',5)): put(ids,g[0]['t'],g[0]['d'],g[0]['p'])
# 1-8: two flutes over muted violins, clarinets and violas under them; then the strings alone
for b in range(1,9):
    fl=b<=4
    spread(sel(b,'RH',2),['v1 fl' if fl else 'v1']); spread(sel(b,'RH',6),['v2'])
    if b==1: spread([q for q in sel(b,'LH',4)],['cl']) 
    else: spread(sel(b,'LH',4),['cl va' if fl else 'va'])
    if b==1: spread([q for q in sel(b,'LH',4) if q['x']>2],['va'])
    spread(sel(b,'LH',5),['vc'])
# 9-14: the bass arrives, the harp opens the chords
for b in range(9,15):
    m=sel(b,'RH',2)
    if b==9:
        spread([q for q in m if q['x']>=3],['v1 fl']); harp(sel(9,'LH',5)); harp([q for q in m if q['x']<3]); put('cb',T0(9),4.5,37); put('vc',T0(9),4.5,44); spread([q for q in m if q['x']<3],['va']); spread([q for q in sel(9,'LH',5) if q['x']>=3],['v2 cl']); continue
    for g in groups(m):
        top=g[-1]; put('v1 fl' if b<13 else 'v1 fl ob-12',top['t'],top['d'],top['p'])
        for q in g[:-1]:
            if q['p']==top['p']-12: put('cl',q['t'],q['d'],q['p'])
            else: put('ob' if q['p']>=66 else 'cl',q['t'],q['d'],q['p'])
    spread(sel(b,'RH',6),['v2'])
    for g in groups(sel(b,'LH',4)):
        for i,q in enumerate(reversed(g)): put('va' if i<2 else 'vc',q['t'],q['d'],max(q['p'],48 if i<2 else 36)); 
        if g[0]['x']==1: roll(b,1,[q['p'] for q in g]+[q['p'] for q in sel(b,'RH',6) if q['x']==1])
    for g in groups(sel(b,'LH',5)): put('cb',g[0]['t'],g[0]['d'],g[0]['p']); put('hp',g[0]['t'],2,g[0]['p'],0); [put('bn',q['t'],q['d'],q['p']) for q in g[-1:]]
# 15-18: a chorale of winds over a deep string bass
for b in range(15,19):
    for g in groups(sel(b,'RH',2)):
        u=[q for q in g if q['p']!=g[-1]['p']-12]; put('fl',g[-1]['t'],g[-1]['d'],g[-1]['p']); 
        for i,q in enumerate(reversed(u[:-1])): put('fl' if i==0 else 'ob',q['t'],q['d'],q['p'])
        if len(g)>len(u): put('ob',g[-1]['t'],g[-1]['d'],g[-1]['p']-12)
    for g in groups(sel(b,'LH',4)):
        for i,q in enumerate(reversed(g)): put('cl' if i<2 else 'bn' if q['p']<=64 else 'cl',q['t'],q['d'],q['p'])
    if b%2: put('cb',T0(b),9,39); put('vc',T0(b),9,39); put('vc',T0(b),9,46); roll(b,0,[27+12,46,51,54]); put('hp',T0(b),4,39,0)
# 19-24: strings take it up and it grows
for b in range(19,25):
    w='v1 fl' if b<23 else 'v1 fl ob-12'
    for g in groups(sel(b,'RH',2)):
        top=g[-1]; put(w,top['t'],top['d'],top['p']); 
        for q in g[:-1]: put('v2' if q['p']>=55 else 'va',q['t'],q['d'],q['p']); 
        for q in g[1:-1]: put('cl',q['t'],q['d'],q['p'])
    spread(sel(b,'RH',6),['v2 ob'])
    for g in groups(sel(b,'LH',4)):
        for i,q in enumerate(reversed(g)): put('va' if len(g)>1 and i<2 else 'vc',q['t'],q['d'],q['p']); put('hn',q['t'],q['d'],q['p']) if len(g)>1 or b>=21 else 0
    for g in groups(sel(b,'LH',5)):
        if g[0]['x']==0:
            lo=min(q['p'] for q in g); put('cb',T0(b),4.5,lo+12); put('cb',T0(b),4.5,lo) if lo>=28 and b>=21 else 0; put('vc',T0(b),4.5,lo+12); put('bn',T0(b),4.5,lo+12); put('hp',T0(b),4,lo+12 if lo<28 else lo,0); put('hp',T0(b),4,lo+12 if lo>=28 else lo+24,0)
        else: [put('va cl' if q['p']>=52 else 'va',q['t'],q['d'],q['p']) for q in g]
    ch=sorted({q['p'] for q in sel(b,'LH',4,5)+sel(b,'RH',2,6) if .9<=q['x']<=1.6}); roll(b,1 if b%2==0 else 1.5,ch[:7],.045)
# 25-26: everyone, broad, then letting go
for b in (25,26):
    f=F['leg']
    for g in groups(sel(b,'RH',2)):
        top=g[-1]; put('v1 fl',top['t'],top['d'],top['p']); [put('v2 ob' if i==0 else 'v1 ob',q['t'],q['d'],q['p']) for i,q in enumerate(g[:-1])]
    for g in groups(sel(b,'LH',4)):
        for i,q in enumerate(reversed(g)): put(['v2','va cl','va cl','vc hn','vc hn'][min(i,4)],q['t'],q['d'],q['p'])
        put('hn bn',g[0]['t'],g[0]['d'],g[0]['p']) if g[0]['p']<=67 else 0; put('cb',g[0]['t'],g[0]['d'],g[0]['p']-12)
        roll(b,g[0]['x'],[q['p'] for q in g]+[q['p'] for q in sel(b,'RH',2) if q['x']==g[0]['x']],.05); put('bn',g[0]['t'],g[0]['d'],g[0]['p']-12)
# 27-36: the harp runs, an oboe sings, violins answer
for b in range(27,37):
    harp([q for q in sel(b,'LH',4)+sel(b,'RH',4,6) if q['d']<=.8 or q['st']=='LH'])
    m=sel(b,'RH',2); solo='ob' if b<31 else 'v1' if b<35 else 'v1 fl'
    for g in groups(m):
        top=g[-1]; put(solo,top['t'],top['d'],top['p']); put('v1-12',top['t'],top['d'],top['p']) if b>=35 else 0; put('fl',top['t'],top['d'],top['p']) if 31<=b<35 else 0
        for q in g[:-1]: put('cl',q['t'],q['d'],q['p'])
    for g in groups(sel(b,'LH',5)):
        q=g[0]
        if q['p']<=57: put('cb',q['t'],q['d'],q['p'],PZ); put('vc',q['t'],q['d'],q['p'])
        else: put('hn',q['t'],q['d'],q['p'])
    pad(b,['v2','va'] if b<31 else ['v2','va','va'],(53,68),2 if b<31 else 3)
# 37-42: pressing on to the crest, and down again
for b in range(37,43):
    harp([q for q in sel(b,'LH',4)+sel(b,'RH',4,6) if q['d']<=.8])
    for g in groups(sel(b,'RH',2)):
        top=g[-1]
        if len(g)==1: put('v1 fl' if top['p']<=96 else 'v1',top['t'],top['d'],top['p']); put('v1-12 ob-12',top['t'],top['d'],top['p'])
        elif b==41: put('v1 fl',top['t'],top['d'],top['p']); put('v2 ob',g[0]['t'],g[0]['d'],g[0]['p']); put('v1-12 cl-12' if top['p']<=88 else 'v1-12',top['t'],top['d'],top['p'])
        else: put('v1 cl' if top['p']>=55 else 'v2',top['t'],top['d'],top['p']); put('v2 cl',g[0]['t'],g[0]['d'],g[0]['p'])
    for q in sel(b,'LH',4):
        if q['d']>.8 and b<41: put('ob cl',q['t'],q['d'],q['p'])
    for g in groups(sel(b,'LH',5)):
        q=g[0]; put('hn',q['t'],q['d'],q['p']); put('vc',q['t'],q['d'],q['p']); put('cb-12',q['t'],q['d'],q['p']); put('bn-12' if q['p']>=50 else 'bn',q['t'],q['d'],q['p'])
    if b==42: put('cb',T0(42),4.5,42); put('vc',T0(42),4.5,42); put('va',T0(42),4.5,49); put('hn',T0(42),4.5,57)
    else: pad(b,['v2','va','va'],(54,73),3)
# 43-50: calm: the horn alone over the harp
for b in range(43,51):
    harp([q for q in sel(b,'LH',4)+sel(b,'RH',4,6) if q['d']<=.3 and (b>=47 or q['st']=='LH')])
    m=sel(b,'RH',2)
    if b<47:
        up=b>=45
        for g in groups(m):
            for i,q in enumerate(reversed(g)): put(('fl' if i==0 and q['p']>=64 else 'cl') if up and len(g)==3 else 'v2' if q['p']>=55 and i==0 else 'va',q['t'],q['d'],q['p'])
        for q in sel(b,'RH',6): put('hn',q['t'],q['d'],q['p'])
        put('cb',T0(b),4.5,44,PZ if b in(44,46) else F['leg']); put('vc',T0(b),4.5,51)
    else:
        for g in groups(m): put('v1 fl' if b>=49 else 'v1',g[-1]['t'],g[-1]['d'],g[-1]['p']); [put('v2',q['t'],q['d'],q['p']) for q in g[:-1]]
        for q in sel(b,'LH',5): put('hn' if b<49 else 'cl',q['t'],q['d'],q['p'])
        for q in sel(b,'LH',4):
            if q['d']>1: put('va',q['t'],q['d'],q['p'])
        if b<49: put('cb',T0(b),4.5,42 if b==47 else 42); put('vc',T0(b),4.5,54)
        else: pad(b,['v2','va'],(58,75),2); put('vc',T0(b),4.5,54)
# 51-58: the opening, high and far away
for b in range(51,59):
    harp([q for q in sel(b,'LH',4) if q['d']<=.8])
    for g in groups(sel(b,'RH',2,4,6)):
        for i,q in enumerate(reversed(g)): put('v1',q['t'],q['d'],q['p']); put('fl-12' if q['p']>=84 else 'fl' if q['p']>=72 else 'cl',q['t'],q['d'],q['p'])
    long=[q for q in sel(b,'LH',4) if q['d']>1]; spread(long,['v2','va','va','vc'])
    for q in sel(b,'LH',5): put('va' if q['p']>=48 else 'vc',q['t'],q['d'],q['p'])
    S=sorted({q['p'] for q in sel(b,'LH',4) if q['d']<=.8 and 57<=q['p']<=74})[-3:]; z=6 if long else 9
    for i,p in enumerate(reversed(S)): put('v2' if i==0 else 'cl' if i==1 else 'va',T0(b)+1.5,z*.5-1.5,p)
# 59-65: home
for b in range(59,66):
    m=sel(b,'RH',2)
    if b==59:
        spread([q for q in m if q['x']>=3],['v1 fl']); harp([q for q in sel(b,'LH',4) if q['x']<3]); harp([q for q in m if q['x']<3]); put('cb',T0(b),4.5,37); put('vc',T0(b),4.5,44); spread([q for q in m if q['x']<3],['va']); spread([q for q in sel(b,'LH',4) if q['x']>=3],['v2 cl']); [put('hn',q['t'],q['d'],q['p']) for q in sel(b,'LH',5)]; continue
    for g in groups(m):
        for i,q in enumerate(reversed(g)): put(('v1 fl' if q['p']>=60 and b<63 else 'v1 cl') if i==0 else ('ob' if q['p']>=66 else 'cl' if q['p']>=55 else 'va'),q['t'],q['d'],q['p'])
    spread(sel(b,'RH',6),['v2','v2'])
    for g in groups(sel(b,'LH',4)):
        for i,q in enumerate(reversed(g)): put('va' if q['p']>=48 and i<2 else 'vc',q['t'],q['d'],q['p'])
        if len(g)>2 and g[0]['x']==1: roll(b,1,[q['p'] for q in g]+[q['p'] for q in sel(b,'RH',6) if q['x']==1])
    for g in groups(sel(b,'LH',5)): put('cb',g[0]['t'],g[0]['d'],g[0]['p']); put('hp',g[0]['t'],2,g[0]['p'],0); [put('bn',q['t'],q['d'],q['p']) for q in g[-1:] if len(g)>1]
# 66-72: the harp alone with a few long notes, dying away
for b in range(66,73):
    harp([q for q in sel(b,'LH',4)+sel(b,'RH',4) if q['d']<=.8 or b==71])
    for q in sel(b,'LH',5): put('cb',q['t'],q['d'],q['p'],PZ); put('vc',q['t'],q['d'],q['p'])
    if b in(66,68): put('v2',T0(b),1.5,56 if b==66 else 68); put('v2',T0(b)+1.5,1.5,60 if b==66 else 72); put('v2',T0(b)+3,1.5,56 if b==66 else 68); put('va',T0(b),1.5,53 if b==66 else 65); put('va',T0(b)+1.5,1.5,53 if b==66 else 65); put('va',T0(b)+3,1.5,53 if b==66 else 65)
    for q in sel(b,'RH',2): put('fl' if b>=69 else 'cl',q['t'],q['d'],q['p'])
    for q in sel(b,'RH',6):
        if b<71: put('v1' if q['p']>=68 else 'v2',q['t'],q['d'],q['p'])
    if b==70: [put('va',q['t'],q['d'],q['p']) for q in sel(b,'LH',4) if q['d']>1 and q['p']>=48]; put('vc',T0(70)+3,1.5,44)
    if b==71:
        for p in (89,92): put('v1',T0(71),7.5,p)
        put('va',T0(71),7.5,53); put('va',T0(71),7.5,56); put('v2',T0(71)+1.5,6,61); put('fl',T0(71)+3,4.5,77)
    if b==72: roll(72,0,[49,56,61,65,68,73,77,80],.11); put('v2',T0(72),3,68); put('fl',T0(72),3,80); put('cl',T0(72),3,65); put('cl',T0(72),3,73); put('vc',T0(72),3,49)
end=T0(72)+3
lo=dict(cb=28,vc=36,va=48,bn=34,v1=55,v2=55,fl=60,ob=58,cl=50,hn=35,hp=26); hi=dict(fl=98,ob=89,cl=91,hn=75,bn=72,v1=103,v2=96,va=86,vc=79,hp=101,cb=60)
for k in list(N):
    best={}
    for n in sorted(N[k],key=lambda n:(n[0],n[2],-n[1])):
        while n[2]<lo[k]: n[2]+=12
        while n[2]>hi[k]: n[2]-=12
        if n[1]<=0: continue
        n[1]=min(n[1],end-n[0]); q=(n[0],n[2]); best.setdefault(q,n)
    r=sorted(best.values(),key=lambda n:(n[0],n[2]))
    # the same pitch struck again ends the one still sounding
    last={}
    for n in r:
        if k!='hp' and n[2] in last and last[n[2]][0]+last[n[2]][1]>n[0]: last[n[2]][1]=round(n[0]-last[n[2]][0],3)
        last[n[2]]=n
    N[k]=[n for n in r if n[1]>.02]
# how loud: Debussy's marks, and a little more for whoever has the tune
D=[(1,0,.2),(9,0,.2),(13,1,.24),(13,4.5,.33),(14,6,.24),(15,0,.17),(18,9,.22),(19,0,.25),(22,0,.42),(24,8,.68),(25,0,.72),(25,6,.6),(26,0,.45),(26,8.9,.22),(27,0,.2),(30,0,.27),(31,0,.33),(32,0,.31),(34,8,.34),(36,8,.5),(37,0,.52),(40,0,.64),(41,0,.76),(41,6,.66),(42,0,.52),(42,8.9,.25),(43,0,.2),(46,0,.24),(49,0,.27),(50,9,.2),(51,0,.13),(58,9,.18),(59,0,.2),(63,0,.22),(65,9,.17),(66,0,.12),(70,0,.13),(72,6,.09)]
def curve(k):
    g=dict(fl=.12,cl=.05,ob=.08,bn=0,hn=0,v1=.06,v2=-.03,va=-.04,vc=-.02,cb=0,hp=-.03)[k]; pt=[]
    for b,x,v in D:
        e=0
        if k in('ob',) and 27<=b<31: e=.27
        if k=='hn' and 43<=b<49: e=.27
        if k=='hp' and b>=66: e=.14
        if k in('v2','va') and 27<=b<51: e=-.07
        if k=='hp' and 27<=b<51: e=-.08
        if k=='hp' and 51<=b<59: e=.13
        if k in('fl','cl') and b>=66: e=.06
        pt.append([round(T0(b)+x*.5,3),round(max(.05,min(1,v+.07+g+e)),3)])
    return pt
O=['fl','ob','cl','bn','hn','hp','v1','v2','va','vc','cb']
bars=[[T0(b),b,9,8] for b in range(1,73)]
o=dict(id='clair',title=C['title'],by=C['by'],bpm=C['bpm'],unit=1.5,end=end,bars=bars,ferm=[[T0(72),end]],tempi=C['tempi'],mutes=C['mutes'],dm=[[0,'pp'],[T0(15),'pp'],[T0(19),'cresc.'],[T0(25),'f'],[T0(25)+3,'dim.'],[T0(27),'pp'],[T0(31),'p'],[T0(35),'cresc.'],[T0(41),'f'],[T0(42),'dim.'],[T0(43),'pp'],[T0(51),'ppp'],[T0(59),'pp'],[T0(66),'ppp']],parts=[dict(id=k,nm=k,dyn=curve(k),n=N[k]) for k in O])
o['key']=[[round(t,3),f] for t,f in sorted(set(K))] or [[0,-5]]
import short; o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/clair.json','w'),separators=(',',':'))
for k in O: print(k,len(N[k]),min(n[2] for n in N[k]),max(n[2] for n in N[k]),'busiest',max(sum(1 for m in N[k] if m[0]<=n[0]+.01<m[0]+m[1]) for n in N[k]))
print(o['key'],end)
