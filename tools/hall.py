from here import ROOT
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,firwin2,fftconvolve
SR=48000; r=np.random.default_rng(7); T=3.0; N=int(T*SR); t=np.arange(N)/SR
bands=[(20,90,2.5),(90,180,2.45),(180,355,2.3),(355,710,2.15),(710,1400,2.0),(1400,2800,1.75),(2800,5600,1.3),(5600,11000,.85),(11000,20000,.5)]
def late():
    y=np.zeros((N,2))
    for a,b,rt in bands:
        n=r.standard_normal((N,2)); c=np.clip(1.1-np.sqrt(a*b)/500,0,.92)   # low frequencies reach both ears alike
        m=r.standard_normal(N)[:,None]; n=np.sqrt(1-c)*n+np.sqrt(c)*m
        n=sosfiltfilt(butter(3,[a,min(b,SR/2*.98)],'bandpass',fs=SR,output='sos'),n,axis=0); n/=n.std()
        y+=n*np.sqrt((b-a)/20000)*10**(-3*t/rt)[:,None]*(1.0 if a>80 else .7)*(1000/np.sqrt(a*b))**.22
    # density grows over the first 80 ms
    g=np.clip((t-.018)/.07,0,1)**1.3; return y*g[:,None]
L=late(); L/=np.sqrt((L**2).sum(0).mean())
# early reflections: shoebox 23 x 18 x 46 m, conductor's ear, source on stage
W,H,D=23,17,44; ear=np.array([W/2,2.6,14.]); src=np.array([W/2+.6,1.4,8.]); E=np.zeros((N,2)); d0=np.linalg.norm(ear-src)
for i in range(-2,3):
  for j in range(-1,3):
    for k in range(-1,2):
      s=np.array([ (2*i*W+src[0]) if 1 else 0, 2*j*H+src[1], 2*k*D+src[2]])
      for fx in (0,1):
        for fz in (0,1):
          p=s.copy(); 
          if fx: p[0]=2*i*W-src[0]
          if fz: p[2]=2*k*D-src[2]
          v=p-ear; d=np.linalg.norm(v); n=abs(i)*2+abs(j)*2+abs(k)*2+fx+fz
          if n==0 or d>45: continue
          dt=(d-d0)/343; az=v[0]/max(np.hypot(v[0],v[2]),1e-6); g=(d0/d)*.82**n
          for ch,sg in ((0,-1),(1,1)):
              m=int((dt+(-sg*az)*.00030+r.uniform(0,.0004))*SR); 
              if 0<m<N-50:
                  sp=int(4+n*6); pulse=r.standard_normal(sp)*np.hanning(sp+2)[1:-1]; pulse/=np.linalg.norm(pulse); E[m:m+sp,ch]+=pulse*g*np.sqrt((1+sg*az*.75)/1)
E=sosfiltfilt(butter(1,7500,'lowpass',fs=SR,output='sos'),E,axis=0); E*=.55/np.sqrt((E**2).sum(0).mean())
x=E+L; x*=np.clip((T-t)/.4,0,1)[:,None]; x=sosfiltfilt(butter(2,70,'highpass',fs=SR,output='sos'),x,axis=0); x/=np.sqrt((x**2).sum(0).mean())
sf.write(ROOT+'build/banks/hall.wav',x.astype(np.float32)*.5,SR,subtype='FLOAT')
# decay check
e=np.cumsum((x[::-1]**2).sum(1))[::-1]; db=10*np.log10(e/e[0]); i=np.argmax(db<-5); j=np.argmax(db<-35); print('RT60',2*(j-i)/SR,'C80',10*np.log10((x[:3840]**2).sum()/(x[3840:]**2).sum()),'peak',np.abs(x).max())
