// Unscrew 3D models: vehicles.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genCamper(R,cfg){
  const cx=cfg.cx,pal=R.pick(PALS),acc=R.pick(PALS.filter(p=>p!==pal)),CR='#f4f1ea',FR='#3d4450',TY='#2d3138';
  const L=R.f(4.3,4.7),Wd=R.f(1.95,2.05),H=R.f(1.85,1.95),wr=0.38,y0=0.3,yb=y0+2*wr+0.02;
  const ground=box(L+4.6,0.3,Wd+5.6,'#b9d39a',V(0,0.15,0),Q(),{static:true,r:0.06});
  const road=new THREE.Mesh(new THREE.BoxGeometry(L+4.6,0.02,Wd+1.4),partMat('#8d929c'));road.position.y=0.16;decor(ground,road);
  for(let i=-2;i<=2;i++){const ln=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.02,0.1),partMat('#f4f1ea'));ln.position.set(i*1.5,0.17,-Wd/2-0.45);decor(ground,ln)}
  // wheels sit fully under the body, so they never cover a body panel; their one screw faces outward
  for(const sx of[-1,1])for(const sz of[-1,1]){const w=cyl(wr,0.36,TY,V(sx*(L/2-0.85),y0+wr,sz*(Wd/2-0.1)),eul(sz*Math.PI/2,0,0),{side:false});
    const hub=new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.04,20),partMat('#d9dee6',{metalness:.4,roughness:.35}));hub.position.y=0.19;decor(w,hub)}
  // body: a core with three bands of panels (two in the body colour, cream on top), 0.62 high so screws stay 0.52 apart
  const core=box(L,H,Wd,'#5b6270',V(0,yb+H/2,0),Q(),{faces:['+x','-x','+z','-z']});
  const chassis=new THREE.Mesh(new THREE.BoxGeometry(L-0.5,0.3,Wd-0.5),partMat('#3d4450'));chassis.position.y=-H/2-0.15;decor(core,chassis);
  const bands=[pal.main,shade(pal.main,0.93),CR];
  for(const f of['+z','-z'])plankFace(core,f,{w:0.62,cols:bands});
  for(const f of['+x','-x'])plankFace(core,f,{w:0.62,cols:bands,ext:2*PT});
  // windows, doors and lights are centred on the panel screws (axisOffs), so each one fully covers a screw or misses it
  const pw=H/3,b0=-H/2+pw/2,b1=0,bt=H/2-pw/2,cols=axisOffs(L),cab=cols[2],ends=axisOffs(Wd+2*PT)[1];
  for(const f of['+z','-z']){const s=f==='+z'?1:-1; // on -z the u axis runs backwards, so the cab is at -cab
    win(core,f,s*cab,bt,0.8,pw-0.12,PT,pal,{frame:FR});
    if(cx>0.2)win(core,f,0,bt,1.1,pw-0.12,PT,pal,{frame:FR});
    if(cx>0.5)win(core,f,-s*cab,bt,0.9,pw-0.12,PT,pal,{frame:FR});
    if(cx>0.3){const cd=onFace(core,f,s*cab,(b0+b1)/2,0.85,2*pw-0.1,0.14,shade(pal.main,0.85),{gap:PT});
      const hd=new THREE.Mesh(new THREE.BoxGeometry(0.22,0.05,0.05),partMat('#d9dee6',{metalness:.5}));hd.position.set(-s*0.25,0.2,0.09);decor(cd,hd)}}
  const sd=onFace(core,'+z',0,(b0+b1)/2,1.1,2*pw-0.1,0.14,pal.main,{gap:PT});
  const sh=new THREE.Mesh(new THREE.BoxGeometry(0.05,0.3,0.05),partMat('#d9dee6',{metalness:.5}));sh.position.set(-0.42,0.15,0.09);decor(sd,sh);
  if(cx>0.6)onFace(core,'-z',0,b1,0.6,0.4,0.14,'#c9ccd3',{gap:PT});
  // front: wide windscreen, headlights, grille; back: window, tail lights, spare wheel
  win(core,'+x',0,bt,2.0,pw-0.12,PT,pal,{frame:FR});
  for(const s of[-1,1]){const hl=cyl(0.21,0.16,'#fff6d6',V(L/2+PT+0.08,yb+H/2+b0,s*ends),eul(0,0,-Math.PI/2),{side:false,mat:{emissive:srgb('#fff2b0'),emissiveIntensity:.25}});
    const rim=new THREE.Mesh(new THREE.CylinderGeometry(0.25,0.25,0.12,24),partMat('#d9dee6',{metalness:.4}));rim.position.y=-0.03;decor(hl,rim)}
  onFace(core,'+x',0,b0,0.9,0.36,0.14,'#c9ccd3',{gap:PT,noAnchor:true});
  if(cx>0.4)onFace(core,'+x',0,b1,1.0,0.4,0.14,CR,{gap:PT,noAnchor:true});
  win(core,'-x',0,bt,1.2,pw-0.12,PT,pal,{frame:FR});
  for(const s of[-1,1])onFace(core,'-x',s*ends,b0,0.36,0.36,0.14,'#e8283a',{gap:PT,noAnchor:true});
  const sp=cyl(wr,0.22,TY,V(-(L/2+PT+0.11),yb+pw,0),eul(0,0,Math.PI/2),{side:false});
  const spc=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,0.03,20),partMat(acc.main));spc.position.y=0.115;decor(sp,spc);
  // bumpers hang below the lowest panel screws
  for(const s of[-1,1])box(0.3,0.3,Wd+0.2,'#c9ccd3',V(s*(L/2+PT+0.15),yb-0.05,0),Q(),{faces:[s>0?'+x':'-x','+y']});
  // roof, roof box and rails
  const roof=box(L+2*PT+0.1,0.2,Wd+2*PT+0.1,CR,V(0,yb+H+0.1,0),Q(),{faces:['+y']});
  if(cx>0.35)onFace(roof,'+y',-0.3,0,1.9,1.2,0.42,acc.main,{faces:['+y','+z','-z'],r:0.12});
  if(cx>0.65)for(const s of[-1,1])onFace(roof,'+y',0,s*(Wd/2-0.05),L*0.85,0.16,0.16,'#5b6270',{noAnchor:true});
  // awning over the sliding door, held up by two poles; it hangs above the window screws
  if(cx>0.55){const aw=box(2.2,0.1,1.3,acc.light,V(0,yb+H-0.1,Wd/2+PT+0.72),eul(0.12,0,0),{faces:['+y']});
    for(let i=0;i<4;i++){const st=new THREE.Mesh(new THREE.BoxGeometry(0.28,0.012,1.3),partMat(acc.main));st.position.set(-0.825+i*0.55,0.056,0);decor(aw,st)}
    const ph=yb+H-0.25-y0;for(const s of[-1,1]){const pole=new THREE.Mesh(new THREE.CylinderGeometry(0.03,0.03,ph,8),partMat('#9aa6b5'));pole.position.set(s*1.0,-ph/2,0.6);decor(aw,pole)}}
  // camping table and two stools in front
  if(cx>0.85){const tz=Wd/2+2.0,tb=box(1.0,0.08,0.7,WOOD[0],V(0.2,y0+0.72,tz),Q(),{faces:['+y']});
    for(const[lx,lz]of[[-0.4,-0.27],[0.4,-0.27],[-0.4,0.27],[0.4,0.27]]){const lg=new THREE.Mesh(new THREE.CylinderGeometry(0.03,0.03,0.68,6),partMat('#9aa6b5'));lg.position.set(lx,-0.38,lz);decor(tb,lg)}
    for(const s of[-1,1]){const st=box(0.42,0.1,0.42,acc.main,V(0.2+s*0.95,y0+0.45,tz),Q(),{faces:['+y']});
      const lg=new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.06,0.4,8),partMat('#9aa6b5'));lg.position.y=-0.24;decor(st,lg)}}
}
model('camper','vehicles',genCamper);
