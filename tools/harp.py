"""harp: each string rung out, one strength (all VSCO 2 CE has)"""
from here import ROOT,VSCO
import sys; import bank,json,numpy as np,soundfile as sf,soxr
SR=48000; tab=[]; parts=[np.zeros((2400,2))]; pos=2400
for a in sorted(bank.A['Strings/Harp'],key=lambda a:a['m']):
    if a['m']<34 and 'G1' in a['f']: continue   # too faint, all noise
    y,sr=bank.load(a['f']); y=soxr.resample(y,sr,SR,quality='VHQ'); y=bank.hp(y,bank.f(a['m'])*.6); e=bank.env(y,.004); i=int(np.argmax(e>e.max()*.08)); y=y[max(0,i-int(.003*SR)):]
    e=bank.env(y,.05); pk=e.max(); nz=np.percentile(e[-int(.5*SR):],50); ln=min(len(y)/SR,6.5 if a['m']<60 else 5 if a['m']<76 else 3.2); below=np.where(e>max(pk*10**(-44/20),nz*2.2))[0][-1]; ln=min(ln,below/SR+.3); y=y[:int(ln*SR)].copy(); fo=int(min(1.2,ln*.45)*SR); y[-fo:]*=(np.cos(np.linspace(0,np.pi/2,fo))**2)[:,None]; y[:96]*=np.linspace(0,1,96)[:,None]
    y=bank.pan(y,.8,0); k=bank.env(bank.kw(y),.12).max()/np.sqrt(2); y=y*(.16/k); e=bank.env(y,.006); on=float(np.argmax(e>.6*e.max())/SR)
    m=a['m']+bank.cents_off(y,round(a['m']),0)*0
    tab.append(dict(m=round(m,3),l=0,rr=0,on=round(on,4),o=round(pos/SR,6),d=round(len(y)/SR,6))); parts+=[y,np.zeros((2400,2))]; pos+=len(y)+2400
    print(a['f'][-14:],round(a['m'],2),'len',round(ln,1),'noise dB',round(20*np.log10(nz/pk)),'on',round(on,4))
x=np.concatenate(parts); g=min(1,.89/np.abs(x).max()); sf.write(ROOT+'build/banks/hp_st.wav',(x*g).astype(np.float32),SR,subtype='FLOAT'); json.dump(dict(g=round(1/g,5),ch=2,z=tab),open(ROOT+'build/banks/hp_st.json','w')); print(len(x)/SR,g)
