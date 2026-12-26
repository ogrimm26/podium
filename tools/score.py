"""LilyPond event dump -> compact score for the engine. score.py NAME"""
from here import ROOT
import sys,json,collections,re
from pieces import P
import mxml
LV={'ppp':.08,'pp':.17,'p':.3,'mp':.42,'mf':.54,'f':.72,'ff':.9,'fff':1.0}
SEC={'fl':1,'ob':1,'cl':1,'bn':1,'pc':1,'hn':1,'tp':1,'tb':1,'tu':1}
F=dict(stac=1,leg=2,pizz=4,trem=8,trill=16,ferm=32,acc=64,ten=128,gr=256,marc=512,end=1024)
def read(n):
    ev=[]; mp={}; kk=[]
    for i,l in enumerate(open(ROOT+f'events/{n}.txt')):
        c=l.rstrip('\n').split('\t')
        if c[0]=='#map': mp[c[2]]=int(c[1]); continue
        if c[0]=='#key': kk.append((float(c[1])*4,c[2],c[3])); continue
        ev.append(dict(t=float(c[0])*4,g=float(c[1])*4,bar=int(c[2]),mp=float(c[3])*4,ts=tuple(int(x) for x in re.findall(r'\d+',c[4])),st=int(c[5]),v=int(c[6]),vid=c[7],tr=int(float(c[8])),nm=c[9],k=c[10],a=c[11:],i=i))
    for t,a,f in kk:
        if a in mp: ev.append(dict(t=t,g=0,bar=0,mp=0,ts=(4,4),st=mp[a],v=0,vid='',tr=0,nm='',k='key',a=[f],i=0))
    return ev
def curve(evs,tend):
    """absolute marks, hairpins and cresc./dim. words -> a line of levels"""
    marks=[]
    for e in evs:
        t=e['t']
        if e['k']=='dyn' and e['a'][0] in LV: marks.append((t,1,'abs',LV[e['a'][0]]))
        elif e['k']=='dyn' and e['a'][0] in('fp','sfp'): marks.append((t,1,'abs',LV['p']))
        elif e['k'] in('cresc','decr'): marks.append((t,0 if e['a'][0]=='1' else 2,'end' if e['a'][0]=='1' else e['k'],None))
        elif e['k']=='text':
            s=e['a'][0].lower(); m=re.match(r'\s*(ppp|pp|p|mf|f|ff)\b(?!\S*cresc\w*\S)',s)
            if m and m[1] in LV and not s.startswith('piu'): marks.append((t,1,'abs',LV[m[1]]))
            if 'cresc' in s: marks.append((t,2,'wcresc',None))
            elif re.search(r'dim|decr|morendo',s): marks.append((t,2,'wdecr',None))
            elif re.search(r'pi.? *f',s): marks.append((t,1,'rel',.1))
            elif re.search(r'pi.? *p\b',s): marks.append((t,1,'rel',-.09))
    marks=sorted(set(marks)); out=[(0,.3)]; cur=.3; op=None
    def lvl(x): return max(.06,min(1,x))
    for i,(t,_,k,v) in enumerate(marks):
        if k in('abs','rel'):
            nv=v if k=='abs' else lvl(cur+v)
            if op:
                t0,l0,up=op
                if (nv>l0)==up and abs(nv-l0)>.02: out+=[(t,nv)]
                else:   # hairpin up, then a sudden drop (or the other way): reach a step beyond, then jump
                    pk=lvl(l0+(.17 if up else -.13)); out+=[(max(t0,t-.02),pk),(t,nv)]
                op=None
            else: out+=[(t-.01,cur),(t,nv)]
            cur=nv
        elif k=='end':
            if op and not op[3:]:
                t0,l0,up=op; nx=[(a,d) for a,_,b,d in marks[i:] if b=='abs' and a<=t+4.01][:1]
                if nx and (nx[0][1]>l0)==up and nx[0][0]<=t+1.01: tgt=nx[0][1]
                else: tgt=lvl(l0+min(.17,.05*max(1,t-t0)+.05)*(1 if up else -1))
                out.append((t,tgt)); cur=tgt; op=None
        else:
            if op:
                t0,l0,up=op[:3]
                if up==('cresc' in k): continue
                if t>t0+.1: cur=lvl(l0+(.15 if up else -.12)); out.append((t,cur))
            else: out.append((t,cur))
            op=(t,cur,'cresc' in k) if k[0]!='w' else (t,cur,'cresc' in k,'w'); 
            if len(op)>3:  # a word lasts until the next mark
                nx=[(a,d) for a,_,b,d in marks[i+1:] if b=='abs'][:1]
                op=op[:3] if nx else (t,cur,'cresc' in k)
                if not nx: out.append((min(tend,t+12),lvl(cur+(.2 if 'cresc' in k else -.2)))); cur=out[-1][1]; op=None
                elif nx[0][0]>t+48: out.append((t+32,lvl(cur+(.25 if 'cresc' in k else -.15)))); cur=out[-1][1]; op=None
    return out
def simp(c):
    o=[]
    for t,v in c:
        while o and o[-1][0]>t: o.pop()
        o.append([round(t,3),round(v,3)])
    r=[o[0]]
    for i in range(1,len(o)):
        if i<len(o)-1 and abs(o[i][1]-r[-1][1])<.004 and abs(o[i+1][1]-o[i][1])<.004: continue
        r.append(o[i])
    return r
def seqs(ev,C):
    """sections typeset one after another (seq: first staff, last staff, start, bars before), and a player who changes instrument (split: staff -> time, new number)"""
    for e in ev:
        for a,b,o,k in C.get('seq',[]):
            if a<=e['st']<=b: e['t']+=o; e['bar']+=k if e['bar'] else 0; break
        if e['st'] in C.get('split',{}) and e['t']>=C['split'][e['st']][0]: e['st']=C['split'][e['st']][1]
    if C.get('seq'): ev.sort(key=lambda e:(e['t'],e['g'],e['i']))
def build(n):
    C=P[n]; ev=mxml.read(C['xml']) if 'xml' in C else read(n); XM='xml' in C; seqs(ev,C); keep=C.get('keep'); cut=C.get('cut',(0,1e9)); drop=C.get('drop',[]); t0=cut[0]
    def mapt(t):
        """beat after the cuts, or None"""
        if t<cut[0]-1e-6 or t>=cut[1]-1e-6: return None
        s=0
        for a,b in drop:
            if a-1e-6<=t<b-1e-6: return None
            if t>=b-1e-6: s+=b-a
        return t-t0-s
    bars={}; fer=set(); parts=[]
    for e in ev:
        if e['g']==0 and e['k']!='key':
            b=mapt(e['t']-e['mp']) if e['t']-e['mp']>=-1e-6 else (mapt(e['t']) if e['mp']>=0 else None)
            if b is not None and abs(b*4-round(b*4))<1e-3: bars.setdefault(round(b,3),(e['bar'],e['ts']))
    tend=max(mapt(e['t'])+float(e['a'][1]) *4 for e in ev if e['k']=='note' and e['g']==0 and mapt(e['t']) is not None)
    byst=collections.defaultdict(list)
    for e in ev: byst[e['st']].append(e)
    for st,pid,tr in C['parts']:
        E=[]
        for s in (st if isinstance(st,(list,tuple)) else [st]):
            for e in byst[s]:
                m=mapt(e['t']); 
                if m is None:
                    # a pizz./arco or dynamic just before the cut still counts
                    if e['t']<cut[0] and e['k'] in('dyn','text'): m=0
                    else: continue
                if e['t']<cut[0]: m=0
                E.append(dict(e,t=m))
        E.sort(key=lambda e:(e['t'],e['g'],e['i']))
        art=collections.defaultdict(set); trm={}; slur=collections.defaultdict(list); ties=set(); pz=[(0,False)]; mode=False
        for e in E:
            key=(round(e['t'],4),e['g'],e['v'])
            if e['k']=='art': art[key].add(e['a'][0])
            elif e['k']=='trem': trm[key]=int(e['a'][0])
            elif e['k']=='slur': slur[e['v']].append((e['t'],e['g'],int(float(e['a'][0]))))
            elif e['k']=='tie': ties.add(key)
            elif e['k']=='trillspan' and e['a'][0]=='-1': art[key].add('trill')
            elif e['k']=='dyn' and e['a'][0] in('sf','sfz','fz','rfz','sfp','fp','sff'): art[(round(e['t'],4),0)].add('sf')
            elif e['k']=='text':
                s=e['a'][0].lower()
                if 'pizz' in s: pz.append((e['t'],True))
                elif 'arco' in s: pz.append((e['t'],False))
        for a in C.get('pizz',{}).get(pid,[]): pz.append(tuple(a))
        pz.sort()
        cur=curve(E,tend); notes=[]; seen={}
        # slur spans per voice
        spans=collections.defaultdict(list)
        for v,l in slur.items():
            o=None
            for t,g,d in l:
                if d==1 and o is not None: spans[v].append((o,t+ (g*.01))); o=None
                if d==-1: o=t+g*.01
        N=[e for e in E if e['k']=='note']; N.sort(key=lambda e:(e['t'],e['g'],e['i'])); held={}
        if XM:
            m=collections.defaultdict(list)
            for v,l in spans.items(): m[v//10]+=l
            spans=m
        for e in N:
            p=60 if tr=='perc' else int(float(e['a'][0]))+(e['tr'] if XM else 0)+tr; d=float(e['a'][1])*4; key=(round(e['t'],4),e['g'],e['v']); A=set(art[key])|set(e['a'][2].split(',') if len(e['a'])>2 else [])|art[(round(e['t'],4),0)]
            tied='tie-event' in A or key in ties; fl=0
            if e['g']!=0: fl|=F['gr']
            h=held.pop((e['v'],p),None)
            if h and abs(h['t']+h['d']-e['t'])<.01 and e['g']==0:
                h['d']+=d; 
                if any(a<=e['t']+1e-6<b-1e-6 for a,b in spans[e['v']]): h['f']|=F['leg']
                else: h['f']&=~F['leg']
                if 'fermata' in A: h['f']|=F['ferm']; fer.add((round(e['t'],3),round(e['t']+d,3)))
                if tied: held[(e['v'],p)]=h
                continue
            if 'staccato' in A or 'staccatissimo' in A: fl|=F['stac']
            if 'accent' in A or 'sf' in A: fl|=F['acc']
            if 'marcato' in A: fl|=F['marc']
            if 'tenuto' in A or 'portato' in A: fl|=F['ten']
            if 'trill' in A or 'prall' in A: fl|=F['trill']
            if 'fermata' in A: fl|=F['ferm']; fer.add((round(e['t'],3),round(e['t']+d,3)))
            x=e['t']+e['g']*.01
            if any(a-1e-6<=x<b-1e-6 for a,b in spans[e['v']]): fl|=F['leg']
            if [m for t,m in pz if t<=e['t']+1e-6][-1]: fl|=F['pizz']
            q=dict(t=e['t'],g=e['g'],d=d,p=p,f=fl,v=e['v'],tm=trm.get(key) if e['g']==0 else None)
            if tied: held[(e['v'],p)]=q
            k2=(round(e['t'],3),e['g'],p)
            if k2 in seen:
                o=seen[k2]
                if q['d']>o['d'] or tied: o['d']=max(o['d'],q['d']); o['f']=q['f']
                if tied: held[(e['v'],p)]=o
                o['x2']=1; continue
            seen[k2]=q; notes.append(q)
        # measured tremolo written with a stroke becomes real repeated notes
        out=[]; bps=C['bpm']/60*C['unit']   # quarters per second at the marked tempo
        for q in notes:
            if q['tm'] and q['tm']>=8:
                st=4/q['tm']; k=round(q['d']/st)
                if q['tm']<=C.get('maxmeas',16) and bps/st<=C.get('maxrate',13.5) and k>=1:
                    for i in range(k): out.append(dict(q,t=q['t']+i*st,d=st,f=(q['f']&~(F['leg']))|(0 if i==0 else 0) if i==0 else q['f']&F['pizz'],rep=1))
                    continue
                q['f']|=F['trem']
            out.append(q)
        # grace notes: just before the beat, in real time
        g=collections.defaultdict(list)
        for q in out:
            if q['f']&F['gr']: g[(q['t'],q['v'])].append(q)
        for (t,v),l in g.items():
            gs=sorted(set(q['g'] for q in l)); step=min(.085*bps,.25 if len(gs)<3 else .125)
            for q in l: i=gs.index(q['g']); q['t']=max(0,t-step*(len(gs)-i)); q['d']=step; q['f']|=F['leg']
        out.sort(key=lambda q:(q['t'],q['p']))
        lo=dict(cb=28,hn=34).get(pid,0)
        for q in out:
            while q['p']<lo: q['p']+=12
        parts.append(dict(id=pid,nm=C['names'].get(pid,pid) if 'names' in C else pid,dyn=simp(cur),n=out))
    # trills: upper neighbour from the notes used round about
    allp=[(q['t'],q['p']%12) for pt in parts for q in pt['n']]
    for pt in parts:
        r=[]
        for q in pt['n']:
            up=0
            if q['f']&F['trill']:
                c=collections.Counter(p for t,p in allp if abs(t-q['t'])<16); up=2 if c[(q['p']+2)%12]>=c[(q['p']+1)%12] else 1
            r.append([round(q['t'],3),round(q['d'],3),q['p'],q['f']]+([up] if up else []))
        pt['n']=r
    if C.get('final'):   # an excerpt ends on a held chord
        for pt in parts:
            for r in pt['n']:
                if r[0]>=tend-2.01: r[1]=round(tend-r[0],3); r[3]=(r[3]&~1)|32
        fer.add((round(tend-2,3),round(tend,3)))
    B=sorted((t,b,ts) for t,(b,ts) in bars.items() if t<tend-1e-3)
    # what the page prints: marks most parts agree on
    dm=collections.defaultdict(collections.Counter); used=set()
    for st,_,_ in C['parts']: used|=set(st if isinstance(st,(list,tuple)) else [st])
    for e in ev:
        t=mapt(e['t'])
        if t is None or e['st'] not in used: continue
        if e['k']=='dyn': dm[round(t*2)/2][e['a'][0]]+=1
        elif e['k']=='text' and re.match(r'\s*(cresc|dim|decresc)',e['a'][0].lower()): dm[round(t*2)/2]['cresc.' if 'cresc' in e['a'][0].lower() and 'de' not in e['a'][0].lower() else 'dim.']+=1
        elif e['k'] in('cresc','decr') and e['a'][0]=='-1' : dm[round(t*2)/2]['<' if e['k']=='cresc' else '>']+=.4
    pm=[]
    for t in sorted(dm):
        x,c=dm[t].most_common(1)[0]
        if pm and (t-pm[-1][0]<C.get('gap',2.2) or x==pm[-1][1]): continue
        if not re.match(r'^(p{1,5}|f{1,4}|m[pf]|s?f+z?|sfp|fp|rfz|cresc\.|dim\.|<|>)$',x): continue
        pm.append([t,x])
    # one start per bar; silent bars, which the dump cannot see, put back
    C2=[];
    for b in B:
        if C2 and C2[-1][1]==b[1] and b[0]-C2[-1][0]<16: continue
        while C2 and C2[-1][1]<b[1]-0 and b[0]-C2[-1][0]>C2[-1][2][0]*4/C2[-1][2][1]+.01 and b[1]>C2[-1][1]+1: p=C2[-1]; C2.append((p[0]+p[2][0]*4/p[2][1],p[1]+1,p[2]))
        C2.append(b)
    B=C2
    o=dict(dm=pm,id=n,title=C['title'],by=C['by'],bpm=C['bpm'],unit=C['unit'],end=round(tend,3),bars=[[t,b,ts[0],ts[1]] for t,b,ts in B],ferm=sorted(fer),parts=parts)
    # the key signature, from the first violins
    vs=[a for a,b,c in C['parts'] if b=='v1'][0]; vs=vs if isinstance(vs,(list,tuple)) else [vs]; ky=[]
    for e in sorted(ev,key=lambda e:e['t']):
        if e['k']=='key' and e['st'] in vs:
            t=mapt(e['t']); f=int(float(e['a'][0]))
            if t is None: 
                if e['t']<cut[0]: ky=[[0,f]]
                continue
            if not ky or ky[-1][1]!=f: ky.append([round(t,3),f])
    o['key']=C.get('key') or ky or [[0,0]]; import short; o['sh']=short.make(o)
    for k in('beats','marks','tempi','about','src','year','level','mutes'): 
        if k in C: o[k]=C[k]
    json.dump(o,open(ROOT+f'dist/scores/{n}.json','w'),separators=(',',':'))
    return o
if __name__=='__main__':
    import os; os.makedirs(ROOT+'dist/scores',exist_ok=True)
    for n in sys.argv[1:] or P:
        if P[n].get('own'): continue
        o=build(n); print(n,'beats',o['end'],'bars',len(o['bars']),o['bars'][0],o['bars'][-1],'ferm',o['ferm'][:12]); 
        for p in o['parts']: print('  ',p['id'],len(p['n'])) if not p['n'] else print('  ',p['id'],len(p['n']),min(x[2] for x in p['n']),max(x[2] for x in p['n']),'dyn',p['dyn'][:7])
