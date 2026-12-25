#!/usr/bin/env node
// Why a realism model loses screws or parts. For one model in games/unscrew/real/, over four difficulties at levels 1, 8 and 20:
//   - the parts that end up without a screw, and so are left out, with the levels where that happens;
//   - every slot that can never be a screw, and what is in the way: the five rays the game casts (finalize() in game.js),
//     with the parts close by and the distance. A * marks an anchor;
//   - pairs of slots on different parts that are too close together, so only one of them can be used;
//   - parts that wait for each other, so that none of them can come off (a deadlock): the game drops screws at random to get out of it;
//   - on expert, level 20: how many screws there are, facing down and up, hidden, free at the start, and per side.
// Use it while building a model (docs/UNSCREW-BLENDER.md). `npm run unscrew:models` then plays the levels.
//
//   npm run unscrew:why -- harbourcrane
import { createRequire } from "node:module";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const model = process.argv[2];
if (!model) { console.error("usage: npm run unscrew:why -- <realism model>"); process.exit(1); }
const server = await startServer({ dir: join(dirname(fileURLToPath(import.meta.url)), ".."), port: 0, host: "127.0.0.1" });
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const p = await b.newPage();
await p.goto(`http://127.0.0.1:${server.address().port}/games/unscrew/index.html`);
await p.waitForFunction(() => typeof REAL !== "undefined");
if (!await p.evaluate(m => REAL_MODELS.some(r => r.name === m), model)) { console.error(`no realism model "${model}"`); process.exit(1); }
await p.evaluate(m => REAL.load(m), model);
const out=await p.evaluate((model)=>{
  const g=GENS_REAL.find(g=>g[0]===model)[1],lost={},counts={};let n=0;
  for(const diff of ["easy","normal","hard","expert"])for(const level of [1,8,20]){const cfg=cfgFor(diff,level),Rr=rng("w"+diff+level);BLD={group:new THREE.Group(),parts:[]};g(Rr,cfg);const built=BLD.parts.filter(p=>!p.static);
    const lv=finalize(Rr,cfg,"real");n++;const live=new Set(lv.parts);
    for(const p of built)if(!live.has(p)){(lost[p.label]=lost[p.label]||[]).push(diff[0]+level)}
    if(diff==="expert"&&level===20){const down=lv.screws.filter(s=>s.n.y<-.5).length,up=lv.screws.filter(s=>s.n.y>.5).length,hid=lv.screws.filter(s=>s.hid).length,free=lv.screws.filter(s=>!firstBlocker(s,lv.parts.map(q=>q.ray))).length;
      const az=[0,0,0,0];lv.screws.forEach(s=>{if(Math.abs(s.n.y)<=.5)az[Math.round((Math.atan2(s.n.x,s.n.z)/Math.PI*2+4))%4]++});counts.x={n:lv.screws.length,down,up,hid,free,"front,right,back,left":az}}}
  // reasons, on the full model
  BLD={group:new THREE.Group(),parts:[]};const cfg=cfgFor("expert",20);g(rng("z"),cfg);BLD.group.updateMatrixWorld(true);PROXY_MAT.side=THREE.DoubleSide;
  const rays=BLD.parts.map(p=>p.ray),rc=new THREE.Raycaster(),o=V(),ok=[];const bad=[];
  for(const p of BLD.parts)p.slots.forEach((s,i)=>{const wp=p.mesh.localToWorld(s.p.clone()),wn=s.n.clone().applyQuaternion(p.mesh.quaternion).normalize(),[t1,t2]=basis(wn);let st0=null,r="";
    if(wp.y<.1)r="too low";
    for(const[a,bb]of[[0,0],[.15,0],[-.15,0],[0,.15],[0,-.15]]){if(r)break;o.copy(wp).addScaledVector(wn,.012).addScaledVector(t1,a).addScaledVector(t2,bb);rc.set(o,wn);rc.near=0;rc.far=1000;
      const h=rc.intersectObjects(rays.filter(q=>q!==p.ray),false),c0=new Map(),c1=new Map(),L=new Map();let near="",stat=false;
      for(const x of h){const q=x.object.userData.part;if(Math.abs((L.get(q)??-9)-x.distance)<1e-4)continue;L.set(q,x.distance);c0.set(q,(c0.get(q)||0)+1);if(x.distance>.113)c1.set(q,(c1.get(q)||0)+1);if(x.distance<.13)near+=" "+q.label+"@"+x.distance.toFixed(3);if(q.static)stat=true}
      const i0=[...c0].filter(e=>e[1]%2).map(e=>e[0].label),i1=[...c1].filter(e=>e[1]%2).map(e=>e[0].label);let st;
      if(!i0.length&&!i1.length)st=near?"x":"open";else if(i0.length===1&&i1.length===1&&i0[0]===i1[0])st="under "+i0[0];else st="x";
      if(stat&&!a&&!bb)r="points at static";else if(st==="x")r=`ray(${a},${bb}) near[${near}] in0[${i0}] in1[${i1}]`;else if(st0&&st!==st0)r=`mixed ${st0} / ${st}`;st0=st}
    if(r)bad.push(`${p.label}#${i}${s.force?"*":""}: ${r}`);else ok.push({part:p,l:p.label,i,p:wp,n:wn,f:s.force,st:st0})});
  const near=[];for(const a of ok)for(const c of ok)if(a!==c&&a.l!==c.l){const d=a.p.clone().sub(c.p);const hit=c.n.dot(a.n)<.8?d.length()<.42:(Math.abs(d.dot(a.n))<.1&&d.addScaledVector(a.n,-d.dot(a.n)).length()<.52);if(hit&&a.l<c.l)near.push(`${a.l}#${a.i} ~ ${c.l}#${c.i}`)}
  // parts that wait for each other: take away whatever can come off with every slot in use, and look at what is left
  PROXY_MAT.side=THREE.FrontSide;let left=BLD.parts.slice();const slots=new Map(left.map(q=>[q,ok.filter(a=>a.part===q)])),waits=q=>[...new Set(slots.get(q).map(a=>firstBlocker({part:q,p:a.p,n:a.n},left.map(m=>m.ray))).filter(Boolean))];
  for(let go=true;go;){go=false;for(const q of left.slice())if(!waits(q).length){left=left.filter(m=>m!==q);go=true}}
  const on=new Map(left.map(q=>[q,waits(q)]));for(let go=true;go;){go=false;for(const q of [...on.keys()])if(![...on.values()].some(w=>w.includes(q))){on.delete(q);go=true}} // only the knot itself
  const knot=[...on].map(([q,w])=>`${q.label} waits for ${w.map(m=>m.label).join(", ")}`);
  return{lost,n,bad,near,counts,knot}},model);
console.log("parts left out, in how many of",out.n,"levels:");for(const[k,v]of Object.entries(out.lost))console.log("  ",k,v.length,v.join(","));
console.log("bad slots:\n  "+out.bad.join("\n  "));console.log("crowding:\n  "+out.near.join("\n  "));console.log("parts that wait for each other:"+(out.knot.length?"\n  "+out.knot.join("\n  "):" none"));console.log("expert, level 20:",JSON.stringify(out.counts.x));
await b.close();server.close();
