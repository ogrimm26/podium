/* ---------- the lessons: one for each way of leading. See it, copy it, then one thing at a time, then all of it ---------- */
const LES={id:'les',title:'How to conduct',by:'A two-minute lesson',blurb:'',how:'Beethoven’s hymn, a small orchestra, and you.',marks:[[0,'The beginning']],sec:120};
const WAYS={baton:'Beat with a finger',tap:'Tap',shape:'Shape',wave:'Wave the phone'};
/* the usual way: the ball gives the beat */
const PUSH={k:'push',h:'Push a swell',p:'Keep the beat. With your other thumb, tap + on Swell three times. It climbs slowly, breaks at the top, then eases away.',n:1,ctl:1}, PACE={k:'pace',h:'Press on',p:'Tap + on Pace three times, and feel them gather speed, little by little.',n:1,ctl:1}, POINT={k:'point',h:'Point at the cellos',p:'Tap them, in blue on the stage. They step into the light and strike.',n:1};
const LESSONS={
baton:[
 {k:'show',h:'Find the beat',p:'Watch the ball. It meets the line on every beat.',n:6},
 {k:'land',h:'Give the beat',p:'Put a finger over here, beside the ball, and keep it down. Swing up, then land on the line together.',n:6},
 {k:'run',h:'Find the flow',p:'Every beat you land lights more of the hall. Skip some if you like, and land on the ones you love.',n:8},
 {k:'size',h:'Draw them down',p:'Keep the beat, but stay under the lowest line. Hear them whisper.',a:0,b:.36,n:4},
 {k:'size',h:'Open them up',p:'Now swing right past the top line, and fill the hall.',a:.7,b:2,n:4},
 PUSH,PACE,POINT,
 {k:'end',h:'The hall is yours',p:'Beat, swell, point. That is conducting.'}],
tap:[
 {k:'show',h:'Find the beat',p:'Watch the ball. It lands on every beat.',n:6},
 {k:'land',h:'Give the beat',p:'Tap anywhere over here as the ball lands.',n:6},
 {k:'run',h:'Find the flow',p:'Every beat you land lights more of the hall. Skip some if you like, and land on the ones you love.',n:8},
 {k:'size',h:'Draw them down',p:'Keep tapping, but down inside the gold band. Hear them whisper.',a:0,b:.34,n:4},
 {k:'size',h:'Open them up',p:'Move up into the gold band, and fill the hall.',a:.68,b:2,n:4},
 PUSH,PACE,POINT,
 {k:'end',h:'The hall is yours',p:'Beat, swell, point. That is conducting.'}],
shape:[
 {k:'touch',h:'Take the sound in hand',p:'Put a finger in the middle, and leave it there.',n:1},
 {k:'place',h:'Up is louder',p:'Slide slowly up into the gold box, and stay a moment.',box:[-.45,.45,.66,1.1],n:4},
 {k:'place',h:'Down is softer',p:'Now sink to the bottom. Hear them drop to a whisper.',box:[-.45,.45,-.1,.24],n:4},
 {k:'place',h:'Right is bright',p:'Slide to the right. The sound turns crisp and clear.',box:[.42,1.1,.25,.75],n:4},
 {k:'place',h:'Left is warm',p:'And to the left it turns dark and smooth.',box:[-1.1,-.42,.25,.75],n:4},
 {k:'swell',h:'Draw one long wave',p:'Climb to the top without hurrying, then sink back down.',n:3},
 {...PUSH,p:'With your other thumb, tap + on Swell three times. It climbs slowly, breaks at the top, then eases away.'},PACE,
 {k:'end',h:'The hall is yours',p:'Keep moving with the tune, as if you were drawing it.'}],
wave:[
 {k:'first',h:'Hold it like a baton',p:'Grip the phone firmly, screen towards you. Swing it down once, and stop short, as if tapping a table in the air.',n:1},
 {k:'land',h:'Give the beat',p:'Swing down each time the ring shuts.',n:6},
 {k:'size',h:'Draw them down',p:'Use only your wrist. Tiny flicks, still on the beat.',a:0,b:.42,n:4},
 {k:'size',h:'Open them up',p:'Now the whole arm. Hold on tight.',a:.6,b:2,n:4},
 {k:'end',h:'The hall is yours',p:'Swing on the beat for light, wide for thunder, small for a whisper.'}]};
/* for those who want the pace in their own hand */
const LEAD={
baton:[
 {k:'show',h:'One bounce is one beat',p:'Watch the ball. It drops, lands and springs back up. The players speak when it lands.',n:8},
 {k:'copy',h:'Now bounce along with it',p:'Put a finger on the ball. Land when it lands, float up, and wait for the next one.',n:6},
 {k:'tempo',h:'Slow them down',p:'Now lead without the ball. Leave more time between landings.',lo:.6,hi:.86,n:5},
 {k:'tempo',h:'Now wake them up',p:'Land a little sooner each time, until the pointer sits in the gold.',lo:1.12,hi:1.45,n:5},
 {k:'size',h:'Height is loudness',p:'Keep the same speed, but bounce no higher than the lowest line.',a:0,b:.36,n:5},
 {k:'size',h:'Now fill the hall',p:'Same speed again. Swing right up past the top line.',a:.7,b:2,n:5},
 {k:'both',h:'Both at once',p:'Slow and soft: long waits, tiny bounces.',lo:.55,hi:.92,a:0,b:.42,n:5},
 {k:'both',h:'And the other way',p:'Quick and loud: sooner landings, tall bounces.',lo:1.06,hi:1.6,a:.62,b:2,n:5},
 {k:'hold',h:'Make them wait',p:'Land, and rest your finger there. The note hangs in the air until you move.',n:1},
 {k:'end',h:'That is all of it',p:'When you land is the tempo. How high you bounce is the loudness.'}],
tap:[
 {k:'show',h:'One tap is one beat',p:'Watch the ring close. The players speak at the moment it shuts.',n:8},
 {k:'copy',h:'Tap along',p:'Tap each time the ring shuts. A short tap, then lift.',n:6},
 {k:'tempo',h:'Slow them down',p:'Now lead without the ring. Leave more time between taps, until the pointer sits in the gold.',lo:.6,hi:.86,n:5},
 {k:'tempo',h:'Now wake them up',p:'Tap a little sooner each time.',lo:1.12,hi:1.45,n:5},
 {k:'size',h:'Low is soft',p:'Same speed, but tap down inside the gold band. Where you tap sets the loudness.',a:0,b:.34,n:5},
 {k:'size',h:'High is loud',p:'Move up into the gold band and hear the hall fill.',a:.68,b:2,n:5},
 {k:'both',h:'Climb as you go faster',p:'Quick taps, high up. This is how you drive to a big finish.',lo:1.06,hi:1.6,a:.6,b:2,n:5},
 {k:'hold',h:'Make them wait',p:'Tap, and keep the finger down. The note hangs in the air until your next tap.',n:1},
 {k:'end',h:'That is all of it',p:'When you tap is the tempo. How high you tap is the loudness. Press and stay to hold a note.'}],
shape:[
 {k:'touch',h:'Take the sound in hand',p:'Put a finger in the middle, and leave it there.',n:1},
 {k:'place',h:'Up is louder',p:'Slide slowly up into the gold box, and stay a moment.',box:[-.45,.45,.72,1.1],n:4},
 {k:'place',h:'Down is softer',p:'Now sink to the bottom. Hear them drop to a whisper.',box:[-.45,.45,-.1,.24],n:4},
 {k:'place',h:'Right presses on',p:'Slide to the right. The further you go, the faster they run.',box:[.42,1.1,.25,.75],n:4},
 {k:'place',h:'Left holds back',p:'And to the left they broaden.',box:[-1.1,-.42,.25,.75],n:4},
 {k:'swell',h:'Shape one long wave',p:'Start at the bottom, climb to the top without hurrying, then sink back down.',n:3},
 {k:'place',h:'Broad and loud',p:'The top left corner. Slow and full, the way a great ending goes.',box:[-1.1,-.3,.66,1.1],n:4},
 {k:'end',h:'That is all of it',p:'Up and down is loudness, left and right is speed. Move with the tune, slowly, as if you were drawing it.'}],
wave:[
 {k:'first',h:'Hold it like a baton',p:'Grip the phone firmly, screen towards you. Swing it down once, and stop short, as if tapping a table in the air.',n:1},
 {k:'tempo',h:'Keep it swinging',p:'One swing down is one beat. Keep it even, about as fast as a calm walk.',lo:.78,hi:1.3,n:6},
 {k:'tempo',h:'Slow them down',p:'Let the phone float up for longer before each swing.',lo:.55,hi:.88,n:4},
 {k:'tempo',h:'Now wake them up',p:'Shorter and sooner.',lo:1.1,hi:1.6,n:4},
 {k:'size',h:'Small is soft',p:'Use only your wrist. Tiny flicks, same speed.',a:0,b:.42,n:4},
 {k:'size',h:'Wide is loud',p:'Now the whole arm. Hold on tight.',a:.6,b:2,n:4},
 {k:'hold',h:'Make them wait',p:'Swing down and stop dead. The note hangs in the air until you swing again.',n:1},
 {k:'end',h:'That is all of it',p:'When you swing is the tempo. How wide is the loudness. Stop still to hold a note.'}]};
let les=null, lesWay='baton', lesLead=false, STEPS=LESSONS.baton; const wayKey=(w,l)=>l?w+'.lead':w+'.keep';
async function lesson(way,lead){ way=LESSONS[way]?way:'baton'; lead=!!lead; if(way==='wave'&&!mot.on){ if(!await motion(true)){ motion(false); cantWave(); return; } } lesWay=way; lesLead=lead; STEPS=(lead?LEAD:LESSONS)[way]; open_(LES); }
function lesStart(){ les={i:0,got:0,say:'',t0:performance.now(),last:0,r:1,way:lesWay}; $('les').hidden=false; lesStep(0); }
function lesEnd(){ if(cond&&les) cond.push(0); les=null; $('les').hidden=true; }
const lesFb=(t,ok)=>{ $('lfb').textContent=t; $('lfb').className=ok?'ok':''; }, lesDots=()=>[...$('ldots').children].forEach((d,k)=>d.className=k<les.got?'on':'');
function lesStep(i){ const s=STEPS[i]; Object.assign(les,{i,got:0,say:'',good:0,since:performance.now(),hold:0,dwell:0,rest:0,sw:0,next:0}); $('lh1').textContent=s.h; $('lp1').textContent=s.p; const D=$('ldots'); D.textContent=''; for(let k=0;k<(s.n>1&&s.k!=='show'?s.n:0);k++) D.append(el('i')); lesFb('',0); $('lskip').hidden=s.k==='end'; $('lskip').textContent=s.k==='show'?'I see it':'Skip'; paceV=cond.pace=0; cond.push(0); btn=null; for(const [id,f] of fingers) if(f.ctl) fingers.delete(id); ctlF={}; $('lgo').hidden=s.k!=='end'; $('ln1').textContent=s.k==='end'?'':`${i+1} of ${STEPS.length-1}`; lay();
  if(s.k==='show'){ cond.reset(0); cond.mode=les.way; ctx.resume(); cond.listen(clock()+.4); } else if(cond.keep&&cond.mode==='listen') cond.take(les.way,clock()); else if(s.k==='copy'){ orch.hush(.25); cond.reset(0); cond.mode=les.way; les.b0=clock()+.6; } if(s.k==='end'){ set.lead=lesLead; set[lesLead?'learned':'learned2']=1; set.ways={...(set.ways||{}),[wayKey(les.way,lesLead)]:1}; set[lesLead?'taught':'taught2']=3; if(les.way!=='wave'||mot.on) set.mode=les.way; store.set('set',set); } }
/* a landing while they keep the time. q: 2 right with them, 1 near, 0 somewhere between */
function lesPoint(id){ const s=STEPS[les.i]; if(les.next||s.k!=='point') return; if(id==='vc'){ lesFb('There they are',1); les.next=performance.now()+1900; } else lesFb(id?SEATS[id].nm+'. Now the cellos, in blue':'That was everybody. Now the cellos, in blue',0); }
/* a landing */
function lesLand(q){ const s=STEPS[les.i]; if(les.next||!['land','run','size','first'].includes(s.k)) return; const tap=les.way==='tap', wave=les.way==='wave', S=cond.typ||cond.St, late=performance.now()-les.since>20000; if(s.k==='first'){ lesFb('That is a beat. They heard you',1); les.next=performance.now()+900; return; } let ok=q>0||late&&s.k!=='run', say='';
  if(s.k==='size'){ if(S>s.b+(late?.06:0)){ ok=false; say=tap?'Lower. Tap inside the gold band':wave?'Smaller. Just the wrist':'Smaller. Stay under the lowest line'; } else if(S<s.a-(late?.08:0)){ ok=false; say=tap?'Higher. Tap inside the gold band':wave?'Wider. Use the whole arm':'Bigger. Reach past the top line'; } }
  if(ok){ les.got++; say=q===2?['Right with them','Lovely','Hear that?'][les.got%3]:'Good. A touch closer'; } else { say=say||(wave?'Land as the ring shuts':tap?'Tap as the ball lands':'Meet the ball on the line'); } lesDots(); lesFb(say,ok); if(les.got>=s.n) les.next=performance.now()+500; }
/* each time the ball or the hand lands */
function lesBeat(auto,t){ const s=STEPS[les.i]; if(s.k==='show'){ if(++les.got>=s.n) lesStep(1); return; } if(auto||cond.keep&&s.k!=='first') return; if(s.k==='first'){ lesFb('That is a beat. They heard you',1); les.next=les.next||performance.now()+900; return; } if(!['copy','tempo','size','both'].includes(s.k)||les.next) return; const r=cond.rate/cond.nominal, S=cond.St, tap=les.way==='tap', wave=les.way==='wave'; let ok=true, say=''; const late=performance.now()-les.since>22000?1.6:1;
  if(s.k==='copy'){ const T=1/cond.nominal, e=((t-les.b0)/T), d=(e-Math.round(e))*T; ok=Math.abs(d)<.15*late; say=ok?'Together':tap?(d<0?'A little early. Let the ring shut first':'A little late. Tap as it shuts'):d<0?'A little early. Let the ball land first':'A little late. Fall with the ball'; }
  const slow=r<s.lo-.03*(late-1)*3, fast=r>s.hi+.03*(late-1)*3, loud=S>s.b, soft=S<s.a, sooner=tap?'Tap a little sooner':wave?'Swing a little sooner':'Land a little sooner', wait=tap?'Wait longer between taps':wave?'Float up for longer':'Wait longer at the top'; if(s.k==='tempo'||s.k==='both'){ if(slow){ ok=false; say=s.lo>1?'Quicker. '+sooner:'Too slow now. '+sooner; } if(fast){ ok=false; say=s.lo<1?'Still quick. '+wait:'A touch too quick. Ease back'; } if(fast&&s.lo<1&&S<s.b&&s.k==='both') say='Soft enough. Now slower'; }
  if(s.k==='size'||s.k==='both'){ if(loud){ say=ok||s.k==='size'?(tap?'Lower. Tap inside the gold band':wave?'Smaller. Just the wrist':'Smaller. Stay under the lowest line'):'Smaller and slower'; ok=false; } if(soft){ say=ok||s.k==='size'?(tap?'Higher. Tap inside the gold band':wave?'Wider. Use the whole arm':'Bigger. Reach past the top line'):tap?'Higher and quicker':'Bigger and quicker'; ok=false; } }
  if(les.many>1){ ok=false; say=tap?'That was more than one tap for a beat. Tap, lift, wait':wave?'That was more than one swing for a beat':'That was more than one bounce for a beat. Drop, land, float'; }
  if(ok){ les.got++; say=say||['Good. Keep it there','Yes, like that','That is it'][les.got%3]; } else if(s.k!=='copy') les.got=Math.max(0,les.got-1); lesDots(); lesFb(say,ok);
  if(les.got>=s.n) les.next=performance.now()+500; }
function lesTick(){ const s=STEPS[les.i], now=performance.now(); if(les.next&&now>les.next){ les.next=0; lesStep(les.i+1); return; } const dt=les.pt?Math.min(.05,(now-les.pt)/1000):0; les.pt=now; if(les.next) return;
  if(s.k==='hold'){ if(cond.holding) les.hold+=1; else if(les.hold>45){ les.next=now+900; lesFb('And on they go. Yours to command',1); } else les.hold=0; if(les.hold===46) lesFb(les.way==='tap'?'They are waiting for you. Tap again to go on':les.way==='wave'?'They are waiting for you. Swing again to go on':'They are waiting for you. Bounce again to go on',1); }
  /* a finger at rest when the piece comes round again starts it again */ if(les.way==='shape'&&cond.touch&&cond.shape&&cond.state==='ready') cond.beat(clock(),cond.shape.y,.4,clock());
  if(s.k==='push'){ const w=cond.sw; if(!w.v) les.rest=0; else if(w.v>0&&!les.rest&&w.l>.06){ les.rest=1; lesFb('It climbs. Keep the beat',1); } else if(les.rest===1&&w.v<.6&&w.done){ les.rest=0; lesFb('Further. Three taps fill it',0); } else if(les.rest===1&&w.v>=.6&&w.done&&!w.crest){ les.rest=2; lesFb('And it breaks',1); les.next=now+2600; } }
  if(s.k==='pace'){ if(paceV>.5){ les.dwell+=dt; if(les.dwell>.6&&!les.rest){ les.rest=1; lesFb('Feel them gather speed',1); } if(les.dwell>4.8){ paceTo(0); les.next=now+900; } } else if(paceV>0&&!les.rest) lesFb('A little more',1); }
  if(s.k==='bal'){ if(Object.values(cond.bal).some(v=>v>.13)){ if(!les.dwell) lesFb('There they are',1); les.dwell+=dt; if(les.dwell>1.4) les.next=now; } }
  if(s.k==='rest'){ if(cond.state==='play'&&(les.way==='wave'?hand.speed<.1:!cond.touch)){ les.rest+=dt; if(les.rest>2.8){ lesFb('Good',1); les.next=now+900; } } else les.rest=0; }
  if(s.k==='touch'&&cond.state==='play'&&cond.touch){ les.rest+=dt; if(les.rest>.6&&les.rest-dt<=.6) lesFb('Good. Leave it there and listen',1); if(les.rest>3) les.next=now; }
  if(s.k==='place'&&cond.shape&&cond.touch){ const {x,y}=cond.shape, [a,b,c,d]=s.box, w=s.w||0, inn=x>=a&&x<=b&&y>=c&&y<=d; if(inn){ les.dwell+=dt; const g=Math.min(s.n,Math.floor(les.dwell/.55)); if(g!==les.got){ les.got=g; lesDots(); lesFb(g<s.n?'There. Stay with it':'Lovely',1); } if(g>=s.n) les.next=now+500; } else { les.dwell=Math.max(0,les.dwell-dt*.5); if(les.got&&les.dwell<les.got*.55-.5){ les.got--; lesDots(); } lesFb(y<c?'Higher':y>d?'Lower':x<a?'Further right':'Further left',0); } }
  if(s.k==='swell'&&cond.shape&&cond.touch){ const y=cond.shape.y; if(les.sw===0){ lesFb('Start at the bottom',0); if(y<.3){ les.sw=1; les.st=now; les.got=1; lesDots(); lesFb('Now climb, slowly',1); } } else if(les.sw===1){ if(y<.3) les.st=now; if(y>.74){ if(now-les.st<900){ les.sw=0; les.got=0; lesDots(); lesFb('Too sudden. Take four beats to climb',0); } else { les.sw=2; les.st=now; les.got=2; lesDots(); lesFb('Listen to that. And back down',1); } } } else if(les.sw===2&&y<.32){ les.sw=3; les.got=3; lesDots(); lesFb('A real phrase',1); les.next=now+900; } } }
/* the ball or the ring that shows the way, in the pad's own coordinates */
function lesBall(){ const s=STEPS[les.i]; if(s.k==='show'){ const G=cond.grid, i=Math.max(0,cond.nb-1); if(cond.state!=='play'||cond.pos<G[i].t) return {u:.5,S:.55}; return {u:clamp((cond.pos-G[i].t)/cond.len(i),0,1),S:.55}; } if(s.k==='copy'){ const e=(clock()-les.b0)*cond.nominal; return {u:e-Math.floor(e),S:.55}; } return null; }
