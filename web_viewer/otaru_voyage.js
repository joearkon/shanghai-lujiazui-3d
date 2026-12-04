import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=79';
import {batch,panel} from './otaru_funami.js?v=79';
const V=T.Vector3,Y=new V(0,1,0),ease=x=>{x=T.MathUtils.clamp(x,0,1);return x*x*(3-2*x)};
export function voyage(root,p,rot,A,C,state,U,presets){
 const D=C+22, boat=new T.Group(),B=batch(boat),L=batch(boat),G=batch(boat);
 root.add(boat);
 const teak=0x8d4c2f,cream=0xf4d7a7,steel=0xc0bcc0,navy=0x1b343e,red=0xa53620;
 const ribs=[[-6.2,.045,.22],[-5.8,.55,.14],[-5.17,1.14,.06],[-4.27,1.49,0],[4.51,1.49,0],[5.41,1.25,.04],[5.58,1.02,.05]];
 const bands=[[-.87,.85,navy],[-.48,.93,teak],[-.32,.96,0x975235],[-.14,.98,teak],[.04,1,cream],[.14,1,red],[.225,1,navy],[.31,1,teak]];
 for(const s of [-1,1]){
   const q=([x,w,h],[y,r])=>[x,y+h,w*s*r];
   for(let j=1;j<ribs.length;j++){
     let a=ribs[j-1],b=ribs[j];
     for(let i=1;i<bands.length;i++){
       let f=bands[i-1],g=bands[i];B.face([q(a,f),q(b,f),q(b,g),q(a,g)],f[2]);
       if(i<4)B.beam(q(a,g),q(b,g),.009,0x513e33);
     }
     const t=bands[7];B.beam(q(a,t),q(b,t),.046,teak);
     if(j<4||j>4)B.face([q(a,t),q(b,t),[b[0],.31+b[2],0],[a[0],.31+a[2],0]],teak);
   }
   for(let x of [-2.77,2.84]){
     const r=j=>[x+.27*Math.sin(j*Math.PI/12),.36+.27*Math.cos(j*Math.PI/12),s*1.535];
     for(let j=0;j<24;j++)B.beam(r(j),r(j+1),.057,j%6<2?cream:0xf05a26);
     B.beam(r(0),[x,.83,s*1.41],.018,cream);
   }
   for(let x of [-4,-1.85,1.85,4]){
     B.orb(x,-.15,1.543*s,.09,.289,.09,navy);
     B.beam([x,.09,1.54*s],[x,.33,1.47*s],.013,cream);
   }
   const name=panel(boat,0,-.14,s*1.501,3.41,.29,(g,w,h)=>{
     g.fillStyle='#142f39';g.fillRect(0,0,w,h);g.fillStyle='#ffe6af';
     g.font='bold '+h*.6+'px serif';g.textAlign='center';g.fillText('小樽運河　•　OTARU  CANAL',w*.5,h*.71,w*.94);
   },s<0?Math.PI:0);
   name.material.emissiveMap=name.material.map;name.material.emissive.setHex(0x988879);
   const roof=(x,j)=>[x,1.26+.36*Math.cos(j*Math.PI/10),1.44*s*j/5];
   for(let i=0;i<=8;i++){
     const x=-4.24+1.06*i;
     B.beam([x,.27,1.38*s],roof(x,5),.027,steel);
     for(let j=0;j<5;j++){
       B.beam(roof(x,j),roof(x,j+1),.022,0xb28e66);
       if(i<8)B.face([roof(x,j),roof(x+1.06,j),roof(x+1.06,j+1),roof(x,j+1)],j===4?red:0xf1e1bb);
     }
     if(i===8)continue;
     G.face([[x,.28,s*1.38],[x+1.06,.28,s*1.38],roof(x+1.06,5),roof(x,5)],0xb9d7df);
     B.beam(roof(x,5),roof(x+1.06,5),.048,red);
     L.face([[x,1.23,s*1.44],[x+1.06,1.23,s*1.44],[x+1.06,1.188,s*1.44],[x,1.188,s*1.44]],cream);
     const z=.76*s,j=x+.49;
     B.box(j,.026,z,.49,.155,.94,red);B.box(j+.226,.216,z,.081,.44,.94,red);
     if((i+s)%4===0)continue;
     const coat=[navy,0xce8263,0xd2bea3,0x475946,0x563039][(i+2+s)%5],hat=i===0?navy:i%2?0xd7b392:0x863136;
     B.orb(j,.37,z,.15,.316,.212,coat);
     B.orb(j,.658,z,.157,.081,.18,hat);
     B.orb(j-.02,.776,z,.115,.144,.107,0xe2ae88);
     B.orb(j,.87,z,.133,.101,.125,hat);
     B.orb(j,.965,z,.039,.045,.039,cream);
     for(let t of [-1,1]){
       B.orb(j-.123,.784,z+t*.049,.014,.01,.009,navy);
       if(i===2||i===5){
         B.beam([j,.55,z+t*.15],[j-.21,.46,z+t*.17],.061,coat);
         B.beam([j-.21,.46,z+t*.17],[j-.285,.73,z+t*.081],.054,coat);
         if(t>0)B.box(j-.304,.754,z,.028,.108,.18,navy);
       } else {
       B.beam([j,.55,z+t*.15],[j-.126,.257,z+t*.218],.063,coat);
       B.orb(j-.149,.242,z+t*.207,.066,.055,.05,navy);
       }
       B.box(j-.29,.15,z+t*.082,.41,.14,.133,navy);
       B.box(j-.465,-.04,z+t*.082,.115,.35,.123,navy);
     }
   }
   L.face([[-4.35,.3,1.45*s],[-4.35,.45,1.45*s],[-4.1,.45,1.45*s],[-4.1,.3,1.45*s]],s>0?0x49dd97:0xff4533);
 }
 B.box(.1,-.32,0,9.02,.14,2.82,teak);B.box(5.55,-.2,0,.08,1.1,2.08,navy);
 B.box(-4.08,.33,.71,.24,.37,.71,navy);
 for(let x of [-4.24,4.24]){
   G.face([[x,.32,-1.38],[x,.32,1.38],[x,1.27,1.43],[x,1.62,0],[x,1.27,-1.43]],0x96c2cd);
   B.beam([x,.3,0],[x,1.62,0],.028,steel);
   B.box(x,1.48,0,.17,.135,.241,navy);
   let q=x+Math.sign(x)*.09;
   L.face([[q,1.424,-.083],[q,1.536,-.083],[q,1.536,.083],[q,1.424,.083]],0xffe2a3);
 }
 // A windward drift breaks up at warm panels and catches on the ribs.
 const powder=new T.PlaneGeometry(8.48,2.84,190,72);
 const vertices=powder.attributes.position;
 for(let i=0;i<vertices.count;i++){
   const x=vertices.getX(i),z=-vertices.getY(i);
   const gust=Math.sin(x*2+z*4)+.43*Math.sin(x*7.2-z*9)+.21*Math.cos(x*18+z*17);
   const rib=Math.pow(Math.cos(x*Math.PI/1.06),24);
   const ridge=1.15-Math.abs(z+.19+.15*Math.sin(1.31*x))*1.56;
   const amount=ease((ridge+gust*.36+rib*.62+.12*Math.sin(i*74.13))*1.54);
   const edge=ease((4.24-Math.abs(x))*7);
   vertices.setXYZ(i,x,1.26+.36*Math.cos(z*Math.PI/2.88)-.019+edge*amount*(.069+.009*gust+.016*rib),z);
 }
 powder.computeVertexNormals();
 const roofSnow=new T.Mesh(powder,new T.MeshStandardMaterial({color:0xe3ebf4}));
 boat.add(roofSnow);
 // Raised fairlead, rope and brass rubbing strakes in the passenger's foreground.
 const bowLevel=x=>.37+Math.max(0,-5.17-x)*.155;
 for(let j=-4;j<=4;j++){
   const z=j*.18,x=-6.08+Math.abs(z)*.89;
   B.beam([x,bowLevel(x),z],[-5.17,.371,z],.006,0x483629);
 }
 for(let s of [-1,1]){
   B.beam([-5.84,.451,.097*s],[-5.84,.61,.097*s],.03,0x766142);
   B.beam([-6.14,.53,.08*s],[-5.8,.47,.55*s],.019,0xbb975d);
 }
 B.beam([-5.84,.604,-.206],[-5.84,.604,.206],.029,0xc5ae82);
 const knot=t=>{
   const r=.064+.0035*t,x=-5.46+Math.sin(t)*r;
   return [x,bowLevel(x)+.01,.39+Math.cos(t)*r];
 };
 for(let i=0;i<155;i++)B.beam(knot(i/5),knot((i+1)/5),.011,0xc1a578);
 B.beam(knot(31),[-5.84,.553,.097],.011,0xc1a578);
 const trim=batch(boat);
 for(let s of [-1,1]){
   for(let x=-4.2;x<4.48;x+=.142){
     trim.face([[x,.241,s*1.505],[x+.039,.241,s*1.505],[x+.039,.269,s*1.505],[x,.269,s*1.505]],0x385aff);
     if(Math.abs(x)>1.76)B.orb(x,.088,s*1.49,.012,.012,.01,0x826b48);
   }
 }
 const leds=trim.finish();
 leds.material=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true});
 const landing=new T.Group();root.add(landing);
 landing.position.set(...p(D,-6,0));landing.rotation.y=rot(D);
 const plank=batch(landing);
 function ramp(z){return .05+.31*T.MathUtils.clamp((z+2.71)/1.25,0,1)}
 for(let i=0;i<19;i++){
   const a=-2.71+i*.095,b=a+.094;
   plank.face([[4.49,ramp(a),a],[5.32,ramp(a),a],[5.32,ramp(b),b],[4.49,ramp(b),b]],i%2?0x997658:0xb48b66);
 }
 for(let x of [4.49,5.32]){
   for(let z of [-2.71,-1.17])plank.beam([x,ramp(z),z],[x,ramp(z)+.85,z],.022,steel);
   plank.beam([x,.91,-2.71],[x,1.21,-1.17],.034,teak);
 }
 plank.finish();
 const visitors=pedestrians(landing);
 // One-way turns at the narrow gangway. Both visitors have a waiting position.
 function board(seconds){
   visitors.begin();
   const phase=(seconds/7)%4,index=Math.floor(phase);
   for(let j=0;j<2;j++){
     const progress=ease((phase-index)*1.22);
     const steps=j?[0,0,1,0]:[0,1,1,1];
     const start=steps[index],end=steps[(index+1)%4];
     const u=T.MathUtils.lerp(start,end,progress),sign=j?1:-1;
     const x=4.91+sign*1.78*(1-ease(u/.35));
     const z=-3.14+(3.14-sign*.52)*ease((u-.26)/.74);
     const yaw=-sign*Math.PI*.5*(1-ease((u-.25)/.11))+(end<start?Math.PI:0);
     const gait=start===end?0:Math.sin(Math.PI*progress);
     visitors.draw(j?3:6,new V(x,ramp(z),z),yaw,gait,u*5);
   }
   visitors.end();
 }
 const plate=panel(boat,5.605,-.018,0,1.55,.408,(g,w,h)=>{
   g.fillStyle='#163041';g.fillRect(0,0,w,h);g.strokeStyle='#c8ae82';g.lineWidth=h*.024;g.strokeRect(5,5,w-10,h-10);
   g.fillStyle='#fff3cb';g.textAlign='center';g.font='bold '+h*.44+'px serif';g.fillText('小 樽 運 河',w/2,h*.51);
   g.font=h*.174+'px serif';g.fillText('O T A R U   C A N A L',w/2,h*.82);
 },Math.PI/2);
 plate.material.emissiveMap=plate.material.map;plate.material.emissive.setHex(0xffdeaa);
 for(let s of [-1,1]){
   for(let x of [4.42,5.4])B.beam([x,.33,s],[x,.679,s],.026,steel);
   if(s>0)B.beam([4.42,.675,s],[5.4,.675,s],.028,teak);
   B.box(5.566,.27,.886*s,.106,.093,.181,steel);
   L.face([[5.63,.239,s*.82],[5.63,.239,s*.956],[5.63,.311,s*.956],[5.63,.311,s*.82]],0xffb656);
 }
 B.beam([5.4,.675,-1],[5.4,.675,1],.035,teak);
 const skin=B.finish();const lamps=L.finish(),glaze=G.finish();
 lamps.material=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true});
 Object.assign(glaze.material,{transparent:true,opacity:.18,roughness:.2,depthWrite:false});glaze.castShadow=false;
 const mats=new Set(boat.children.filter(m=>m.material?.isMeshStandardMaterial&&!m.material.map).map(m=>m.material));
 const lit={value:0};
 for(let m of mats)m.onBeforeCompile=s=>{
   s.uniforms.cabin=lit;
   if(m===roofSnow.material)return;
   if(m===skin.material){
     s.vertexShader='varying vec3 localHull;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalHull=position;');
     s.fragmentShader='varying vec3 localHull;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
       if(localHull.y<.37){
         float x=localHull.x, y=localHull.y;
         float grain=sin(470.*y+sin(6.*x+19.*y)+.47*sin(12.*x));
         float marks=fract(sin(dot(floor(vec2(x*6.,y*135.)),vec2(21.8,7.83)))*5758.);
         diffuseColor.rgb*=.87+.07*grain+.13*marks;
         diffuseColor.rgb+=vec3(.09,.058,.032)*smoothstep(.97,1.,marks);
         diffuseColor.rgb*=.49+.51*smoothstep(-.6,-.37+.044*sin(x*4.),y);
       }`);
   }
   s.fragmentShader='uniform float cabin;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(.51,.30,.14)*cabin;');
 };
 roofSnow.material.customProgramCacheKey=()=> 'canal-drift';
 skin.material.customProgramCacheKey=()=> 'canal-woodgrain';
 const carry=new V(),targetCarry=new V();
 const hull={value:new T.Vector4()},speed={value:0},duration=256;
 let time=new URLSearchParams(location.search).get("preset")==="canal_deck"?2:165,paused=false,rate=1,prev,stamp=0;
 const ui=document.createElement('div');ui.id='boat-strip';ui.hidden=true;
 ui.innerHTML='<button type="button"></button><input type="range" min="0" max="256" step=".1"><button type="button">1×</button><output></output>';
 document.querySelector('#local-shots').after(ui);
 const [play,seek,tempo,read]=ui.children;
 play.onclick=()=>{paused=!paused};tempo.onclick=()=>{rate=rate===1?2:rate===2?4:1;tempo.textContent=rate+'×'};
 seek.oninput=()=>{time=Number(seek.value)};
 const following=k=>['canal_follow','canal_bow','canal_deck'].includes(k);
 // Smooth end stops with a long constant-speed centre section.
 function coast(t){
   const x=T.MathUtils.clamp(t,0,1),a=.085;
   return (x<a?x*x/(2*a):x>1-a?1-a-(1-x)**2/(2*a):x-a*.5)/(1-a);
 }
 function sample(t){
   let d=D,n=-6,turn=0,id=0;
   if(t<104){d=D-(D-A-21)*coast(t/104);n=-6*(1-ease((D-d)/26));}
   else if(t<116){d=A+21;n=0;turn=Math.PI*ease((t-104)/12);id=1}
   else if(t<222){d=A+21+(D-A)*coast((t-116)/106);n=0;turn=Math.PI;id=2}
   else if(t<234){d=D+21;n=0;turn=Math.PI*(1+ease((t-222)/12));id=1}
   else if(t<250){let f=ease((t-234)/16);d=D+21*(1-f);n=-6*f;id=3}
   else id=4;
   const a=rot(Math.floor(d)),theta=a+(rot(Math.floor(d)+1)-a)*(d%1)+turn;
   return {d,n,id,theta,v:new V(...p(d,n,0))};
 }
 function pose(t,k){
   const o=sample(t),bow=k!=='canal_follow';
   const local=(x,h,z)=>new V(x,h,z).applyAxisAngle(Y,o.theta).add(o.v);
   const lift=1-ease((Math.abs(o.d-C)-12)/21);
   const turning=Math.max(1-ease(Math.abs(t-110)/12),1-ease(Math.abs(t-228)/12));
   const eye=bow?local(-4.45,2.92+2.35*lift,0):local(14.35-6.04*turning,3.53+3.7*lift+12.92*turning,5.34-2.5*turning);
   const aim=bow?local(-26,k==='canal_deck'?2.6+2.35*lift:2.23,0):local(-2.9+3.86*turning+1.58*lift,1.22-.57*turning-.38*lift,0);
   return {...o,eye,aim};
 }
 return {hull,speed,sample,following,
   deckEye(){return boat.localToWorld(new V(-4.59,1.14,0))},
   enter(k){
     ui.hidden=!following(k);stamp=0;carry.set(0,0,0);targetCarry.set(0,0,0);
     if(!following(k))return;
     prev=pose(time,k);Object.assign(presets[k],{p:prev.eye.toArray(),t:prev.aim.toArray()});
   },
   // Keep temporary floor corrections out of the stored camera orbit.
   beforeClamp(eye,target){carry.copy(eye);targetCarry.copy(target)},
   afterClamp(eye,target){carry.sub(eye);targetCarry.sub(target)},
   tick(now,camera,controls,fly){
     const k=state.preset,on=following(k);
     const dt=Math.min(.12,Math.max(0,(now-stamp)/1000));
     if(on&&!paused&&stamp&&!fly)time=(time+dt*rate)%duration;
     stamp=now;
     const o=on?pose(time,k):sample(0);
     if(on){
       if(fly){fly.p1.copy(o.eye);fly.t1.copy(o.aim)}
       else{
         // Preserve the photographer's orbit relative to the moving boat.
         camera.position.add(carry).sub(prev.eye).applyAxisAngle(Y,o.theta-prev.theta).add(o.eye);
         controls.target.add(targetCarry).sub(prev.aim).applyAxisAngle(Y,o.theta-prev.theta).add(o.aim);
       }
       presets[k].t=o.aim.toArray();prev=o;
       const en=state.lang==='en';
       if(Math.abs(Number(seek.value)-time)>.06)seek.value=time;seek.setAttribute('aria-label',en?'Cruise position':'游船进度');
       play.textContent=paused?'▶':'Ⅱ';play.title=paused?(en?'Resume':'继续'):(en?'Pause':'暂停');
       tempo.title=en?'Cruise speed':'巡游速度';
       read.textContent=(en?['To Asakusa','Turning','To Chuo','Docking','Moored']:['前往浅草桥','缓慢调头','返回中央桥','靠岸','停泊'])[o.id]+' · '+Math.floor(100*time/duration)+'%';
     }
     boat.position.copy(o.v);boat.position.y=.012*Math.sin(now*.0016);
     boat.rotation.set(.003*Math.cos(now*.0014),o.theta,0,'YXZ');
     hull.value.set(o.v.x,-o.v.z,Math.cos(o.theta),Math.sin(o.theta));
     speed.value=on&&!paused?Math.min(1,Math.abs(o.d-sample(Math.max(0,time-.1)).d)*3.6):0;
     landing.visible=!on;
     if(!on)board(now*.001);
     roofSnow.visible=state.cover>3;
     roofSnow.material.emissive.setRGB(.108*U.night.value,.099*U.night.value,.09*U.night.value);
     roofSnow.position.y=.049*(Math.min(100,state.cover)/100-1);
     leds.visible=state.blue;
     leds.material.color.setScalar(.28+U.night.value*9);
     lit.value=U.night.value;lamps.material.color.setScalar(.72+lit.value*3.8);
   }
 };
}
