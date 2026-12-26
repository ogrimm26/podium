"""Mozart's Concerto No. 23 in A, first movement (Mutopia, Willow Chargin's edition, CC0). The cadenza is not in that edition: this one is written here, from the movement's own themes."""
from here import ROOT
import sys,json,re; import score,short
from pieces import P
F=score.F; o=score.build('k488'); A=(298-1)*4.; PC=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
def nt(s): m=re.match(r"([a-g])([#bn]?)(\d)$",s); return PC[m[1]]+dict([('#',1),('b',-1),('n',0),('',0)])[m[2]]+12*(int(m[3])+1)
def line(t,txt):
    """'e5:2 [a4 c#5]:1 r:1 | ...' with sixteenths by default; '~' joins to the next; returns notes"""
    R=[]; d0=.25
    for tok in re.findall(r"\[[^\]]*\]\S*|\S+",txt):
        if tok=='|': assert abs((t-A)%4)<1e-6 or abs((t-A)%4-4)<1e-6,(txt,t-A); continue
        m=re.match(r"(\[[^\]]*\]|r|[a-g][#bn]?\d)(?::([\d.]+))?([.~]?)$",tok); assert m,tok; d=float(m[2]) if m[2] else d0
        if m[1]!='r':
            for q in m[1].strip('[]').split(): R.append([round(t,3),d,nt(q),F['leg'] if m[3]!='.' else F['stac']])
        t+=d
    return R,t
alb=lambda a,b,c:' '.join([f'{a}:.5 {b}:.5 {c}:.5 {b}:.5'])
RH=["e5:2 c#5:2 |","d5:1.5 f#5:.5 b4:.5 d5:.5 g#4:.5 b4:.5 |","f#5:2 d5:2 |","e5:1.5 g5:.5 c#5:.5 e5:.5 a#4:.5 c#5:.5 |",
"b4 c#5 d5 e5 f#5 e5 d5 c#5 b4 d5 f#5 b5 a5 g#5 f#5 e5 |","c#5 e5 a5 c#6 e6 c#6 a5 e5 c#5 a4 e4 a4 c#5 e5 a5 g5 |","f#5 d5 a4 d5 f#5 a5 d6 a5 c6 a5 f#5 d#5 c5 d#5 f#5 a5 |","c#6 a5 e5 c#5 a4 c#5 e5 a5 g#5 d5 b4 g#4 d5:.5 r:.5 |",
"f#5:.5 e5:.5 e5:.75 e5 e5:1 e5:1 |","e5:.5 a5:.5 g#5:.5 f#5:.5 e5:.5 d#5:.5 d5:.5 c#5:.5 |","c#5:.5 b4:.5 b4:.75 b4 b4:1 b4:1 |","b4:.5 e5:.5 d#5:.5 d5:.5 c#5:.5 b4:.5 a4:.5 g#4:.5 |",
"f5:.5 e5:.5 e5:.75 e5 e5:1 e5:1 |","e5:.5 a5:.5 g#5:.5 g5:.5 f#5:.5 f5:.5 e5:.5 d#5:.5 |",
"e5 g#5 f#5 a5 g#5 b5 a5 c#6 b5 d6 c#6 e6 d6 c#6 b5 a5 |","g#5 b5 a5 f#5 e5 g#5 f#5 d5 c#5 e5 d5 b4 a4 c#5 b4 g#4 |",
"e4 f4 f#4 g4 g#4 a4 a#4 b4 c5 c#5 d5 d#5 e5 f5 f#5 g5 |","g#5 a5 a#5 b5 c6 c#6 d6 d#6 e6 d6 b5 g#5 e5 d5 b4 g#4 |",
"[a4 e5]:2 [e4 c#5]:2 |","d5:1.5 f#5:.5 b4:1 d5:1 |","c#5:1 c#5 d5 e5 f#5 g#5 a5 b5 c#6 d6 c#6 b5 a5 |","T:4 |","T:4 |"]
LH=[(alb('e3','a3','c#4')+' ')*2+'|',(alb('e3','b3','d4')+' ')*2+'|',(alb('f#3','b3','d4')+' ')*2+'|',(alb('f#3','c#4','e4')+' ')*2+'|',
"[b2 f#3]:2 [d3 b3]:1 [e3 b3]:1 |","[e2 e3]:2 r:1 [c#3 a3]:1 |","[d3 a3]:2 [d#3 a3]:2 |","[e2 e3]:2 [e3 d4]:1 r:1 |",
(alb('a3','e4','c#4')+' ')*2+'|',(alb('a3','e4','c#4')+' ')*2+'|',(alb('g#3','e4','b3')+' ')*2+'|',(alb('g#3','e4','d4')+' ')*2+'|',
(alb('a3','e4','c4')+' ')*2+'|',alb('a3','e4','c4')+' d3:.5 a3:.5 d#3:.5 a3:.5 |',"[e2 e3]:1 r:1 [e3 g#3 d4]:1 r:1 |","[e2 e3]:1 r:1 [e3 g#3 d4]:1 r:1 |",
"[e2 e3]:4 |","r:2 [e3 g#3 d4]:1 r:1 |",(alb('e3','c#4','a3')+' ')*2+'|',(alb('d3','b3','f#3')+' ')*2+'|',"[e2 e3]:1 r:3 |","[e3 g#3 d4]:4 |","r:4 |"]
assert len(RH)==len(LH)==23; n=23; L=n*4
rh=[];lh=[];t=A
for b in range(n):
    if RH[b][0]=='T': # the trill, begun slowly
        k=0; x=t; first=RH[b-1][0]!='T'
        while x<t+(4 if first else 3.7)-.01: s=.25 if first and k<4 else 1/6 if first and k<10 else .125; rh.append([round(x,3),round(s,3),83 if k%2==0 else 85,F['leg']]); x+=s; k+=1
        if not first: rh+=[[round(t+3.74,3),.13,81,F['leg']],[round(t+3.87,3),.13,83,F['leg']]]
    else: r,e=line(t,RH[b]); rh+=r; assert abs(e-t-4)<1e-6,(b,e-t)
    r,e=line(t,LH[b]); lh+=r; assert abs(e-t-4)<1e-6,(b,'lh',e-t); t+=4
B0,B1=A,A+4; D=L-4   # bar 298 of the edition (rest, then the marked cadenza and its trill) gives way to these bars
mv=lambda x:round(x if x<B1-1e-6 else x+D,3)
for i,p in enumerate(o['parts']):
    p['n']=[[mv(q[0]),*q[1:]] for q in p['n'] if not(B0-.6<=q[0]<B1-1e-6)]; p['dyn']=[[mv(a),v] for a,v in p['dyn'] if not(B0<=a<B1)]
pf=[p for p in o['parts'] if p['id']=='pf']; pf[0]['nm'],pf[1]['nm']='rh','lh'
# trills in the solo part become real notes, from the upper neighbour's scale
SC={1,2,4,6,8,9,11}
def up(p,key): 
    q=p+1
    while q%12 not in key: q+=1
    return q
KE={1,3,4,6,8,9,11}; out=[]
for q in pf[0]['n']:
    if q[3]&F['trill'] and q[1]>=.5:
        key=KE if 99*4-4<=q[0]<143*4-4 else SC; u=q[2]+(q[4] if len(q)>4 else 0) or up(q[2],key); x=q[0]; k=0; e=q[0]+q[1]
        while x<e-.06: out.append([round(x,3),.125,q[2] if k%2==0 else u,F['leg']]); x+=.125; k+=1
    else: out.append([q[0],q[1],q[2],q[3]&~F['trill']])
pf[0]['n']=sorted(out+rh); pf[1]['n']=sorted([q[:4] for q in pf[1]['n']]+lh)
o['bars']=[[mv(t),b,x,y] for t,b,x,y in o['bars'] if t<B0-.1]+[[A+4*i,298,4,4] for i in range(n)]+[[mv(t),b,x,y] for t,b,x,y in o['bars'] if t>B0+.1]
o['end']=round(o['end']+D,3); o['ferm']=[[mv(a),mv(b)] for a,b in o['ferm'] if not(B0-.1<=a<B1)]; o['dm']=[[mv(a),x] for a,x in o['dm'] if not(B0<=a<B1)]+[[A,'mf'],[A+32,'p'],[A+56,'cresc.'],[A+64,'f'],[A+72,'p'],[A+80,'cresc.']]; o['dm'].sort(key=lambda x:x[0])
# the soloist's own loudness: fuller where the hands are busy, singing where they are not, and rising into each tutti
import bisect
N=sorted(pf[0]['n']+pf[1]['n']); T=[q[0] for q in N]; orch=sorted(q[0] for p in o['parts'] if p['id'] not in('pf',) for q in p['n']); dy=[]
for b in range(0,int(o['end']),2):
    i,j=bisect.bisect_left(T,b),bisect.bisect_left(T,b+4); m=N[i:j]
    if not m: continue
    dens=len(m)/4; hi=max(q[2] for q in m); k=bisect.bisect_left(orch,b+4)-bisect.bisect_left(orch,b); v=.40+.022*min(8,dens)+.0035*(hi-76)+.0016*min(50,k); dy.append([b,v])
cad=[(0,.56),(4*4,.6),(6*4,.68),(8*4-.1,.6),(8*4,.38),(11*4,.40),(12*4,.36),(14*4,.42),(16*4,.52),(17*4,.62),(18*4-.6,.66),(18*4,.42),(20*4,.46),(21*4,.56),(22*4,.6),(23*4-.2,.74)]
dy=[[a,v] for a,v in dy if not(A-1<=a<A+L)]+[[A+a,v] for a,v in cad]; dy.sort(); S=[[round(a,2),round(max(.3,min(.8,sum(v for x,v in dy if abs(x-a)<=4)/max(1,sum(1 for x,v in dy if abs(x-a)<=4)))) if not(A<=a<A+L) else v,3)] for a,v in dy]
for p in pf: p['dyn']=S
o['free']=[[A,A+L,A+L-8]]; o['tempi']=[[0,o['bpm'],2],[A,62,2],[A+8*4,54,2],[A+12*4,50,2],[A+14*4,62,2],[A+17*4,70,2],[A+18*4,48,2],[A+20*4,60,2],[A+21*4,56,2],[A+L,o['bpm'],2]]
o['beats']=[[0,2]]; o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/k488.json','w'),separators=(',',':'))
print('beats',o['end'],'bars',len(o['bars']),'cadenza at',A,{p['id']+p['nm']:len(p['n']) for p in o['parts']}); print(collections.Counter(x[1] for x in o['sh']['L']) if 0 else o['sh']['L'][:14])
