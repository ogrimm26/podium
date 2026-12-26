from here import ROOT,VSCO
import soundfile as sf,numpy as np,re,sys,os,json
from multiprocessing import Pool
R=VSCO
D=['Strings/Violin Section','Strings/Viola Section','Strings/Cello Section','Strings/Solo Contrabass','Strings/Solo Violin','Strings/Harp','Brass/F Horn','Brass/Trumpet','Brass/Tenor Trombone','Brass/Tuba','Brass/OldTrombone/Sustain','Woodwinds','Percussion/Timpani']
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nom(f):
    m=re.findall(r'(?<![A-Za-z])([A-G])(#|b)?(-?\d)(?![0-9])',os.path.basename(f))
    if not m: return None
    a,b,o=m[0]; return N[a]+(b=='#')-(b=='b')+12*(int(o)+1)
def f0(x,sr,mid):
    best=None
    n=len(x); 
    if n<4096: return None
    N2=1<<18; X=np.abs(np.fft.rfft(x*np.hanning(n),N2))**.5
    c=[]
    for off in np.arange(-13,14,.05) if mid else []:
        f=440*2**((mid+off-69)/12); s=0
        for h in range(1,9):
            k=f*h/sr*N2
            if k<N2//2-2: s+=X[int(round(k))]/(h**.5)
        # penalise subharmonics: odd halves
        c.append((s,off))
    return c
def one(f):
    x,sr=sf.read(f,always_2d=True); m=x.mean(1); d=len(m)/sr
    w=max(1,int(.01*sr)); e=np.sqrt(np.convolve(m**2,np.ones(w)/w,'same'))[::w]
    pk=np.abs(x).max(); er=e.max(); 
    on=int(np.argmax(e>er*.1)); at=int(np.argmax(e>er*.7))
    a=int((on*.01+.15)*sr); b=min(len(m),a+int(1.2*sr)); seg=m[a:b]
    if len(seg)<2000: seg=m[int(on*.01*sr):][:sr//2]
    S=np.abs(np.fft.rfft(seg*np.hanning(len(seg))))**2; fr=np.fft.rfftfreq(len(seg),1/sr)
    cen=float((S*fr).sum()/(S.sum()+1e-20)); nn=nom(f); f0m=None
    if nn is not None:
        # choose octave by yin-like autocorr
        N2=1<<(int(np.ceil(np.log2(len(seg)*2)))); A=np.fft.irfft(np.abs(np.fft.rfft(seg,N2))**2)
        best=(-9,0)
        for o in (-12,0,12,24):
            for off in np.arange(-1.5,1.5,.02):
                L=sr/(440*2**((nn+o+off-69)/12)); i=int(L); 
                if i+1>=len(seg)//2: continue
                v=((1-L+i)*A[i]+(L-i)*A[i+1])/A[0]
                v-=0.004*abs(o)/12*(0 if o>=0 else 1)
                if v>best[0]+(.02 if o<best[1]-1.6 else 0): best=(v,o+off)
        f0m=round(nn+best[1],2)
    rel=float(20*np.log10(np.sqrt((seg**2).mean())+1e-9))
    corr=float(np.corrcoef(x[a:b,0],x[a:b,1])[0,1]) if x.shape[1]>1 and b-a>500 else None
    tail=float(20*np.log10(np.sqrt((m[-int(.05*sr):]**2).mean())+1e-9)); head=float(20*np.log10(np.sqrt((m[:int(.02*sr)]**2).mean())+1e-9))
    return dict(f=f[len(R):],sr=sr,ch=x.shape[1],d=round(d,2),pk=round(float(pk),3),rms=round(rel,1),cen=round(cen),on=on*10,at=at*10,nom=nn,f0=f0m,corr=corr and round(corr,2),tail=round(tail,1),head=round(head,1))
if __name__=='__main__':
    F=[os.path.join(p,q) for d in D for p,_,fs in os.walk(R+d) for q in fs if q.lower().endswith('.wav')]
    with Pool(4) as P: r=P.map(one,sorted(F),chunksize=8)
    json.dump(r,open(ROOT+'build/ana.json','w'))
    print(len(r))
