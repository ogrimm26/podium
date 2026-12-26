"""src/ and the finished scores -> dist/, the page. Needs only Python. The recordings in dist/snd are made by tools/."""
import json,shutil,os,sys
R=os.path.dirname(os.path.abspath(__file__))+'/'; D=R+'dist/'; sys.path.insert(0,R+'tools'); from pieces import P; from order import O
L=[]
for n in O:
    s=json.load(open(D+f'scores/{n}.json')); p=P[n]
    by=[q for q in L if q['by']==p['by']]
    L.append(dict(id=n,title=p['title'],by=p['by'],years=p.get('years') or (by[0]['years'] if by else ''),blurb=p['blurb'],how=p['how'],ens=p.get('ens','Full orchestra'),marks=p['marks'],sec=round(s['end']/(p['bpm']*p['unit']/60)+2.5*len(s['ferm'])),first=p.get('first',0),note=p.get('note','')))
open(D+'pieces.js','w').write('const PIECES='+json.dumps(L,ensure_ascii=False,indent=1)+';\n')
for f in ('engine','conductor','glyphs','paint','stage','app','lesson'): shutil.copy(R+f'src/{f}.js',D+f+'.js')
h=open(R+'src/page.html').read().replace('<!--SCRIPTS-->','\n'.join(f'<script src="{f}.js"></script>' for f in ('pieces','engine','conductor','glyphs','paint','stage','lesson','app','hero')))
open(D+'index.html','w').write(h); shutil.copy(R+'src/hero.js',D+'hero.js')
print('files',sum(len(f) for _,_,f in os.walk(D)),'MB',sum(os.path.getsize(os.path.join(a,x)) for a,_,f in os.walk(D) for x in f)/1e6)
