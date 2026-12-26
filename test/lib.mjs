import {page} from './page.mjs';
export const EXTRA='window.__x={get ctlF(){return ctlF},get fingers(){return fingers},get baton(){return baton},get fx(){return fx},get mot(){return mot},get paceV(){return paceV},leave,finish,lesson,choose,options,motion,due,HAP,get piece(){return piece},store,down,up};';
export async function open(id='b7_2',{w=412,h=860,dpr=1,mode,from}={}){ const p=await page({w,h,dpr,extra:EXTRA}); const {W,X,step}=p; p.x=W.__x; p.V=[]; W.navigator.vibrate=P=>{ p.V.push([p.now(),[].concat(P)]); return true; }; if(mode) X.set.mode=mode; X.open_(X.PIECES.find(q=>q.id===id)); await new Promise(r=>setTimeout(r,700)); step(700); if(from) X.begin(from); step(200); 
  p.L=[]; p.hook=()=>{ const c=X.cond, o=c.on.land; c.on.land=(q,j,e,t,at,...z)=>{ p.L.push({q,j,e,t:p.now()}); o(q,j,e,t,at,...z); }; }; p.hook();
  /* where a good finger is at this moment: on the line exactly with the heard beat */
  p.y=(amp=150,below=14)=>{ const c=X.cond,G=c.grid,L=X.stage.lineY(); if(c.state!=='play') return L-90+(p.now()%2000<400?0:Math.min(130,(p.now()%2000-400)*.6)); const pos=c.pos-c.lat*c.now; let i=Math.max(0,c.nb-1); while(i>0&&G[i].t>pos) i--; const u=Math.max(0,Math.min(1,(pos-G[i].t)/c.len(i))); return L+below-amp*Math.pow(Math.sin(Math.PI*u),.9); };
  p.go=(ms,o={})=>{ const e=p.now()+ms; while(p.now()<e){ p.ptr('pointermove',(o.x??290)+3*Math.sin(p.now()/300),p.y(o.amp,o.below)+(o.j?o.j():0),o.id??1); p.also&&p.also(); step(o.hz===60?16:8); } };
  p.start=(o={})=>{ p.ptr('pointerdown',o.x??290,X.stage.lineY()-90,o.id??1); let g=0; while(X.cond.state!=='play'&&g++<400) p.go(8,o); };
  p.I=()=>1000*X.cond.len(X.cond.nb)/X.cond.tempoAt(X.cond.pos);
  return p; }
