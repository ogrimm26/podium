"""Toccata and Fugue in D minor, scored for this page's orchestra from Bach's organ piece (Mutopia, CC0)."""
from here import ROOT
import json,collections
from pieces import P
F=dict(stac=1,leg=2,pizz=4,trem=8,trill=16,ferm=32,acc=64,ten=128,gr=256,marc=512); C=P['toc']
R=[l.rstrip('\n').split('\t') for l in open(ROOT+'events/toc.txt') if l[0]!='#']
tie=set((c[0],c[5],c[6]) for c in R if c[10]=='tie'); fm=set((c[0],c[5],c[6]) for c in R if c[10]=='art' and c[11]=='fermata'); held={}; src=[]
for c in R:
    if c[10]!='note' or float(c[1])!=0: continue
    t,b,x,st,v,p,d=float(c[0])*4,int(c[2]),float(c[3])*16,{'1':'R','4':'L','7':'P'}[c[5]],int(c[6]),int(float(c[11])),float(c[12])*4
    a=c[13] if len(c)>13 else ''; tied='tie-event' in a or (c[0],c[5],c[6]) in tie; k=(st,v,p); h=held.pop(k,None)
    if h and abs(h['t']+h['d']-t)<.01: h['d']+=d; q=h
    else: q=dict(t=t,x=x,b=b,st=st,v=v,p=p,d=d,f=0,m=1 if 'prall' in a else 0); src.append(q)
    if (c[0],c[5],c[6]) in fm: q['f']=F['ferm']
    if tied: held[k]=q
A=lambda b,x=0:(b-1)*4+x/4
N=collections.defaultdict(list)
RNG=dict(cb=(28,60),vc=(36,76),va=(48,88),bn=(34,72),v1=(55,100),v2=(55,96),fl=(60,96),ob=(58,89),cl=(50,91),hn=(35,77),tp=(52,84),tb=(34,72),tu=(26,58),pc=(74,106))
def put(i,t,d,p,f=0): N[i].append([round(t,3),round(d,3),p,f])
def give(ids,q,f):
    for i in ids.split():
        o=0
        for s in '+-':
            if s in i: i,o=i.split(s); o=int(s+o)
        p=q['p']+o
        if i=='S': i='v1' if p>=62 else 'v2' if p>=57 else 'va' if p>=48 else 'vc'      # whichever strings can reach it
        if i=='T': i='v2' if p>=60 else 'va' if p>=50 else 'vc'
        if i=='W': i='fl' if p>=70 else 'cl' if p>=52 else 'bn'
        if i=='X': i='ob' if p>=60 else 'bn'
        opt=i[0]=='?'; i=i.lstrip('?'); lo,hi=RNG[i]
        if opt and not lo<=p<=hi: continue
        while p<lo: p+=12
        while p>hi: p-=12
        g=f|q['f']
        if q['m'] and i not in('hn','tb','tu','cb'):   # the bite on the first note
            put(i,q['t'],.09,p,F['leg']); put(i,q['t']+.09,.09,p-2,F['leg']); put(i,q['t']+.18,q['d']-.18,p,g)
        else: put(i,q['t'],q['d'],p,g)
def seg(a,z,R1='',R2=None,L1='',L2=None,PD='',f=0):
    """from a to z: right hand upper and lower voice, left hand the same, pedal"""
    a,z=A(*a),A(*z)
    for st,hi,lo in (('R',R1,R2),('L',L1,L2),('P',PD,None)):
        Q=[q for q in src if q['st']==st and a-1e-6<=q['t']<z-1e-6]; g=collections.defaultdict(set)
        for q in Q: g[q['t']].add(q['v'])
        top={'R':(2,) ,'L':(5,2),'P':(8,)}[st]
        for q in Q:
            ids=hi if lo is None or q['v'] in top else lo
            if ids: give(ids,q,f)
def hold(ids,a,z,ps,f=0):
    for p in ps:
        for i in ids.split(): put(i,A(*a),A(*z)-A(*a),p,f)
S,LG,TR,TN,AC=F['stac'],F['leg'],F['trem'],F['ten'],F['acc']
full='v1 fl ob'; low='v2 cl'
# the call, the answer, and the echo in the depths
seg((1,0),(1,8),'v1 fl ob','v2 cl'); seg((1,8),(2,0),'v2 cl ob',None,'va bn'); seg((2,0),(2,8),'','', 'vc bn hn','cb vc')
seg((2,8),(4,0),'hn v2','hn va','tb vc','vc tb','cb tu'); hold('ti',(2,8),(3,4),[50],TR); hold('va',(2,12),(3,4),[58,61],TR); hold('bn',(2,8),(3,4),[38]); hold('cl',(3,0),(3,4),[64,67,70]); hold('ob',(3,0),(3,4),[73,76])
# the runs
seg((4,0),(6,0),'S','S','T','T',f=S); seg((6,0),(7,6.5),'S fl','S','T cl','T',f=S); seg((7,14),(8,0),'v1 fl',None,'v2 cl',f=0); seg((8,0),(10,8),'S W+12','S','T W','T',f=S)
seg((10,8),(11,3.9),'hn ob cl v2','v1 fl hn','tb va bn','tb vc','cb tu'); hold('ti',(10,8),(12,4),[50],TR); hold('v1',(10,12),(11,4),[82,85],TR); hold('tp',(11,0),(11,4),[70,73])
seg((11,3.9),(12,0),'','v1 v2 cl ob'); seg((12,0),(12,6.9),'v1 ob','v2 cl','va hn','vc','cb vc bn')
# over a repeated A
seg((12,6.9),(14,0),'v1',None,'v2',f=S); seg((13,0),(14,0),'fl'); seg((14,0),(16,1),'S',None,'v2',f=S); seg((14,0),(15,0),'ob')
seg((16,1),(18,3.9),'W','W','T','T','vc cb',f=0); seg((16,1),(18,3.9),'T',None,'','','',f=F['pizz']); hold('hn',(18,0),(18,4),[57,61,64])
seg((18,3.9),(19,4),'S',None); seg((19,4),(21,4),'v1 ob','v2 cl','va','va','vc cb bn'); seg((19,12),(20,0),'','','','',''); seg((21,0),(21,4),'','v2 hn','va hn','vc hn','cb vc bn'); seg((21,4),(22,0),'v1 v2 ob')
# broken chords, thrown from desk to desk
seg((22,0),(22,8),'v1 fl ob','v2 cl','va hn','va hn','vc bn hn'); seg((22,8),(23,8),'v1',None,'v2',f=S); seg((23,8),(24,8),'W',None,'W',f=S); seg((24,8),(25,8),'S',None,'T',f=S); seg((25,8),(26,8),'cl',None,'bn',f=S); seg((26,8),(27,8),'S X+12',None,'T W',f=S)
seg((27,8),(29,0),'v1 fl ob tp','v2 cl hn','va tb hn',None,''); seg((27,8),(29,7),'','','','','cb tu vc bn tb'); hold('ti',(27,8),(27,12),[45],TR); hold('ti',(27,12),(28,0),[50],TR); hold('ti',(28,8),(29,0),[45],TR)
seg((29,7),(30,1),'v1 ob fl','v2 cl hn','va hn','vc bn','cb vc bn tu'); hold('ti',(29,12),(30,0),[45],TR); hold('tb',(29,12),(30,0),[57,49]); 
seg((30,1),(30,8.9),'','','va','vc','')
# the fugue: violas, seconds, firsts, and at last the basses
seg((30,8.9),(32,0),'',None,'va',f=S); seg((32,0),(34,0),'v2',None,'va',f=S); seg((34,0),(39,0),'v2',None,'va' ,f=S); seg((36,0),(39,0),'','','bn cl',f=S)
seg((39,0),(45,0),'v1',None,'vc','va',f=S); seg((39,8),(42,0),'ob'); seg((45,0),(47,1),'v1','v2','vc','va',f=0); seg((47,1),(52,0),'v1','v2','T','va',f=0); seg((49,0),(52,0),'ob','cl','bn')
seg((52,0),(54,0),'v1 ob','v2 cl','va hn','va','cb vc bn tb',f=0); seg((54,0),(58,0),'v1 fl','v2 ob','va cl','vc','cb vc bn tu',f=0); hold('hn',(54,0),(55,0),[58,62]); hold('hn',(55,0),(56,0),[57,62]); hold('tp',(57,8),(58,0),[72])
# lighter company
seg((58,0),(60,0),'ob','cl','cl bn-12','bn',f=S); seg((60,0),(62,0),'fl','cl','cl',f=S); 
for b in (62,64): seg((b,0),(b+1,0),'v1','v2 va-12','va',f=S)
for b in (63,65): seg((b,0),(b+1,0),'fl','ob cl-12','cl',f=S)
seg((66,0),(68,0),'v1','cl hn','va',f=S); seg((68,0),(70,0),'v1 fl','v2','va',f=S); seg((70,0),(73,0),'v1 fl','v2','v2 ob','va',f=0)
seg((73,0),(76,0),'v1','v2','T','T',f=S); seg((74,0),(76,0),'','','W',f=S); seg((76,0),(78,0),'','','T bn',f=S); seg((78,0),(81,0),'hn cl','hn cl','T',f=S); seg((81,0),(84,0),'hn ob','hn ob','T bn',f=0)
for b in range(78,84):   # the chords over the running bass sit in their own voice
    for q in src:
        if q['b']==b and q['st']=='R': give('hn cl' if b<81 else 'hn ob',q,TN)
seg((84,0),(86,8.9),'v1 ob','v2','va cl','vc bn','',f=0)
# the basses again, in C minor, under a trill
seg((86,8.9),(91,0),'v1 ob','v2','v2 cl','va','cb vc bn tb',f=0); seg((91,0),(95,0),'v1 fl','v2','va cl','vc','cb vc bn',f=0); seg((95,0),(100,0),'v1 ob','v2','va cl','va','cb vc bn',f=0)
seg((100,0),(105,0),'v1 fl','v2 ob','T cl','vc bn','cb',f=0); seg((105,0),(109,9),'v1 fl ob','v2 cl','T bn','hn','cb vc',f=0); hold('hn',(106,0),(108,0),[57,64]); hold('ti',(108,0),(109,0),[45],TR)
# the pedals alone
seg((109,8.9),(112,0),'v1 ob fl','v2 cl','v2 cl va','va','cb vc bn tb tu',f=TN); seg((112,0),(116,0),'v1 fl ob','v2 cl','va hn','vc','cb vc bn tu',f=0)
seg((116,0),(120,0),'v1','v2','va','vc','cb vc',f=0); seg((117,0),(118,0),'fl',None,'cl'); seg((118,0),(120,0),'ob','','bn cl')
seg((120,0),(122,0),'v1 fl ob','v2 cl','va hn','vc','cb vc bn tb',f=0); seg((122,0),(124,0),'v1 fl ob','v2 cl','va hn','vc','cb vc bn tu',f=0); hold('tp',(123,8),(124,0),[69])
seg((124,0),(127,0),'v1 fl ob ?tp','v2 cl','va hn','vc hn','cb vc bn tb tu',f=0); hold('ti',(126,0),(127,0),[45],TR); hold('tb',(126,8),(127,0),[57,61,64])
# the ground gives way: B flat, and speech
seg((127,0),(127,8),'v1 fl ob tp','v2 cl hn','va tb hn','vc tb bn','cb tu'); hold('ti',(127,0),(127,3),[46],TR); hold('cb',(127,0),(127,8),[34]); hold('v1',(127,0),(127,8),[82,86]); hold('cy bd',(127,0),(127,4),[60],AC)
seg((127,8),(130,0),'S W','T W','T bn','T bn',f=0)
seg((130,0),(131,8),'v1 fl ob tp','v2 cl hn','va tb hn','vc tb','cb vc bn tu'); seg((131,8),(132,6),'','','','','vc cb bn tb'); seg((132,6),(133,8),'v1 fl ob','v2 cl hn','va hn','vc bn','cb vc bn tu'); hold('ti',(132,4),(133,4),[52],TR); hold('tb',(133,0),(133,8),[52,55,60]); hold('tp',(133,0),(133,8),[67,72])
seg((133,8),(134,8),'fl','cl'); seg((134,8),(136,0),'v1 fl','v2 cl','va'); seg((136,0),(136,14),'v1 v2 ob','cl hn','va bn','vc')
# the last great steps
seg((136,14),(141,0),'v1 fl ob tp','v2 cl hn','va tb hn','vc tb bn','cb tu vc bn'); 
for b,p in ((137,45),(138,43),(139,45),(140,45)):
    hold('ti',(b,0),(b,8),[p],AC); hold('ti',(b,8),(b,14),[50 if b in(137,139,140) else 48],AC)
seg((141,0),(143,0),'v1 fl ob tp','v2 cl hn','va tb hn','vc bn','cb tu vc bn'); hold('v1',(141,0),(141,4),[81]); hold('v1',(141,4),(141,12),[79]); hold('v1',(141,12),(142,0),[77]); hold('v1',(142,0),(142,8),[76]); hold('v1',(142,8),(143,0),[74])
hold('ti',(142,0),(142,8),[45],TR); hold('ti',(142,8),(143,0),[46],TR); seg((143,0),(144,0),'v1 ob tp hn','v2 cl hn va','va tb bn','vc','cb tu vc'); 
fe=F['ferm']
for i,ps in dict(v1=(86,81),v2=(69,65),va=(57,62),vc=(50,45),fl=(81,86),ob=(74,77),cl=(69,65),hn=(50,57,62,65),tp=(74,69),tb=(50,53,57),bn=(38,45),tu=(38,),cb=(38,)).items(): hold(i,(143,0),(144,0),ps,fe)
hold('ti',(143,0),(144,0),[50],TR|fe); hold('bd cy',(143,0),(143,8),[60],AC)
end=A(144)
for k in list(N):
    best={}
    for n in sorted(N[k],key=lambda n:(n[0],n[2],-n[1])):
        n[1]=min(n[1],end-n[0]); best.setdefault((n[0],n[2]),n)
    r=sorted(best.values(),key=lambda n:(n[0],n[2])); last={}
    for n in r:
        o=last.get(n[2])
        if o and o[0]+o[1]>n[0]: o[1]=round(n[0]-o[0],3)
        last[n[2]]=n
    N[k]=[n for n in r if n[1]>.02]
D=[(1,0,.86),(1,7.9,.86),(1,8,.62),(1,15.9,.6),(2,0,.9),(2,7.9,.8),(2,8,.3),(2,12,.45),(3,0,.72),(3,3.9,.95),(3,4,.8),(3,15,.3),(4,0,.34),(5,8,.45),(6,0,.5),(7,6,.72),(7,14,.75),(8,0,.72),(10,7,.4),(10,8,.35),(10,12,.6),(11,3,.95),(11,4,.85),(12,0,.8),(12,6,.4),(12,8,.42),(13,8,.6),(14,8,.45),(15,15,.24),(16,0,.3),(18,0,.42),(19,2,.62),(20,0,.5),(21,0,.62),(21,8,.8),(22,0,.86),(22,7.9,.7),(22,8,.6),(23,8,.4),(24,8,.34),(25,8,.26),(26,0,.34),(27,7,.8),(27,8,.92),(28,15,.92),(29,7,.85),(30,0,.8),(30,7,.4),(30,8.5,.3),(34,0,.34),(39,0,.42),(44,0,.4),(47,0,.44),(51,15,.52),(52,1,.68),(56,0,.74),(57,15,.7),(58,0,.36),(61,15,.4),(62,0,.46),(62,15.9,.46),(63,0,.32),(63,15.9,.32),(64,0,.46),(64,15.9,.46),(65,0,.32),(65,15.9,.32),(66,0,.46),(69,0,.4),(72,0,.52),(73,0,.36),(78,0,.28),(82,0,.38),(86,8,.55),(86,9,.7),(92,0,.62),(95,0,.5),(100,0,.52),(104,0,.6),(108,15,.78),(109,9,.86),(112,0,.82),(115,8,.62),(116,0,.45),(117,0,.4),(119,0,.4),(120,0,.62),(123,0,.72),(124,0,.84),(126,15,.95),(127,0,1),(127,7,.75),(127,8,.55),(129,0,.4),(129,15,.5),(130,0,.92),(131,8,.8),(132,4,.6),(132,6,.62),(133,0,.85),(133,7,.6),(133,8,.36),(135,15,.55),(136,13,.8),(136,14,.95),(140,15,.97),(141,0,.82),(142,8,.72),(143,0,.95),(143,8,1),(143,15,.9)]
OFF=dict(v1=.04,v2=.01,va=0,vc=-.05,cb=0,fl=.02,ob=0,cl=.02,bn=.02,hn=-.04,tp=-.08,tb=-.06,tu=-.06,ti=-.08,cy=-.1,bd=-.06)
O=['fl','ob','cl','bn','hn','tp','tb','tu','ti','cy','bd','v1','v2','va','vc','cb']
o=dict(id='toc',title=C['title'],by=C['by'],bpm=C['bpm'],unit=1,end=end,bars=[[A(b),b,4,4] for b in range(1,144)],ferm=sorted({(round(q['t'],3),round(q['t']+q['d'],3)) for q in src if q['f']}),tempi=C['tempi'],beats=[[0,1]],
 dm=[[0,'ff'],[A(1,8),'mf'],[A(2),'ff'],[A(2,8),'p'],[A(3),'ff'],[A(4),'p'],[A(6),'cresc.'],[A(8),'f'],[A(10,8),'p'],[A(11),'ff'],[A(12,6),'mp'],[A(15),'dim.'],[A(16),'p'],[A(19),'cresc.'],[A(22),'ff'],[A(23,8),'dim.'],[A(25,8),'pp'],[A(26),'cresc.'],[A(27,8),'ff'],[A(30,8),'p'],[A(39),'mp'],[A(52),'f'],[A(58),'p'],[A(66),'mf'],[A(73),'p'],[A(82),'cresc.'],[A(86,8),'f'],[A(95),'mf'],[A(104),'cresc.'],[A(109,8),'ff'],[A(116),'mp'],[A(120),'f'],[A(127),'fff'],[A(127,8),'mf'],[A(130),'ff'],[A(133,8),'p'],[A(135),'cresc.'],[A(136,14),'ff'],[A(143),'fff']],
 parts=[dict(id=k,nm=k,dyn=[[round(A(b,x),3),round(max(.06,min(1,v+OFF[k])),3)] for b,x,v in D],n=N[k]) for k in O])
o['key']=[[0,-1]]; import short; o['sh']=short.make(o); json.dump(o,open(ROOT+'dist/scores/toc.json','w'),separators=(',',':'))
for k in O: print(k,len(N[k]),min(n[2] for n in N[k]),max(n[2] for n in N[k]),'busiest',max(sum(1 for m in N[k] if m[0]<=n[0]+.01<m[0]+m[1]) for n in N[k][::5]))
# anything of Bach's that nobody plays?
have=collections.defaultdict(set)
for k in N:
    for n in N[k]: have[round(n[0],2)].add(n[2]%12)
lost=[(q['b'],round(q['x'],2),q['p']) for q in src if q['p']%12 not in have[round(q['t'],2)] and not q['m']]; print('left out',len(lost),lost[:12])
