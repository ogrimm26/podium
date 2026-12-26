"""In the Hall of the Mountain King, scored for this page's players from Grieg's own piano version (Mutopia, CC0)."""
from here import ROOT
import json,collections
from pieces import P
F=dict(stac=1,leg=2,pizz=4,trem=8,trill=16,ferm=32,acc=64,ten=128,gr=256,marc=512)
C=P['king']; RH=collections.defaultdict(list); LH=collections.defaultdict(list)
for l in open(ROOT+'events/king.txt'):
    c=l.rstrip('\n').split('\t')
    if c[10]!='note': continue
    b=int(c[2]); x=(round(float(c[3])*4,4),float(c[1])*4,int(float(c[11])),float(c[12])*4); (RH if c[5]=='1' else LH)[b].append(x)
N=collections.defaultdict(list); T=lambda b,x:(b-1)*4+x
def put(ids,b,x,d,p,f=0,o=0):
    for i in ids.split(): 
        k,_,s=i.partition('+' if '+' in i else '-'); q=p+o+(int(s)*(1 if '+' in i else -1) if s else 0); N[k].append([round(T(b,x),3),round(d,3),q,f])
def theme(b):
    m={}
    for x,g,p,d in RH[b]:
        if g==0: m[x]=max(m.get(x,(0,0)),(p,d))
    return [(x,p,d) for x,(p,d) in sorted(m.items())]
def off(b):  # the chords off the beat
    r=[]
    for x in (1,3):
        S=sorted(set(p for y,g,p,d in RH[b] if y==x and g==0)); L=[p for y,g,p,d in LH[b] if y==x and g==0]; r.append((x,sorted(set(S[:-1]+[p for p in L if p>=45]))))
    return r
def line(ids,b,f,sh=0,ln=.5):
    for x,p,d in theme(b): put(ids,b,x,d,p,f|(F['acc'] if d>=1 and b<50 else 0),sh)
S,PZ=F['stac'],F['pizz']
put('hn',1,0,4,54,F['ferm']); put('hn',1,0,4,66,F['ferm'])
for b in range(2,10): 
    line('vc',b,PZ,12); line('cb',b,PZ,0)
    if b>=6:
        line('bn',b,S,0)
for b in range(10,18):
    line('bn',b,S,12 if b<14 else 0); 
    for y,g,p,d in LH[b]: put('cb',b,y,1,p,PZ)
    line('vc',b,PZ,0 if b>=14 else 12)
for b in range(18,26):
    line('vc',b,PZ,12 if b<22 else 0); line('bn',b,S,12 if b<22 else 0); 
    for y,g,p,d in LH[b]: put('cb',b,y,1,p+12,PZ)
    if b>=22: line('va',b,PZ,12)
for b in range(26,50):
    late=b>=42; v=0 if late else PZ
    if b<34: line('v1',b,PZ); (line('v2',b,PZ,0) if b<30 else line('v2',b,PZ,-12)); (line('cl',b,S) if b>=30 else line('ob',b,S,12)); 
    elif b<42: line('ob',b,S,0 if b>=38 else 0); line('v1',b,PZ); line('v2',b,PZ,-12 if b>=38 else 0); (line('fl',b,S) if b>=38 else line('cl',b,S)); 
    else: line('v1',b,S,12 if b<46 else 0); line('v2',b,S,0 if b<46 else -12); line('fl',b,S,24 if b<46 else 12); line('ob',b,S,12 if b<46 else 0); line('cl',b,S,0 if b>=46 else 12)
    for x,ch in off(b):
        k=[p for p in ch if 50<=p<=69][:3] or ch[:2]
        for p in k: put('hn',b,x,.5,p if p<=67 else p-12,S)
        for p in k[:2]: put('va',b,x,.5,p,S if late else PZ)
    for x in (0,2):
        r=min(p for y,g,p,d in LH[b] if y==x); put('cb',b,x,1,r if r<=52 else r-12,v); put('vc',b,x,.5,r+12 if r<40 else r,v|(0 if not late else S)); put('bn',b,x,.5,r+12 if r<36 else r,S)
    if late:
        for y,g,p,d in LH[b]:
            if y not in(0,2): put('vc',b,y,.33,p+12 if p<36 else p,S)
        if b>=46: put('ti',b,0,1,47); put('ti',b,2,1,47 if b%4 else 42)
for b in range(50,74):
    A=F['marc'] if b>=58 else 0; hi=58<=b<66
    for x,p,d in theme(b):
        a=S|(F['acc'] if x==0 else 0); put('v1',b,x,d,p,a,-12 if hi else 0); put('v2',b,x,d,p,a,-12); put('fl',b,x,d,p,a,0 if not hi else -12); put('pc',b,x,d,p,a,12 if not hi else 0); put('ob',b,x,d,p,a,-12 if not hi else -24); put('cl',b,x,d,p,a,-12 if not hi else -12); put('va',b,x,d,p,a,-24)
    for y,g,p,d in LH[b]:
        if p>=40: put('tb',b,y,d,p,S|(F['acc'] if y in(0,2) else 0)); put('bn vc',b,y,d,p,S|(F['acc'] if y in(0,2) else 0)); put('cb tu',b,y,d,p-12,S)
    root=66 if hi else 71
    for x in (1,3):
        for p in ((58,61,66) if hi else (59,62,66)): put('hn',b,x,.5,p,S|F['acc'])
        put('tp',b,x,.5,root,S); put('tp',b,x,.5,root-(5 if not hi else 8),S)
    for x in (0,1,2,3): put('ti',b,x,1,42 if hi else 47,F['acc'] if x==0 else 0)
    if b in(50,54,58,62,66,70) or b>=70: put('cy',b,0,2,60,F['acc'])
    put('bd',b,0,1,60); put('bd',b,2,1,60) if b>=58 else None
def crash(b,x,ch=(62,65,68,71)):
    A=F['marc']|F['acc']|S
    for i,g in enumerate((68,69,70)): put('v1+12 fl+12',b,x-.36+.12*i,.12,g,F['gr']|F['leg'])
    put('v1',b,x,.5,83,A); put('v1',b,x,.5,86 if ch[1]==65 else 78,A); put('v2',b,x,.5,74,A); put('v2',b,x,.5,71,A); put('va',b,x,.5,ch[0],A); put('va',b,x,.5,ch[1],A); put('fl',b,x,.5,83,A); put('fl',b,x,.5,86,A); put('pc',b,x,.5,95,A); put('ob',b,x,.5,83,A); put('ob',b,x,.5,74,A); put('cl',b,x,.5,77 if ch[1]==65 else 78,A); put('cl',b,x,.5,68 if ch[1]==65 else 71,A)
    for p in ch[:3]: put('hn',b,x,.5,p,A); put('tb',b,x,.5,p-12,A)
    put('tp',b,x,.5,71,A); put('tp',b,x,.5,74,A); put('bn',b,x,.5,59,A); put('bn',b,x,.5,53 if ch[1]==65 else 54,A); put('vc',b,x,.5,59,A); put('vc',b,x,.5,50,A); put('cb',b,x,.5,35,A); put('tu',b,x,.5,35,A); put('ti',b,x,1,47,F['acc']); put('bd',b,x,1,60,F['acc'])
def bass(b,x,p):
    A=F['marc']|S; put('cb tu',b,x,.6,p-12 if p-12>=28 else p,A); put('vc bn tb',b,x,.6,p,A); put('ti',b,x,1,47 if p%12 in(11,7) else 42,F['acc'])
for b in (74,75,78,79,82,83): bass(b,0,47); crash(b,1)
for b in (76,77,80,81):
    for x,p,d in theme(b): put('v1',b,x,d,p,S|F['acc'],0 if b>78 else 12); put('v2 cl',b,x,d,p,S,-12 if b>78 else 0); put('fl',b,x,d,p,S,0 if b>78 else 12); put('ob',b,x,d,p,S,-12 if b>78 else 0); put('va',b,x,d,p,S,-24 if b>78 else -12); (put('pc',b,x,d,p,S,0) if b>78 else 0)
    for x in (0,2): bass(b,x,max(p for y,g,p,d in LH[b] if y==x))
    for x in (1,3):
        ch=sorted(p for y,g,p,d in LH[b] if y==x)
        for p in ch: put('hn',b,x,.5,p,S|F['acc'])
        put('tp',b,x,.5,ch[-1]+12,S|F['acc']); put('tp',b,x,.5,ch[1]+12,S); put('tb',b,x,.5,ch[0],S)
bass(84,0,47)
for b,xs in ((84,(1,2,3)),(85,(0,1,2,3))):
    for x in xs: crash(b,x)
put('ti',86,0,8,47,F['trem']); put('cb',86,0,8,35,F['trem']); put('vc',86,0,8,47,F['trem']); put('bd',86,0,.5,60)
bass(88,0,47); crash(88,1,(62,66,71)); put('cy',88,1,2,60,F['acc'])
end=T(89,0); 
D=[[0,.3],[4,.17],[68,.17],[100,.22],[132,.34],[164,.5],[195,.74],[196,.9],[260,.95],[288,1],[330,1],[335.9,1],[340,.17],[347.9,.8],[348,1]]
for k in N: N[k]=sorted([n for n in N[k]],key=lambda n:(n[0],n[2]))
for k in N:   # nobody plays the same note twice at once, and everybody stays on the instrument
    for n in N[k]:
        lo=dict(cb=28,vc=36,va=48,bn=34).get(k,0)
        while n[2]<lo: n[2]+=12
    s=set(); r=[]
    for n in N[k]:
        q=(n[0],n[2])
        if q not in s: s.add(q); r.append(n)
    N[k]=r
bars=[[ (b-1)*4,b,4,4] for b in range(1,89)]
o=dict(id='king',title=C['title'],by=C['by'],bpm=C['bpm'],unit=C['unit'],end=end,bars=bars,ferm=[[0,4]],beats=C['beats'],tempi=C['tempi'],dm=[[0,'p'],[4,'pp'],[100,'p'],[164,'mf'],[180,'cresc.'],[196,'ff'],[292,'sfz'],[340,'pp'],[343,'cresc.'],[348,'ff']],parts=[dict(id=k,nm=k,dyn=D,n=N[k]) for k in ('fl','pc','ob','cl','bn','hn','tp','tb','tu','ti','cy','bd','v1','v2','va','vc','cb')])
o['key']=[[0,2]]; import short; o['sh']=short.make(o)
json.dump(o,open(ROOT+'dist/scores/king.json','w'),separators=(',',':'))
R=dict(fl=(60,98),pc=(74,108),ob=(58,91),cl=(50,94),bn=(34,72),hn=(35,77),tp=(52,86),tb=(34,72),tu=(26,60),v1=(55,103),v2=(55,96),va=(48,88),vc=(36,79),cb=(28,60))
for k in N: 
    lo,hi=min(n[2] for n in N[k]),max(n[2] for n in N[k]); print(k,len(N[k]),lo,hi,'' if k not in R or (lo>=R[k][0] and hi<=R[k][1]) else 'OUT '+str([(n[0]//4+1,n[2]) for n in N[k] if not R[k][0]<=n[2]<=R[k][1]][:6]))
