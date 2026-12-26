"""Builds the orchestra's sample banks from VSCO 2 CE (CC0). Usage: bank.py OUTDIR [bank ...]"""
from here import ROOT,VSCO
import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import soundfile as sf,numpy as np,soxr,json,os,sys,re,zlib
from scipy.signal import lfilter,butter,sosfilt,sosfiltfilt,fftconvolve
from multiprocessing import Pool
R=VSCO; SR=48000
ANA=[a for a in json.load(open(ROOT+'build/ana.json')) if a['f0'] is not None or 'Timpani' in a['f']]
A={}
FIX={'octave':0}
for a in ANA:
    # the files count middle C as C3: true pitch is nominal+12, except harp and solo violin sustains; measured f0 gives the cents
    d=os.path.dirname(a['f']); base=a['nom']
    if base is None: continue
    o=0 if ('Harp' in d or 'Arco Vib' in d) else 12
    if d.endswith('Solo Violin/Pizz'): o=0
    m=a['f0']; cents=(m-base+.5)%1-.5 if m is not None else 0
    semis=round((m-base)%12)%12
    if abs(cents)>.45: cents=0
    if 'susLong_F#5' in a['f']: o-=1
    a['m']=base+o+cents; A.setdefault(d,[]).append(a)
def lay(f):
    m=re.search(r'_[vV](\d)',f); 
    if m: return int(m.group(1))
    m=re.search(r'_(pp|p|mf|f|ff)(?=[_.])',f); return {'pp':1,'p':1,'mf':2,'f':3,'ff':4}[m.group(1)] if m else 1
def kw(x):
    # BS.1770 style weighting at 48 kHz
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0)
    return lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0)
def env(x,win):
    m=(x**2).sum(1) if x.ndim>1 else x**2; w=np.hanning(int(win*SR)|1); w/=w.sum()
    return np.sqrt(np.maximum(fftconvolve(m,w,'same'),1e-14))
_c={}
def load(f):
    if f not in _c:
        if len(_c)>40: _c.clear()
        x,sr=sf.read(R+f,always_2d=True)
        if x.shape[1]==1: x=np.repeat(x,2,1)
        x=x[:,:2]-x[:,:2].mean(0); _c[f]=(x,sr)
    return _c[f]
def pitched(a,p,cents=0):
    x,sr=load(a['f']); r=2**((p+cents/100-a['m'])/12)
    y=soxr.resample(x,sr,SR/r if False else SR,quality='VHQ') if abs(r-1)<1e-6 else soxr.resample(x,sr*r,SR,quality='VHQ')
    return y
def hp(x,f): 
    return sosfiltfilt(butter(2,f,'highpass',fs=SR,output='sos'),x,axis=0)
def f(p): return 440*2**((p-69)/12)
def pan(x,w,pos,mono=0):
    """narrow the stereo image of a take to width w and set it at pos (-1..1), equal power"""
    m=(x[:,0]+x[:,1])/2; s=(x[:,0]-x[:,1])/2*w
    # if the two microphones disagree in phase, one alone is cleaner than their sum
    if mono:
        c=np.corrcoef(x[:SR*3,0],x[:SR*3,1])[0,1]
        if c<.25: m=x[:,0] if (x[:,0]**2).sum()>(x[:,1]**2).sum() else x[:,1]
    t=(pos+1)*np.pi/4; L=(m+s)*np.cos(t)*1.414; Rr=(m-s)*np.sin(t)*1.414
    return np.stack([L,Rr],1)
def level(x): return np.sqrt((kw(x)**2).sum(1).mean()/x.shape[1])
def sustain(y,start_db,flat):
    """trim to where the note speaks and take the slow swell out, vibrato kept"""
    e=env(y,.06); L=len(y); ref=np.percentile(e[:int(min(L,7*SR))],80)
    i=int(np.argmax(e>ref*10**(start_db/20))); i=max(0,i-int(.012*SR)); y=y[i:]
    e=env(y,flat); usable=len(y)
    late=np.where(e[int(.3*SR):]<ref*10**(-22/20))[0]
    if len(late): usable=min(usable,late[0]+int(.3*SR))
    y=y[:usable]; e=e[:usable]; g=ref/np.maximum(e,ref*10**(-14/20))
    t=np.arange(len(y))/SR; k=np.clip((t-.10)/.35,0,1); g=1+(g-1)*k
    # keep the attack from being weaker than the body by more than a little
    return y*g[:,None]/ref
def loopit(x,s,Lp,X,solo):
    """bake a crossfade so that [s,s+Lp) repeats without a seam; for one player, hunt for the length that matches best"""
    s,Lp,X=int(s*SR),int(Lp*SR),int(X*SR); best=Lp; rho=0
    if solo:
        hopm=int(min(.9*SR,Lp-1.0*SR,len(x)-s-Lp-10)); hopm=max(hopm,int(.02*SR)); a=x[s-X:s].mean(1); a=a/np.linalg.norm(a); seg=x[s-X+Lp-hopm:s+Lp+hopm].mean(1)
        num=fftconvolve(seg,a[::-1],'valid'); c=np.cumsum(np.r_[0,seg**2]); den=np.sqrt(c[X:]-c[:-X]+1e-12)[:len(num)]
        q=num/den; k=int(np.argmax(q)); rho=float(q[k]); best=Lp-hopm+k
    Lp=best; e=s+Lp; y=x[:e].copy(); assert len(x)>=e,(len(x),e); u=np.linspace(0,1,X,endpoint=False)
    a,b=np.cos(u*np.pi/2),np.sin(u*np.pi/2); n=np.sqrt(a*a+b*b+2*max(rho,0)*a*b)
    y[e-X:e]=x[e-X:e]*(a/n)[:,None]+x[s-X:s]*(b/n)[:,None]
    return y,s/SR,e/SR,rho
def rng(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def near(dirs,layer,p,n,lo=0,hi=99):
    c=[]
    for w,(d,ls) in enumerate(dirs):
        for a in A[d]:
            if lay(a['f'])==ls[layer] : c.append((abs(a['m']-p),w,a))
    c.sort(key=lambda t:t[0]); return [t[2] for t in c[:n]]
S='Strings/'
def comps(kind,layer,p):
    """which takes make up one section sound at pitch p"""
    out=[]; r=rng(kind,layer,p)
    if kind[0]=='sec':
        _,main,solo=kind; ms=near([main],layer,p,4); ms=[a for a in ms if abs(a['m']-p)<=5.2] or ms[:1]
        n=len(ms); pos=[-.45,.4,-.05,.7][:n]
        for i,a in enumerate(ms):
            w=1/(1+.22*abs(a['m']-p)); out.append((a,w,r.uniform(-5,5),pos[i],r.uniform(0,.028) if i else 0))
        if solo:
            ss=near([solo],layer,p,3 if p<84 else 4)
            far=ms and abs(ms[0]['m']-p)>4
            for i,a in enumerate(ss):
                if abs(a['m']-p)>7: continue
                out.append((a,(.8 if far else .3)/(1+.15*abs(a['m']-p)),r.uniform(-8,8),[-.7,.6,.1,-.25][i],r.uniform(.004,.034)))
    return out
def cents_off(y,p,sus):
    m=y.mean(1) if y.ndim>1 else y; s=m[int(.25*SR):][:int(1.5*SR)] if sus else m[int(.05*SR):][:int(.35*SR)]
    if len(s)<4000: return 0
    N=1<<int(np.ceil(np.log2(len(s)*2))); w=np.hanning(len(s)); A=np.fft.irfft(np.abs(np.fft.rfft(s*w,N))**2); W=np.fft.irfft(np.abs(np.fft.rfft(w,N))**2); A=A/np.maximum(W,W[0]*1e-3)
    c=np.arange(-45,45.5,1.); k=max(1,int(round(f(p)/220))); La=k*SR/(440*2**((p+c/100-69)/12)); i=La.astype(int); v=(1-La+i)*A[i]+(La-i)*A[i+1]; j=int(np.argmax(v)); return float(c[j]) if v[j]/A[0]>.8 and 0<j<len(c)-1 else 0
def retune(y,ct): return soxr.resample(y,SR*2**(-ct/1200),SR,quality='VHQ') if abs(ct)>2.5 else y
def make_sus(job):
    name,cfg,p,layer=job
    T=cfg['s']+cfg['lp']+cfg['x']+.8 ; N=int(T*SR); solo=cfg['kind'][0]=='solo'
    if not solo:
        mix=np.zeros((N,2)); tot=0
        for a,w,c,po,dl in comps(cfg['kind'],layer,p):
            y=pitched(a,p,c); y=hp(hp(y,f(p)*.62),f(p)*.62); y=sustain(y,-9 if layer else -11,.35)
            y=pan(y,.7,po); r=rng(name,p,a['f'])
            if len(y)<N:   # not long enough: carry on from inside the note
                need=N-len(y)+int(.5*SR); X=int(.5*SR); 
                while len(y)<N:
                    st=int(r.uniform(.5,max(.6,len(y)/SR-2.2))*SR); add=y[st:]; u=np.linspace(0,np.pi/2,X)[:,None]
                    y=np.concatenate([y[:-X],y[-X:]*np.cos(u)+add[:X]*np.sin(u),add[X:]])
            d=int(dl*SR); mix[d:]+=w*y[:N-d]
        e=env(mix,.2); ref=np.median(e[int(.5*SR):]); t=np.arange(N)/SR; k=np.clip((t-.12)/.3,0,1)*.88; x=mix*(np.clip(ref/np.maximum(e,1e-6),.4,2.5)**k)[:,None]
    else:
        d,ls=cfg['kind'][1]; a=near([(d,ls)],layer,p,1)[0]; y=pitched(a,p); y=retune(y,cents_off(y,p,1)); y=hp(y,f(p)*.55)
        y=sustain(y,-9,.45)
        if cfg.get('calm'):   # keep the vibrato, halve its throb
            e=env(y,.085); m_=np.median(e[int(.4*SR):]); k=np.clip((np.arange(len(y))/SR-.12)/.2,0,1)*cfg['calm']; y=y*(np.clip(m_/np.maximum(e,1e-6),.4,2.5)**k)[:,None]
        # slow heaving inside the note would come round again with every loop: most of it out, the vibrato stays
        e=env(y,.26); m_=np.median(e[int(.4*SR):]); y=y*(np.clip(m_/np.maximum(e,1e-6),.5,2)**(np.clip((np.arange(len(y))/SR-.15)/.25,0,1)*.85))[:,None]
        # speak promptly: the first tenth of a second is brought up where the player swelled into the note, and a spat start is eased
        e=env(y,.035); m_=np.median(e[int(.35*SR):int(1.2*SR)]); t=np.arange(len(y))/SR; want=m_*np.clip(t/.05,0,1)**.8; q=np.clip(want/np.maximum(e,1e-6),.62,2.4); q=np.where(t<.012,1+(q-1)*t/.012,q); w=np.clip((.42-t)/.2,0,1); q=env(np.repeat(((1+(q-1)*w))[:,None],2,1)/np.sqrt(2),.02); q[:int(.02*SR)]=np.maximum(q[:int(.02*SR)],.62); q[int(.5*SR):]=1; y=y*q[:,None]
        y=pan(y,0,0,1); x=y[:,:1]*1.0
        if cfg.get('ch',1)==2: x=y
        avail=len(x)/SR-.12;  
        lp=min(cfg['lp'],(avail-cfg['s'])-.92) if avail-cfg['s']>3.2 else avail-cfg['s']-.45; xx=min(cfg['x'],cfg['s']-.12); 
        if lp<1.2: cfg=dict(cfg,s=.6,x=.4); lp=min(cfg['lp'],avail-.6-.40); xx=.4
        cfg=dict(cfg,lp=lp,x=xx)
    if name[:2]=='cb': x=x.mean(1,keepdims=True)
    y,ls_,le,rho=loopit(x,cfg['s'],cfg['lp'],cfg['x'],solo)
    fi=int(.004*SR); y[:fi]*=np.linspace(0,1,fi)[:,None]
    g=.1/level(y[int(ls_*SR):]); y=y*g
    e=env(y,.03); on=float(np.argmax(e>.5*np.median(e[int(ls_*SR):]))/SR)
    pk=np.abs(y).max()
    return dict(m=p,l=layer,ls=ls_,le=le,on=round(on,4),rho=round(rho,3),pk=float(pk)),y
def make_short(job):
    name,cfg,p,layer,rr=job; solo=cfg['kind'][0]=='solo'; N=int(cfg['len']*SR)
    def prep(a,p,c=0):
        y=pitched(a,p,c); y=hp(y,f(p)*.5); e=env(y,.012); pk=e.max(); i=int(np.argmax(e>pk*.12)); y=y[max(0,i-int(.012*SR)):]/pk; return retune(y,cents_off(y,p,0)) if solo else y
    def pick(d,ls,n,kk):
        c=[a for a in A[d] if lay(a['f'])==ls[layer]]; c.sort(key=lambda a:(round(abs(a['m']-p),1),a['f'])); return c
    mix=np.zeros((N,2)); r=rng(name,p,layer,rr)
    if solo:
        d,ls=cfg['kind'][1]; c=pick(d,ls,1,rr); m0=c[0]['m']; same=[a for a in c if abs(a['m']-m0)<.6]
        a=same[rr%len(same)] if len(same)>rr else (c[len(same):][0] if rr and abs(c[len(same):][0]['m']-p)<5 else same[0])
        y=pan(prep(a,p),0,0,1); L=min(N,len(y)); mix[:L]+=y[:L]
    else:
        _,(d,ls),sol=cfg['kind']; c=[a for a in pick(d,ls,1,rr) if abs(a['m']-p)<=5.2][:6] or pick(d,ls,1,rr)[:2]
        c=c[rr%2::2][:3]+c[(rr+1)%2::2][:1] if len(c)>3 else c
        for i,a in enumerate(c):
            y=pan(prep(a,p,r.uniform(-5,5)),.7,[-.4,.45,0,.65][i]); dd=int((0 if i==0 else r.uniform(0,.014))*SR); L=min(N-dd,len(y)); mix[dd:dd+L]+=y[:L]/(1+.25*abs(a['m']-p))
        if sol:
            far=abs(c[0]['m']-p)>4; ds,lss=sol; cc=[a for a in A[ds] if lay(a['f'])==lss[layer]]; cc.sort(key=lambda a:(round(abs(a['m']-p),1),a['f'])); 
            for i,a in enumerate(cc[rr%2:][:3]):
                if abs(a['m']-p)>7: continue
                y=pan(prep(a,p,r.uniform(-8,8)),.4,[-.6,.55,.1][i]); dd=int(r.uniform(.002,.016)*SR); L=min(N-dd,len(y)); mix[dd:dd+L]+=y[:L]*(.7 if far else .28)
    y=mix; 
    # stop when it has died away
    e=env(y,.03); pk=e.max(); last=np.where(e>pk*10**(-46/20))[0][-1]; y=y[:min(N,last+int(.03*SR))]
    fo=int(min(.12,len(y)/SR*.3)*SR); y[-fo:]*=(np.cos(np.linspace(0,np.pi/2,fo))**2)[:,None]
    fi=int(.002*SR); y[:fi]*=np.linspace(0,1,fi)[:,None]
    k=env(kw(y),.08).max()/np.sqrt(2); y=y*(.16/k); 
    e=env(y,.012); on=float(np.argmax(e>.6*e.max())/SR)
    if (solo and cfg.get('ch',1)==1) or name[:2]=='cb': y=y[:,:1] if solo else y.mean(1,keepdims=True)
    return dict(m=p,l=layer,rr=rr,on=round(on,4),pk=float(np.abs(y).max())),y
def make_timp(job):
    name,cfg,file,m,l=job; y,sr=load(file); y=soxr.resample(y,sr,SR,quality='VHQ'); y=hp(y,38)
    if cfg['roll']:
        e=env(y,.25); ref=np.percentile(e,70); i=int(np.argmax(e>ref*.35)); y=y[i:]; e=env(y,.5); ref=np.percentile(e,60); g=ref/np.maximum(e,ref*.25); y=y*g[:,None]
        y=y[:int(8*SR)]; y,a,b,rho=loopit(y,1.2,3.2,1.0,False); fi=int(.03*SR); y[:fi]*=np.linspace(0,1,fi)[:,None]; y*=.1/level(y[int(a*SR):])
        return dict(m=m,l=l,ls=a,le=b,on=.02,pk=float(np.abs(y).max())),y
    e=env(y,.004); i=int(np.argmax(e>e.max()*.1)); y=y[max(0,i-int(.004*SR)):][:int(cfg['len']*SR)]
    fo=int(.5*SR); fo=min(fo,len(y)//2); y=y.copy(); y[-fo:]*=(np.cos(np.linspace(0,np.pi/2,fo))**2)[:,None]
    y*=.2/(env(kw(y),.08).max()/np.sqrt(2)); e=env(y,.006)
    return dict(m=m,l=l,rr=0,on=round(float(np.argmax(e>.6*e.max())/SR),4),pk=float(np.abs(y).max())),y
def rngp(a,b,st): return list(range(a,b+1,st))
sus=dict(s=.95,lp=3.0,x=.9)
VS=(S+'Violin Section/susVib',{0:1,1:2}); VA=(S+'Viola Section/susvib',{0:1,1:2}); VC=(S+'Cello Section/susvib',{0:1,1:3})
SV=(S+'Solo Violin/Arco Vib',{0:1,1:3}); CB=(S+'Solo Contrabass/SusVib',{0:1,1:3})
sp=dict(len=1.0,rr=2); pz=dict(len=1.6,rr=2)
w=dict(s=.95,lp=3.0,x=.6)
BANKS={
 'vn_sus':dict(sus,t='sus',kind=('sec',VS,SV),z=rngp(57,102,4)),
 'va_sus':dict(sus,t='sus',kind=('sec',VA,None),z=rngp(50,89,4)),
 'vc_sus':dict(sus,t='sus',kind=('sec',VC,None),z=rngp(38,80,4)),
 'cb_sus':dict(sus,t='sus',kind=('sec',CB,None),z=rngp(29,59,4)),
 'vn_trem':dict(sus,lp=2.2,t='sus',kind=('sec',(S+'Violin Section/Trem',{0:1,1:2}),(S+'Solo Violin/Trem',{0:1,1:2})),z=rngp(57,96,4)),
 'va_trem':dict(sus,lp=2.2,t='sus',kind=('sec',(S+'Viola Section/trem',{0:1,1:2}),None),z=rngp(50,86,4)),
 'vc_trem':dict(sus,lp=2.2,t='sus',kind=('sec',(S+'Cello Section/trem',{0:1,1:2}),None),z=rngp(38,74,4)),
 'cb_trem':dict(sus,lp=2.2,t='sus',kind=('sec',(S+'Solo Contrabass/Trem',{0:1,1:2}),None),z=rngp(29,56,4)),
 'vn_spic':dict(sp,t='short',kind=('sec',(S+'Violin Section/Spic',{0:1,1:2}),(S+'Solo Violin/spic',{0:1,1:2})),z=rngp(57,99,4)),
 'va_spic':dict(sp,t='short',kind=('sec',(S+'Viola Section/spic',{0:1,1:2}),None),z=rngp(50,86,4)),
 'vc_spic':dict(sp,t='short',kind=('sec',(S+'Cello Section/spic',{0:1,1:2}),None),z=rngp(38,77,4)),
 'cb_spic':dict(sp,t='short',kind=('sec',(S+'Solo Contrabass/Spic',{0:1,1:3}),None),z=rngp(29,59,4)),
 'vn_pizz':dict(pz,t='short',kind=('sec',(S+'Violin Section/Pizz',{0:1,1:2}),None),z=rngp(57,90,4)),
 'va_pizz':dict(pz,t='short',kind=('sec',(S+'Viola Section/pizz',{0:1,1:2}),None),z=rngp(50,83,4)),
 'vc_pizz':dict(pz,t='short',kind=('sec',(S+'Cello Section/pizzT',{0:1,1:2}),None),z=rngp(38,74,4)),
 'cb_pizz':dict(pz,t='short',kind=('sec',(S+'Solo Contrabass/Pizz',{0:1,1:1}),None),z=rngp(29,56,4)),
 'fl_sus':dict(w,calm=.3,t='sus',kind=('solo',('Woodwinds/Flute/mix',{0:1,1:3})),z=[60,64,69,72,76,81,84,88,93,96]),
 'ob_sus':dict(w,calm=.55,t='sus',kind=('solo',('Woodwinds/Oboe/Vib',{0:1,1:3})),z=[58,62,65,70,74,77,82,86,89]),
 'cl_sus':dict(w,t='sus',kind=('solo',('Woodwinds/Clarinet/susLong',{0:1,1:2,2:3})),z=[50,53,58,62,65,70,74,77,82,86,89]),
 'bn_sus':dict(w,t='sus',kind=('solo',('Woodwinds/Bassoon/mix',{0:1,1:2})),z=[34,38,41,45,48,55,57,60,64,67,72]),
 'hn_sus':dict(w,t='sus',kind=('solo',('Brass/F Horn/sus',{0:1,1:2,2:3})),z=[36,39,43,46,50,53,57,60,64,67,70,74,77]),
 'tp_sus':dict(w,calm=.4,t='sus',kind=('solo',('Brass/Trumpet/sus',{0:1,1:3})),z=[53,57,60,63,67,70,74,77,81,84]),
 'tb_sus':dict(w,t='sus',kind=('solo',('Brass/Tenor Trombone/sus',{0:1,1:2,2:3})),z=[34,39,41,46,50,53,57,60,63,65,69]),
 'tu_sus':dict(w,t='sus',kind=('solo',('Brass/Tuba/sus',{0:1,1:2,2:3})),z=[29,34,39,41,46,50,53,58]),
 'pc_sus':dict(w,calm=.5,t='sus',kind=('solo',('Woodwinds/Piccolo/Sus',{0:1,1:1})),z=[79,84,90,96,103]),
 'fl_st':dict(len=.7,rr=2,t='short',kind=('solo',('Woodwinds/Flute/stac',{0:1,1:3})),z=[63,69,72,76,81,84,88,93,96]),
 'ob_st':dict(len=.7,rr=2,t='short',kind=('solo',('Woodwinds/Oboe/Stacc',{0:1,1:3})),z=[58,62,65,70,74,77,82,86,89]),
 'cl_st':dict(len=.7,rr=2,t='short',kind=('solo',('Woodwinds/Clarinet/stac',{0:1,1:2})),z=[50,53,58,62,66,70,74,77,82,86,89]),
 'bn_st':dict(len=.7,rr=2,t='short',kind=('solo',('Woodwinds/Bassoon/stac',{0:1,1:2})),z=[34,38,41,45,48,52,57,60,64,67,72]),
 'hn_st':dict(len=.9,rr=2,t='short',kind=('solo',('Brass/F Horn/stac',{0:1,1:2,2:3})),z=[36,39,43,46,50,53,57,60,65,70,74,77]),
 'tp_st':dict(len=.8,rr=2,t='short',kind=('solo',('Brass/Trumpet/stac',{0:1,1:3})),z=[53,57,60,63,67,70,74,77,81,84]),
 'tb_st':dict(len=.8,rr=2,t='short',kind=('solo',('Brass/Tenor Trombone/stac',{0:1,1:2,2:4})),z=[34,41,46,49,53,58,62,65]),
 'tu_st':dict(len=.8,rr=1,t='short',kind=('solo',('Brass/Tuba/stac',{0:1,1:2})),z=[34,39,41,46,50,53,58]),
}
# blends of two folders: flute = plain tone when soft, vibrato when loud; bassoon = whichever is nearer
A['Woodwinds/Flute/mix']=[dict(a,f=a['f']) for a in A['Woodwinds/Flute/susNV'] if lay(a['f'])==1]+[dict(a,L3=1) for a in A['Woodwinds/Flute/susvib']]
A['Woodwinds/Bassoon/mix']=A['Woodwinds/Bassoon/vib']+A['Woodwinds/Bassoon/sus']
_lay=lay
if 1:
    vib={a['f'] for a in A['Woodwinds/Flute/susvib']}
    def lay(f): return 3 if f in vib else _lay(f)
TIMP={1:None}
def run(name,out):
    c=BANKS[name]
    if c['t']=='sus': jobs=[(name,c,p,l) for l in sorted(c['kind'][1][1]) for p in c['z']]; fn=make_sus
    elif c['t']=='short': jobs=[(name,c,p,l,r) for l in sorted(c['kind'][1][1]) for p in c['z'] for r in range(c['rr'])]; fn=make_short
    else: jobs=[(name,c,ff,m,l) for ff,m,l in c['files']]; fn=make_timp
    tab=[]; parts=[]; pos=int(.05*SR)
    parts.append(np.zeros((pos,1)))
    for j in jobs:
        z,y=fn(j); ch=y.shape[1]; z['o']=round(pos/SR,6); z['d']=round(len(y)/SR,6)
        if 'ls' in z: z['ls']=round(z['ls'],6); z['le']=round(z['le'],6)
        # after a loop, a little more of the loop, so the encoder never sees an edge there
        if 'ls' in z:
            a=int(round(z['ls']*SR)); y=np.concatenate([y,y[a:a+int(.06*SR)]*np.linspace(1,0,int(.06*SR))[:,None]])
        gap=np.zeros((int(.05*SR),ch)); parts+= [y,gap]; pos+=len(y)+len(gap); tab.append(z)
    ch=max(p.shape[1] for p in parts); parts=[p if p.shape[1]==ch else np.repeat(p,ch,1) for p in parts]; x=np.concatenate(parts)
    pk=np.abs(x).max(); g=min(1,.89/pk); x=x*g
    sf.write(f'{out}/{name}.wav',x.astype(np.float32),SR,subtype='FLOAT')
    json.dump(dict(g=round(1/g,5),ch=ch,z=tab),open(f'{out}/{name}.json','w'))
    return name,round(len(x)/SR,1),ch,round(float(20*np.log10(g)),1),[z['rho'] for z in tab if z.get('rho')]
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); names=sys.argv[2:] or list(BANKS)
    with Pool(4) as P:
        for r in P.imap_unordered(run2:=__import__('functools').partial(run,out=out),names): print(r[0],r[1],'s ch',r[2],'gain dB',r[3],'loop match min/med',(min(r[4]),sorted(r[4])[len(r[4])//2]) if r[4] else '')
