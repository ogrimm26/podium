"""The practice tune: Beethoven's hymn from the Ninth, set plainly for strings and one oboe so that every beat can be heard."""
from here import ROOT
import json,sys; import short
A=[66,66,67,69,69,67,66,64,62,62,64,66]; T=[]
def ph(end): return [(p,1) for p in A]+([(66,1.5),(64,.5),(64,2)] if end==0 else [(64,1.5),(62,.5),(62,2)])
B=[(64,1),(64,1),(66,1),(62,1),(64,1),(66,.5),(67,.5),(66,1),(62,1),(64,1),(66,.5),(67,.5),(66,1),(64,1),(62,1),(64,1),(57,2)]
mel=ph(0)+ph(1)+B+ph(1); C=dict(D=(50,(2,6,9)),A=(45,(9,1,4,7)),b=(47,(11,2,6)),E=(52,(4,8,11,2)),G=(43,(7,11,2)))
a0='DDDD AADA DDDD DDAA'; a1='DDDD AADA bbGG AADD'; b='AADD AADD AADb bEAA'; ch=(a0+a1+b+a1).replace(' ',''); assert len(ch)==64
N={k:[] for k in('v1','v2','va','vc','cb','ob')}; R=9
def near(pcs,c,av): return min((p for p in range(c-7,c+8) if p%12 in pcs and p not in av),key=lambda p:abs(p-c))
for r in range(R):
    t=r*64.
    for p,d in mel:
        N['v1'].append([t,d,p+(12 if r%3==2 else 0),2 if d<1 or d==1.5 else 0]); 
        if r%3==1: N['ob'].append([t,d,p+12,2])
        t+=d
    x2,xa=62,57; m={}; tt=0
    for p,d in mel: m[tt]=p; tt+=d
    q=0
    while q<64:
        n=2 if q%2==0 and ch[q]==ch[q+1] else 1; root,pc=C[ch[q]]; top=m.get(q,66); x2=near(pc,min(61,top-3),{top}); xa=near(pc,55,{x2,top}); N['v2'].append([r*64+q,n,x2,2 if q%4==0 else 0]); N['va'].append([r*64+q,n,xa,2 if q%4==0 else 0]); q+=n
    for q in range(64):
        root=C[ch[q]][0]; p=root-(12 if root>50 else 0); N['vc'].append([r*64+q,1,p+(12 if p<43 else 0),128]); N['cb'].append([r*64+q,1,p-12 if p-12>=28 else p,4])
end=R*64; dy=lambda x:[[0,x]]
o=dict(id='les',title='The lesson',by='Beethoven',bpm=72,unit=1,end=end,bars=[[i*4,i%16+1,4,4] for i in range(end//4)],ferm=[],tempi=[],beats=[[0,1]],dm=[[0,'mf']],key=[[0,2]],
 parts=[dict(id=k,nm=k,dyn=dy(v),n=N[k]) for k,v in(('v1',.58),('v2',.48),('va',.48),('vc',.52),('cb',.54),('ob',.55))])
o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/les.json','w'),separators=(',',':')); print({k:(len(v),min(n[2] for n in v),max(n[2] for n in v)) for k,v in N.items()})
