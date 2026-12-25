// Unscrew 3D models: animals. Spots, scales and plates make natural cover plates that hide screws.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genTurtle(R,cfg){
  const cx=cfg.cx,y0=pad(R,3.1,'#ead9a6');
  const skin=R.pick(['#9cc66b','#8dbb5e','#a8cf78']),sh=R.pick([['#5f8a3a','#729c45','#8fb85a'],['#7a5a32','#8c6a3c','#a8844e'],['#4f7f6a','#5f927c','#7cae96']]);
  const LH=0.46,r1=1.75,h1=0.46,b1=y0+LH,r2=1.3,h2=0.5,r3=1.0,h3=0.26,ph=Math.PI/2;
  // legs (flippers) under the rim of the shell, the front pair angled forward; each has a screw at its tip
  for(const[th,big]of[[ph+0.95,1],[ph-0.95,1],[-ph+1.0,0],[-ph-1.0,0]]){const L=big?1.0:0.8,rr=1.55+L/2-0.45;
    const lg=box(big?0.6:0.52,LH,L,skin,V(Math.cos(th)*rr,y0+LH/2,Math.sin(th)*rr),eul(0,Math.atan2(Math.cos(th),Math.sin(th)),0),{faces:['+z','+x','-x']});
    if(big&&cx>0.7)for(const s of[-1,1]){const cl=new THREE.Mesh(new THREE.ConeGeometry(0.05,0.14,8),partMat('#f4f1ea'));cl.rotation.x=Math.PI/2;cl.position.set(s*0.15,-0.14,L/2+0.05);decor(lg,cl)}}
  // shell: a rim and a middle tier, each a core clad with plates (the scutes) that cover the core's side screws,
  // then a cap carrying hexagonal plates (no screws on the rim's top ring: they would crowd out the plates' screws)
  const rim=cyl(r1,h1,shade(sh[0],0.8),V(0,b1+h1/2,0),Q(),{top:false,sideN:12,phase:ph});
  cladCyl(rim,12,{cols:[sh[0],shade(sh[0],0.9)],phase:ph});
  const belly=new THREE.Mesh(new THREE.CylinderGeometry(r1-0.2,r1-0.35,0.14,32),partMat('#e8d48a'));belly.position.y=-h1/2-0.07;decor(rim,belly);
  const mid=cyl(r2,h2,shade(sh[1],0.8),V(0,b1+h1+h2/2,0),Q(),{top:false,sideN:9,phase:ph});
  cladCyl(mid,9,{cols:[sh[1],shade(sh[1],0.9)],phase:ph});
  if(cx>0.6)for(let k=0;k<6;k++){const a=k/6*Math.PI*2;addSlot(mid,V(Math.cos(a)*(r3+0.23),h2/2,Math.sin(a)*(r3+0.23)),UPV)}
  const yC=b1+h1+h2,cap=cyl(r3,h3,shade(sh[2],0.85),V(0,yC+h3/2,0),Q(),{top:false,sideN:6,phase:ph});
  // hex plates (0.18 thick, 0.26 from centre to edge) each cover a screw in the cap
  const hx=[[0,0]];for(let k=0;k<6;k++){const a=k/6*Math.PI*2+Math.PI/6;hx.push([Math.cos(a)*0.6,Math.sin(a)*0.6])}
  hx.slice(0,cx>0.45?7:4).forEach(([x,z],i)=>{addSlot(cap,V(x,h3/2,z),UPV);const hh=i?0.18:0.26;
    cyl(0.3,hh,i?shade(sh[2],i%2?1:0.92):sh[2],V(x,yC+h3+hh/2,z),Q(),{seg:6,side:false})});
  // head on a neck, held clear of the front plate so that plate keeps its screws; a tail tucked under the shell
  const head=box(0.82,0.68,0.95,skin,V(0,b1+0.12,r1+PT+0.62),Q(),{faces:['+x','-x','+y','+z']});
  const neck=new THREE.Mesh(new THREE.CylinderGeometry(0.24,0.26,0.5,16),partMat(shade(skin,0.92)));neck.rotation.x=Math.PI/2;neck.position.set(0,-0.08,-0.6);decor(head,neck);
  for(const s of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(0.1,14,10),partMat('#17212e',{roughness:.25}));e.position.set(s*0.41,0.13,0.2);decor(head,e)}
  const mouth=new THREE.Mesh(new THREE.BoxGeometry(0.44,0.03,0.02),partMat('#4f6b38'));mouth.position.set(0,-0.13,0.485);decor(head,mouth);
  if(cx>0.2)box(0.32,0.26,0.8,skin,V(0,y0+0.3,-2.0),Q(),{faces:['-z','+y']});
  // a pond and a few rocks; the rocks sit between the directions the rim plates' screws point in
  const pond=new THREE.Mesh(new THREE.CylinderGeometry(0.8,0.8,0.02,32),partMat('#5fc4ea',{roughness:.1}));pond.scale.z=0.7;pond.position.set(-1.95,0.16,1.75);decor(BLD.parts[0],pond);
  for(const a of R.shuffle([15,195,255]).slice(0,1+Math.round(cx*1.2))){const t=a*Math.PI/180;blob(R.f(0.34,0.4),'#a3a7ad',V(Math.cos(t)*2.8,y0+0.26,Math.sin(t)*2.8),R,3)}
}
model('turtle','animals',genTurtle);
