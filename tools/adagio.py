"""Pathetique Sonata, Adagio cantabile, scored for this page's players from Beethoven's own piano piece (Mutopia, CC0)."""
from here import ROOT
import json,collections
from pieces import P
F=dict(stac=1,leg=2,pizz=4,trem=8,trill=16,ferm=32,acc=64,ten=128,gr=256); C=P['adag']; LG,PZ,TN=F['leg'],F['pizz'],F['ten']
R=[l.rstrip('\n').split('\t') for l in open(ROOT+'events/pat2.txt') if l[0]!='#']
tie=set((c[0],c[5],c[6]) for c in R if c[10]=='tie'); held={}; src=[]; gr=collections.defaultdict(list)
for c in R:
    if c[10]!='note': continue
    t,b,x,st,v,p,d=float(c[0])*4,int(c[2]),round(float(c[3])*16,3),'R' if c[5]=='1' else 'L',int(c[6]),int(float(c[11])),float(c[12])*4
    if float(c[1])!=0: gr[(round(t,3),st)].append((float(c[1]),p)); continue
    tied='tie-event' in (c[13] if len(c)>13 else '') or (c[0],c[5],c[6]) in tie; k=(st,v,p); h=held.pop(k,None)
    if h and abs(h['t']+h['d']-t)<.01: h['d']+=d; q=h
    else: q=dict(t=t,b=b,x=x,st=st,v=v,p=p,d=d); src.append(q)
    if tied: held[k]=q
A=lambda b,x=0:(b-1)*2+x/4
N=collections.defaultdict(list)
RNG=dict(cb=(28,60),vc=(36,76),va=(48,88),bn=(34,72),v1=(55,100),v2=(55,96),fl=(60,96),ob=(58,89),cl=(50,91),hn=(35,77))
def put(ids,t,d,p,f=LG):
    for i in ids.split():
        o=0
        for s in '+-':
            if s in i: i,o=i.split(s); o=int(s+o)
        if i=='I': i='v2' if p+o>=55 else 'va'        # the rocking middle: seconds, or violas below them
        if i=='J': i='v2' if p+o>=62 else 'va' if p+o>=48 else 'vc'
        q=p+o; lo,hi=RNG[i]
        while q<lo: q+=12
        while q>hi: q-=12
        N[i].append([round(t,3),round(d,3),q,f])
def bars(a,z,st): return [q for q in src if a<=q['b']<=z and q['st']==st]
def at(L):
    g=collections.defaultdict(list)
    for q in L: g[q['t']].append(q)
    return [sorted(g[t],key=lambda q:q['p']) for t in sorted(g)]
def tune(a,z,ids,under='',f=LG,x0=-1,x1=99,only=None):
    """the top line, graces and all; under: whatever the right hand's same voice holds beneath it"""
    for g in at([q for q in bars(a,z,'R') if q['v']==2 and x0<=(q['b']-a)*8+q['x']<x1]):
        t=g[-1]; G=sorted(gr.get((round(t['t'],3),'R'),[]))
        for i,(k,p) in enumerate(G): put(ids,t['t']-(.09 if len(G)>1 else .22)*(len(G)-i),(.09 if len(G)>1 else .22),p,F['gr']|LG)
        put(ids,t['t'],t['d'],t['p'],f)
        for q in g[:-1]:
            if under: put(under,q['t'],q['d'],q['p'],f)
def mid(a,z,ids,f=LG):
    for q in bars(a,z,'R'):
        if q['v']==3: put(ids,q['t'],q['d'],q['p'],f)
def left(a,z,bass,ids='',f=LG,bf=LG,vb=None):
    for g in at(bars(a,z,'L')):
        for i,q in enumerate(g):
            lowv=(vb is None and i==0) or (vb is not None and q['v'] in vb)
            if lowv and bass: put(bass,q['t'],q['d'],q['p'],bf)
            elif not lowv and ids: put(ids,q['t'],q['d'],q['p'],f)
def hold(ids,b,x,d,ps,f=LG):
    for p in ps: put(ids,A(b,x),d/4,p,f)
# 1-8: a clarinet sings, violas rock, cellos walk
tune(1,8,'cl','va'); mid(1,8,'va'); left(1,8,'vc cb',bf=LG)
# 9-16: first violins and a flute an octave higher, horns holding
tune(9,16,'v1 fl','v2'); mid(9,16,'I'); left(9,16,'vc cb','va cl' ,vb=(5,7,9,11,13))
for b in range(9,16): hold('hn',b,0,8,[63])
# 17-28: an oboe over quiet repeated chords, and the way back
tune(17,22,'ob'); left(17,22,'J','J',f=TN,bf=TN); hold('bn',18,0,8,[52]); hold('bn',19,0,8,[55]); hold('bn',20,0,8,[58]); hold('bn',21,0,4,[60]); hold('cb',22,2,6,[46],PZ); tune(23,25,'cl','va cl'); mid(24,25,'vc'); left(23,25,'vc bn','va'); hold('cb',24,0,8,[34]); hold('cb',25,0,2,[39])
mid(26,28,'cl va'); left(26,28,'cb vc bn'); 
for g in at([q for q in bars(26,28,'R') if q['v']==2]):
    if g[0]['b']==26: [put('ob',q['t'],q['d'],q['p']) for q in g[-1:]]
    else: [put('va hn',q['t'],q['d'],q['p']) for q in g]
for q in bars(26,26,'R'):
    if q['v']==3 and q['d']>.5: put('hn',q['t'],q['d'],q['p'])
# 29-36: a horn has it
tune(29,36,'hn','va'); mid(29,36,'va'); left(29,36,'vc'); 
for g in at(bars(29,36,'L')): put('cb',g[0]['t'],min(g[0]['d'],1),g[0]['p'],PZ)
# 37-50: darker, in triplets: violins ask, cellos and bassoon answer
tune(37,41,'v1'); mid(37,41,'I',f=TN); left(37,41,'vc bn'); tune(38,40,'ob',x0=0,x1=4); tune(40,40,'ob')
hold('hn',37,0,8,[59]); hold('hn',39,0,8,[59]); hold('hn',41,0,8,[59]); hold('cb',37,0,4,[44]); hold('cb',41,0,2,[44])
S=F['acc']|TN
for g in at([q for q in bars(42,43,'R')]):
    lone=g[-1]
    if g[0]['b']==43 and g[0]['x']>=6: [put('va cl hn',q['t'],q['d'],q['p'],TN) for q in g]; continue
    put('v1 fl' ,lone['t'],lone['d'],lone['p'],S if len(g)>1 else LG); put('ob-12' if lone['p']>80 else 'ob',lone['t'],lone['d'],lone['p'],LG); [put('v2 cl',q['t'],q['d'],q['p'],S) for q in g[:-1]]
for g in at(bars(42,43,'L')):
    put('cb vc',g[0]['t'],g[0]['d'],g[0]['p'],TN); [put('J',q['t'],q['d'],q['p'],TN) for q in g[1:]]
    if g[0]['x'] in(0,4): [put('hn bn' if q['p']<60 else 'hn',q['t'],.95,q['p'],F['acc']) for q in g[-3:]]
tune(44,47,'cl v1'); mid(44,50,'I',f=TN); left(44,47,'vc bn'); hold('cb',44,0,2,[40]); hold('cb',45,0,4,[40]); hold('hn',44,0,8,[59]); hold('hn',45,0,8,[59]); hold('hn',47,0,4,[59])
for g in at([q for q in bars(44,44,'R') if q['v']==2]): [put('I',q['t'],q['d'],q['p'],TN) for q in g if q['p']<64]
tune(48,50,'v1 cl'); left(48,50,'vc bn'); hold('hn',48,0,8,[56]); hold('hn',49,0,8,[56]); hold('hn',50,0,8,[55]); hold('cb',50,4,4,[39])
# 51-58: cellos sing high on their top string
tune(51,58,'vc cl','va'); mid(51,58,'I'); left(51,58,'cb bn')
# 59-65: everybody, warmly
tune(59,66,'v1 fl ob-12','v2',x1=58); mid(59,65,'I'); left(59,66,'vc cb','va cl',vb=(5,7,9,11,13))
for b in range(59,65): hold('hn',b,0,8,[63,56 if b%2 else 55])
# the farewells
tune(66,67,'v1',x0=6); tune(68,70,'v1 fl','v2',x1=20); left(66,69,'vc','va',f=TN,bf=TN); hold('cb',66,0,2,[44]); hold('cb',67,0,4,[39]); hold('cb',69,0,4,[39]); hold('hn',67,0,8,[63]); hold('hn',69,0,8,[63,61]); hold('cl',68,0,2,[60,56]); hold('bn',68,0,2,[44])
tune(70,70,'ob',x0=4); tune(71,71,'cl',x0=0); tune(72,72,'hn',x0=4); hold('v1',72,0,2,[68]); left(70,72,'vc bn','va'); hold('va',71,4,4,[67]); hold('va',72,4,4,[55]); hold('cb',72,4,4,[39])
f=F['ferm']
for x,d,g in ((0,1,0),(2,1,0),(4,4,f)):
    for i,ps in dict(v1=(68,),v2=(60,63),va=(56,51),vc=(44,48),cb=(32,),cl=(56,60),bn=(44,),hn=(56,51)).items(): put_=[N[i].append([A(73,x),d/4,p,(TN|g) if d==4 else F['stac']|TN]) for p in ps]
end=A(74)
for k in list(N):
    best={}
    for n in sorted(N[k],key=lambda n:(n[0],n[2],-n[1])):
        n[0]=max(0,n[0]); n[1]=min(n[1],end-n[0]); best.setdefault((n[0],n[2]),n)
    r=sorted(best.values(),key=lambda n:(n[0],n[2])); last={}
    for n in r:
        o=last.get(n[2])
        if o and o[0]+o[1]>n[0]: o[1]=round(n[0]-o[0],3)
        last[n[2]]=n
    N[k]=[n for n in r if n[1]>.02]
D=[(1,0,.28),(3,6,.36),(4,0,.33),(8,6,.27),(9,0,.36),(11,6,.44),(12,0,.41),(16,6,.3),(17,0,.27),(20,4,.36),(22,4,.33),(23,2,.26),(24,0,.25),(26,7,.42),(27,0,.26),(27,7,.32),(28,4,.2),(28,7,.17),(29,0,.28),(31,6,.35),(36,6,.24),(37,0,.18),(41,2,.24),(41,7,.42),(42,0,.62),(43,3,.68),(43,7,.6),(44,0,.45),(44,4,.34),(45,0,.18),(48,0,.17),(50,0,.2),(50,7,.32),(51,0,.3),(53,6,.38),(58,6,.32),(59,0,.42),(61,6,.52),(62,0,.48),(66,0,.36),(66,6,.22),(67,4,.34),(68,0,.22),(69,4,.42),(70,2,.26),(70,4,.34),(70,7,.24),(71,4,.3),(71,7,.2),(72,4,.26),(72,7,.17),(73,0,.15)]
G=dict(v1=.06,v2=-.03,va=-.05,vc=-.07,cb=0,fl=.03,ob=.06,cl=.05,bn=-.02,hn=-.06)
SOLO=[('cl',1,9,.16),('va',1,9,-.03),('ob',17,23,.22),('cl',23,26,.08),('hn',29,37,.24),('vc',38,42,.12),('cl',44,51,.1),('vc',51,59,.16),('cl',51,59,.06),('ob',70,71,.14),('cl',71,72,.16),('hn',72,73,.26)]
def curve(k):
    r=[]
    pts=sorted(set([(b,x) for b,x,_ in D]+[(b,0) for i,a,z,e in SOLO if i==k for b in(a,z)]+[(b-1,7.8) for i,a,z,e in SOLO if i==k for b in(a,z) if b>1]))
    T=[(A(b,x),v) for b,x,v in D]
    for b,x in pts:
        t=A(b,x); lo=[p for p in T if p[0]<=t+1e-6][-1]; hi=[p for p in T if p[0]>=t-1e-6]; hi=hi[0] if hi else lo; v=lo[1] if hi[0]-lo[0]<.01 else lo[1]+(hi[1]-lo[1])*(t-lo[0])/(hi[0]-lo[0]); e=sum(e for i,a,z,e in SOLO if i==k and a<=b<z); r.append([round(t,3),round(max(.06,min(1,v+.05+G[k]+e)),3)])
    return r
O=['fl','ob','cl','bn','hn','v1','v2','va','vc','cb']
o=dict(id='adag',title=C['title'],by=C['by'],bpm=C['bpm'],unit=.5,end=end,bars=[[A(b),b,2,4] for b in range(1,74)],ferm=[[A(73,4),end]],tempi=C['tempi'],beats=[[0,.5]],dm=[[0,'p'],[A(24),'cresc.'],[A(27),'p'],[A(28,4),'pp'],[A(29),'p'],[A(37),'pp'],[A(41,2),'cresc.'],[A(42),'sf'],[A(44),'p'],[A(45),'pp'],[A(50),'cresc.'],[A(51),'p'],[A(59),'mp'],[A(66,4),'pp'],[A(69),'<'],[A(70),'p'],[A(73),'pp']],parts=[dict(id=k,nm=k,dyn=curve(k),n=N[k]) for k in O])
o['key']=[[0,-4]]; import short; o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/adag.json','w'),separators=(',',':'))
for k in O: print(k,len(N[k]),min(n[2] for n in N[k]),max(n[2] for n in N[k]),'busiest',max(sum(1 for m in N[k] if m[0]<=n[0]+.01<m[0]+m[1]) for n in N[k]))
have=collections.defaultdict(set)
for k in N:
    for n in N[k]: have[round(n[0],2)].add(n[2]%12)
lost=[(q['b'],round(q['x'],2),q['st'],q['v'],q['p']) for q in src if q['p']%12 not in have[round(q['t'],2)]]; print('left out',len(lost),lost[:16]); print(collections.Counter(q['v'] for q in src if q['st']=='L'))
