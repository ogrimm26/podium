"""MusicXML -> the same event rows as the LilyPond dump"""
from here import MCTL
import xml.etree.ElementTree as ET,re
R=MCTL
ST={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def read(name):
    r=ET.parse(R+name+'/sheet.xml').getroot(); ev=[]; i=0
    names={p.get('id'):(p.findtext('part-name') or '').replace('\n',' ') for p in r.iter('score-part')}
    # one ruler for every part: the length most parts give each bar
    def blen(M,div):
        t=mx=0.
        for e in M:
            if e.tag=='attributes': div=float(e.findtext('divisions') or div)
            elif e.tag=='backup': t-=float(e.findtext('duration'))/div
            elif e.tag=='forward': t+=float(e.findtext('duration'))/div
            elif e.tag=='note' and e.find('chord') is None and e.find('grace') is None: t+=float(e.findtext('duration') or 0)/div
            mx=max(mx,t)
        return mx,div
    import collections
    T=[]
    for P in r.findall('part'):
        d=1;l=[]
        for M in P.findall('measure'): x,d=blen(M,d); l.append(round(x,3))
        T.append(l)
    LN=[collections.Counter(c).most_common(1)[0][0] for c in zip(*T)]
    # some parts in 12/8 against others in common time: four beats either way
    LN=[l/1.5 if any(abs(x*1.5-l)<.01 for x in c) and l==6 else l for l,c in zip(LN,zip(*T))]
    for pi,P in enumerate(r.findall('part'),1):
        mi=0
        t0=0.; div=1; ts=(4,4); tr=0; 
        for M in P.findall('measure'):
            bar=int(re.sub(r'\D','',M.get('number') or '0') or 0); t=t0; mx=t0; last=t0; gn=0; pend=[]
            own=T[pi-1][mi]; sc=LN[mi]/own if own and abs(own/LN[mi]-1.5)<.01 else 1
            def out(tt,k,*a,g=0,v=1):
                nonlocal i; i+=1; tt=t0+(tt-t0)*sc
                if k=='note': a=(a[0],a[1]*sc)+a[2:]
                if k=='rest': a=(a[0]*sc,)
                ev.append(dict(t=round(tt,5),g=g,bar=bar,mp=round(tt-t0,5),ts=(4,4) if sc!=1 or (ts==(12,8) and LN[mi]==4) else ts,st=pi,v=v,vid='',tr=tr,nm=names[P.get('id')],k=k,a=[str(x) for x in a],i=i))
            for e in M:
                if e.tag=='attributes':
                    div=float(e.findtext('divisions') or div)
                    if e.find('time') is not None: ts=(int(e.findtext('time/beats')),int(e.findtext('time/beat-type')))
                    if e.find('key/fifths') is not None: out(t,'key',int(e.findtext('key/fifths')))
                    x=e.find('transpose')
                    if x is not None: tr=int(x.findtext('chromatic') or 0)+12*int(x.findtext('octave-change') or 0)
                elif e.tag=='backup': t-=float(e.findtext('duration'))/div
                elif e.tag=='forward': t+=float(e.findtext('duration'))/div; mx=max(mx,t)
                elif e.tag=='direction':
                    tt=t+float(e.findtext('offset') or 0)/div
                    for d in e.findall('direction-type'):
                        for y in d.findall('dynamics'):
                            for z in y: out(tt,'dyn',z.tag if z.tag!='other-dynamics' else (z.text or ''))
                        for y in d.findall('wedge'):
                            ty=y.get('type')
                            if ty=='crescendo': out(tt,'cresc',-1); wk='cresc'
                            elif ty=='diminuendo': out(tt,'decr',-1); wk='decr'
                            elif ty=='stop': out(tt,'cresc',1)
                        for y in d.findall('words'):
                            if (y.text or '').strip(): out(tt,'text',y.text.strip())
                elif e.tag=='note':
                    v=int(e.findtext('voice') or 1); ch=e.find('chord') is not None; gr=e.find('grace') is not None; d=0 if gr else float(e.findtext('duration') or 0)/div
                    if e.find('cue') is not None: 
                        if not ch: t+=d
                        continue
                    tt=last if ch else t; 
                    if not ch: last=t
                    if gr and not ch: gn+=1
                    g=0
                    if e.find('rest') is None:
                        if e.find('pitch') is not None: p=60+ST[e.findtext('pitch/step')]+int(float(e.findtext('pitch/alter') or 0))+12*(int(e.findtext('pitch/octave'))-4)
                        else: p=60
                        A=[]; n=e.findall('notations'); tm=None; 
                        if any(x.get('type')=='start' for x in e.findall('tie')): A.append('tie-event')
                        for N in n:
                            for a in N.findall('articulations/*'): A.append({'strong-accent':'marcato','detached-legato':'portato'}.get(a.tag,a.tag))
                            if N.find('fermata') is not None: A.append('fermata')
                            for o in N.findall('ornaments/*'):
                                if o.tag in('trill-mark','wavy-line') and o.get('type')!='stop': A.append('trill')
                                if o.tag=='tremolo': tm=(o.get('type') or 'single',int(o.text or 3))
                            for sl in N.findall('slur'):
                                if sl.get('type') in('start','stop'): out(tt,'slur',-1 if sl.get('type')=='start' else 1,v=v*10+int(sl.get('number') or 1)%10,g=-(9-gn)/64 if gr else 0)
                        if gr: g=-(9-gn)/64
                        else: g=0
                        if tm and tm[0] in('start','stop') and not gr:
                            pend.append((tt,p,d,','.join(A),v))
                            if tm[0]=='stop' and not ch:
                                a=min(x[0] for x in pend); b=max(x[0]+x[2] for x in pend)
                                for x in pend: out(a,'note',x[1],(b-a)/4,x[3],v=x[4]); 
                                out(a,'trem',32,v=v); pend=[]
                        else:
                            out(tt,'note',p,d/4,','.join(A),g=g,v=v)
                            if tm: out(tt,'trem',4*2**tm[1],g=g,v=v)
                    else: out(tt,'rest',d/4,v=v)
                    if not ch: 
                        t+=d
                        if not gr: gn=0
                    mx=max(mx,t)
            for x in pend: out(x[0],'note',x[1],x[2]/4,x[3],v=x[4])
            t0+=LN[mi]; mi+=1
    return ev
