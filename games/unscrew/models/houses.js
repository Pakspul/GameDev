// Unscrew 3D models: houses. Places people live in, seen from outside.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genCanalHouse(R,cfg){
  const cx=cfg.cx,y0=0.3,D=R.f(2.6,2.9),hz=-0.6,n=cx>0.7?3:cx>0.2?2:1,FR='#f4f1ea';
  const BR=R.shuffle([['#a3473a','#b5574a'],['#7e3a32','#8f4a40'],['#b8693f','#c7794d'],['#5f4b45','#6e5952']]);
  // narrow fronts (under 2.4), so each brick course has two screws near the ends and the middle stays free for windows
  const Ws=[...Array(n)].map(()=>R.f(2.05,2.35)),TW=Ws.reduce((a,b)=>a+b,0)+(n-1)*0.04;
  const ground=box(TW+3,0.3,D+5.2,'#c2b8a8',V(0,0.15,0),Q(),{static:true,r:0.06}),qz=(D+5.2)/2;
  const water=new THREE.Mesh(new THREE.BoxGeometry(TW+3,0.02,1.3),partMat('#4f9ec4',{roughness:.15}));water.position.set(0,0.16,qz-0.65);decor(ground,water);
  const quay=new THREE.Mesh(new THREE.BoxGeometry(TW+3,0.04,0.18),partMat('#8d8478'));quay.position.set(0,0.17,qz-1.37);decor(ground,quay);
  let x=-TW/2;
  Ws.forEach((W,i)=>{const hx=x+W/2;x+=W+0.04;
    const H=R.f(4.6,5.4),br=BR[i%BR.length],bc=[br[0],br[1]],end=[i===0&&'-x',i===n-1&&'+x'].filter(Boolean);
    const core=box(W,H,D,'#6b5f58',V(hx,y0+H/2,hz),Q(),{faces:['+z','-z',...end]});
    plankFace(core,'+z',{w:0.7,cols:bc});
    if(cx>0.4)plankFace(core,'-z',{w:0.7,cols:bc});
    if(cx>0.3)for(const f of end)plankFace(core,f,{w:0.7,cols:bc});
    // tall sash windows in pairs, a door on the ground floor; all end within 0.5 of the middle,
    // clear of the footprint of the brick courses' screws (0.69 from the middle on the narrowest front, minus 0.15)
    const fh=H/3,ds=R.pick([-1,1]);
    for(let k=1;k<3;k++)for(const s of[-1,1])win(core,'+z',s*0.27,-H/2+fh*(k+0.5),0.46,Math.min(1.25,fh-0.4),PT,null,{frame:FR});
    win(core,'+z',-ds*0.27,-H/2+fh*0.6,0.46,0.9,PT,null,{frame:FR});
    const door=onFace(core,'+z',ds*0.25,-H/2+0.86,0.5,1.62,0.14,R.pick(['#2f5d46','#7a2e2e','#24406b']),{gap:PT});
    const kn=new THREE.Mesh(new THREE.SphereGeometry(0.05,10,8),partMat('#f3cf5a',{metalness:.4}));kn.position.set(-ds*0.14,0,0.09);decor(door,kn);
    if(cx>0.5)onFace(door,'+z',0,0.62,0.38,0.28,0.14,FR);
    // the stoop belongs to the street: a screw on it would crowd the door's lowest screw
    const stoop=new THREE.Mesh(new THREE.BoxGeometry(0.6,0.16,0.44),partMat('#b9b2a6'));stoop.position.set(hx+ds*0.25,0.23,hz+D/2+PT+0.22);decor(ground,stoop);
    if(cx>0.6)for(let k=1;k<3;k++)win(core,'-z',0,-H/2+fh*(k+0.5),0.6,1.0,PT,null,{frame:FR});
    // stepped gable at the front; steps face only forward and up, so neighbouring gables never block each other
    const ns=cx>0.5?3:2,gz=hz+D/2+PT-0.17,top=y0+H;let gs=null;
    for(let k=0;k<ns;k++){const wk=W*(1-0.24*(k+0.5)*(3/ns)*0.85);gs=box(wk,0.6,0.34,br[0],V(hx,top+0.3+k*0.6,gz),Q(),{faces:['+z','+y']})}
    if(cx>0.35){const hb=box(0.3,0.3,0.8,'#5b3f2e',V(hx,top+ns*0.6-0.25,gz+0.17+0.4),Q(),{faces:['+y','+z']});
      const rope=new THREE.Mesh(new THREE.CylinderGeometry(0.015,0.015,0.6,6),partMat('#3d3a36'));rope.position.set(0,-0.45,0.3);decor(hb,rope);
      const hook=new THREE.Mesh(new THREE.TorusGeometry(0.06,0.015,6,12),partMat('#3d3a36'));hook.position.set(0,-0.78,0.3);decor(hb,hook)}
    // roof behind the gable, ridge running front to back; its screws sit near the ridge so they clear the neighbours
    const hA=0.6*ns-0.15,Lr=D+PT-0.34,g=prismX(W,hA,Lr);g.rotateY(-Math.PI/2);
    const roof=addPart(g,R.pick(['#4a4f5a','#5b4a44','#a8533f']),V(hx,top,hz-D/2+Lr/2),Q());
    for(const s of[-1,1])for(const zz of(cx>0.6?[-Lr/4,Lr/4]:[0]))addSlot(roof,V(s*W/2*0.35,hA*0.65,zz),V(s*hA,W/2,0));
    addSlot(roof,V(0,hA*0.3,-Lr/2),V(0,0,-1));
  });
  // a little boat moored in the canal (decoration)
  const hull=new THREE.Mesh(new THREE.BoxGeometry(1.8,0.22,0.6),partMat('#7a5236'));hull.position.set(TW/2-0.8,0.25,qz-0.6);decor(ground,hull);
}
model('canalhouse','houses',genCanalHouse);
