import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export const paint=(color,o)=>new T.MeshPhysicalMaterial({color,roughness:.32,clearcoat:.7,clearcoatRoughness:.22,...o});
export const WHITE=paint(0xf6f8ff),BLUE=paint(0x1b50d6),SKY=paint(0x5b8af0),NIGHT=paint(0x0d1738,{roughness:.6,clearcoat:0,specularIntensity:.25,envMapIntensity:.4}),GOLD=paint(0xf7b30c,{metalness:.25,roughness:.28}),RED=paint(0xe8483f),GREEN=paint(0x18a66a),INK=paint(0x0e1b3d);
export const mesh=(g,m,p,to)=>{const x=new T.Mesh(g,m);if(p)x.position.set(...p);x.castShadow=x.receiveShadow=true;if(to)to.add(x);return x};
export const block=(w,h,d,r)=>new RoundedBoxGeometry(w,h,d,5,r);
export const cap=(r,l)=>new T.CapsuleGeometry(r,l,6,18),ball=r=>new T.SphereGeometry(r,28,20),cyl=(a,b,h)=>new T.CylinderGeometry(a,b,h,40);
const smooth=p=>{const c=new T.CatmullRomCurve3(p.map(q=>new T.Vector3(q[0],q[1],0)));return c.getPoints(56).map(q=>new T.Vector2(Math.max(0,q.x),q.y))};
export function canvasTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw(g,w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.g=g;return t}
export const flat=(w,h,tex)=>new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:true,toneMapped:false,depthWrite:false}));
/* a thick rounded tile with a drawing on its front */
export function tile(w,h,draw,mat=WHITE,res=300,d=.16){const g=new T.Group();mesh(block(w,h,d,Math.min(.075,d/2.1)),mat,null,g);if(draw){const f=flat(w*.96,h*.96,canvasTex(w*res|0,h*res|0,draw));f.position.z=d/2+.006;g.add(f);g.face=f}return g}
export const LOGO=[[[10,36],[48,36],[48,180],[10,180]],[[54,36],[97,88],[97,146],[54,94]],[[103,88],[146,6],[146,82],[103,146]],[[152,6],[190,6],[190,180],[152,180]]];
export const poly=(pts,k,ox,oy,depth,bev=0)=>{const s=new T.Shape();pts.forEach(([x,y],i)=>s[i?'lineTo':'moveTo']((x-ox)/k,(oy-y)/k));return new T.ExtrudeGeometry(s,{depth,bevelEnabled:!!bev,bevelThickness:bev,bevelSize:bev*.9,bevelOffset:-bev*.9,bevelSegments:4})};

export function robot(){
 const bot=new T.Group(),hips=new T.Group();bot.add(hips);
 const legs=[-1,1].map(s=>{const l=new T.Group();l.position.set(s*.32,.78,0);mesh(cap(.15,.34),SKY,[0,-.28,0],l);mesh(block(.44,.27,.66,.13),BLUE,[s*.01,-.645,.09],l);bot.add(l);return l});
 const torso=mesh(new T.LatheGeometry(smooth([[0,0],[.3,.01],[.52,.1],[.66,.32],[.7,.6],[.64,.92],[.5,1.16],[.3,1.28],[0,1.31]]),48),WHITE,[0,.66,0],hips);torso.scale.z=.86;
 const belt=mesh(new T.TorusGeometry(.695,.05,14,60),BLUE,[0,1.12,0],hips);belt.rotation.x=Math.PI/2;belt.scale.y=.86;
 const badge=new T.Group();badge.position.set(0,1.44,.565);badge.rotation.x=-.24;hips.add(badge);
 LOGO.forEach((p,i)=>badge.add(new T.Mesh(poly(p,440,100,93,.05),new T.MeshBasicMaterial({color:[0x1b50d6,0x5b8af0,0xf7b30c,0x1b50d6][i],toneMapped:false}))));
 mesh(cyl(.2,.24,.2),SKY,[0,1.99,0],hips);
 const head=new T.Group();head.position.set(0,2.06,0);hips.add(head);
 mesh(block(1.9,1.42,1.24,.44),WHITE,[0,.72,0],head);mesh(block(1.52,.98,.2,.09),NIGHT,[0,.72,.56],head);
 [-1,1].forEach(s=>{mesh(cyl(.29,.29,.18),BLUE,[s,.72,0],head).rotation.z=Math.PI/2;mesh(new T.TorusGeometry(.2,.045,12,36),GOLD,[s*1.09,.72,0],head).rotation.y=Math.PI/2});
 const ant=new T.Group();ant.position.set(0,1.4,0);head.add(ant);mesh(cyl(.045,.06,.34),SKY,[0,.16,0],ant);const bulb=paint(0xf0a412,{emissive:0xffb400,emissiveIntensity:.3});mesh(ball(.15),bulb,[0,.4,0],ant);
 const tex=canvasTex(768,495,()=>{});const fc=flat(1.4,.9,tex);fc.position.set(0,.72,.668);head.add(fc);
 const g=tex.g;
 const pill=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x-w/2,y-h/2,w,h,Math.min(r,w/2,h/2));g.fill()};
 /* f: mood, lx, ly, shut, open(0-1), wide(0-1), chart(0-1) */
 const face=f=>{g.setTransform(1.5,0,0,1.5,0,0);g.clearRect(0,0,512,330);const cx=256+f.lx*34,cy=126-f.ly*20,C='#8FD0FF';
  if(f.chart>0){[.42,.62,.5,.78,1].forEach((v,i)=>{const k=Math.max(0,Math.min(1,f.chart*2.2-i*.22)),h=26+190*v*k;g.fillStyle=i==4?'#FFC445':'#9DBBFF';pill(116+i*70,266-h/2,46,h,12)});tex.needsUpdate=true;return}
  g.fillStyle=g.strokeStyle=C;g.lineCap='round';
  [-1,1].forEach(s=>{const x=cx+s*102;g.lineWidth=22;
   if(f.mood=='happy'||(f.mood=='wink'&&s==1)){g.beginPath();g.arc(x,cy+24,40,Math.PI*1.08,Math.PI*1.92);g.stroke()}
   else if(f.mood=='star'){g.fillStyle='#FFC445';g.beginPath();for(let i=0;i<10;i++){const r=i%2?23:54,a=i*Math.PI/5-Math.PI/2;g.lineTo(x+r*Math.cos(a),cy+r*Math.sin(a))}g.closePath();g.fill();g.fillStyle=C}
   else if(f.mood=='wow'){pill(x,cy,78,Math.max(12,104*(1-f.shut)),40);if(f.shut<.4){g.fillStyle='#fff';g.beginPath();g.arc(x+14,cy-22,12,0,7);g.fill();g.fillStyle=C}}
   else if(f.mood=='sad'){pill(x,cy+6,58,Math.max(12,76*(1-f.shut)),30);g.lineWidth=14;g.beginPath();g.moveTo(x-s*38,cy-66);g.lineTo(x+s*36,cy-46);g.stroke()}
   else{pill(x,cy,62,Math.max(12,92*(1-f.shut)),31);if(f.shut<.4){g.fillStyle='#fff';g.beginPath();g.arc(x+10,cy-22,9,0,7);g.fill();g.fillStyle=C}}});
  const my=cy+92,o=f.open;
  if(o>.07){const w=(52+64*f.wide)*(.78+.22*o)+(f.mood=='happy'||f.mood=='star'?18:0),h=16+72*o*(1-.35*f.wide);
   g.beginPath();if(f.mood=='sad')g.ellipse(cx,my,w/2,h/2,0,0,7);else{const t=my-h*.42;g.moveTo(cx-w/2,t+6);g.quadraticCurveTo(cx-w/2,t,cx-w/2+8,t);g.lineTo(cx+w/2-8,t);g.quadraticCurveTo(cx+w/2,t,cx+w/2,t+6);g.bezierCurveTo(cx+w/2,t+h*1.1,cx+w*.28,t+h*1.15,cx,t+h*1.15);g.bezierCurveTo(cx-w*.28,t+h*1.15,cx-w/2,t+h*1.1,cx-w/2,t+6)}
   g.fill();if(h>40){g.save();g.clip();g.fillStyle='#FF8E7A';g.beginPath();g.ellipse(cx,my+h*.62,w*.34,h*.34,0,0,7);g.fill();g.restore()}}
  else{g.lineWidth=14;g.beginPath();if(f.mood=='sad')g.arc(cx,my+30,30,Math.PI*1.18,Math.PI*1.82);else{const r=f.mood=='calm'?30:44;g.arc(cx,my-r*.75,r,Math.PI*.14,Math.PI*.86)}g.stroke()}
  tex.needsUpdate=true};
 const arm=s=>{const sh=new T.Group();sh.position.set(s*.66,1.62,0);hips.add(sh);mesh(ball(.21),BLUE,null,sh);mesh(cap(.115,.42),WHITE,[0,-.34,0],sh);const el=new T.Group();el.position.y=-.66;sh.add(el);mesh(ball(.135),SKY,null,el);mesh(cap(.115,.34),WHITE,[0,-.3,0],el);const hand=new T.Group();hand.position.y=-.66;el.add(hand);mesh(ball(.2),BLUE,null,hand).scale.set(1,1.08,.8);mesh(cap(.06,.12),BLUE,[-s*.16,.02,.09],hand).rotation.z=-s*.7;return{sh,el,hand}};
 /* graduation cap */
 const hat=new T.Group();mesh(cyl(.62,.66,.3),INK,[0,.12,0],hat);const top=mesh(block(1.75,.09,1.75,.04),INK,[0,.32,0],hat);top.rotation.y=Math.PI/4;mesh(ball(.07),GOLD,[0,.4,0],hat);const tas=new T.Group();tas.position.set(.02,.4,.02);hat.add(tas);const cord=mesh(cap(.022,1.0),GOLD,[.42,-.01,.42],tas);cord.rotation.set(Math.PI/2,0,-Math.PI/4,'YXZ');cord.rotation.order='YXZ';cord.rotation.y=Math.PI/4;cord.rotation.x=Math.PI/2;cord.rotation.z=0;const hang=new T.Group();hang.position.set(.8,-.02,.8);tas.add(hang);mesh(cap(.022,.3),GOLD,[0,-.18,0],hang);mesh(cyl(.05,.09,.24),GOLD,[0,-.45,0],hang);hat.hang=hang;head.add(hat);hat.position.y=1.46;
 return{bot,hips,head,legs,L:arm(-1),R:arm(1),face,bulb,ant,hat};
}
/* a friendly person, simple shapes */
export function person(){
 const SKIN=paint(0xb9784a,{clearcoat:.15,roughness:.55}),HAIR=paint(0x1c1512,{clearcoat:.3,roughness:.5}),SHIRT=paint(0xf7b30c,{clearcoat:.1,roughness:.6}),TR=paint(0x22345f,{clearcoat:.1,roughness:.6});
 const g=new T.Group(),hips=new T.Group();g.add(hips);
 [-1,1].forEach(s=>{mesh(cap(.19,.62),TR,[s*.25,.62,0],g);mesh(block(.36,.24,.6,.1),WHITE,[s*.26,.12,.1],g)});
 const t=mesh(new T.LatheGeometry(smooth([[0,0],[.4,.02],[.5,.2],[.5,.7],[.56,1.15],[.42,1.38],[.2,1.46],[0,1.47]]),48),SHIRT,[0,.95,0],hips);t.scale.z=.72;
 mesh(cyl(.15,.17,.25),SKIN,[0,2.45,0],hips);
 const head=new T.Group();head.position.set(0,2.5,0);hips.add(head);const h=mesh(ball(.62),SKIN,[0,.6,0],head);h.scale.set(1,1.08,.95);
 [-1,1].forEach(s=>{mesh(ball(.13),SKIN,[s*.61,.55,0],head);mesh(ball(.065),INK,[s*.22,.62,.555],head);mesh(new T.TorusGeometry(.17,.022,10,32),INK,[s*.22,.62,.6],head);const b=mesh(cap(.025,.16),HAIR,[s*.23,.86,.555],head);b.rotation.z=Math.PI/2+s*.1});
 mesh(cap(.02,.06),INK,[0,.64,.62],head).rotation.z=Math.PI/2;mesh(ball(.075),SKIN,[0,.5,.62],head);
 const sm=mesh(new T.TorusGeometry(.17,.028,10,24,Math.PI*.7),paint(0xffffff),[0,.4,.555],head);sm.rotation.z=Math.PI*1.15;
 const hr=mesh(new T.SphereGeometry(.68,36,24,0,Math.PI*2,0,Math.PI*.5),HAIR,[0,.68,-.07],head);hr.rotation.x=-.3;hr.scale.set(1,1.02,1);[-.35,-.08,.2,.42].forEach((x,i)=>mesh(ball(.24),HAIR,[x,1.2-Math.abs(x)*.25,.22],head));
 const arm=s=>{const sh=new T.Group();sh.position.set(s*.55,2.12,0);hips.add(sh);mesh(ball(.2),SHIRT,null,sh);mesh(cap(.15,.4),SHIRT,[0,-.3,0],sh);const el=new T.Group();el.position.y=-.62;sh.add(el);mesh(cap(.115,.42),SKIN,[0,-.27,0],el);mesh(ball(.17),SKIN,[0,-.62,0],el);return{sh,el}};
 return{g,hips,head,L:arm(-1),R:arm(1)};
}
