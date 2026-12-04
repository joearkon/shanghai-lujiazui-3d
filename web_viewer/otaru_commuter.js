import * as T from 'three';

// Three-car 721-inspired local. The skin, fittings and lamps share one
// metric cab frame so neither end floats away from the curved shell.
export function commuter(root,level,blockers,batch,panel,night,rail,bed){
 const cars=[],lights=[];
 for(let i=0;i<3;i++){
 const metal=0xb2bdc2,steel=0x48525c,iron=0x252c35,green=0x249057,snow=0xdbebf5;
 const train=new T.Group();cars.push(train);train.name='Sapporo local';root.add(train);
 train.position.set(258-.029*8,level,172);train.rotation.y=Math.atan(.029);
 const B=batch(train),glazing=batch(train);
 const {box,beam,face,orb}=B;
 const halves=[-1,1];
 const cv=document.createElement('canvas');cv.width=cv.height=96;
 const ctx=cv.getContext('2d'),glow=ctx.createRadialGradient(48,48,0,48,48,48);
 for(const [t,a] of [[0,1],[.16,.39],[.39,.12],[.89,.006],[1,0]])glow.addColorStop(t,'rgba(255,211,134,'+a+')');
 ctx.fillStyle=glow;ctx.fillRect(0,0,96,96);
 const halo=new T.SpriteMaterial({map:new T.CanvasTexture(cv),depthWrite:false,blending:T.AdditiveBlending,transparent:true});
 halo.onBeforeCompile=s=>{
   s.uniforms.winterNight=night;
   s.fragmentShader='uniform float winterNight;\n'+s.fragmentShader.replace('#include <opaque_fragment>','diffuseColor.a *= .18+.74*winterNight;\n#include <opaque_fragment>');
 };
 function lit(p,a){const m=p.material;m.emissiveMap=m.map;m.emissive.setRGB(a,a,a);return p;}
 function plaque(x,y,z,w,h,label,color,angle,bg='#16212a'){
   return lit(panel(train,x,y,z,w,h,(c,W,H)=>{
     c.fillStyle=bg;c.fillRect(0,0,W,H);c.textAlign='center';c.textBaseline='middle';
     c.fillStyle=color;c.font='bold '+H*.74+'px sans-serif';c.fillText(label,W/2,H*.52,W*.93);
   },angle),.54);
 }
 function cab(center,end){
   // Centre is flat, then wraps back around the outer corner.
   const bend=x=>.025*x*x+.222*Math.pow(Math.abs(x)/1.408,12);
   const at=(x,y,t=0)=>[x,y,center+end*(9.986+t-bend(x))];
   const arch=x=>3.46+.439*Math.sqrt(Math.max(0,1-(x/1.408)**2));
   const strip=(left,right,L,H,t,k,tones)=>{
     const point=(x,f)=>at(x,typeof f==='number'?f:f(x),t);
     for(let j=0;j<36;j++){
       const a=T.MathUtils.lerp(left,right,j/36),b=T.MathUtils.lerp(left,right,(j+1)/36);
       face([point(a,L),point(b,L),point(b,H),point(a,H)],k,tones);
     }
   };
   const rb=(x,y,w,h,depth,k,offset=.035)=>box(...at(x,y,offset),w,h,depth,k);
   strip(-1.408,1.408,1.11,arch,0,metal,[.69,.69,1.22,1.22]);
   strip(-1.408,1.408,1.672,1.99,.009,green);
   strip(-1.398,1.398,3.33,3.362,.019,steel);
   // Gangway surround, hinges, access step, recessed window and gaskets.
   for(const [w,h,t,k] of [[.874,2.13,.028,iron],[.841,2.104,.055,metal],[.729,1.982,.078,steel],[.67,1.915,.095,0x91a1a8]])
     rb(0,2.241,w,h,.035,k,t);
   rb(0,1.837,.659,.31,.011,green,.118);
   rb(0,2.627,.576,1.043,.021,iron,.117);
   rb(0,2.652,.52,.958,.014,0x445b64,.131);
   rb(0,1.446,.548,.177,.028,iron,.121);
   rb(.241,2.031,.133,.025,.039,metal,.151);
   for(const h of [1.698,2.98])rb(-.346,h,.033,.082,.052,steel,.118);
   rb(0,3.611,.709,.351,.06,steel);
   lit(panel(train,...at(0,3.611,.075),.649,.308,(c,w,h)=>{
     c.fillStyle='#1c252d';c.fillRect(0,0,w,h);c.textAlign='center';
     c.fillStyle='#ffedb8';c.font='bold '+h*.55+'px sans-serif';c.fillText('普  通',w/2,h*.55);
     c.fillStyle='#e9f9ee';c.font=h*.225+'px Arial';c.fillText('Local',w/2,h*.88);
   },end<0?Math.PI:0),.88);
   for(const s of halves){
     const band=(x,u,...args)=>strip(s*x,s*u,...args);
     band(.45,1.345,2.133,3.307,.016,iron);
     band(.485,1.307,2.19,3.266,.021,0x718490,[.21,.21,.95,.95]);
     band(.49,1.302,2.21,2.465,.024,0x283741);
     band(.52,1.276,2.42,2.454,.026,0x465963);
     band(.51,1.282,3.172,3.253,.024,0x394650);
     band(.49,1.319,3.45,x=>arch(x)-.086,.017,steel);
     band(.523,1.272,3.474,x=>arch(x)-.118,.024,iron);
     for(const [x,y,r] of [[.674,3.595,.091],[1.109,1.84,.087]]){
       const X=x*s;
       for(const [size,t,k] of [[r*1.28,.028,iron],[r*1.14,.052,metal],[r,.074,steel]])
         beam(at(X,y,t-.02),at(X,y,t+.01),size,k);
       const head=end<0,bulb=new T.Mesh(new T.SphereGeometry(r*.88,20,12),new T.MeshBasicMaterial());
       bulb.material.color.setRGB(...(head?[3.9,2.72,1.23]:y<2?[1.63,.012,.006]:[.047,.051,.055]));
       bulb.scale.z=.36;bulb.position.set(...at(X,y,.092));train.add(bulb);
       {
         const spot=new T.Sprite(halo);spot.position.set(...at(X,y,.145));spot.scale.setScalar(.944);train.add(spot);lights.push({spot,bulb,end,y});
       }
     }
     for(const dx of [0,.024])beam(at((.99+dx)*s,2.251,.074),at((.695+dx)*s,2.729,.068),.009,iron);
     beam(at(.903*s,2.38,.078),at(.557*s,2.914,.078),.015,iron);
     beam(at(.417*s,1.318,.103),at(.417*s,3.211,.103),.018,metal);
     rb(.838*s,1.305,.463,.044,.175,steel,.094);
     rb(.836*s,1.341,.43,.031,.126,snow,.101);
     // Segmented plough cheeks, coupler hoses and fasteners.
     band(.68,1.219,.52,1.115,-.14,0x73818b,[.88,.88,.62,.62]);
     band(.012,1.215,x=>.336+.135*x*x,.704,-.124,0x86949c);
     beam(at(s*.49,.977,-.01),at(s*.562,.706,.017),.04,iron);
     for(let j=0;j<5;j++)orb(...at(.643*s,.43+j*.047,-.116),.015,.015,.013,steel);
   }
   plaque(...at(-end*.688,3.131,.042),.302,.124,'F - 9','#f6f5e7',end<0?Math.PI:0,'#3d4d58');
   rb(0,.956,.43,.343,.28,steel,.126);
   for(let j=0;j<4;j++){
     const corners=[[-.207,.78],[.207,.78],[.207,1.131],[-.207,1.131]];
     face([at(...corners[j],.27),at(...corners[(j+1)%4],.27),at(0,.956,.395)],0x69727a);
   }
   for(let j=-12;j<=12;j++){
     const x=j*.088,f=Math.sin(j*7.9+end);
     orb(...at(x,arch(x)-.007,-.149),.137,.058+.021*f,.187+.031*f,snow);
     if(Math.abs(j)>3)orb(...at(x,.565+.121*x*x,-.124),.106,.044+.023*f,.028,0xc9dae6);
   }
   // Join the arched front to the extruded roof and side walls.
   for(let j=0;j<36;j++){
     const a=-1.408+j*2.816/36,b=a+2.816/36;
     face([at(a,arch(a)),at(b,arch(b)),[b,arch(b),center+end*9.69],[a,arch(a),center+end*9.69]],metal);
   }
 }
 {
   const z=i*20.24;
   box(0,2.285,z,2.816,2.35,19.43,metal);
   for(let j=0;j<40;j++){
     const p=(a,d)=>[1.408*Math.cos(a*Math.PI/40),3.46+.439*Math.sin(a*Math.PI/40),z+d*9.706];
     face([p(j,-1),p(j+1,-1),p(j+1,1),p(j,1)],j>7&&j<33?snow:metal);
   }
   box(0,3.993,z,1.82,.32,4.97,0x929da2);
   for(let j=0;j<28;j++)box(0,4.156,z-2.3+j*.17,1.59,.017,.086,steel);
   for(let j=-2;j<=2;j++)box(0,.83,z+j*1.79,2.05,.48,1.56,j%2?iron:steel);
   if(i===1){
     for(const x of [-.42,.42])for(const f of [-1,1]){
       beam([x,4,z+6],[x,4.7,z+6+f*.96],.033,steel);
       beam([x,4.7,z+6+f*.96],[x,5.42,z+6],.028,steel);
     }
     box(0,5.44,z+6,1.62,.068,.21,iron);box(0,3.961,z+6,1.23,.137,1.62,steel);
   }
   if(i!==1){
     const end=i?-1:1;
     cab(z,-end);
     for(const x of [-.405,.405])beam([x,3.85,z-end*8.9],[x,4.073,z-end*8.9],.069,steel);
   }
   if(i<2)for(let j=0;j<11;j++)box(0,2.324,z+9.718+j*.08,1.76+j%2*.08,2.301,.083,iron);
   for(const s of halves){
     const v=z+s*6.37;
     box(0,.728,v,2.13,.6,2.67,iron);
     for(const f of [-1,1]){
       beam([-1.136,.615,v+f*.979],[1.136,.615,v+f*.979],.402,iron);
       for(const x of [-1.16,1.16])orb(x,.616,v+f*.979,.08,.153,.153,steel);
     }
     const side=(y,a,t,h,l,k,x=1.418)=>box(x*s,y,z+a,t,h,l,k);
     side(1.834,0,.029,.31,19.425,green);
     for(const y of [1.258,1.293,1.328,1.363,1.398,3.368,3.429])side(y,0,.018,.013,19.392,0x9aabb3);
     for(const a of [-6.825,0,6.825]){
       side(2.256,a,.046,2.074,1.264,iron);
       side(2.255,a,.02,2.022,1.188,0x9daeb3,1.446);side(1.831,a,.014,.301,1.167,green,1.46);
       side(2.66,a,.015,.98,.731,iron,1.462);side(2.671,a,.013,.902,.659,0x587383,1.476);
       side(2.315,a,.009,.097,.164,0xffcd62,1.485);side(1.261,a,.094,.034,1.255,steel);
     }
     for(const a of [-8.598,-5.181,-3.42,-1.67,1.67,3.42,5.181,8.598]){
       const wide=Math.abs(a)<8,L=wide?1.59:1.21;
       side(2.637,a,.032,1.051,L,iron);
       const p=(d,h)=>[s*1.443,h,z+a+d*(L/2-.047)];
       glazing.face([p(-1,2.155),p(1,2.155),p(1,3.12),p(-1,3.12)],0x718996,[.16,.19,1.22,.99]);
       if(wide)for(const m of [-.51,.29])side(2.274,a+m,.016,.231,.213,0x314451,1.454);
       side(2.632,a+.23,.045,.993,.023,steel,1.449);
       side(2.122,a,.043,.021,L,metal,1.445);
     }
     plaque(s*1.445,3.249,z+3.42,1.114,.18,'普通   札 幌','#ffd493',s*Math.PI/2);
     plaque(s*1.449,1.513,z-2,.852,.113,['クハ721-9','モハ721-9','クモハ721-9'][i],'#233341',s*Math.PI/2,'#a4b2ba');
   }
   const x=258+(z-8)*.029,v=172+z;
   blockers.push({ring:[[x-2,v-10],[x+2,v-10],[x+2,v+10],[x-2,v+10]],top:level+4.22});
 }
 B.finish();
 const windows=glazing.finish();windows.castShadow=false;
 const used=new Set();
 train.traverse(o=>{
   const m=o.material;if(!m?.isMeshStandardMaterial||m.map||used.has(m))return;
   used.add(m);
   m.onBeforeCompile=s=>{
     s.uniforms.winterNight=night;s.uniforms.pane={value:o===windows?1:0};
     s.vertexShader='varying vec3 shellP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
       shellP=position;
       #ifdef USE_INSTANCING
         shellP=(instanceMatrix*vec4(position,1.)).xyz;
       #endif`);
     s.fragmentShader='uniform float pane,winterNight; varying vec3 shellP;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       float h=shellP.y;
       float lines=sin(h*471.)*(1.-smoothstep(.002,.015,fwidth(h)));
       float dirt=(1.-smoothstep(.9,1.88,h))*(.17+.044*sin((shellP.x+shellP.z)*31.));
       diffuseColor.rgb*=1.+lines*.048-dirt;
       vec3 light=vec3(.10,.14,.19)*(1.+.32*sin(shellP.z*.62));
       if(pane>.5){
         float n=sin(floor(shellP.z/.78)*23.13);
         vec2 p=vec2(mod(shellP.z,.78)-.39,h-2.314-n*.051);
         float head=step(.04,n)*(1.-smoothstep(.91,1.04,min(length(p/vec2(.094,.113)),length((p+vec2(0.,.155))/vec2(.174,.084)))));
         diffuseColor.rgb*=1.-head*.68;
         light=vec3(1.94,1.13,.59)*(.71+.22*sin(shellP.z*2.73)+1.93*(1.-smoothstep(.009,.019,abs(h-3.027))));
       }
       totalEmissiveRadiance+=winterNight*diffuseColor.rgb*light;`);
   };
 });
}
 // Bogies follow the mapped station road and its continuation towards
 // Minami-Otaru. The far reversal represents the next arriving service.
 const tracks=new Map(rail),path=new T.CurvePath();
 const points=[[254.61,64.02],...tracks.get(867130482),...tracks.get(565767946).slice(1)].map(([x,z])=>new T.Vector3(x,bed(z),z));
 for(let j=1;j<points.length;j++)path.add(new T.LineCurve3(points[j-1],points[j]));
 const len=path.getLength(),start=points[0].distanceTo(points[1])+2.17;
 let offset=0,clock=0;
 const api={cars,seek(u){offset=u-clock;api.update(clock)},update(t){
   clock=t;const u=T.MathUtils.euclideanModulo(t+offset,142);
   const slide=T.MathUtils.smoothstep(u,36,84)*(1-T.MathUtils.smoothstep(u,91,139));
   const d=start+(len-start-58)*slide;
   cars.forEach((car,j)=>{
     const s=d+j*20.24,a=path.getPoint((s-6.5)/len),b=path.getPoint((s+6.5)/len);
     const dir=b.clone().sub(a).normalize();
     car.position.lerpVectors(a,b,.5).addScaledVector(dir,-20.24*j);
     car.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),dir);
   });
   for(const {spot,bulb,end,y} of lights){
     const head=(u>=33&&u<88?1:-1)===end;spot.visible=head;
     bulb.material.color.setRGB(...(head?[3.9,2.72,1.23]:y<2?[1.63,.012,.006]:[.047,.051,.055]));
   }
   api.time=u;api.travel=d-start;
 }};
 return api;
}

