"""A two-stave short score: whoever has the tune, over whoever has the bass. Drawing-ready."""
import collections
TY=[(4,0,0),(3,1,1),(2,1,0),(1.5,2,1),(1,2,0),(.75,3,1),(.5,3,0),(.375,4,1),(.25,4,0),(.1875,5,1),(.125,5,0),(.0625,6,0)]   # length, type (0 whole 1 half 2 crotchet 3 quaver..), dots
TR=[(4/3,1),(2/3,2),(1/3,3),(1/6,4),(1/12,5)]
ST=[('C',0),('D',2),('E',4),('F',5),('G',7),('A',9),('B',11)]
def spell(p,k):
    best=None
    for i,(n,s) in enumerate(ST):
        for a in(-1,0,1,-2,2):
            if (s+a-p)%12: continue
            lof={'F':-1,'C':0,'G':1,'D':2,'A':3,'E':4,'B':5}[n]+7*a   # place on the line of fifths
            d=lof-(k+2); c=(abs(d) if -5<=d<=6 else abs(d)+20)+(3 if abs(a)==2 else 0)
            if best is None or c<best[0]: best=(c,i+7*((p-s-a)//12-1),a)
    return best[1],best[2]
KS={'s':[3,0,4,1,5,2,6],'f':[6,2,5,1,4,0,3]}
def ksacc(step,k): 
    if k>0 and step in KS['s'][:k]: return 1
    if k<0 and step in KS['f'][:-k]: return -1
    return 0
def make(o):
    B=[b[0] for b in o['bars']]+[o['end']]; parts=[p for p in o['parts'] if p['id'] not in('ti','tr','cy','bd','tt') and p['n']]
    def lev(p,t):
        v=p['dyn'][0][1]
        for a,x in p['dyn']:
            if a<=t+.05: v=x
            else: break
        return v
    idx=[]
    for p in parts:
        by=collections.defaultdict(list); bi=0
        for n in p['n']:
            while bi<len(B)-2 and n[0]>=B[bi+1]-1e-3: bi+=1
            by[bi].append(n)
        ent={}; e=-99
        for n in p['n']:
            if n[0]-e>=7.9: ent[n[0]]=1
            e=max(e,n[0]+n[1])
        idx.append((p,by,sorted(ent)))
    lead=[];low=[];prev=None
    for bi in range(len(B)-1):
        t0,t1=B[bi],B[bi+1]; best=None; bl=None
        for j,(p,by,ent) in enumerate(idx):
            N=[n for n in by.get(bi,[]) if not n[3]&256]
            if not N: continue
            top={}
            for n in N: top[n[0]]=max(top.get(n[0],0),n[2])
            seq=[top[t] for t in sorted(top)]; rep=sum(a==b for a,b in zip(seq,seq[1:]))/max(1,len(seq)-1); av=sum(seq)/len(seq); solo=any(t0-8<=x<t1 for x in ent)
            s=2.4*lev(p,t0+.5)+min(len(set(seq)),6)*.2+(min(av,88)-60)/30-.7*rep-(1 if N[0][3]&8 else 0)+(.3 if p['id']=='v1' else 0)+(.45 if solo and p['id'] not in('hn','tb','tp') else .15 if solo else 0)+(.5 if j==prev else 0)-(1.1 if p['id']=='hp' else 0)-(.4 if p['id'] in('cb','tu') else 0)-(.25 if len(seq)==1 and N[0][1]<1.1 else 0)
            if len(seq)>14 and o['bpm']*o['unit']>110: s-=.25
            if p['id']=='pf': s=s+1.3 if p.get('nm')!='lh' else -9
            if best is None or s>best[0]: best=(s,j)
            if p['id'] in('cb','vc','bn','tu','va','tb') or p.get('nm')=='lh':
                q=min(n[2] for n in N); r=(q-(6 if p['id']=='cb' else 0)-(20 if p.get('nm')=='lh' else 0),j)
                if bl is None or r<bl: bl=r
        lead.append(best[1] if best else None); prev=best[1] if best else prev; low.append(bl[1] if bl and (not best or bl[1]!=best[1]) else None)
    # one odd bar in the middle of somebody's line is not a change of leader
    for i in range(1,len(lead)-1):
        if lead[i-1]==lead[i+1]!=lead[i] and lead[i-1] is not None and idx[lead[i-1]][1].get(i): lead[i]=lead[i-1]
    out=dict(L=[],n=[],r=[],c=[[],[]]); keys=o['key']; gid=[0]
    def kat(t): 
        k=keys[0][1]
        for a,f in keys:
            if a<=t+1e-3: k=f
        return k
    lastlab=None
    for s,who in ((0,lead),(1,low)):
        clef=None
        for bi in range(len(B)-1):
            t0,t1=B[bi],B[bi+1]; j=who[bi]; ln=t1-t0; k=kat(t0)
            if j is None: out['r'].append([s,round(t0,3),0,0,1]); continue
            p,by,_=idx[j]; N=[n for n in by.get(bi,[]) if not n[3]&256]; m={}
            for n in N:
                t=round(n[0],3)
                if t not in m or (n[2]>m[t][2])==(s==0) and n[2]!=m[t][2]: m[t]=n
            # a note held over from the bar before
            pn=[n for n in by.get(bi-1,[]) if n[0]+n[1]>t0+.05 and n[0]<t0] if bi and who[bi-1]==j else []
            seq=[]
            if pn and t0 not in m: x=max(pn,key=lambda n:n[2]) if s==0 else min(pn,key=lambda n:n[2]); seq.append([t0,x[0]+x[1]-t0,x[2],0,1])
            for t in sorted(m): seq.append([t,m[t][1],m[t][2],m[t][3],0])
            up=12 if p['id']=='cb' else 0; ps=[x[2]+up for x in seq]; av=sum(ps)/len(ps); 
            want=(0 if av>=(65 if clef!=0 else 60) else 1) if s else (1 if av<(54 if clef!=1 else 60) or min(ps)<53 and av<61 else 0)
            if want!=clef: clef=want; out['c'][s].append([round(t0,3),clef])
            o8=0
            if clef==0 and min(ps)>=79 and av>84: o8=1
            if s==0:
                lab=(p['id'])
                if lab!=lastlab: out['L'].append([round(t0 if seq[0][0]-t0<1.6 else seq[0][0],3),lab]); lastlab=lab
            mem={}; cur=t0; G=None
            for i,(t,d,pp,f,held) in enumerate(seq):
                nx=seq[i+1][0] if i+1<len(seq) else t1; d=min(d,nx-t,t1-t)
                if t-cur>.12: rests(out,s,cur-t0,t-t0,t0)
                step,alt=spell(pp+up-12*o8,k); mid=34 if clef==0 else 22; pos=mid-step; key=step%7; w=mem.get(step,ksacc(key,k)); acc=None
                if w!=alt and not held: acc=alt; mem[step]=alt
                x=t; left=d; first=1
                while left>.055:
                    c=min(TY,key=lambda a:abs(a[0]-left) if a[0]<=left+.03 else 99+a[0]); tri=0
                    for l,ty in TR:
                        if abs(l-left)<.02: c=(l,ty,0); tri=1
                    if c[0]>left+.04 and not tri: break
                    beamable=c[1]>=3; beat=int((x-t0+1e-3)//1)
                    if beamable:
                        if G is None or G[1]!=beat or G[2]<x-.02: gid[0]+=1; G=[gid[0],beat,x+c[0]]
                        G[2]=x+c[0]
                    else: G=None
                    tie=1 if left-c[0]>.055 or (i==len(seq)-1 and abs(x+c[0]-t1)<.02 and bi+1<len(B)-1 and who[bi+1]==j and any(n[0]+n[1]>t1+.05 and n[2]==pp for n in N)) else 0
                    out['n'].append([s,round(x,3),c[1],c[2],pos,acc if first and acc is not None else 9,G[0] if beamable else 0,tri,tie,(f&(1|64|32|512|16)) if first else 0,round(c[0],3),o8,1 if f&2 else 0]); x+=c[0]; left-=c[0]; first=0
                cur=t+d
            if t1-cur>.12: rests(out,s,cur-t0,ln,t0)
    regroup(out,B,o)
    return out
def regroup(out,B,o):
    # quavers go together across two beats, anything quicker stays inside its beat
    ts={round(b[0],3):(b[2],b[3]) for b in o['bars']}; import bisect; st=[b[0] for b in o['bars']]; g=max([n[6] for n in out['n']]+[0]); by=collections.defaultdict(list)
    for n in out['n']:
        if not n[6]: continue
        i=max(0,bisect.bisect_right(st,n[1]+1e-3)-1); by[(n[0],i)].append(n)
    for (s,i),N in by.items():
        num,den=ts[round(st[i],3)]
        if den==4 and num in(2,4) or den==2: win=2
        else: win=1.5 if den==8 else 1
        W=collections.defaultdict(list)
        for n in N: W[int((n[1]-st[i]+1e-3)//win)].append(n)
        for w in W.values():
            if (all(n[2]==3 and n[3]==0 and not n[7] for n in w) or win==1.5 and all(n[2]==3 and n[3]==0 for n in w)) and all(abs(a[1]+a[10]-b[1])<.02 for a,b in zip(w,w[1:])):
                g+=1
                for n in w: n[6]=g
def rests(out,s,a,b,t0):
    a=round(a*12)/12; b=round(b*12)/12
    if a<1e-3 and b>=1.9 and False: return
    while b-a>.11:
        g=lambda v:abs(v*4-round(v*4))>.05   # off the plain grid: a triplet's rest
        if g(a) or g(b):
            nb=int(a+1e-3)+1; m=min(b,nb) if a%1>.02 or b<nb else a
            if m-a>.11:
                l,ty=min(TR,key=lambda z:abs(z[0]-(m-a))); out['r'].append([s,round(t0+a,3),ty,0,0]); a=m; continue
        for l,ty in ((4,0),(2,1),(1,2),(.5,3),(.25,4),(.125,5)):
            if l<=b-a+.02 and abs(a/l-round(a/l))<.03: break
        else: l,ty=(b-a,3)
        out['r'].append([s,round(t0+a,3),ty,0,0]); a+=l
