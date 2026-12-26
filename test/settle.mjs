/* Swell filled by taps, held at the top, then easing back to normal by itself; a hush the same; and a thumb that keeps it there */
import {open} from './lib.mjs'; const out=console.log, [,,w='412',h='860',hand='right',tag='bt',id='b7_2']=process.argv; const p=await open(id,{w:+w,h:+h,dpr:2}); const {X,x,ptr,step}=p, st=X.stage; X.set.side=hand; X.set.sideBy=1; step(60); const sx=st.px, C=()=>st.ctl(), cx=sx+(hand==='left'?.3:.7)*st.pw; const shot=f=>p.shot(`out/${tag}_${f}.png`);
shot('ready'); p.start({x:cx}); const go=ms=>p.go(ms,{x:cx}); go(4000); const tap=(X0,Y0,ms=70)=>{ ptr('pointerdown',sx+X0,Y0,5); go(ms); ptr('pointerup',sx+X0,Y0,5); go(60); }; const c=()=>X.cond, L=()=>c().sw.l.toFixed(2);
out('height for loudness, px:',st.room().toFixed(0),' pad',(st.h-st.py).toFixed(0),' soft/medium/loud at',[.3,.54,.78].map(S=>Math.round(st.room()*Math.pow(S/.9,1.2))).join('/'));
const line=async(ms,every)=>{ const a=[],t0=p.now(); while(p.now()-t0<ms){ go(every); a.push(c().sw.v.toFixed(2)+'/'+c().sw.l.toFixed(2)+(c().sw.crest?'*':'')); } return a.join(' '); };
const crest=()=>c().marks.filter(m=>m[0]==='a').map(m=>`beat ${m[1]} strength ${m[3]} crest ${m[4]}`).join(', ');
tap(C().x,C().bp); tap(C().x,C().bp); tap(C().x,C().bp); out('three taps, asked/sounding each second:',await line(26000,1000),'|',crest());
tap(C().x,C().bm); out('one −:',await line(12000,1000)); tap(C().x,C().bp); out('one +, then another on the way back:',await line(9000,1000)); tap(C().x,C().bp); out('   ',await line(5000,1000)); ptr('pointerdown',sx+C().x,C().c-C().r*c().sw.v,5); out('thumb resting on the knob:',await line(9000,1500)); ptr('pointerup',sx+C().x,C().c-C().r*c().sw.v,5); out('thumb off:',await line(9000,1500));
out('errors',p.errs.slice(0,3)); process.exit();
