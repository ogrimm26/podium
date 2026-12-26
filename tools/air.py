"""Bach's Air for strings, from a flute and guitar arrangement (Mutopia, CC0); the bass gets its falling octaves back."""
from here import ROOT
import json,collections
from pieces import P
F=dict(leg=2,pizz=4,trill=16,ferm=32,ten=128,gr=256); C=P['air']; src=[]; gr=collections.defaultdict(list); held={}
R=[l.rstrip('\n').split('\t') for l in open(ROOT+'events/air.txt') if l[0]!='#']; tie=set((c[0],c[5],c[6]) for c in R if c[10]=='tie')
for c in R:
    if c[10]!='note': continue
    b,x,p,d,k=int(c[2]),float(c[3])*4,int(float(c[11])),float(c[12])*4,('m' if c[5]=='1' else 'i' if c[6]=='4' else 'b')
    if float(c[1]): gr[(b,x)].append((float(c[1]),p)); continue
    src.append(dict(b=b,x=x,p=p,d=d,k=k,tie='tie-event' in (c[13] if len(c)>13 else '') or (c[0],c[5],c[6]) in tie))
order=[1,2,3,4,5,6,1,2,3,4,5,7]+list(range(8,20))*2; N=collections.defaultdict(list); bars=[]
def put(i,t,d,p,f):
    L=N[i]
    if f&F['leg'] or True:
        for n in reversed(L[-8:]):
            if n[4] and n[2]==p and abs(n[0]+n[1]-t)<.01: n[1]=round(n[1]+d,3); n[4]=f&1024; return
    L.append([round(t,3),round(d,3),p,f&1023,f&1024])
for j,b in enumerate(order):
    t0=j*4; bars.append([t0,b,4,4]); Q=sorted([q for q in src if q['b']==b],key=lambda q:(q['x'],q['p']))
    for q in Q:
        g=F['leg']|(1024 if q['tie'] else 0)
        if q['k']=='m':
            for i,(a,p) in enumerate(sorted(gr.get((b,q['x']),[]))): N['v1'].append([round(t0+q['x']-.0,3),.25,p,F['leg'],0]); q=dict(q,x=q['x']+.25,d=q['d']-.25)
            put('v1',t0+q['x'],q['d'],q['p'],g)
        elif q['k']=='i':
            same=[r for r in Q if r['k']=='i' and r['x']==q['x']]; put('va' if len(same)>1 and q is same[0] else 'v2' if q['p']>=57 else 'va',t0+q['x'],q['d'],q['p'],g)
            if len(same)==1 and q['p']<=76: put('va',t0+q['x'],q['d'],q['p'],g)
    B=[q for q in Q if q['k']=='b']
    for i,q in enumerate(B):
        p=q['p']-12
        if i and B[i-1]['p']==q['p'] and q['x']%1>.4 and p-12>=36: p-=12
        put('vc',t0+q['x'],q['d'],p,F['ten']); put('cb',t0+q['x'],q['d'],p-12 if p-12>=28 else p,F['pizz'])
end=len(order)*4
for k in N: N[k]=[n[:4] for n in sorted(N[k],key=lambda n:(n[0],n[2]))]
for k in ('v1','v2','va','vc','cb'):
    m=max(n[0] for n in N[k])
    for n in N[k]:
        if n[0]==m: n[1]=end-n[0]; n[3]=(n[3]&~4)|32
D=[]; T=lambda j:j*4
for t,v in ((0,.34),(8,.4),(14,.46),(20,.38),(23.9,.32),(24,.22),(32,.3),(38,.34),(44,.27),(47.9,.25),(48,.34),(56,.44),(64,.38),(72,.42),(80,.52),(84,.55),(88,.44),(95.9,.34),(96,.24),(104,.32),(112,.28),(120,.36),(128,.48),(132,.52),(136,.4),(142,.28),(144,.2)): D.append([t,v])
G=dict(v1=.12,v2=-.02,va=-.01,vc=-.03,cb=.02)
o=dict(id='air',title=C['title'],by=C['by'],bpm=C['bpm'],unit=1,end=end,bars=bars,ferm=[[end-2,end]],tempi=C['tempi'],beats=[[0,1]],dm=[[0,'mp'],[24,'p'],[48,'mp'],[80,'mf'],[96,'p'],[128,'mf'],[140,'dim.']],parts=[dict(id=k,nm=k,dyn=[[t,round(v+G[k],3)] for t,v in D],n=N[k]) for k in ('v1','v2','va','vc','cb')])
o['key']=[[0,2]]; import short; o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/air.json','w'),separators=(',',':'))
for k in N: print(k,len(N[k]),min(n[2] for n in N[k]),max(n[2] for n in N[k]))
