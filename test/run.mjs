/* the quick set, four at a time: fails if a test stops, or if the page reports an error. Everything is also printed */
import {spawn} from 'child_process'; import os from 'os'; import fs from 'fs';
const dir=new URL('.',import.meta.url).pathname; fs.mkdirSync(new URL('../out',import.meta.url),{recursive:true});
const T=[
  ['pupil.mjs',[],o=>/ended at .*The hall is yours/.test(o)&&/errs \[\]/.test(o),'a pupil finishes the first lesson'],
  ['all.mjs',['ekn'],o=>/end card: true/.test(o)&&/state ready/.test(o),'a whole performance, its end card and its replay'],
  ['picker.mjs',['b7_2','0','some'],o=>/missed 0 /.test(o)&&/\[\]\s*$/.test(o),'landing on one beat in three counts every time'],
  ['steady.mjs',['b7_2'],o=>{ const a=[...o.matchAll(/apart ([\d.]+) ms/g)]; return a.length>0&&a.every(m=>+m[1]<1); },'the orchestra holds its time under any hand'],
  ['swell.mjs',[],o=>{ const a=[...o.matchAll(/missing (\d+) twice (\d+) late (\d+) cut (\d+)/g)]; return a.length>0&&a.every(m=>m.slice(1).every(n=>+n===0)); },'Swell and Pace lose no notes'],
  ['strip.mjs',['b7_2'],o=>/rows in all/.test(o),'the score strip draws']];
let bad=0; const run=async([f,a,ok,what])=>{ const t=Date.now(); const [code,o]=await new Promise(r=>{ let s=''; const p=spawn(process.execPath,[dir+f,...a],{cwd:dir+'..'}); p.stdout.on('data',d=>s+=d); p.stderr.on('data',d=>s+=d); p.on('close',c=>r([c,s])); }); const good=code===0&&ok(o); if(!good){ bad++; console.log(o); } console.log(good?'ok  ':'FAIL',what,`(${f}, ${((Date.now()-t)/1000).toFixed(0)} s)`); };
const q=[...T]; await Promise.all(Array.from({length:Math.min(4,os.cpus().length)},async()=>{ while(q.length) await run(q.shift()); })); process.exit(bad?1:0);
