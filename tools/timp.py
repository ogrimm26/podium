import sys; sys.argv=['x']
from here import ROOT
import bank,json,numpy as np,soundfile as sf
P='Percussion/'
hit={1:41.46,2:46.81,3:49.48,4:52.41,5:54.59}; roll={1:41.95,2:47.4,3:49.3,4:52.3,5:54.9}
def write(name,jobs):
    tab=[];parts=[np.zeros((2400,2))];pos=2400
    for j in jobs:
        z,y=bank.make_timp(j); z['o']=round(pos/48000,6); z['d']=round(len(y)/48000,6)
        if 'ls' in z: y=np.concatenate([y,y[int(z['ls']*48000):][:2880]*np.linspace(1,0,2880)[:,None]])
        if y.shape[1]==1:y=np.repeat(y,2,1)
        parts+=[y,np.zeros((2400,2))]; pos+=len(y)+2400; tab.append(z)
    x=np.concatenate(parts); g=min(1,.89/np.abs(x).max()); sf.write(ROOT+f'build/banks/{name}.wav',(x*g).astype(np.float32),48000,subtype='FLOAT'); json.dump(dict(g=round(1/g,5),ch=2,z=tab),open(ROOT+f'build/banks/{name}.json','w')); print(name,len(x)/48000,g)
J=[]
for l,v in ((0,1),(1,3),(2,4)):
    for d in hit:
        for rr in (1,2):
            vv=3 if (d==1 and v==4) else v; J.append(('ti_hit',dict(roll=0,len=2.6),f'{P}Timpani/Timpani{d}_Hit_v{vv}_rr{rr}_Sum.wav',hit[d],l))
write('ti_st',J)
R=[('ti_roll',dict(roll=1),f'{P}Timpani/Rolls/Timpani{d}_Roll_v{3 if l==0 else (4 if d==5 else 5)}_rr1_Sum.wav',roll[d],l) for l in (0,1) for d in roll]
write('ti_sus',R)
