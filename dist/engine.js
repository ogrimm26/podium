/* The orchestra: recorded players (VSCO 2 CE, CC0), layered soft to loud, driven note by note from a score.
   Positions are in quarter notes ("beats" of the score file); the conductor decides how fast they pass. */
const FL={stac:1,leg:2,pizz:4,trem:8,trill:16,ferm:32,acc:64,ten:128,gr:256,marc:512};
const DRUM={ti:1,tr:1,cy:1,bd:1,tt:1,hp:1,pf:1}, STR={v1:1,v2:1,va:1,vc:1,cb:1};
/* id: name, banks, pan (-1 left..1 right as the conductor sees it), depth 0..1, trim dB, zone shift, mirrored */
const SEATS={
 v1:{nm:'First violins',b:'vn',pan:-.62,z:.12,db:.8,n:12}, v2:{nm:'Second violins',b:'vn',pan:-.26,z:.2,db:-2,shift:2.2,mir:1,n:10},
 va:{nm:'Violas',b:'va',pan:.24,z:.2,db:-1.5,n:8}, vc:{nm:'Cellos',b:'vc',pan:.58,z:.12,db:-.5,n:8}, cb:{nm:'Double basses',b:'cb',pan:.8,z:.32,db:.3,n:5},
 fl:{nm:'Flutes',b:'fl',pan:-.16,z:.5,db:-2.5,n:2}, pc:{nm:'Piccolo',b:'pc',pan:-.26,z:.52,db:-7,n:1}, ob:{nm:'Oboes',b:'ob',pan:.14,z:.5,db:-2.5,n:2},
 ca:{nm:'Cor anglais',b:'ob',pan:.24,z:.44,db:1,shift:5,n:1},
 cl:{nm:'Clarinets',b:'cl',pan:-.18,z:.6,db:-2.8,n:2}, bn:{nm:'Bassoons',b:'bn',pan:.16,z:.6,db:-2.8,n:2},
 hn:{nm:'Horns',b:'hn',pan:-.45,z:.75,db:-.8,n:4}, tp:{nm:'Trumpets',b:'tp',pan:.3,z:.8,db:-.5,n:2}, tb:{nm:'Trombones',b:'tb',pan:.5,z:.82,db:-1,n:3}, tu:{nm:'Tuba',b:'tu',pan:.62,z:.82,db:-5,n:1},
 ti:{nm:'Timpani',b:'ti',pan:.02,z:.92,db:-2.5,n:1}, tr:{nm:'Triangle',b:'tr',pan:.1,z:.92,db:-12,n:1}, cy:{nm:'Cymbals',b:'cy',pan:-.1,z:.92,db:-5,n:1}, bd:{nm:'Bass drum',b:'bd',pan:-.16,z:.92,db:-5,n:1}, tt:{nm:'Tam-tam',b:'tt',pan:-.2,z:.95,db:-8,n:1}, hp:{nm:'Harp',b:'hp',pan:-.62,z:.34,db:-7.5,n:1},
 pf:{nm:'Piano',b:'pf',pan:-.08,z:.06,db:2.6,n:1}};
const clamp=(x,a,b)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t, dbg=d=>Math.pow(10,d/20);
/* level 0..1 (ppp..fff) to dB; squeeze<1 narrows the range for a phone's own speaker */
const levelDb=(x,q)=>x>1?(x-1)*20:(-27*Math.pow(1-x,1.25))*q;
class Bank{
  constructor(buf,meta){ this.buf=buf; this.g=meta.g; this.layers=[]; this.loops=meta.z.some(z=>z.ls!==undefined);
    for(const z of meta.z){ const L=(this.layers[z.l]=this.layers[z.l]||[]); let c=L.find(c=>c.m===z.m); if(!c) L.push(c={m:z.m,rr:[]}); c.rr.push(z); }
    this.layers=this.layers.filter(Boolean); for(const L of this.layers) L.sort((a,b)=>a.m-b.m); }
  zone(l,p,shift,rr,alt){ const L=this.layers[Math.min(l,this.layers.length-1)]; let b=L[0],bd=1e9,b2=L[0],b2d=1e9; for(const c of L){ const d=Math.abs(c.m-(p+shift)); if(d<bd){ b2=b; b2d=bd; bd=d; b=c; } else if(d<b2d){ b2d=d; b2=c; } } if(alt&&b2d<(alt===2?3.2:8)) b=b2; return b.rr[rr%b.rr.length]; }
}
class Orchestra{
  constructor(ctx,hall,opt={}){ this.ctx=ctx; this.banks={}; this.parts={}; this.live=new Set(); this.cap=opt.cap||130; this.squeeze=opt.squeeze||1; this.lite=!!opt.lite; this.mutes=opt.mutes; this.n=0;
    this.out=ctx.createGain(); this.out.gain.value=opt.volume??1;
    const sh=ctx.createWaveShaper(), N=4097, c=new Float32Array(N), k=.72; for(let i=0;i<N;i++){ const x=(i/(N-1)*2-1)*2, a=Math.abs(x); c[i]=(a<k?x:Math.sign(x)*(k+(1-k)*Math.tanh((a-k)/(1-k))))*.985; } sh.curve=c;
    const half=this.half=ctx.createGain(); half.gain.value=.5; this.master=ctx.createGain(); this.master.gain.value=.5;
    const air=ctx.createBiquadFilter(); air.type='highshelf'; air.frequency.value=3600; air.gain.value=-2.6; air.connect(half); this.air=air; const deep=ctx.createBiquadFilter(); deep.type='lowshelf'; deep.frequency.value=115; deep.gain.value=2.2; air.disconnect(); air.connect(deep); deep.connect(half); this.phone(!!opt.phone); const body=this.body=ctx.createGain(); body.gain.value=1; const wave=this.crest=ctx.createGain(); wave.gain.value=1; half.connect(wave); wave.connect(body); body.connect(sh); sh.connect(this.out); this.out.connect(opt.dest||ctx.destination);
    this.wet=ctx.createGain(); this.wet.gain.value=1; this.conv=ctx.createConvolver(); this.conv.normalize=false; if(hall) this.conv.buffer=hall; this.wet.connect(this.conv); const wg=this.wetGain=ctx.createGain(); wg.gain.value=opt.wet??1.05; this.conv.connect(wg); wg.connect(this.master);
  }
  /* a phone's own speaker: whispers brought up, crashes held, and the basses' overtones added where so small a speaker has no bottom */
  phone(on){ const c=this.ctx; this.master.disconnect(); this.small=on; this.squeeze=on?.8:1; this.master.gain.value=.5; if(!on){ this.master.connect(this.air); return; }
    if(!this.ph){ const K=c.createDynamicsCompressor(); K.threshold.value=-28; K.knee.value=14; K.ratio.value=2.3; K.attack.value=.014; K.release.value=.38; const hp=c.createBiquadFilter(); hp.type='highpass'; hp.frequency.value=85; hp.Q.value=.6; const lo=c.createBiquadFilter(); lo.type='lowpass'; lo.frequency.value=170; const ab=c.createWaveShaper(), A=new Float32Array(2049); for(let i=0;i<2049;i++) A[i]=Math.abs(i/1024-1); ab.curve=A; const up=c.createBiquadFilter(); up.type='highpass'; up.frequency.value=150; const g=c.createGain(); g.gain.value=.55; lo.connect(ab); ab.connect(up); up.connect(g); g.connect(K); hp.connect(K); K.connect(this.air); this.ph={hp,lo}; }
    this.master.connect(this.ph.hp); this.master.connect(this.ph.lo); }
  /* a swell, carried past the compressor that a small speaker needs, or it would be ironed flat there */
  lean(l,page){ const x=this.small?(l>0?4.2*l*(1-.8*page):3.6*l):(l>0?.8*l-2.4*l*clamp((page-.6)/.25,0,1):0); if(Math.abs(x-(this.lx||0))<.04&&(x!==0||this.lx===0)) return; this.lx=x; this.body.gain.setTargetAtTime(dbg(x),this.ctx.currentTime,.05); }
  /* it breaks: a lift that everybody hears, and a long fall */
  crash(p,page,t){ const g=this.crest.gain, n=Math.max(this.ctx.currentTime,t||0), x=(this.small?3.4:1.8)*p*(1-.55*page); g.setTargetAtTime(dbg(x),n,.012); g.setTargetAtTime(1,n+.09,.30); }
  /* the moment a landing and the beat meet: everybody opens for an instant */
  bloom(v,t){ const p=this.half.gain, n=Math.max(this.ctx.currentTime,t||0); p.setTargetAtTime(.5*dbg(1.5*v),n,.014); p.setTargetAtTime(.5,n+.07,.16); }
  /* how much heart is in it: with a hand that is with them the hall opens up and the top shines; left alone they play plainly. Never a word about time. tilt: dark or bright, for a hand that shapes */
  spirit(g,tilt=0,sw=0,page=.5){ const t=this.ctx.currentTime, set=(p,v)=>p.setTargetAtTime(v,t,.22); if(g===null){ g=.5; } set(this.master.gain,.5*dbg(-1.4+1.8*g)); set(this.wetGain.gain,1.05*(.84+.34*g)*(1+.16*Math.max(0,sw)*page)); set(this.air.gain,-3.9+2.6*g+4.5*tilt+3*Math.max(0,sw)*clamp((page-.55)/.35,0,1)); }
  seat(id){ const c=this.ctx,S=SEATS[id]; if(this.parts[id]) return this.parts[id];
    const p={id,S,lv:.3,cur:.3,off:0,layers:[],rr:0,last:null,held:[],act:0};
    p.in=c.createGain(); p.tone=c.createBiquadFilter(); p.tone.type='highshelf'; p.tone.frequency.value=2600; p.tone.gain.value=0; for(const k of ['gain','frequency','Q','detune']) try{ p.tone[k].automationRate='k-rate'; }catch(e){} /* a filter that is worked out afresh for every sample costs a phone dearly */
    p.gain=c.createGain(); p.gain.gain.value=dbg(S.db+levelDb(.3,this.squeeze)); p.in.connect(p.tone); p.tone.connect(p.gain); let o=p.gain;
    if(S.mir){ const sp=c.createChannelSplitter(2), mg=c.createChannelMerger(2); p.gain.channelCount=2; p.gain.channelCountMode='explicit'; o.connect(sp); sp.connect(mg,0,1); sp.connect(mg,1,0); o=mg; }
    if(this.mutes&&this.mutes.includes(id)){ const m=c.createBiquadFilter(), k=c.createBiquadFilter(); m.type='highshelf'; m.frequency.value=1500; m.gain.value=-9; k.type='peaking'; k.frequency.value=1050; k.Q.value=.9; k.gain.value=2.5; o.connect(m); m.connect(k); o=k; } const pan=c.createStereoPanner(); pan.pan.value=S.pan*.82; o.connect(pan); const dry=c.createGain(); dry.gain.value=1-.42*S.z; pan.connect(dry); dry.connect(this.master);
    const send=c.createGain(); send.gain.value=.55+.55*S.z; const pre=c.createDelay(.1); pre.delayTime.value=.004+.016*S.z; pan.connect(pre); pre.connect(send); send.connect(this.wet);
    for(let i=0;i<3;i++){ const g=c.createGain(); g.gain.value=0; g.connect(p.in); p.layers.push(g); }
    p.flat=c.createGain(); p.flat.connect(p.in); this.parts[id]=p; this.setLevel(p,.3,c.currentTime,0); return p; }
  mix(x,n){ if(n<2) return [1,0,0]; const y=clamp((x-.12)/.76,0,1)*(n-1), i=Math.min(n-2,Math.floor(y)), f=y-i, w=[0,0,0]; w[i]=Math.cos(f*Math.PI/2); w[i+1]=Math.sin(f*Math.PI/2); return w; }
  /* where a section stands between its softest and loudest playing, moved continuously under held notes */
  setLevel(p,x,t,tau=.045){ x=clamp(x,.02,1.12); p.cur=x; const q=this.squeeze, n=(this.banks[p.S.b+'_sus']||{layers:[1,1]}).layers.length, set=(a,v)=>tau?a.setTargetAtTime(v,t,tau):(a.value=v); let w=this.mix(x,n);
    if(!STR[p.id]){ const y=clamp((x-.12)/.76,0,1)*(n-1); if(p.dom===undefined||p.dom>n-1||Math.abs(y-p.dom)>.62) p.dom=Math.round(y); set(p.gain.gain,dbg(p.S.db+(p.trim||0)+levelDb(x,q))); const home=n>1?.2+.62*p.dom/(n-1):.55; set(p.tone.gain,clamp((x-home)*13,-5,5)); if(!p.w) for(let i=0;i<3;i++) p.layers[i].gain.value=1; p.w=[0,0,0]; p.w[p.dom]=1; return; }
    set(p.gain.gain,dbg(p.S.db+(p.trim||0)+levelDb(x,q))); set(p.tone.gain,lerp(-3.5,2.2,x)); for(let i=0;i<3;i++) set(p.layers[i].gain,w[i]); p.w=w; }
  src(b,z,p,t,off,cents){ const s=this.ctx.createBufferSource(); s.buffer=b.buf; const r=Math.pow(2,(p-z.m+cents/100)/12); s.playbackRate.value=r; if(z.ls!==undefined){ s.loop=true; s.loopStart=z.o+z.ls; s.loopEnd=z.o+z.le; s.start(t,z.o+off); } else s.start(t,z.o+off,Math.max(.02,z.d-off)); this.n++; s.onended=()=>{ this.n--; s.disconnect(); if(s.out) s.out.disconnect(); }; return s; }
  pick(P,n){ if(STR[P.id]) return this.mix(P.cur,n); const w=[0,0,0]; w[Math.min(P.dom||0,n-1)]=1; return w; }
  /* one note begins. o: {p,f,sec: expected length, from: previous pitch if slurred, vel: extra dB, up: trill step, bite} -> a handle to end it with */
  on(id,t,o){ const P=this.parts[id]||this.seat(id), S=P.S, c=this.ctx, p=o.p, f=o.f, h={id,p,t,nodes:[],P,o,gains:[]}, J=o.jit===undefined?1:o.jit; const str=!!STR[id], R=Math.random; t+=J*(R()+R()-1)*(str?.007:.009); t=Math.max(t,c.currentTime+.002); const cents=(R()-.5)*(str?4:6), vel0=(o.vel||0)+(R()-.5)*1.1;
    if(!STR[id]&&!DRUM[id]) for(const k of this.live) if(k.id===id&&k.p===p&&!k.off){ h.alt=1; h.under=1; break; } /* two players on one note must not be the same recording, and one leads */
    if(!STR[id]&&!DRUM[id]){ P.rep=P.lp===p&&t-P.lt<1.6?(P.rep+1)%4:0; P.lp=p; P.lt=t; if(!h.alt&&(P.rep===1||P.rep===2)) h.alt=2; } /* nor may a note said again be the same take */ P.last=h; P.act=1; const vel=vel0-(h.under?6:0); const B=n=>this.banks[S.b+'_'+n], sus=B('sus'), sh0=str?((f&FL.pizz)?B('pizz'):B('spic')):B('st'), bite=o.bite===undefined?.5:o.bite;
    if(DRUM[id]){ if((f&(FL.trill|FL.trem))&&B('sus')){ this.hold(h,B('sus'),t,p,f,vel,cents,{att:.03}); } else this.short(h,sh0,t,p,vel+((f&(FL.acc|FL.marc))?2.5:0),0,P.rr++); return h; }
    if(f&FL.pizz){ this.short(h,sh0,t,p,vel+2+((f&FL.acc)?2:0),cents,P.rr++); return h; }
    const slur=o.from!==undefined&&o.from!==p, acc=(f&(FL.acc|FL.marc))?1:0;
    const brief=!slur&&!(f&FL.leg)&&((f&FL.stac)&&(o.ps??o.sec)<.5||(o.ps??o.sec)<(str?.17:.15));
    if(brief&&sh0){ this.short(h,sh0,t,p,vel+acc*3+(str?0:-.5),cents,P.rr++,o.sec); if(!(f&FL.stac)||o.sec<.3) return h; vel; h.brief=1; return h; }
    const bank=(f&FL.trem)&&B('trem')||sus; if(!bank) return h;
    if((f&FL.trill)&&o.up&&!(f&FL.trem)){ this.trill(h,sus,t,p,o,vel,cents); return h; }
    /* a fresh bow or tongue: a real short note underneath gives the start its edge */
    const edge=!slur&&sh0&&!(f&FL.trem);
    if(edge&&str&&!(this.lite&&o.sec<.4&&!acc)){ const e=-13+bite*9+acc*6.5+(f&FL.ten?-3:0)-(o.sec>1.2&&!acc?3:0); if(this.n<this.cap) this.short(h,sh0,t,p,vel+e,cents,P.rr++,.3,1); }
    else if(edge&&acc&&this.n<this.cap) this.short(h,sh0,t,p,vel-5,cents,P.rr++,.3,1);
    this.hold(h,bank,t,p,f,vel+acc*(str?1.5:2.5),cents,{slur,from:o.from,att:slur?(str?.055:.035):(str?lerp(.07,.03,bite):.014),acc});
    return h; }
  short(h,b,t,p,vel,cents,rr,sec,one){ if(!b) return; const P=h.P,S=P.S,n=b.layers.length,w=this.mix(clamp(P.cur+vel*.012,0,1),n), c=this.ctx;
    if((one||h.id==='pf'||(!STR[h.id]&&!DRUM[h.id])||this.n>this.cap*.6)&&n>1){ /* the nearer take alone will do */ let k=0; for(let l=1;l<n;l++) if(w[l]>w[k]) k=l; for(let l=0;l<n;l++) w[l]=l===k?1:0; }
    for(let l=0;l<n;l++){ if(w[l]<.16) continue; const z=b.zone(l,p,S.shift||0,rr,h.alt), pre=Math.min(z.on,.05), g=c.createGain(); const r=Math.pow(2,(p-z.m)/12), at=Math.max(c.currentTime+.001,t-pre/r); const v=w[l]*dbg(vel)*b.g; if(z.on>pre+.002){ g.gain.setValueAtTime(0,at); g.gain.linearRampToValueAtTime(v,at+.012); } else g.gain.setValueAtTime(v,at);
      let cut=0; if(!DRUM[h.id]&&!(h.o.f&FL.pizz)){ /* what rings on after a short note is the hall's business: let the recording go as soon as it is only tail */ const e=one?t+.13:sec!==undefined&&sec<.24?t+Math.max(.07,sec*1.05):t+(this.lite?.2:.3), u=one||sec<.24?.05:.08; g.gain.setTargetAtTime(0,e,u); cut=e+u*5; }
      const s=this.src(b,z,p,at,z.on-pre,cents); if(cut&&cut<at+(z.d-z.on+pre)/r-.01) s.stop(cut); s.connect(g); s.out=g; g.connect(P.flat); h.nodes.push(s); (h.gs=h.gs||[]).push(g); } }
  layer(h,b,l,t,off,att,v,cents,glide,z){ const c=this.ctx, g=c.createGain(); z=z||b.zone(l,h.p,h.P.S.shift||0,0,h.alt); g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(v,t+att); const s=this.src(b,z,h.p,t,off,cents);
    if(glide){ const r=s.playbackRate.value; s.playbackRate.setValueAtTime(r*Math.pow(2,glide/1200),t); s.playbackRate.linearRampToValueAtTime(r,t+.055); }
    s.connect(g); s.out=g; g.connect(h.P.layers[l]); h.nodes.push(s); h.gains.push({g,l,s,v}); }
  hold(h,b,t,p,f,vel,cents,k){ const P=h.P,S=P.S,n=b.layers.length,w=this.pick(P,n), v=dbg(vel)*b.g; h.b=b; h.v=v; h.cents=cents; h.att=k.att; h.have=0; h.tOn=t;
    const dir=k.slur?Math.sign(p-k.from):0, glide=k.slur&&STR[h.id]?-dir*Math.min(38,14+Math.abs(p-k.from)*4):0;
    for(let l=0;l<n;l++){ if(this.lite?w[l]<Math.max(...w)-1e-6||l&&w[l]===w[l-1]:w[l]<(this.n>this.cap*.7?.4:h.o.sec<.6?.2:.03)) continue; const z=b.zone(l,p,S.shift||0,0,h.alt); let off,at=t;
      if(k.slur) off=lerp(z.on+.09,Math.max(z.on+.12,z.ls*.8),Math.random()); else { const lead=Math.min(z.on,.04); off=z.on-lead; at=Math.max(this.ctx.currentTime+.001,t-lead); }
      this.layer(h,b,l,at,off,k.att,v,cents,glide,z); h.have|=1<<l; }
    if(k.acc){ /* an accent blooms and settles */ for(const x of h.gains){ x.g.gain.setTargetAtTime(v*.72,t+.12,.16); } }
    else if(h.o.sec>1.1&&!(f&FL.trem)){ /* a long note opens a little after it begins */ const T=Math.min(1.4,h.o.sec*.32); for(const x of h.gains){ x.g.gain.linearRampToValueAtTime(v*.86,t+k.att+.02); x.g.gain.setTargetAtTime(v*1.08,t+k.att+.04,T); } }
    this.live.add(h); }
  trill(h,b,t,p,o,vel,cents){ /* two slurred neighbours, alternating */ const step=.072+.012*Math.random(), n=Math.min(400,Math.max(2,Math.round(o.sec*1.02/step))); h.tr={b,step,next:t,k:0,n,vel,cents,up:o.up,cur:null}; h.tOn=t; this.live.add(h); this.trillStep(h,this.ctx.currentTime+.12); }
  trillStep(h,until){ const T=h.tr; while(T&&T.next<until&&!h.off){ const q={id:h.id,p:h.p+(T.k%2?T.up:0),t:T.next,nodes:[],P:h.P,o:h.o,gains:[]}; const w=this.pick(h.P,T.b.layers.length); for(let l=0;l<T.b.layers.length;l++){ if(w[l]<.2) continue; const z=T.b.zone(l,q.p,h.P.S.shift||0,0); this.layer(q,T.b,l,T.next,T.k?z.on+.1+Math.random()*.3:Math.max(0,z.on-.02),T.k?.018:.03,dbg(T.vel)*T.b.g,T.cents,0,z); }
      if(T.cur) this.release(T.cur,T.next+.004,.014); T.cur=q; T.next+=T.step*(T.k<3?1.25-.08*T.k:1)*(.94+.12*Math.random()); T.k++; } }
  release(h,t,tau){ for(const x of h.gains){ const u=Math.max(t,(h.t||0)+.001); if(h.att!==undefined) x.g.gain.cancelScheduledValues(u); /* a bloom still to come must not wake a note that has ended */ x.g.gain.setTargetAtTime(0,u,tau); x.s.stop(t+tau*5.5); } if(h.old){ for(const x of h.old){ x.g.gain.setTargetAtTime(0,Math.max(t,h.t+.001),tau); try{ x.s.stop(t+tau*5.5); }catch(e){} } h.old=null; } }
  /* the note ends at t. legato: the next note takes over, so let go quickly and quietly underneath it */
  off(h,t,legato){ if(h.off) return; h.off=1; this.live.delete(h); if(h.id==='pf'){ /* the damper falls: later under a slur, never on the top strings, which have none */ if(h.p>90||!h.gs) return; const e=Math.max(t+(h.o.f&FL.leg?.07:.015),h.t+.09), u=h.p<48?.085:h.p<65?.06:.045; h.gs.forEach((g,i)=>{ g.gain.setTargetAtTime(0,e,u); try{ h.nodes[i].stop(e+u*7); }catch(x){} }); return; } if(h.tr){ if(h.tr.cur) this.release(h.tr.cur,t,.05); return; } const str=STR[h.id], tau=legato?(str?.045:.03):(h.id==='ti'?.12:str?.075:.05); t=Math.max(t,(h.tOn||0)+(h.att||0)+.012); this.release(h,t,tau); }
  /* called often: keeps held notes in step with the hand (a layer that was silent at the start may be needed now) */
  tick(){ const now=this.ctx.currentTime; for(const h of this.live){ if(h.tr){ this.trillStep(h,now+.12); continue; } if(now<h.tOn+.1) continue; const w=h.P.w; if(!STR[h.id]){ /* a wind player who swells changes colour once, quickly */ const l=Math.min(h.P.dom,h.b.layers.length-1); if(h.gains.length&&h.gains[h.gains.length-1].l!==l&&h.o.sec>.5){ const old=h.gains; h.gains=[]; const z=h.b.zone(l,h.p,h.P.S.shift||0,0,h.alt); this.layer(h,h.b,l,now+.005,lerp(z.on+.15,z.ls*.9,Math.random()),.2,h.v,h.cents,0,z); for(const x of old){ x.g.gain.setTargetAtTime(0,now+.02,.07); x.s.stop(now+.5); } } continue; }
      if(h.rn===undefined) h.rn=h.tOn+2.1+Math.random()*1.3; else if(now>h.rn&&!h.off&&!this.lite&&this.n<this.cap*.72&&h.gains.length){ /* a long note: some desks change bow, so no stretch of the recording comes round again */ h.rn=now+2+Math.random()*1.5; const old=h.gains; h.gains=[]; h.sw=(h.sw||0)^1; let k=0; for(let l=0;l<h.b.layers.length;l++) if(w[l]>.08){ const z=h.b.zone(l,h.p,h.P.S.shift||0,0,h.sw); this.layer(h,h.b,l,now+.005,lerp(z.on+.2,z.le-.3,Math.random()),.75,h.v*1.06,h.cents+(Math.random()-.5)*5,0,z); k|=1<<l; } h.have=k; for(const x of old){ x.g.gain.setTargetAtTime(0,now+.28,.3); x.s.stop(now+2.4); } h.old=old; }
      for(let l=0;l<h.b.layers.length;l++) if(w[l]>(this.lite?.78:this.n>this.cap*.7?.5:.08)&&!(h.have&(1<<l))){ h.have|=1<<l; const z=h.b.zone(l,h.p,h.P.S.shift||0,0,h.alt); this.layer(h,h.b,l,now+.005,lerp(z.on+.15,z.ls*.9,Math.random()),.18,h.v,h.cents,0,z); } } }
  hush(tau=.12){ const t=this.ctx.currentTime; for(const h of [...this.live]) this.off(h,t,0); }
}
/* Plays a score at a position that somebody else moves. */
class Player{
  constructor(orch,score){ this.o=orch; this.s=score; this.reset(0); this.parts=score.parts.map(p=>{ const q=orch.seat(p.id); const N=p.n.map(a=>({t:a[0],d:a[1],p:a[2],f:a[3],up:a[4]})); /* who follows whom under a slur */ const by=new Map(); let prev=[]; let i=0;
      while(i<N.length){ let j=i; while(j<N.length&&Math.abs(N[j].t-N[i].t)<1e-4) j++; const g=N.slice(i,j); for(const n of g){ const c=prev.filter(m=>(m.f&FL.leg)&&Math.abs(m.t+m.d-n.t)<.03&&!m.nx); if(c.length){ let b=c[0]; for(const m of c) if(Math.abs(m.p-n.p)<Math.abs(b.p-n.p)) b=m; b.nx=n; n.pv=b; } } prev=prev.filter(m=>m.t+m.d>N[i].t+.05).concat(g); i=j; }
      /* a single line in a pair of winds, when loud, is played by both */
      let k=0; for(let a=0;a<N.length;a++){ const n=N[a]; let alone=true; for(let b=Math.max(0,a-6);b<Math.min(N.length,a+7);b++) if(b!==a&&N[b].t<n.t+n.d-.01&&N[b].t+N[b].d>n.t+.01){ alone=false; break; } n.solo=alone; }
      this.phrase(p.id,N,score,p.nm); this.yieldTo(p,N,score); return {id:p.id,seat:q,n:N,dyn:p.dyn,i:0,di:0,on:[],rest:0}; }); }
  /* when a wind player has the tune in a quiet place, it comes forward and the long notes under it give way, as they would in any good orchestra */
  yieldTo(p,N,s){ const L=s.sh&&s.sh.L; if(!L||DRUM[p.id]) return; const lead=s.parts.reduce((o,q)=>(o[q.id]=o[q.id]||q,o),{}); let j=0; const at=(D,b)=>{ let v=D[0][1]; for(const d of D){ if(d[0]>b) break; v=d[1]; } return v; }; let seg=-1,k=0; for(const n of N){ while(j<L.length-1&&L[j+1][0]<=n.t+1e-3) j++; const id=L[j][1]; if(L[j][0]>n.t+1e-3||STR[id]||!lead[id]) continue; if(seg!==j||Math.abs((this.yb||-99)-n.t)>=2){ seg=j; this.yb=n.t; k=1-clamp((at(lead[id].dyn,n.t+.05)-.3)/.42,0,1); } if(p.id===id) n.ex=(n.ex||0)+1.2+4.6*k; else if(n.d>=.9||!STR[p.id]) n.ex=(n.ex||0)-.6-3*k; } }
  /* the small things players do without being asked: lean on the bar, lighten the offbeat, follow the line up and down, let the end of a slur go */
  phrase(id,N,s,nm){ if(DRUM[id]&&id!=='pf') return; const lh=nm==='lh'?-3.4:0; const B=s.bars; let b=0, W=[], sum=0; for(let i=0;i<N.length;i++){ const n=N[i]; while(b<B.length-1&&B[b+1][0]<=n.t+1e-3) b++; const x=n.t-B[b][0], num=B[b][2]||4, den=B[b][3]||4, u=4/den; let v=0; if(x<.02) v=.9; else if(Math.abs(x/u-Math.round(x/u))>.05) v=-.8; else if(num===4&&Math.abs(x-2*u)<.02||num===6&&Math.abs(x-3*u)<.02) v=.35; else v=-.25;
      W.push(n.p); sum+=n.p; if(W.length>14) sum-=W.shift(); if(W.length>3) v+=clamp((n.p-sum/W.length)*.13,-1.1,1.3); if(n.pv&&!(n.f&FL.leg)) v-=1.3; if(n.f&(FL.acc|FL.marc|FL.trem)) v=Math.max(v,0); n.ex=v+lh; } }
  reset(b){ this.pos=b; if(this.parts) for(const p of this.parts){ for(const h of p.on) this.o.off(h.h,this.o.ctx.currentTime,0); p.on=[]; p.i=0; while(p.i<p.n.length&&p.n[p.i].t<b-1e-3) p.i++; p.di=0; } }
  /* a trill that has to go round again */
  back(b){ for(const p of this.parts) if(p.id==='pf'&&p.n.length){ while(p.i>0&&p.n[p.i-1].t>=b) p.i--; } }
  level(p,b){ const D=p.dyn; if(D[p.di]&&D[p.di][0]>b) p.di=0; while(p.di<D.length-1&&D[p.di+1][0]<=b) p.di++; const a=D[p.di],n=D[p.di+1]; return !n||n[0]-a[0]<.02?a[1]:lerp(a[1],n[1],clamp((b-a[0])/(n[0]-a[0]),0,1)); }
  /* start and end whatever falls in the next stretch. when(beat) -> audio time; limit: no beginning at or past this beat */
  run(to,limit,when,rate,g,page=rate){ const o=this.o; for(const p of this.parts){ 
      for(let i=p.on.length-1;i>=0;i--){ const e=p.on[i]; if(e.end<=to&&(e.end<limit||e.end<=limit&&!e.ferm)){ const leg=e.n.nx&&(e.n.nx.h); if(e.n.nx&&!e.n.nx.h&&e.n.nx.t<limit&&e.n.nx.t>e.end-.05&&e.end<=to) continue; o.off(e.h,when(e.end)+(leg?.02:0),!!leg); p.on.splice(i,1); if(!e.n.nx||e.n.nx.h) e.n.h=1; if(e.n.pv&&e.n.pv.h) e.n.pv.h=1; /* the recording may go now */ } }
      while(p.i<p.n.length&&p.n[p.i].t<=to&&p.n[p.i].t<limit-1e-3){ const n=p.n[p.i++], t=when(n.t), sec=n.d/rate; const L=this.level(p,n.t+.02), G=g(p.id,n.t,L); p.lv=L; const x={ps:n.d/page,p:n.p,f:G.acc?n.f|FL.acc:n.f,sec,up:n.up,vel:(n.f&FL.gr?-3:0)+(G.vel||0)+(n.ex||0),bite:G.bite}; if(n.pv&&n.pv.h) x.from=n.pv.p; const seat=p.seat; const lv=clamp(L+G.off,.03,1.1); if(Math.abs(lv-seat.cur)>.015) o.setLevel(seat,lv,t-.03>o.ctx.currentTime?t-.03:o.ctx.currentTime,.02); 
        if(n.solo&&L>=.66&&(p.seat.S.n===2||p.id==='hn'||p.id==='tp')) x.vel+=1.8; /* a2: louder, not a second take that would beat against the first */ n.h=o.on(p.id,t,x);
        const cut=n.f&FL.leg?1:n.f&FL.ten?.98:lerp(.97,.8,clamp((G.bite??.5)*1.1-.1,0,1)); p.on.push({h:n.h,end:n.t+n.d*cut,n,ferm:n.f&FL.ferm}); } } }
  /* before the first beat: one section tries a phrase of its part, a different one each time */
  tryout(id,rate){ this.quiet(); const o=this.o, P=this.parts.filter(p=>p.id===id&&p.n.length); if(!P.length) return null; const L=Math.max(4,5.5*rate), C=[]; for(const p of P){ let e=-9; for(let i=0;i<p.n.length;i++){ const n=p.n[i]; if(n.t-e>=.9||i===0||(n.f&FL.leg)&&!n.pv&&n.t-(C.length?C[C.length-1].s:-99)>=4){ const S=new Set(); let k=0; for(let j=i;j<p.n.length&&p.n[j].t<n.t+L;j++){ S.add(p.n[j].p); k++; } if(k>1||DRUM[id]) C.push({p,i,s:n.t,v:Math.min(S.size,9)+Math.min(k,14)*.15+(k>45?-3:0)}); } e=Math.max(e,n.t+n.d); } } if(!C.length) return null; C.sort((a,b)=>b.v-a.v||a.s-b.s); const K=C.slice(0,Math.max(1,Math.min(6,C.length))); this.turn=this.turn||{}; const c=K[(this.turn[id]=(this.turn[id]??-1)+1)%K.length];
    const t0=o.ctx.currentTime+.06, lv=clamp(this.level(c.p,c.s+.05),.56,.85), H=[], T=[]; this.trial={id,lv,H,T,end:0}; o.setLevel(c.p.seat,lv,o.ctx.currentTime,.01); const m=new Map(); let q=0; for(let j=c.i;j<c.p.n.length&&q<64;j++){ const n=c.p.n[j]; if(n.t>=c.s+L) break; q++; const t=t0+(n.t-c.s)/rate, d=Math.min(n.d,c.s+L+1-n.t), leg=(n.f&FL.leg)&&n.nx, x={p:n.p,f:n.f&~FL.trill,sec:d/rate,vel:n.ex||0,bite:.5}; if(n.pv&&m.has(n.pv)) x.from=n.pv.p; const h=o.on(id,t,x); m.set(n,h); o.off(h,t+d*(leg?1:.92)/rate+(leg?.02:0),!!leg); H.push(h); T.push(t); this.trial.end=Math.max(this.trial.end,t+d/rate+.3); } return this.trial; }
  quiet(){ const T=this.trial, now=this.o.ctx.currentTime; this.trial=null; if(!T||now>T.end+1) return; for(const h of T.H){ for(const g of [...(h.gs||[]),...h.gains.map(x=>x.g)]){ if(g.gain.cancelAndHoldAtTime) g.gain.cancelAndHoldAtTime(now); else g.gain.cancelScheduledValues(now); g.gain.setTargetAtTime(0,now,.04); } for(const n of h.nodes) try{ n.stop(now+.3); }catch(e){} } }
  /* the continuous part: every section follows the page plus the hand */
  shade(g){ const now=this.o.ctx.currentTime; for(const p of this.parts){ const lv=this.trial&&this.trial.id===p.id?this.trial.lv:clamp(this.level(p,this.pos)+g(p.id,this.pos,this.level(p,this.pos)).off,.03,1.1); if(Math.abs(lv-p.seat.cur)>.004) this.o.setLevel(p.seat,lv,now,.07); p.seat.heard=p.on.length?lv:0; } this.o.tick(); }
  done(){ return this.parts.every(p=>p.i>=p.n.length); }
}
