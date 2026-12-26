from here import ROOT
import json,sys; import short; from order import O
for n in O+['les']:
    f=ROOT+f'dist/scores/{n}.json'; s=json.load(open(f)); s['sh']=short.make(s); json.dump(s,open(f,'w'),separators=(',',':'))
