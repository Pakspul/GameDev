// Unscrew 3D models: machines and robots.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genRobot(R,cfg){
  const cx=cfg.cx,pal=R.pick(PALS),acc=R.pick(PALS.filter(p=>p!==pal)),y0=pad(R,3.4,'#e9dcc4'),legH=R.f(1.4,1.7),footH=0.42;
  for(const s of[-1,1]){const fx=s*0.66;
    box(1.05,footH,1.4,acc.dark,V(fx,y0+footH/2,0.14),Q(),{faces:['+y','+z',s>0?'+x':'-x']});
    const leg=box(0.76,legH,0.86,pal.dark,V(fx,y0+footH+legH/2,0),Q(),{faces:['+z','-z',s>0?'+x':'-x']});
    const pl=onFace(leg,'+z',0,0,0.62,legH*0.85,0.14,pal.light);if(cx>0.3)onFace(pl,'+z',0,legH*0.18,0.46,0.42,0.14,acc.main);
    if(cx>0.6)onFace(leg,s>0?'+x':'-x',0,0,0.6,legH*0.7,0.14,pal.light)}
  const py=y0+footH+legH;box(1.95,0.5,1.06,pal.dark,V(0,py+0.25,0),Q(),{faces:['+z','-z','+x','-x']});
  const TW=R.f(2.2,2.5),TH=R.f(1.9,2.2),TD=1.4,ty=py+0.5+TH/2;
  const torso=box(TW,TH,TD,'#5b6270',V(0,ty,0),Q(),{faces:['+z','-z','+x','-x']});
  cladBox(torso,['+z','-z','+x','-x'],{dir:'v',w:0.5,cols:[pal.main,shade(pal.main,0.92)],postColor:pal.dark});
  const chest=onFace(torso,'+z',0,0.12,TW*0.62,TH*0.55,0.14,pal.light,{gap:PT,faces:[]});faceSlot(chest,'+z',-TW*0.2,-TH*0.17);faceSlot(chest,'+z',TW*0.2,-TH*0.17);
  [-1,0,1].forEach((i,k)=>onFace(chest,'+z',i*0.5,TH*0.1,0.38,0.38,0.14,['#ffd166','#8be3ff','#ff9fb2'][k]));
  onFace(torso,'+z',0,-TH/2+0.2,TW+0.05,0.4,0.14,acc.dark,{gap:PT});
  if(cx>0.2){const bp=onFace(torso,'-z',0,0,TW*0.62,TH*0.72,0.45,acc.main,{gap:PT});if(cx>0.5)for(const v of[-0.42,0,0.42])onFace(bp,'-z',0,v,TW*0.5,0.36,0.14,acc.dark)}
  const off=TW/2+PT+0.32,shY=ty+TH/2-0.38;
  for(const s of[-1,1]){const ax=s*off;
    cyl(0.44,0.52,acc.main,V(ax,shY,0),eul(0,0,-s*Math.PI/2),{sideN:5});
    const uh=TH*0.42,uy=shY-0.48-uh/2;box(0.62,uh,0.72,pal.light,V(ax,uy,0),Q(),{faces:['+z','-z',s>0?'+x':'-x']});
    const ey=uy-uh/2-0.3;cyl(0.32,0.6,acc.dark,V(ax,ey,0),eul(0,0,Math.PI/2),{top:false,side:false});
    const fh=TH*0.4,fy=ey-0.3-fh/2;const fa=box(0.6,fh,0.7,pal.light,V(ax,fy,0),Q(),{faces:['+z','-z',s>0?'+x':'-x']});
    if(cx>0.4)onFace(fa,'+z',0,0,0.46,fh*0.7,0.14,acc.main);
    box(0.72,0.48,0.72,acc.dark,V(ax,fy-fh/2-0.25,0.04),Q(),{faces:['+z','-z',s>0?'+x':'-x']})}
  const neck=new THREE.Mesh(new THREE.CylinderGeometry(0.3,0.34,0.32,24),partMat('#5b6270'));neck.position.y=TH/2+0.16;decor(torso,neck);
  const HW=R.f(1.45,1.75),HH=R.f(1.05,1.25),HD=1.25,hy=ty+TH/2+0.3+HH/2;
  const head=box(HW,HH,HD,pal.main,V(0,hy,0),Q(),{faces:['-z','+x','-x']});
  const face=onFace(head,'+z',0,-0.02,HW*0.84,HH*0.74,0.14,'#2d3a4d',{faces:[]});faceSlot(face,'+z',-HW*0.3,-HH*0.2);faceSlot(face,'+z',HW*0.3,-HH*0.2);
  if(cx>0.5)onFace(face,'+z',0,-HH*0.2,HW*0.3,0.26,0.14,'#5b6270');
  for(const s of[-1,1]){const eye=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,0.04,20),new THREE.MeshStandardMaterial({color:srgb('#8ff3ff'),emissive:srgb('#4fd9ff'),emissiveIntensity:.9}));eye.rotation.x=Math.PI/2;eye.position.set(s*HW*0.2,HH*0.14,0.08);decor(face,eye)}
  for(const s of[-1,1])onFace(head,s>0?'+x':'-x',0,0,0.58,0.58,0.22,acc.main);
  const tpp=onFace(head,'+y',0,0,HW*0.72,HD*0.7,0.14,acc.light);
  const ant=new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.05,0.6,10),partMat('#9aa6b5'));ant.position.y=0.37;decor(tpp,ant);
  const ball=new THREE.Mesh(new THREE.SphereGeometry(0.13,16,12),new THREE.MeshStandardMaterial({color:srgb('#ff6b6b'),emissive:srgb('#ff3b3b'),emissiveIntensity:.5}));ball.position.y=0.72;decor(tpp,ball)
}
model('robot','machines',genRobot);
