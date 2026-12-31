/* The speaking robot at the top of the home page: the promo film staged again for a wide space. rig.js is the robot itself. */
import * as T from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import {paint,WHITE,BLUE,SKY,GOLD,RED,GREEN,INK,mesh,block,cap,ball,cyl,canvasTex,flat,tile,LOGO,poly,robot,person} from './rig.js';
const F='Outfit, sans-serif',cl=x=>Math.max(0,Math.min(1,x)),ease=x=>{x=cl(x);return x*x*x*(x*(x*6-15)+10)},back=x=>{x=cl(x);return 1+2.4*(x-1)**3+1.4*(x-1)**2},span=(t,a,b)=>ease((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k;
const pop=(t,a,b=99,d=.42)=>Math.max(.0001,back((t-a)/d)*(1-ease((t-b)/.22)));
const show=(o,k)=>{o.visible=k>.002;o.scale.setScalar(Math.max(.001,k))};
const elastic=x=>x<=0?0:x>=1.4?1:1-Math.exp(-6*x)*Math.cos(13*x);
window.ready=(async()=>{
 const D=await(await fetch('data.json')).json();await document.fonts.load('800 80px Outfit');await document.fonts.load('600 80px Outfit');
 const w=(n,i)=>D.words.filter(q=>q[0]==n)[i][2];
 const W=1200,H=900,gl=new T.WebGLRenderer({canvas:document.getElementById('c'),alpha:true,antialias:true,preserveDrawingBuffer:true});
 gl.toneMapping=T.NeutralToneMapping;gl.toneMappingExposure=.88;gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFShadowMap;gl.setClearColor(0,0);gl.setSize(W,H,false);
 const S=new T.Scene(),cam=new T.PerspectiveCamera(26,W/H,1,80);S.environment=new T.PMREMGenerator(gl).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.45;S.add(new T.AmbientLight(0xdfe8ff,.75));
 const sun=new T.DirectionalLight(0xffffff,2.5);sun.position.set(-2.6,9,7);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.radius=7;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;Object.assign(sun.shadow.camera,{left:-6,right:6,top:7,bottom:-3,near:1,far:26});S.add(sun);const rim=new T.DirectionalLight(0x8fb0ff,1.4);rim.position.set(6,4,-4);S.add(rim);
 const shade=new T.ShadowMaterial({color:0x0c2a78,opacity:.24}),floor=new T.Mesh(new T.PlaneGeometry(60,40),shade);floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;S.add(floor);
 const R=robot();S.add(R.bot);const P=person();S.add(P.g);
 const grp=()=>{const g=new T.Group();S.add(g);return g};
 const txt=(g,s,x,y,sz,col='#0E1B3D',wt=800)=>{g.font=`${wt} ${sz}px ${F}`;g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y)};
 const tick=(g,x,y,r,col='#18A66A')=>{g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=r*.26;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(x-r*.42,y+r*.02);g.lineTo(x-r*.1,y+r*.34);g.lineTo(x+r*.46,y-r*.32);g.stroke()};

 /* scene 1: numbers that talk */
 const NUMS=[['+18%',GOLD,'#0E1B3D',-2.75,4.75,-.4],['−9%',RED,'#fff',2.75,4.9,-.5],['?',WHITE,'#1B50D6',-3.0,2.75,-.1],['42',BLUE,'#fff',3.0,2.8,-.1],['%',SKY,'#fff',1.35,5.35,-1]].map(([s,m,c,x,y,z],i)=>{const g=tile(s.length>2?1.25:.85,.8,(k,a,b)=>txt(k,s,a/2,b*.54,b*.6,c),m);g.p=[x,y,z];S.add(g);return g});
 /* scene 2: sales up, money gone */
 const bars=[.7,1.05,1.5,2.05].map((h,i)=>{const b=mesh(block(.42,1,.42,.05),i==3?GREEN:SKY,null,grp());b.parent.position.set(-2.55+i*.52,0,-1.2);b.position.y=.5;b.h=h;return b.parent.b=b,b.parent});
 const coin=()=>{const c=new T.Group();mesh(cyl(.36,.36,.14),GOLD,null,c);const r=mesh(new T.TorusGeometry(.3,.035,10,44),GOLD,[0,.065,0],c);r.rotation.x=Math.PI/2;S.add(c);return c};
 const pile=[...Array(9)].map((_,i)=>{const c=coin();c.i=i;return c});
 const rain=[...Array(26)].map((_,i)=>{const c=coin();c.r=[Math.sin(i*12.9898)*43758.5%1,Math.sin(i*78.233)*12543.1%1,Math.sin(i*39.42)*9631.7%1].map(x=>Math.abs(x));return c});
 /* scene 3: magnifier */
 const mag=new T.Group();mesh(new T.TorusGeometry(.62,.085,16,60),GOLD,null,mag);mesh(cap(.085,.62),BLUE,[0,-1.08,0],mag);const lens=mesh(new T.CircleGeometry(.6,48),paint(0x101b3f,{roughness:.1}),null,mag);lens.castShadow=false;const eyeT=canvasTex(300,300,g=>{g.fillStyle='#8FD0FF';g.beginPath();g.roundRect(92,48,116,204,58);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(172,104,20,0,7);g.fill()});const eye=flat(1.1,1.1,eyeT);eye.position.z=.02;mag.add(eye);S.add(mag);
 /* scene 4: calendar and three cards */
 const cal=tile(2.5,2.25,(g,a,b)=>{g.fillStyle='#1B50D6';g.beginPath();g.roundRect(0,0,a,b*.24,[30,30,0,0]);g.fill();txt(g,'EVERY MONTH',a/2,b*.125,b*.115,'#fff');const on=[1,3,8,10,15,17,22,24];for(let i=0;i<28;i++){const x=a*.075+(i%7)*a*.1235,y=b*.3+(i/7|0)*b*.167;g.fillStyle=on.includes(i)?'#F7B30C':'#C6D4F6';g.beginPath();g.roundRect(x,y,a*.1,b*.135,14);g.fill()}});S.add(cal);[-.7,.7].forEach(x=>mesh(cap(.06,.22),GOLD,[x,1.13,.04],cal));
 const head=(g,a,b,s)=>txt(g,s,a/2,b*.86,b*.135);
 const cards=[
  tile(1.72,1.9,(g,a,b)=>{[.3,.5,.4,.7].forEach((h,i)=>{g.fillStyle=i==3?'#F7B30C':'#1B50D6';g.beginPath();g.roundRect(a*(.14+i*.19),b*(.72-h*.8),a*.14,b*h*.8,10);g.fill()});head(g,a,b,'Report')}),
  tile(1.72,1.9,(g,a,b)=>{g.lineCap=g.lineJoin='round';g.lineWidth=20;g.strokeStyle='#1B50D6';g.beginPath();g.moveTo(a*.12,b*.62);g.lineTo(a*.32,b*.44);g.lineTo(a*.5,b*.52);g.stroke();g.setLineDash([4,36]);g.strokeStyle='#F7B30C';g.lineWidth=22;g.beginPath();g.moveTo(a*.5,b*.52);g.lineTo(a*.87,b*.15);g.stroke();g.setLineDash([]);head(g,a,b,'Forecast')}),
  tile(1.72,1.9,(g,a,b)=>{const v=[.55,.46,.28,.16,.34,.5,.62];v.forEach((h,i)=>{g.fillStyle=i==3?'#E8483F':'#5B8AF0';g.beginPath();g.roundRect(a*(.1+i*.117),b*(.72-h*.9),a*.085,b*h*.9,8);g.fill()});head(g,a,b,'Cash plan')})];
 cards.forEach(c=>S.add(c));
 const fee=tile(2.9,.72,(g,a,b)=>txt(g,'1 agreed fee',a/2,b*.54,b*.6),GOLD);S.add(fee);
 /* scene 5: one problem, a track, a file */
 const prob=grp();const pr=tile(2.1,2.1,(g,a,b)=>{[.3,.55,.42,.75].forEach((h,i)=>{g.fillStyle=i==2?'#E8483F':'#1B50D6';g.beginPath();g.roundRect(a*(.13+i*.2),b*(.86-h*.9),a*.14,b*h*.9,10);g.fill()});g.strokeStyle='#E8483F';g.lineWidth=13;g.lineJoin='round';g.beginPath();[[.56,0],[.5,.16],[.6,.26],[.49,.42]].forEach(q=>g.lineTo(q[0]*a,q[1]*b));g.stroke()}),ok=tile(2.1,2.1,(g,a,b)=>{[.3,.45,.6,.8].forEach((h,i)=>{g.fillStyle=i==3?'#F7B30C':'#1B50D6';g.beginPath();g.roundRect(a*(.13+i*.2),b*(.86-h*.9),a*.14,b*h*.9,10);g.fill()});tick(g,a*.2,b*.2,a*.12)});prob.add(pr,ok);
 const flag=(chk)=>{const g=new T.Group();mesh(cap(.05,2.9),WHITE,[0,1.45,0],g);const f=new T.Group();f.position.set(.05,2.45,0);g.add(f);const m=mesh(block(1.3,.85,.06,.03),chk?WHITE:GREEN,[.65,0,0],f);if(chk){const x=flat(1.28,.83,canvasTex(384,249,(k,a,b)=>{for(let i=0;i<6;i++)for(let j=0;j<4;j++){if((i+j)%2){k.fillStyle='#0E1B3D';k.fillRect(i*a/6,j*b/4,a/6,b/4)}}}));x.position.set(.65,0,.04);f.add(x)}else{const x=flat(1.28,.83,canvasTex(384,249,(k,a,b)=>txt(k,'START',a/2,b*.54,100,'#fff')));x.position.set(.65,0,.04);f.add(x)}g.f=f;S.add(g);return g};const fA=flag(0),fB=flag(1);
 const track=mesh(block(30,.1,1.7,.04),BLUE,[4,-.055,.1],grp());for(let i=0;i<30;i++)mesh(block(.5,.02,.12,.005),WHITE,[-10.5+i,.0,.1],track.parent);
 const days=tile(3.5,.72,(g,a,b)=>txt(g,'3 to 7 working days',a/2,b*.54,b*.5,'#fff'),BLUE);S.add(days);
 const file=tile(1.45,1.8,(g,a,b)=>{g.fillStyle='#18A66A';g.beginPath();g.roundRect(a*.08,b*.07,a*.84,b*.2,14);g.fill();txt(g,'YOUR FILE',a/2,b*.175,b*.1,'#fff');for(let i=0;i<5;i++)for(let j=0;j<3;j++){g.fillStyle=i==4&&j==2?'#F7B30C':'#C6D4F6';g.beginPath();g.roundRect(a*(.08+j*.29),b*(.33+i*.122),a*.26,b*.095,8);g.fill()}});S.add(file);
 /* scene 6: the real course pictures */
 const names='foundations excel budgeting variance forecasting threestatement aiagents aicash aipython aidcf aifraud kpi saas sql python aicfo aiboard aiclose'.split(' ');
 const tl=new T.TextureLoader(),wall=await Promise.all(names.map(async n=>{const t=await tl.loadAsync(`assets/thumbs/${n}.jpg`);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}));const W2=[...Array(35)].map((_,i)=>{const t=wall[(i*5+(i/5|0)*3)%18];const g=new T.Group();mesh(block(2.32,1.34,.12,.05),WHITE,null,g);const f=new T.Mesh(new T.PlaneGeometry(2.24,1.26),new T.MeshBasicMaterial({map:t,toneMapped:false}));f.position.z=.066;g.add(f);S.add(g);return g});
 const mist=new T.Mesh(new T.PlaneGeometry(40,24),new T.MeshBasicMaterial({color:0xe9effd,transparent:true,opacity:0,toneMapped:false,depthWrite:false}));mist.position.set(0,3,-2.2);S.add(mist);const free=grp();const ft=tile(3.7,1.5,(g,a,b)=>txt(g,'FREE!',a/2,b*.55,b*.88),GOLD,240,.34);free.add(ft);
 /* scene 7: checks */
 const list=tile(2.5,1.9,(g,a,b)=>{[0,1,2].forEach(i=>{g.fillStyle='#C6D4F6';g.beginPath();g.roundRect(a*.3,b*(.17+i*.27),a*(.6-i*.09),b*.11,16);g.fill();g.lineWidth=7;g.strokeStyle='#B9C8EE';g.beginPath();g.arc(a*.165,b*(.225+i*.27),b*.075,0,7);g.stroke()})});S.add(list);const ticks=[0,1,2].map(i=>{const f=flat(.46,.46,canvasTex(160,160,g=>tick(g,80,80,72)));f.position.set(-.83,.5-i*.49,.1);list.add(f);return f});
 /* scene 8: the logo as a profit bridge */
 const M=grp(),goldM=paint(0xf7b30c,{emissive:0xf7b30c,emissiveIntensity:0,metalness:.15,roughness:.3});const mp=LOGO.map((p,i)=>{const g=new T.Group();mesh(poly(p,38,100,180,.62,.05),[BLUE,SKY,goldM,BLUE][i],null,g);M.add(g);return g});const glow=new T.PointLight(0xffc04a,0,9,1.6);S.add(glow);
 const conf=[...Array(70)].map((_,i)=>{const m=mesh(block(.16,.1,.02,.008),[GOLD,BLUE,WHITE,SKY,GREEN][i%5],null,S);m.castShadow=false;m.r=[1,2,3,4].map(k=>Math.abs(Math.sin((i+1)*k*127.1)*43758.5453)%1);return m});
 const BURST=[[33.98,.1,3.2,.2],[7.05,0,4.2,0],[24.9,0,4.4,-.4],[30.15,0,5,-.6],[36.0,-1.7,4.4,-.2],[38.45,0,5,0]];

 /* poses: arms [shoulder z, x, elbow z] mirrored for the left arm */
 const K=[ // t, {channels}
 [-1,{x:0,z:0,yaw:0,lean:.12,hy:0,hp:.05,hr:.1,Lz:.25,Lx:0,Le:.2,Rz:.35,Rx:-2.0,Re:.1,sy:1}],
 [.75,{hr:-.12,Rz:.3,Rx:-1.6,Re:-.1,lean:.2}],[1.8,{lean:.02,Rz:1.0,Rx:-.4,Re:1.0,Lz:1.0,Lx:-.4,Le:1.0,hr:.06}],[2.9,{hr:-.08,Rz:1.5,Re:.9,Lz:.7}],
 [4.1,{x:.3,yaw:-.25,hy:-.35,hr:0,Lz:1.75,Lx:-.3,Le:.2,Rz:.3,Rx:0,Re:.2}],[5.2,{yaw:.1,hy:.35,hp:.25,Lz:.9,Lx:-.5,Le:1.1,Rz:.9,Rx:-.5,Re:1.1,hr:.12}],[6.0,{hr:-.14,hp:.02,hy:0}],
 [6.95,{x:0,yaw:0,lean:0,hy:0,hp:0,hr:.08,Rz:2.35,Rx:-.12,Re:.8,Lz:.3,Lx:0,Le:.25}],[9.15,{Rz:.95,Rx:-1.35,Re:-1.25,hr:-.1,lean:.1,Lz:.7,Le:1}],
 [11.0,{x:1.15,yaw:-.3,lean:0,hy:-.1,hr:.05,Rz:.4,Rx:0,Re:.3,Lz:1.75,Lx:-.35,Le:.1}],[13.0,{hr:-.08,Lz:1.45,Rz:1.1,Rx:-.4,Re:1.1}],
 [14.55,{x:0,yaw:0,hy:-.4,hp:-.22,hr:0,Lz:2.5,Lx:-.2,Le:.1,Rz:.3,Rx:0,Re:.2}],[15.4,{hy:0,hp:-.28,Lz:.5,Rz:2.75,Re:.15}],[16.35,{hy:.4,Rz:2.35,Re:0}],[17.0,{hy:0,hp:0,hr:.08,Lz:1.0,Lx:-.4,Le:1,Rz:1,Rx:-.4,Re:1}],[17.75,{Lz:.55,Lx:-1.15,Le:-.35,Rz:.55,Rx:-1.15,Re:-.35,hp:.12,hr:-.06}],
 [19.0,{x:-1.05,yaw:.3,hy:.35,hp:-.05,hr:.12,Lz:.6,Lx:-.3,Le:1.1,Rz:1.6,Rx:-.4,Re:.25}],[20.55,{hr:0,Rz:2.6,Rx:-.5,Re:.3}],[20.8,{Rz:1.3,Rx:-1.0,Re:0,lean:.14}],[21.3,{lean:0,hy:-.1,hr:-.1,Lz:2.3,Lx:0,Le:.4,Rz:1.7,Rx:-.2}],
 [22.55,{x:0,yaw:1.05,hy:-.35,hr:0,lean:.16,Lz:.25,Lx:0,Le:.1,Rz:.25,Rx:0,Re:.1}],[24.15,{yaw:0,lean:0,hy:0,hr:.08,Lz:.42,Lx:-1.2,Le:-.35,Rz:.42,Rx:-1.2,Re:-.35}],
 [25.45,{x:0,hr:0,Lz:.3,Lx:0,Le:.2,Rz:.3,Rx:0,Re:.2}],[26.9,{Lz:1.8,Lx:-.3,Le:.4,Rz:1.8,Rx:-.3,Re:.4,hr:.08,hp:-.08}],[28.4,{hr:-.08,Rz:1.2,Re:1,Lz:2.2}],[29.95,{Lz:2.5,Rz:2.5,Le:.3,Re:.3,hr:0,hp:-.1}],
 [31.45,{x:-1.15,yaw:.12,hy:0,hp:0,Lz:.7,Lx:-1.2,Le:-.3,Rz:.7,Rx:-1.2,Re:-.3}],[32.55,{yaw:.35,hy:.45,hr:.08,Lz:.4,Lx:0,Le:.3,Rz:.9,Rx:-.4,Re:.9}],[33.85,{Rz:2.68,Rx:0,Re:0,hr:-.05,hy:.35}],
 [34.75,{x:2.15,z:.3,yaw:-.3,hy:-.35,hp:-.1,hr:0,Lz:2.2,Lx:-.3,Le:.15,Rz:.3,Rx:0,Re:.2}],[36.0,{hy:0,hr:.08,Lz:.4,Le:.3,Rz:2.4,Rx:-.1,Re:.7}],[37.4,{yaw:-.15,hr:.08,Rz:2.35,Rx:-.12,Re:.8,Lz:.35,Lx:0,Le:.3,hp:0}],[38.2,{hr:0,Lz:2.5,Le:.3,Rz:2.5,Re:.3}],[39.6,{hr:.1,Lz:.5,Le:.8}]];
 const CH={};K.forEach(([t,o])=>{for(const k in o)(CH[k]=CH[k]||[]).push([t,o[k]])});
 const val=(k,t)=>{const L=CH[k];if(!L)return 0;let v=L[0][1];for(let i=1;i<L.length;i++){const[a,b]=L[i];if(t<a)break;const d=(k=='x'||k=='z')?.5:.4;v=mix(v,b,(k=='x'||k=='z')?ease((t-a)/d):back((t-a)/d))}return v};
 const MOOD=[[0,'wow'],[.75,'wink'],[1.7,'calm'],[4.3,'happy'],[5.15,'sad'],[6.95,'happy'],[8.5,'calm'],[11.1,'calm'],[13,'happy'],[14.5,'calm'],[17,'happy'],[19.1,'sad'],[20.75,'happy'],[22.6,'calm'],[24.2,'happy'],[25.6,'calm'],[26.9,'star'],[28.3,'calm'],[29.85,'star'],[31.5,'calm'],[32.5,'calm'],[33.9,'happy'],[34.9,'wow'],[36,'happy'],[38.4,'star'],[39.5,'happy']];
 // camera: t, x, y, z, look x, look y
 const C=[[0,.2,2.9,9.6,.1,3.05],[.75,.1,2.95,9.0,.08,3.05],[1.75,-.1,2.95,8.8,0,3.05],[2.25,.2,3.4,14.2,0,3.05],[4,-.2,3.4,13.6,0,3.05],[4.45,.3,3.2,12.4,-.1,2.6],[6.8,-.2,3.2,11.8,-.1,2.55],[7.1,0,3.2,12.4,0,2.75],[9,.2,3.2,11.8,0,2.75],[9.4,0,3.2,9.6,.1,3],[10.9,0,3.2,9.2,.1,3],[11.3,-.3,3.3,13,-.2,2.75],[14.3,.3,3.3,12.4,-.2,2.75],[14.8,0,3.5,15.4,0,3.2],[18.8,.2,3.5,14.9,0,3.2],[19.3,.4,3.3,12.4,.1,2.65],[22.4,-.3,3.3,11.9,.1,2.65],[22.8,.9,3.2,13.2,0,2.7],[24,.3,3.2,12.8,0,2.7],[24.5,0,3.2,11.6,0,2.7],[25.3,0,3.2,11.2,0,2.7],[25.75,0,3.2,14.2,0,3],[29.7,.2,3.2,13.6,0,3],[30.15,0,3.1,13.4,0,2.9],[31.3,0,3.1,13,0,2.9],[31.75,.3,3.4,14.2,.1,3.05],[34.6,-.2,3.4,13.8,.1,3.05],[35.1,.7,3.2,14.4,0,2.7],[37.6,.3,3.2,13.8,0,2.7],[38.1,0,3.2,13.8,0,2.7],[41,0,3.2,13.4,0,2.7]];
 const jump=(t,a,h=.6,d=.55)=>t>a&&t<a+d?h*Math.sin(Math.PI*(t-a)/d):0,squash=(t,a)=>t>a&&t<a+.35?-.1*Math.sin((t-a)/.35*Math.PI*2)*(1-(t-a)/.35):0;
 const JUMPS=[[6.75,.9],[13.05,.4],[20.7,.7],[24.95,.5],[29.85,.8],[30.6,.6],[36,.7],[38.35,.9]];

 window.frame3=t=>{
  const fi=Math.min(D.mouth.length-1,t*30|0),[op,wd]=D.mouth[fi];
  let mood='calm';MOOD.forEach(m=>{if(t>=m[0])mood=m[1]});
  const b=(t+.9)%3.1,shut=b<.15?Math.sin(b/.15*Math.PI):0;
  const run=span(t,22.6,22.75)*(1-span(t,23.95,24.15)),ph=t*21;
  R.face({mood,lx:val('hy',t)*.9+Math.sin(t*.9)*.12,ly:-val('hp',t)*1.4,shut,open:op,wide:wd,chart:t>3.35&&t<4.0?span(t,3.35,3.8)*.99+.01:0});
  let y=0,sq=0;JUMPS.forEach(([a,h])=>{y+=jump(t,a,h);sq+=squash(t,a-.12)*.6+squash(t,a+.55)});y+=run*Math.abs(Math.sin(ph))*.16;
  const beat=Math.max(0,1-((t+.0)%.5)/.5)**2*.035*(t>7?1:0);
  R.bot.position.set(val('x',t),y,val('z',t));R.bot.rotation.y=val('yaw',t)+(t>31.7&&t<32.45?ease((t-31.75)/.65)*Math.PI*2:0);R.bot.scale.set(1-sq*.6,1+sq-beat,1-sq*.6);
  R.hips.position.y=Math.sin(t*4.2)*.015;R.hips.rotation.x=val('lean',t);R.hips.rotation.z=Math.sin(t*2.1)*.015;
  R.head.rotation.set(val('hp',t)-op*.07+Math.sin(t*5)*.012,val('hy',t),val('hr',t)+Math.sin(t*6.3)*.02);
  R.ant.rotation.z=Math.sin(t*9)*.08+(y?.15*Math.sin(t*20):0);R.bulb.emissiveIntensity=.25+op*1.3;
  const wav=(span(t,7.0,7.3)*(1-span(t,8.9,9.1))+span(t,37.5,37.7)*(1-span(t,38.0,38.2))+span(t,36.1,36.3)*(1-span(t,37.3,37.5))+span(t,39.7,39.9))*Math.sin(t*12)*.38,knock=t<.75?Math.sin(Math.min(1,cl((t-.05)/.6))*Math.PI*4)*.16:0,cheer=(span(t,29.9,30.1)*(1-span(t,31.2,31.4))+span(t,38.3,38.5)*(1-span(t,39.4,39.6)))*Math.sin(t*16)*.2,g=Math.sin(t*5.5)*.05*(op>.05?1:.3);
  R.L.sh.rotation.set(val('Lx',t)+run*Math.sin(ph)*1.1,0,-val('Lz',t)-cheer-g);R.L.el.rotation.set(-run*1.3,0,-val('Le',t)-cheer);
  R.R.sh.rotation.set(val('Rx',t)+knock-run*Math.sin(ph)*1.1,0,val('Rz',t)+cheer+g);R.R.el.rotation.set(-run*1.3,0,val('Re',t)+wav+cheer);
  R.legs[0].rotation.x=-run*Math.sin(ph)*.9+(y>.05&&!run?-.25:0);R.legs[1].rotation.x=run*Math.sin(ph)*.9+(y>.05&&!run?.3:0);
  /* hat */
  const hk=t>26.15&&t<31.35;R.hat.visible=hk;if(hk){const k=cl((t-26.15)/.4);R.hat.position.y=1.42+(1-k*k)*4;R.hat.rotation.z=(1-k)*.5+Math.sin((t-26.55)*14)*.08*Math.exp(-Math.max(0,t-26.55)*4);R.hat.hang.rotation.z=Math.sin(t*6)*.25}R.ant.visible=!(t>26.5&&t<31.35);
  /* 1 */ NUMS.forEach((g,i)=>{show(g,pop(t,1.95+i*.2,3.95+i*.03));g.position.set(g.p[0]+Math.sin(t*1.7+i*2)*.07,g.p[1]+Math.sin(t*2.6+i)*.12,g.p[2]);g.rotation.set(0,Math.sin(t*2+i)*.35,Math.sin(t*1.9+i*1.3)*.12)});
  /* 2 */ bars.forEach((g,i)=>{const k=pop(t,4.3+i*.13,6.75);g.visible=k>.002;g.b.scale.set(1,Math.max(.01,g.b.h*k),1);g.b.position.y=g.b.h*k/2});
  pile.forEach((c,i)=>{const n=8-i,go=5.2+n*.13,k=t<go?pop(t,4.15+i*.03):1-ease((t-go)/.3);c.visible=k>.002&&t<6.9;c.scale.setScalar(Math.max(.001,k));c.position.set(1.95+Math.sin(i*2.1)*.05,.08+i*.155+Math.max(0,t-go)*5.5,.3);c.rotation.set(t>go?(t-go)*14:0,0,0)});
  /* 3 */ const mk=pop(t,9.2,10.85);show(mag,mk);mag.position.set(.37+Math.sin(t*3)*.05,3.02+Math.sin(t*2.3)*.04,1.65);mag.rotation.z=.5+Math.sin(t*3)*.05;eye.rotation.z=-mag.rotation.z;eye.scale.set(1,b<.15?Math.max(.12,1-shut):1,1);
  /* 4 */ show(cal,pop(t,11.35,14.45)*.98);cal.position.set(-1.75,3.7+Math.sin(t*2)*.05,-.3);cal.rotation.set(0,.22+Math.sin(t*1.5)*.06,.03);
  cards.forEach((c,i)=>{const a=[w('a2',1),w('a2',3),w('a2',5)-.1][i]-.12;show(c,pop(t,a,18.95+i*.04));c.position.set((i-1)*2.55,(i==1?5.3:3.95)+Math.sin(t*2.4+i)*.06,0);c.rotation.set(0,(1-i)*.12+(1-ease((t-a)/.5))*2.2,(1-i)*.04)});
  show(fee,pop(t,w('a2',8)-.15,18.95));fee.position.set(0,1.42,1.45);fee.rotation.z=-.04+Math.sin(t*3)*.015;
  /* 5 */ show(prob,pop(t,19.35,22.45));prob.position.set(1.35,3.35,0);const hit=t>20.95;pr.visible=!hit;ok.visible=hit;prob.rotation.set(0,-.2+(hit?(1-ease((t-20.95)/.5))*Math.PI*2:0),hit?0:Math.sin(t*38)*.025);show(days,pop(t,21.5,22.45));days.position.set(.3,1.35,1.5);days.rotation.z=.03;
  const rk=t>22.5&&t<24.35;track.parent.visible=rk;if(rk)track.parent.position.x=-(t-22.6)*4.2;fA.visible=t>22.6&&t<24.2;fA.position.set(4.4-(t-22.75)*5.2,0,-.9);fA.f.rotation.y=Math.sin(t*9)*.2;fB.visible=t>23.2&&t<25.4;const fx=.75+Math.max(0,24.05-t)*5.2;fB.position.set(fx,0,-.9);fB.f.rotation.y=Math.sin(t*9)*.2;fB.scale.setScalar(Math.max(.001,1-ease((t-25.1)/.25)));
  show(file,pop(t,24.25,25.45));file.position.set(0,1.12+y,1.5);file.rotation.set(-.08,Math.sin(t*4)*.12,.04);
  /* 6 */ W2.forEach((g,i)=>{const col=i%5,row=i/5|0,a=25.6+((i*13)%35)*.023;const k=pop(t,a,31.2+col*.03,.5);show(g,k);const dir=col%2?1:-1,sp=((row*1.57+dir*(t-25.5)*.42)%11+11)%11;g.position.set((col-2)*2.45,9.2-sp,-3.6+Math.abs(col-2)*.45);g.rotation.set(0,(2-col)*.16,0)});
  mist.material.opacity=.42*span(t,25.5,26)*(1-span(t,31.1,31.4));mist.visible=mist.material.opacity>.01;const fk=pop(t,w('c2',1)-.1,31.25,.5);show(free,fk*.86);free.position.set(0,1.3,2);const f2=w('c2',3);free.rotation.set(0,Math.sin(t*3)*.1,-.07+Math.sin((t-f2)*22)*.1*(t>f2?Math.exp(-(t-f2)*4):0));if(t>f2)free.scale.multiplyScalar(1+.18*Math.exp(-(t-f2)*5));
  /* 7 */ const px=pop(t,32.45,34.75);P.g.visible=t>32.4&&t<34.95;P.g.position.set(mix(6,1.75,back((t-32.45)/.45))+ease((t-34.65)/.3)*4,Math.abs(Math.sin(t*6.3))*.03+jump(t,34.05,.25,.4),0);P.g.rotation.y=-.3;P.g.scale.setScalar(1.08);const pu=back((t-33.85)/.3),wk=span(t,32.7,32.9)*(1-span(t,33.8,33.95));P.L.sh.rotation.set(-.2*wk,0,mix(mix(-.25,-1.9,wk)+Math.sin(t*14)*.12*wk,-1.95,cl(pu)));P.L.el.rotation.z=mix(-.2,-.5,wk)*(1-cl(pu))-.1;P.R.sh.rotation.set(0,0,.25);P.R.el.rotation.set(-.9,0,-.5);P.head.rotation.set(0,-.35*wk,Math.sin(t*4)*.04);
  show(list,pop(t,32.6,34.7)*.88);list.position.set(.1,5.2+Math.sin(t*2.2)*.05,-.8);list.rotation.y=Math.sin(t*2)*.12;ticks.forEach((f,i)=>show(f,pop(t,[w('t1',5),w('t1',6),w('t1',7)][i],99,.3)));
  /* 8 */ M.visible=t>34.85;M.scale.setScalar(.92);M.position.set(-1.75,0,-.9);if(M.visible){[0,1,3].forEach((j,i)=>{const k=elastic((t-35.0-i*.16)/1.0);mp[j].scale.set(1,Math.max(.001,k),1);mp[j].visible=t>35.0+i*.16});const q=cl((t-35.55)/.42);mp[2].visible=t>35.5;mp[2].position.set(0,(1-q*q)*7,0);mp[2].rotation.z=(1-q)*.5;const fl=Math.exp(-Math.max(0,t-35.97)*2.6)*(t>35.97?1:0);goldM.emissiveIntensity=.08+fl*.9+.1*Math.max(0,Math.sin(t*3));glow.intensity=fl*40;glow.position.set(-1.2,3.4,1.4)}else glow.intensity=0;
  rain.forEach((c,i)=>{const a=38.4+c.r[0]*.9,u=t-a;c.visible=u>0;if(u>0){c.position.set((c.r[1]-.5)*8.4,Math.max(.08+(i%3)*.0,9.5-u*u*9-u*2),(c.r[2])*2.6-1+(Math.abs((c.r[1]-.5)*8.4-2.15)<1.2?1.6:0));const land=9.5-u*u*9-u*2<.08;c.rotation.set(land?0:u*7+i,0,land?0:u*5)}});
  conf.forEach((m,i)=>{let on=false;for(const[a,x,yy,z]of BURST){const u=t-a;if(u>0&&u<1.9){on=true;const an=m.r[0]*6.283,s=2+m.r[1]*3.4,dr=(1-Math.exp(-2.6*u))/2.6;m.position.set(x+Math.cos(an)*s*dr*1.7,yy+(Math.sin(an)*s+3)*dr*1.3-u*u*1.5,z+(m.r[2]-.4)*3*dr*2);m.rotation.set(u*9*m.r[3]+i,u*7,u*5*m.r[2]);m.scale.setScalar(cl((1.9-u)*2)*1.25)}}m.visible=on});
  let c=C.length-2;for(let i=0;i<C.length-1;i++)if(t<C[i+1][0]){c=i;break}const A=C[c],B=C[c+1],u=cl((t-A[0])/(B[0]-A[0])),q=B[0]-A[0]>.7?u:ease(u),v=[1,2,3,4,5].map(i=>mix(A[i],B[i],q));const sh=[[.12,.05],[.42,.05],[20.95,.09],[30.15,.1],[35.97,.13]].reduce((s,[a,m])=>s+(t>a?m*Math.exp(-(t-a)*9)*Math.sin((t-a)*60):0),0);
  cam.position.set(v[0]+sh,v[1]+sh*.7,v[2]);cam.lookAt(v[3]+sh,v[4],0);shade.opacity=.22;gl.domElement.style.opacity=t>40.7?Math.max(0,1-(t-40.7)/.28):1;gl.render(S,cam)};
 window.D=D;return true})();
