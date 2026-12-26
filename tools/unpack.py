"""dist/snd -> build/banks: the page's own recordings as WAV, so that the sound tests run without the original sample sets. Needs ffmpeg."""
from here import ROOT
import json,os,subprocess
S=ROOT+'dist/snd/'; B=ROOT+'build/banks/'; os.makedirs(B,exist_ok=True); T=json.load(open(S+'banks.json'))
for n,t in T.items():
    subprocess.run(['ffmpeg','-v','error','-y','-i',S+n+'.webm','-ar','48000','-c:a','pcm_f32le',B+n+'.wav'],check=True)
    if n!='hall': json.dump(t,open(B+n+'.json','w'))
print(len(T),'recordings in build/banks')
