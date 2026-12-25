// Unscrew 3D models: landmarks and history.
// Each generator builds one model from the building blocks in kit.js and registers it with model().
// Catalogue, rules and recipe: docs/UNSCREW-MODELS.md. A new model also goes at the end of models/order.js.

function genLighthouse(R,cfg){
  const cx=cfg.cx,y0=pad(R,4.4,'#e3d3a2'),ph=Math.PI/2,pal=R.pick(PALS),red=R.pick(['#e8283a','#d9453d','#3d6fb8']),tx=0.8;
  // the tower: stacked, ever narrower segments, each a core clad with eight panels, in stripes
  const rs=[1.5,1.32,1.15,1.0].slice(0,cx>0.9?4:3),hs=rs.map((_,i)=>R.f(1.45,1.7)-i*0.05),segs=[];let y=y0;
  rs.forEach((r,i)=>{const c=cyl(r,hs[i],'#7c8695',V(tx,y+hs[i]/2,0),Q(),{top:false,sideN:8,phase:ph});
    segs.push(cladCyl(c,8,{cols:i%2?['#f4f1ea','#e6e1d6']:[red,shade(red,0.92)],phase:ph}));y+=hs[i]});
  // a door on a panel, a window on the door's own plate: three layers deep. Windows sit on a panel screw each
  const door=onFace(segs[0][0],'+z',0,-hs[0]/2+0.62,0.62,1.2,0.14,'#5b3f2e');
  if(cx>0.3)onFace(door,'+z',0,0.27,0.4,0.4,0.14,'#8fcdee');
  const wy=i=>axisOffs(hs[i])[1];
  win(segs[1][0],'+z',0,wy(1),0.66,0.66,0,{accent:'#f4f6fa'});
  if(cx>0.5)win(segs[1][4],'+z',0,wy(1),0.66,0.66,0,{accent:'#f4f6fa'});
  if(cx>0.7)win(segs[2][2],'+z',0,wy(2),0.62,0.62,0,{accent:'#f4f6fa'});
  if(cx>1.0)win(segs[rs.length-1][6],'+z',0,wy(rs.length-1),0.6,0.6,0,{accent:'#f4f6fa'});
  // the gallery: a disc with a railing, then the lamp room of glass panels under a cap
  const gR=2.0,rl=0.8,dTop=y+0.18;
  const disc=cyl(gR,0.18,'#6b7280',V(tx,y+0.09,0),Q(),{top:false,side:false});
  for(let k=0;k<8;k++){const a=(k+0.5)/8*Math.PI*2;addSlot(disc,V(Math.cos(a)*1.35,0.09,Math.sin(a)*1.35),UPV)}
  if(cx>0.2){const pr=gR-0.12;
    for(let k=0;k<8;k++){const a=k/8*Math.PI*2;box(0.26,0.7,0.26,'#4d5560',V(tx+Math.cos(a)*pr,dTop+0.35,Math.sin(a)*pr),eul(0,Math.PI/2-a,0),{faces:['+z']})}
    for(let k=0;k<8;k++){const am=(k+0.5)/8*Math.PI*2,rr=pr*Math.cos(Math.PI/8),len=2*pr*Math.sin(Math.PI/8)+0.26;
      faceSlot(box(len,0.14,0.26,'#9aa6b5',V(tx+Math.cos(am)*rr,dTop+0.77,Math.sin(am)*rr),eul(0,-am-Math.PI/2,0),{faces:[]}),'+y',0,0)}}
  const lh=1.2,lamp=cyl(rl,lh,'#4d5560',V(tx,dTop+lh/2,0),Q(),{top:false,sideN:6,phase:ph});
  cladCyl(lamp,6,{cols:['#bfe3f2','#d7f0fa'],phase:ph});
  const ch=0.95,cn=cone(rl+PT+0.2,ch,red,V(tx,dTop+lh+ch/2,0),Q(),{n:5});
  const ball=new THREE.Mesh(new THREE.SphereGeometry(0.14,12,10),partMat('#f2d16b'));ball.position.y=ch/2+0.05;decor(cn,ball);
  const rod=new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.025,0.6,6),partMat('#5b6270'));rod.position.y=ch/2+0.4;decor(cn,rod);
  // the keeper's house beside it. Its wall facing the tower has no screws: they would point at the tower's panels.
  // Panels 0.62 high, and the side panels run past the corner instead of posts (see the steam train)
  if(cx>0.15){const hx=-3.0,W=2.3,H=2.0,D=1.9,core=box(W,H,D,'#f1ece0',V(hx,y0+H/2,0.5),Q(),{faces:['+z','-z','-x']});
    plankFace(core,'-x',{w:0.62,color:pal.light});for(const f of['+z','-z'])plankFace(core,f,{w:0.62,color:pal.light,ext:2*PT});
    onFace(core,'+z',0.91,-0.3,0.7,1.4,0.14,pal.dark,{gap:PT});
    win(core,'+z',-0.91,0,0.5,0.5,PT,pal);
    if(cx>0.35)win(core,'-x',0,0,0.5,0.5,PT,pal);
    const pg=new THREE.ConeGeometry(2.0,1.15,4).toNonIndexed();pg.rotateY(Math.PI/4);pg.computeVertexNormals();
    polySlots(addPart(pg,red,V(hx,y0+H+0.575,0.5),Q(),{mat:{flatShading:true}}),4,R)}
  // rocks in the gaps between the directions the tower's panels point in
  for(const a of R.shuffle([22.5,202.5,247.5,112.5]).slice(0,1+Math.round(cx*1.5))){const t=a*Math.PI/180;blob(R.f(0.34,0.46),'#a3a7ad',V(tx+Math.cos(t)*2.9,y0+0.3,Math.sin(t)*2.9),R,3)}
}
model('lighthouse','landmarks',genLighthouse);
