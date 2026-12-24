// Unscrew 3D models: industry.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genWaterTower(R,cfg){
  const cx=cfg.cx,y0=pad(R,3.7,'#c9d6a3'),pal=R.pick(PALS),ST='#5b6270',LT='#9aa6b5';
  const s=1.05,lw=0.36,LH=R.f(2.9,3.3),o=s+lw/2+0.08; // o: centre line of the beams, just outside the legs
  for(const sx of[-1,1])for(const sz of[-1,1])box(lw,LH,lw,ST,V(sx*s,y0+LH/2,sz*s),Q(),{faces:[sx>0?'+x':'-x',sz>0?'+z':'-z']});
  // beams on all four sides at the height of the legs' screw rows, so each beam covers the leg screws behind it
  const rows=axisOffs(LH),bl=2*s+lw,beams=[];
  for(const[k,y]of rows.entries()){if(k===0&&cx<0.45)continue;
    for(const[f,px,pz]of[['+z',0,o],['-z',0,-o],['+x',o,0],['-x',-o,0]]){const ax=f[1]==='x';
      beams.push({f,y,b:box(ax?0.16:bl,0.36,ax?bl:0.16,LT,V(px,y0+LH/2+y,pz),Q(),{faces:[f]})})}}
  // cross braces between the upper two beam rows (decoration on the upper beam, so they leave with it)
  if(cx>0.3){const yU=rows[2],yL=rows[1],dh=yU-yL,len=Math.hypot(bl-0.4,dh),ang=Math.atan2(dh,bl-0.4);
    for(const{f,y,b}of beams){if(y!==yU)continue;const ax=f[1]==='x';
      for(const sg of[-1,1]){const rod=new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.04,len,6),partMat(LT));rod.position.set(0,-dh/2,0);
        rod.rotation.set(ax?sg*(Math.PI/2-ang):0,0,ax?0:sg*(Math.PI/2-ang));decor(b,rod)}}}
  // a pipe down the middle; its side screws are blocked by the beams until those are off
  cyl(0.32,LH,LT,V(0,y0+LH/2,0),Q(),{top:false});
  // platform with a railing, like the windmill's gallery
  const r=1.3,pY=y0+LH,gR=r+PT+0.85;
  const disc=cyl(gR,0.2,'#6b7280',V(0,pY+0.1,0),Q(),{top:false,side:false});
  for(let k=0;k<8;k++){const a=(k+0.5)/8*Math.PI*2;addSlot(disc,V(Math.cos(a)*(r+PT+0.42),0.1,Math.sin(a)*(r+PT+0.42)),UPV)}
  const dTop=pY+0.2;
  if(cx>0.25){const pr=gR-0.12;for(let k=0;k<8;k++){const a=k/8*Math.PI*2;box(0.26,0.7,0.26,ST,V(Math.cos(a)*pr,dTop+0.35,Math.sin(a)*pr),eul(0,Math.PI/2-a,0),{faces:['+z']})}
    for(let k=0;k<8;k++){const am=(k+0.5)/8*Math.PI*2,rr=pr*Math.cos(Math.PI/8),len=2*pr*Math.sin(Math.PI/8)+0.26;
      faceSlot(box(len,0.14,0.26,LT,V(Math.cos(am)*rr,dTop+0.77,Math.sin(am)*rr),eul(0,-am-Math.PI/2,0),{faces:[]}),'+y',0,0)}} // one screw in the middle: the rails overlap at the posts
  // the tank: a core clad with ten staves, a sign, and a cone roof
  const th=R.f(1.7,2.0),n=10,ph=Math.PI/2;
  const tank=cyl(r,th,'#4d5560',V(0,dTop+th/2,0),Q(),{sideN:n,phase:ph,top:false});
  const tp=cladCyl(tank,n,{cols:[pal.main,pal.light],phase:ph});
  if(cx>0.5){const sg=onFace(tp[0],'+z',0,0,0.62,0.66,0.14,'#f4f1ea');
    const drop=new THREE.Mesh(new THREE.SphereGeometry(0.16,14,10),partMat('#4fb3e8'));drop.scale.set(1,1.25,0.4);drop.position.z=0.08;decor(sg,drop)}
  if(cx>0.9){const sg=onFace(tp[5],'+z',0,0,0.62,0.66,0.14,'#f4f1ea');const drop=new THREE.Mesh(new THREE.SphereGeometry(0.16,14,10),partMat('#4fb3e8'));drop.scale.set(1,1.25,0.4);drop.position.z=0.08;decor(sg,drop)}
  const ch=R.f(0.8,1.0),cn=cone(r+PT+0.22,ch,pal.trim,V(0,dTop+th+ch/2,0),Q(),{n:5});
  const fin=new THREE.Mesh(new THREE.SphereGeometry(0.13,12,10),partMat('#f2d16b'));fin.position.y=ch/2+0.05;decor(cn,fin);
  // ladder up the +x side: two rails 0.6 apart (screws need 0.52) in front of the beams, rungs as decoration
  if(cx>0.15){const lx=o+0.08+0.07;let first=null;
    for(const z of[-0.3,0.3]){const rl=box(0.12,LH-0.05,0.12,'#c9ccd3',V(lx,y0+(LH-0.05)/2,z),Q(),{faces:['+x']});first=first||rl}
    for(let y=-LH/2+0.3;y<LH/2-0.1;y+=0.32){const rg=new THREE.Mesh(new THREE.CylinderGeometry(0.03,0.03,0.6,6),partMat('#c9ccd3'));rg.rotation.x=Math.PI/2;rg.position.set(0,y,0.3);decor(first,rg)}}
  // a pump house in the corner, far enough out that the beams' screws miss it
  if(cx>0.6){const hx=-2.1,hz=2.15,hb=box(1.2,1.0,1.0,'#d9c7a8',V(hx,y0+0.5,hz),Q(),{faces:['+x','-x','+z','-z']});
    onFace(hb,'+z',0.2,-0.1,0.42,0.76,0.14,pal.dark);onFace(hb,'+y',0,0,1.4,1.2,0.16,pal.trim)}
  for(const[x,z]of R.shuffle([[2.35,2.3],[-2.4,-2.2],[2.4,-2.3]]).slice(0,1+Math.round(cx)))blob(R.f(0.36,0.5),'#7bb661',V(x,y0+0.36,z),R,3);
}
model('watertower','industry',genWaterTower);

function genWindTurbine(R,cfg){
  const cx=cfg.cx,y0=pad(R,3.8,'#c9d6a3'),pal=R.pick(PALS),ph=Math.PI/2,ST='#5b6270',MT='#9aa6b5',WH=R.pick(['#f4f1ea','#e9edf2']);
  // the tower: segments that narrow towards the top, each a core clad with eight panels
  const rs=[1.0,0.88,0.76,0.66].slice(0,cx>0.8?4:3),hh=cx>0.8?1.2:1.45,segs=[];let y=y0;
  rs.forEach((r,i)=>{const h=hh+R.f(0,0.12),c=cyl(r,h,ST,V(0,y+h/2,0),Q(),{top:false,sideN:8,phase:ph});
    segs.push(cladCyl(c,8,{cols:i%2?[WH,shade(WH,0.94)]:[shade(WH,0.97),shade(WH,0.9)],phase:ph}));y+=h});
  const door=onFace(segs[0][0],'+z',0,-hh/2+0.62,0.62,1.2,0.14,pal.dark);
  if(cx>0.3)onFace(door,'+z',0,0.27,0.4,0.4,0.14,'#ffd166');
  if(cx>0.6)win(segs[1][4],'+z',0,axisOffs(hh)[1],0.5,0.5,0,{accent:'#f4f6fa'});
  // nacelle: a core with clad sides, a hatch plate on its roof, an anemometer and a vent on the plate
  const NL=2.6,NH=1.24,nyaw=R.f(-0.25,0.25),ny=y+NH/2,nq=eul(0,nyaw,0);
  const nac=box(1.15,NH,NL,'#5b6270',V(0,ny,0.25),nq,{faces:['+x','-x','-z','+y']});
  plankFace(nac,'-z',{w:0.62,color:pal.main});for(const f of['+x','-x'])plankFace(nac,f,{w:0.62,color:pal.main,ext:2*PT}); // side panels run past the corner, no posts
  const hatch=onFace(nac,'+y',0,0,0.9,2.3,0.14,pal.dark);
  const am=onFace(hatch,'+y',0,0.82,0.34,0.34,0.5,MT,{faces:['+y']});
  for(const k of[0,1,2]){const a=k*Math.PI*2/3,cp=new THREE.Mesh(new THREE.SphereGeometry(0.09,10,8),partMat('#e8283a'));cp.position.set(Math.cos(a)*0.22,0.27,Math.sin(a)*0.22);decor(am,cp)}
  if(cx>0.4)onFace(hatch,'+y',0,-0.82,0.5,0.5,0.3,pal.light);
  // rotor: three blades whose roots disappear under the hub; the hub's only screw is on its front
  const hubR=1.15,dirN=V(Math.sin(nyaw),0,Math.cos(nyaw)),hc=V(0,ny,0.25).addScaledVector(dirN,NL/2+0.25);
  const hub=cyl(hubR,0.5,'#e8edf2',hc,nq.clone().multiply(eul(Math.PI/2,0,0)),{top:false,side:false});
  addSlot(hub,V(0,0.25,0),UPV);
  const rot0=R.f(0,Math.PI*2/3),bq=nq;
  for(let k=0;k<3;k++){const th=rot0+k*Math.PI*2/3,rad=2.05,dir=V(-Math.sin(th),Math.cos(th),0);
    const bl=box(0.5,3.0,0.14,WH,hc.clone().add(dir.multiplyScalar(rad).applyQuaternion(bq)),bq.clone().multiply(eul(0,0,th)),{faces:['+z']});
    onFace(bl,'+z',0,0,0.46,0.5,0.14,k?pal.main:'#e8283a');
    if(cx>0.7)onFace(bl,'+z',0,1.1,0.46,0.5,0.14,pal.main)}
  const ring=new THREE.Mesh(new THREE.TorusGeometry(hubR-0.02,0.04,8,32),partMat(MT,{metalness:.4}));ring.position.y=0.25;ring.rotation.x=Math.PI/2;decor(hub,ring);
  // a transformer hut and a few bushes
  if(cx>0.2){const hx=-2.3,hz=1.3,hb=box(1.3,1.1,1.0,'#d9c7a8',V(hx,y0+0.55,hz),Q(),{faces:['+x','-x','+z','-z']});
    onFace(hb,'+z',0.2,-0.1,0.42,0.76,0.14,pal.dark);box(1.5,0.16,1.2,pal.trim,V(hx,y0+1.18,hz),Q(),{faces:['+y']})}
  for(const[x,z]of R.shuffle([[2.4,2.0],[-2.4,-2.1],[2.5,-2.0]]).slice(0,1+Math.round(cx)))blob(R.f(0.36,0.5),'#7bb661',V(x,y0+0.36,z),R,3);
}
model('windturbine','industry',genWindTurbine);

