// Unscrew's building blocks: vectors, repeatable random numbers, colours, and parts with screw slots.
// real/real.js (the 3D models from Blender) and game.js (the 2D plates, finalize()) build levels with these.
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const Q=()=>new THREE.Quaternion();
const eul=(x=0,y=0,z=0)=>new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y,z));
const UPV=V(0,1,0);
function hashStr(s){let h=2166136261>>>0;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0}
function rng(seed){let a=hashStr(String(seed));const f=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  return{f:(lo=0,hi=1)=>lo+(hi-lo)*f(),i:(lo,hi)=>lo+Math.floor(f()*(hi-lo+1)),pick:a=>a[Math.floor(f()*a.length)],chance:p=>f()<p,
    shuffle:arr=>{for(let i=arr.length-1;i>0;i--){const j=Math.floor(f()*(i+1));[arr[i],arr[j]]=[arr[j],arr[i]]}return arr}}}
const srgb=hex=>new THREE.Color(hex).convertSRGBToLinear();
function shade(hex,k){const c=new THREE.Color(hex);const h={};c.getHSL(h);c.setHSL(h.h,h.s,Math.max(0,Math.min(1,h.l*k)));return '#'+c.getHexString()}

/* ----- parts: BLD is the level being built ----- */
let BLD=null;
const PROXY_MAT=new THREE.MeshBasicMaterial({visible:false});PROXY_MAT.userData.shared=true;
function partMat(hex,o={}){const m=new THREE.MeshStandardMaterial({roughness:.55,metalness:0,...o});m.color.copy(srgb(hex));return m}
function roundRectShape(w,h,r){const s=new THREE.Shape(),x=-w/2,y=-h/2;r=Math.max(0.001,Math.min(r,w/2-0.0005,h/2-0.0005));
  s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0,false);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2,false);
  s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI,false);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,1.5*Math.PI,false);return s}
function roundPolyShape(vs,r){const s=new THREE.Shape(),n=vs.length;const P=i=>vs[(i+n)%n];
  const toward=(a,b,d)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);return[a[0]+dx/L*d,a[1]+dy/L*d]};
  const o0=toward(P(0),P(1),r);s.moveTo(o0[0],o0[1]);
  for(let i=1;i<=n;i++){const v=P(i),a=toward(v,P(i-1),r),b=toward(v,P(i+1),r);s.lineTo(a[0],a[1]);s.quadraticCurveTo(v[0],v[1],b[0],b[1])}return s}
function roundedBoxGeo(w,h,d,r){r=Math.min(r,w*0.3,h*0.3,d*0.3);const iw=w-2*r,ih=h-2*r;
  const g=new THREE.ExtrudeGeometry(roundRectShape(iw,ih,Math.min(r,iw/2*0.9,ih/2*0.9)),{depth:Math.max(0.001,d-2*r),bevelEnabled:true,bevelThickness:r,bevelSize:r,bevelSegments:3,curveSegments:4});
  g.translate(0,0,-(d-2*r)/2);return g}
function addPart(geo,color,pos,quat,o={}){
  const mesh=new THREE.Mesh(geo,partMat(color,o.mat||{}));mesh.position.copy(pos);mesh.quaternion.copy(quat||Q());
  return regPart(mesh,o.proxy||geo,{...o,color})}
// Any mesh as a part: proxy is the closed shape screws and rays see. The 3D models (real/real.js) come in this way
function regPart(mesh,proxy,o={}){
  mesh.castShadow=true;mesh.receiveShadow=true;BLD.group.add(mesh);
  const pr=new THREE.Mesh(proxy,PROXY_MAT);pr.visible=false;mesh.add(pr);mesh.updateMatrixWorld(true);
  const p={id:BLD.parts.length,mesh,ray:pr,static:!!o.static,slots:[],screws:[],color:o.color,dead:false,alive:true,left:0};
  mesh.userData.part=p;pr.userData.part=p;BLD.parts.push(p);return p}
function addSlot(p,lp,ln,force=false){p.slots.push({p:lp.clone(),n:ln.clone().normalize(),force})}
