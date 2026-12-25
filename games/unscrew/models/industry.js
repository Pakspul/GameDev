// Unscrew 3D models: industry.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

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

