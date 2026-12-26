"""triangle, clashed cymbals, bass drum, tam-tam: no pitch, stored at 60"""
from here import ROOT
import sys; import bank,json,numpy as np,soundfile as sf
P='Percussion/'; SR=48000
B={'tr_st':(3.0,[(f'{P}Triangle3-HitM_v{v}_rr{r}_Sum.wav',l) for l,v in((0,1),(1,2)) for r in(1,2)]),
'cy_st':(4.2,[(f'{P}cymbal-crash1_{v}_rr{r}.wav',l) for l,v in((0,'mp'),(1,'mf'),(2,'ff')) for r in(1,2)]),
'bd_st':(2.6,[(f'{P}BDrumNewhit_v{v}_rr{r}_Sum.wav',l) for l,v in((0,2),(1,4),(2,6)) for r in(1,2)]),
'tt_st':(6.0,[(f'{P}gongHit_{v}.wav',l) for l,v in((0,'p'),(1,'mf'),(2,'f'))])}
for n,(ln,L) in B.items():
    tab=[];parts=[np.zeros((2400,2))];pos=2400;rr={}
    for f,l in L:
        z,y=bank.make_timp((n,dict(roll=0,len=ln),f,60,l)); z['rr']=rr.get(l,0); rr[l]=z['rr']+1; z['o']=round(pos/SR,6); z['d']=round(len(y)/SR,6); parts+=[y,np.zeros((2400,2))]; pos+=len(y)+2400; tab.append(z)
    x=np.concatenate(parts); g=min(1,.89/np.abs(x).max()); sf.write(ROOT+f'build/banks/{n}.wav',(x*g).astype(np.float32),SR,subtype='FLOAT'); json.dump(dict(g=round(1/g,5),ch=2,z=tab),open(ROOT+f'build/banks/{n}.json','w')); print(n,round(len(x)/SR,1),round(g,2))
