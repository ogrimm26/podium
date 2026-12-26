#!/bin/bash
# wav banks -> Opus in WebM, 4 at a time; one json with every table
cd "$(dirname "$0")/.."; B=$PWD/build/banks; D=$PWD/dist/snd; mkdir -p $D
enc(){ n=$(basename $1 .wav); ch=$(python3 -c "import soundfile as s;print(s.info('$1').channels)"); br=$([ $ch = 2 ] && echo ${BR2:-160k} || echo ${BR1:-96k}); ffmpeg -v error -y -i $1 -c:a libopus -b:a $br -vbr on -compression_level 10 -application audio -frame_duration 20 $2/$n.webm; }
export -f enc; export BR1 BR2; ls ${@:-$B/*.wav} | xargs -P4 -I{} bash -c "enc {} $D"
python3 - <<'P'
import json,glob,os
B='build/banks/'; o={}
for f in sorted(glob.glob(B+'*.json')): 
    n=os.path.basename(f)[:-5]; j=json.load(open(f)); j['bytes']=os.path.getsize(f'dist/snd/{n}.webm')
    for z in j['z']:
        for k in ('pk','rho'): z.pop(k,None)
    o[n]=j
o['hall']={'bytes':os.path.getsize('dist/snd/hall.webm')}
json.dump(o,open('dist/snd/banks.json','w'),separators=(',',':'))
print('MB',sum(v['bytes'] for v in o.values())/1e6,{k:round(v['bytes']/1e6,2) for k,v in o.items()})
P
