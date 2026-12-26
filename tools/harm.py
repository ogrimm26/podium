# sanity: how consonant are the parts together at loud moments? each transposing part against the strings
from here import ROOT
import json,sys,collections
A,B=0,1e9
if '-r' in sys.argv: i=sys.argv.index('-r'); A,B=float(sys.argv[i+1]),float(sys.argv[i+2]); del sys.argv[i:i+3]
for n in sys.argv[1:]:
    s=json.load(open(ROOT+f'dist/scores/{n}.json')); P={}
    for j,p in enumerate(s['parts']): P[p['id'] if p['id'] not in P else p['id']+str(j)]=[x for x in p['n'] if A<=x[0]<B]
    ref=[x for k in('v1','v2','va','vc') for x in P[k]]
    for k in P:
        if k in('v1','v2','va','vc','cb'): continue
        best=[]
        for sh in range(-6,7):
            ok=tot=0
            byt=collections.defaultdict(set)
            for t,d,p,f,*_ in ref: byt[round(t)].add(p%12)
            for t,d,p,f,*_ in P[k]:
                S=byt.get(round(t))
                if S and abs(t-round(t))<.01: tot+=1; ok+=(p+sh)%12 in S
            best.append((round(ok/max(1,tot),2),sh))
        b=sorted(best,reverse=True)[:2]; print(n,k,b if b[0][1] or b[0][0]<.6 else 'ok '+str(b[0][0]))
