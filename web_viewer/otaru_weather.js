import * as T from 'three';
const clock={value:0},air={value:0},load={value:1},drift={value:new T.Vector3()};
const env={wTime:clock,wAir:air,wLoad:load,wDrift:drift};
const vars='uniform float wTime,wAir,wLoad;uniform vec3 wDrift;\n';
// Shared gust integrated in metres. Changing intensity never resets particle phase.
export function weather(scene,night){
 const capacity=36000,g=new T.PlaneGeometry(1,1),seeds=new Float32Array(capacity*4);
 let seed=48371;
 for(let i=0;i<seeds.length;i++){seed=(Math.imul(1664525,seed)+1013904223)>>>0;seeds[i]=seed/4294967296;}
 g.setAttribute('seed',new T.InstancedBufferAttribute(seeds,4));
 const height={value:900};
 const mat=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{...env,height,night},vertexShader:vars+`
   #include <common>
   #include <logdepthbuf_pars_vertex>
   attribute vec4 seed;uniform float height,night;
   varying vec2 flake; varying float opacity;
   void main(){
     flake=uv-.5;float heavy=max(0.,wLoad-1.);
     float range=seed.w<.18?11.:seed.w<.68?56.:159.;
     float size=fract(seed.w*173.);float speed=.64+.95*size;
     vec3 center=seed.xyz*range+wDrift*vec3(1.,speed,1.);
     center.x+=.23*sin(1.37*wTime+seed.y*135.);
     center.z+=.19*cos(wTime*.96+seed.x*83.);
     vec3 q=mod(center-cameraPosition+range*.5,range)-range*.5;
     float edge=1.-smoothstep(.40,.50,max(max(abs(q.x),abs(q.y)),abs(q.z))/range);
     vec3 pos=cameraPosition+q;
     // Shelter beneath the Otaru canopies, with a feathered windward edge.
     if(pos.y<31.04&&pos.x>-714.&&pos.x< -605.){
       vec2 d=pos.xz+vec2(970.,63.);
       vec2 p=vec2(d.x-.349*d.y,d.y+.349*d.x)*inversesqrt(1.+.349*.349);
       float z=p.y-163.;
       float west=3.49-abs(p.x-245.34-.022*z);
       float east=min(p.x-259.29-.031*z,262.88+.044*z+step(61.,z)*1.34-p.x);
       edge*=1.-smoothstep(-.12,.58,max(west,east))*smoothstep(-1.,.4,z)*(1.-smoothstep(141.,143.,z));
     }
     vec4 eye=viewMatrix*vec4(pos,1.);
     float d=max(.2,-eye.z),px=2.*d/(height*projectionMatrix[1][1]);
     float blur=1.-smoothstep(1.,5.,d);
     // Soften flakes passing the lens at the heavy preset; keep distant density.
     float soft=smoothstep(0.,.40,heavy)*(1.-smoothstep(.55,.94,heavy));
     float core=(.006+.011*size)*(1.+.54*heavy);
     float width=min(px*96.,max(core+blur*(.045-.012*soft),px*(1.44+size*1.60)*(1.+.26*heavy)));
     vec3 vel=mat3(viewMatrix)*vec3(.69*wAir,-speed,.724*wAir);
     vec2 motion=vel.xy+eye.xy/d*vel.z;
     vec2 axis=normalize(motion+vec2(1.e-5,0.));
     float trail=min(px*40.,length(motion)*(.003+.011*heavy));
     eye.xy+=axis*position.y*(width+trail)+vec2(axis.y,-axis.x)*position.x*width;
     opacity=edge*smoothstep(.46,1.25,d)*(.4+.54*size)*(1.-.72*blur)*(1.-.29*soft*(1.-smoothstep(2.,7.,d)))
       *(1.-.44*smoothstep(23.,85.,d))*(1.-.36*night)*min(1.,wLoad*2.);
     gl_Position=projectionMatrix*eye;
     #include <logdepthbuf_vertex>
   }`,fragmentShader:`
   #include <common>
   #include <logdepthbuf_pars_fragment>
   varying vec2 flake;varying float opacity;
   void main(){
     #include <logdepthbuf_fragment>
     float a=exp(-dot(flake,flake)*13.)*(1.-smoothstep(.39,.5,length(flake)));
     gl_FragColor=vec4(.92,.96,1.,opacity*a);
   }`});
 const snow=new T.InstancedMesh(g,mat,capacity);snow.name='Winter snowfall';
 snow.count=2200;snow.frustumCulled=false;snow.renderOrder=4;scene.add(snow);
 let last=null;
 snow.userData.advance=(t,state,h)=>{
   const dt=last===null?0:Math.min(.27,t-last);last=t;height.value=h;
   const intensity=state.snow/100,extra=Math.max(0,intensity-1);
   clock.value+=dt;load.value=intensity;
   const gust=.75+.21*Math.sin(clock.value*.93)+.13*Math.cos(clock.value*2.07);
   // Gentle gusts for heavy snow, ramping up to the original blizzard speed.
   air.value=state.wind?(.97+5.62*extra**2.3)*gust:0;
   const p=drift.value;p.x+=air.value*.69*dt;p.z+=air.value*.724*dt;p.y-=(1.+.29*extra)*dt;
   snow.visible=state.snow>0;
   snow.count=Math.min(capacity,Math.round(2200*Math.min(1,intensity)+33800*extra**1.55));
 };
 return snow;
}

// One continuous mesh per network. sin(pi*t) fixes the two porcelain anchor points.
export function wireNetwork(root){
 const pos=[],params=[],faces=[],n=20;
 function span(p,q,sag,r){
   const dx=q[0]-p[0],dz=q[2]-p[2],len=Math.hypot(dx,dz);
   const x=-dz/len,z=dx/len;
   for(let i=0;i<=n;i++){
     const t=i/n,phase=(p[0]+dx*t)*.043+(p[2]+dz*t)*.017;
     const gain=Math.sin(Math.PI*t)*Math.min(1.3,len/31)*(.41*x+.912*z);
     for(let j=0;j<5;j++){
       const a=j*Math.PI*2/5,w=r*Math.cos(a),k=pos.length/3;
       pos.push(p[0]+t*dx+x*w,p[1]+(q[1]-p[1])*t-4*sag*t*(1-t)+r*Math.sin(a),p[2]+dz*t+z*w);
       params.push(x*gain,z*gain,phase,gain);
       if(i){const b=j===4?k-4:k+1;faces.push(k-5,k,b,b,b-5,k-5);}
     }
   }
 }
 function finish(){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('sway',new T.Float32BufferAttribute(params,4));g.setIndex(faces);
   const m=new T.MeshBasicMaterial({color:0x272e39,side:T.DoubleSide});
   m.onBeforeCompile=s=>{
     Object.assign(s.uniforms,env);
     s.vertexShader=vars+'attribute vec4 sway;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
       float amplitude=.117*sqrt(wAir);
       float swing=amplitude*(.39+.59*sin(wTime*1.49-sway.z)+.22*sin(wTime*2.79+sway.z));
       transformed.xz+=sway.xy*swing;
       transformed.y+=abs(sway.w)*amplitude*.13*sin(wTime*2.72-sway.z);`);
   };
   const mesh=new T.Mesh(g,m);mesh.name='Wind cables';root.add(mesh);
 }
 return {span,finish};
}

// Wind-lifted snow is translucent geometry in street space. Never modulate
// asphalt or road markings: the wind crosses junctions above both surfaces.
export function spindrift(root,data,mid,level,ground,artery,night,radiance){
 const origins=[],axes=[];
 let seed=7919;
 const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
 const emit=(x,z,h)=>{
   origins.push(x,h(x,z)+.08,z);
   axes.push(h(x+.5,z)-h(x-.5,z),h(x,z+.5)-h(x,z-.5),rand(),rand());
 };
 for(let i=0;i<780;i++){
   const z=rand()*640-320;
   emit(artery(z)+12*(rand()-.5),z,ground);
 }
 for(let i=0;i<390;i++){
   const x=76+rand()*660,z=mid(x)+4*(rand()-.5);
   if(Math.abs(x-artery(z))>7)emit(x,z,level);
 }
 for(const [,w,line] of data.lanes){
   if(w<2.6)continue;
   for(let j=1;j<line.length;j++){
     const [x,z]=line[j-1],dx=line[j][0]-x,dz=line[j][1]-z,L=Math.hypot(dx,dz);
     for(let d=rand()*5;d<L;d+=5){
       const u=x+d*dx/L,v=z+d*dz/L;
       if(Math.abs(u-artery(v))>7&&Math.abs(v-mid(u))>5)emit(u,v,ground);
     }
   }
 }
 const g=new T.PlaneGeometry();
 g.setAttribute('origin',new T.InstancedBufferAttribute(new Float32Array(origins),3));
 g.setAttribute('terrain',new T.InstancedBufferAttribute(new Float32Array(axes),4));
 const mat=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,
   uniforms:{...env,night,irradiance:{value:radiance}},vertexShader:vars+`
 #include <common>
 #include <logdepthbuf_pars_vertex>
 uniform float night;uniform sampler2D irradiance;
 attribute vec3 origin;attribute vec4 terrain;
 varying vec4 puff;varying vec3 tint;
 void main(){
   vec2 grade=clamp(terrain.xy,-.23,.23);
   float a=terrain.z,b=terrain.w;
   float age=fract(wDrift.z*(.133+.057*b)+a);
   float phase=age*3.14159,life=sin(phase);
   vec2 wind=normalize(vec2(.412+.11*sin(a*30.+phase*2.),.911));
   vec2 move=wind*(age-.5)*7.;
   float rise=.18+(.22+1.06*b*b)*life;
   vec3 center=origin+vec3(move.x,dot(grade,move)+rise,move.y);
   vec4 eye=modelViewMatrix*vec4(center,1.);
   vec3 along=normalize(mat3(modelViewMatrix)*vec3(wind.x,dot(grade,wind)+.12*cos(phase),wind.y));
   vec3 across=normalize(cross(along,normalize(eye.xyz))+vec3(.00001,0.,0.));
   float span=1.36+1.46*a+2.14*age;
   eye.xyz+=position.x*span*along+position.y*(.39+1.35*rise)*across;
   float gust=.61+.39*sin(.28*origin.x+.17*origin.z-.82*wDrift.z);
   float opacity=life*life*gust*min(1.,wLoad)*clamp(.066*wAir,0.,.27);
   opacity*=smoothstep(1.,3.,-eye.z)*(1.-smoothstep(56.,118.,-eye.z));
   puff=vec4(uv-.5,a*87.+age*2.,opacity);
   vec3 lamp=texture2D(irradiance,(center.xz+vec2(180.,490.))/vec2(1280.,1152.)).rgb;
   tint=mix(vec3(.78,.86,.95),vec3(.088,.122,.175)+lamp*.88,night);
   gl_Position=projectionMatrix*eye;
   #include <logdepthbuf_vertex>
 }`,fragmentShader:`
 #include <common>
 #include <logdepthbuf_pars_fragment>
 varying vec4 puff;varying vec3 tint;
 void main(){
   #include <logdepthbuf_fragment>
   vec2 p=puff.xy;
   float edge=1.-smoothstep(.31,.5,length(p));
   p.y+=.067*sin(p.x*9.+puff.z)+.028*sin(p.x*19.-puff.z*2.);
   float folds=.74+.16*sin(p.y*34.+puff.z)+.10*sin(p.x*15.-p.y*22.);
   gl_FragColor=vec4(tint,puff.w*edge*folds*exp(-11.*p.x*p.x-19.*p.y*p.y));
 }`});
 const mist=new T.InstancedMesh(g,mat,origins.length/3);
 mist.name='Wind-lifted snow';mist.frustumCulled=false;mist.renderOrder=2;root.add(mist);
 return ()=>{mist.visible=load.value>0&&air.value>.01};
}

// Shallow impacts on the prepared road. The fall switches to tangential motion
// at contact. Vehicle plumes use wheel-local coordinates and the current pitch.
export function streetPowder(root,drivers,mid,level,ground,artery,night){
 const g=new T.BufferGeometry(),xyz=[],seed=[],slopes=[],cars=drivers.map(()=>new T.Matrix4()),speed=drivers.map(()=>0);
 for(let i=0;i<3800;i++){
   const v=-165+Math.random()*285,a=i%3!==0,u=a?89+Math.random()*331:artery(v)+(Math.random()-.5)*10;
   const z=a?mid(u)+(Math.random()-.5)*4.48:v;
   const fn=a?level:ground;
   xyz.push(u,fn(u,z)+.046,z);
   slopes.push(fn(u+.5,z)-fn(u-.5,z),fn(u,z+.5)-fn(u,z-.5));
   seed.push(Math.random(),Math.random(),-1,1);
 }
 for(let j=0;j<drivers.length;j++)for(let k=0;k<58;k++){
   xyz.push(-drivers[j].userData.nose*.59,.044,(k%2?1:-1)*.718);
   slopes.push(0,0);seed.push(Math.random(),Math.random(),j,k%2?1:-1);
 }
 for(const [name,data,n] of [['position',xyz,3],['seeds',seed,4],['slope',slopes,2]])g.setAttribute(name,new T.Float32BufferAttribute(data,n));
 const mat=new T.PointsMaterial({color:0xeaf4ff,transparent:true,depthWrite:false});
 mat.onBeforeCompile=s=>{
   Object.assign(s.uniforms,env,{cars:{value:cars},speed:{value:speed},dusk:night});
   s.vertexShader=vars+`attribute vec4 seeds;attribute vec2 slope;uniform mat4 cars[${cars.length}];
     uniform float speed[${cars.length}],dusk;varying float powder;\n`+s.vertexShader.replace('#include <begin_vertex>',`
     float life=fract(wTime*(.69+.43*seeds.x)+seeds.y);
     vec3 transformed=position;
     float radius=.017+.018*seeds.x;
     powder=smoothstep(0.,.13,life)*(1.-smoothstep(.59,1.,life))*min(1.,wLoad*wLoad*.43)*(1.-dusk*.65);
     if(seeds.z<0.){
       float t=life-.46;
       vec2 move=vec2(.41,.912)*t*wAir*(.14+.132*seeds.x);
       transformed.xz+=move;
       transformed.y+=max(0.,-1.78*t)+dot(slope,move)+.024*max(0.,sin(12.*t));
     }else{
       int i=int(seeds.z);
       transformed.x-=life*(.31+speed[i]*.35);
       transformed.z+=seeds.w*life*(.13+seeds.x*.44);
       transformed.y+=4.*life*(1.-life)*(.037+.245*seeds.x);
       transformed=(cars[i]*vec4(transformed,1.)).xyz;
       powder*=clamp(speed[i]*.185,0.,.94)*.65;
       radius+=.115*life;
     }`).replace('#include <logdepthbuf_vertex>',`
       powder*=1.-smoothstep(38.,83.,-mvPosition.z);
       gl_PointSize=clamp(gl_PointSize*projectionMatrix[1][1]*radius,1.3,36.);
       #include <logdepthbuf_vertex>`);
   s.fragmentShader='varying float powder;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
     diffuseColor.a*=powder*(1.-smoothstep(.041,.5,length(gl_PointCoord-.5)));
     #include <opaque_fragment>`);
 };
 const cloud=new T.Points(g,mat);cloud.frustumCulled=false;root.add(cloud);
 let last=-1;
 const prev=new T.Vector3();
 return t=>{
   cloud.visible=load.value>0;
   const dt=t-last;last=t;
   drivers.forEach((d,j)=>{
     const len=d.position.distanceTo(prev.setFromMatrixPosition(cars[j]));
     speed[j]=dt>0&&dt<1&&len/dt<16?len/dt*d.userData.coverage.value:0;
     d.updateMatrix();cars[j].copy(d.matrix);
   });
 };
}
