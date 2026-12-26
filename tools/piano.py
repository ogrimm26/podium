"""solo piano: Salamander Grand (Yamaha C5) by Alexander Holm, CC BY 3.0. Four strengths, a string every minor third"""
from here import ROOT,SALAMANDER
import sys; import bank,json,numpy as np,soundfile as sf
SR=48000; tab=[]; parts=[np.zeros((2400,2))]; pos=2400; PC={'C':0,'D#':3,'F#':6,'A':9}
for l,v in enumerate((3,6,9,12)):
    for o in range(1,8):
        for n,q in PC.items():
            m=q+12*(o+1)
            if not 33<=m<=90: continue
            y,sr=sf.read(SALAMANDER+f'{n}{o}v{v}.flac',always_2d=True); assert sr==SR
            y=bank.hp(y,bank.f(m)*.55); e=bank.env(y,.003); pk=e[:SR].max(); i=int(np.argmax(e>pk*.12)); y=y[max(0,i-int(.004*SR)):]
            ln=4.6 if m<48 else 4.0 if m<60 else 3.2 if m<72 else 2.4 if m<80 else 1.7; y=y[:int(ln*SR)].copy(); fo=int(ln*.4*SR); y[-fo:]*=(np.cos(np.linspace(0,np.pi/2,fo))**2)[:,None]; y[:72]*=np.linspace(0,1,72)[:,None]
            M=y.mean(1,keepdims=True); y=M+(y-M)*.75; k=bank.env(bank.kw(y),.15).max()/np.sqrt(2); y=y*(.16/k); e=bank.env(y,.004); on=float(np.argmax(e>.5*e.max())/SR)
            tab.append(dict(m=m,l=l,rr=0,on=round(on,4),o=round(pos/SR,6),d=round(len(y)/SR,6))); parts+=[y,np.zeros((2400,2))]; pos+=len(y)+2400
x=np.concatenate(parts); g=min(1,.89/np.abs(x).max()); sf.write(ROOT+'build/banks/pf_st.wav',(x*g).astype(np.float32),SR,subtype='FLOAT'); json.dump(dict(g=round(1/g,5),ch=2,z=tab),open(ROOT+'build/banks/pf_st.json','w')); print(len(x)/SR,'s',len(tab),'g',g,'on',max(t['on'] for t in tab))

# then every string is brought to a gentle stretch of .2 cent a semitone from middle C, by the pitches measured on the third layer (see the notes)
