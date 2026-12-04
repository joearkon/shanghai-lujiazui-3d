import * as T from 'three';
import {patchSampler} from './otaru_skiers.js?v=21';
export const vergeDistrict=(x,z)=>x>=-3260&&x<=-1212&&z>=1240&&z<=3288;
// Atlas stores white, sodium and optional piste irradiance, plus fixture altitude.
// Project onto receiving materials to retain the ski tracks, snow grain and AO.
export function mountainLight(scene,ride,terrainAt,night,fill){
 const V=T.Vector3,S=1024,x0=-3260,z0=1240,buf=new Uint8Array(4*S*S);
 const sources=[],colors=[],optional=[],fixtures=[],obj=new T.Object3D();
 function box(p,w,h,d,angle=0){
   obj.position.copy(p);obj.scale.set(w,h,d);obj.rotation.y=angle;obj.updateMatrix();fixtures.push(obj.matrix.clone());
 }
 // A solid diffuser carries near-field light. Sprites only augment distant glints.
 const lenses=[],lensColors=[];
 function lens(p,w,h,d,a,band){
   box(p,w,h,d,a);lenses.push(fixtures.pop());
   lensColors.push(new T.Color(band===1?0xffcd88:0xfff6e3));
 }
 function spill(p,band,r,power,dx=0,dz=0,nx=0,nz=0){
   const u=(p.x+dx-x0)/2,v=(p.z+dz-z0)/2,R=r*.5;
   for(let j=Math.max(1,Math.floor(v-R));j<Math.min(S-1,v+R);j++)
   for(let i=Math.max(1,Math.floor(u-R));i<Math.min(S-1,u+R);i++){
     const q=((j+.5-v)**2+(i+.5-u)**2+2.12*((i+.5-u)*nx+(j+.5-v)*nz)**2)/(R*R);
     if(q>=1)continue;
     const k=(i+j*S)*4,f=power*(1-q)**2/(1+4*q);
     buf[k+band]=Math.min(255,buf[k+band]+Math.round(190*f));
     if(band!==2)buf[k+3]=Math.max(buf[k+3],Math.ceil(p.y/2.5));
   }
 }
 function head(p,band,r,power,dx=0,dz=0){
   sources.push(...p.toArray());optional.push(band===2?1:0);
   const c=band===1?[1,.52,.15]:band===2?[.68,.86,1]:[1,.91,.74];
   colors.push(...c.map(v=>v*(r>32?10:6)*Math.sqrt(power)));
   spill(p,band,r,power,dx,dz);
 }
 // Add brackets to the five existing utility poles on the station approach.
 for(const [i,[u,v]] of [[-86,-68],[-54.4,-62.3],[-6,-61],[18,-58],[43,-62]].entries()){
   const x=u-2164,z=v+2193,h=terrainAt(x,z)+6.42;
   box(new V(x,h,z+.58),.086,.083,1.18);
   box(new V(x,h,z+1.26),.31,.114,.57);
   head(new V(x,h-.09,z+1.32),i%2,24,.88,0,2);
 }
 // Road lamp origins lie in the snow verge. Use the final cut-and-fill
 // terrain and a single transform for the steel housing, glass and glint.
 const shafts=[],shaftColors=[],Y=new V(0,1,0),sample=patchSampler(scene.getObjectByName('Tengu powder').geometry);
 function rod(a,b,r,color){
   const obj=new T.Object3D(),delta=b.clone().sub(a);
   obj.position.lerpVectors(a,b,.5);obj.scale.set(r,delta.length(),r);
   obj.quaternion.setFromUnitVectors(Y,delta.normalize());obj.updateMatrix();
   shafts.push(obj.matrix);shaftColors.push(new T.Color(color));
 }
 for(const [x,z,nx,nz,m] of ride.vergeLights){
   const y=x>-2758&&x<-1802&&z>1802&&z<2998?sample(x,z):terrainAt(x,z);
   const h=m?6.65:5.27, a=Math.atan2(nx,nz),band=coolRoad(x,z)&&!(m&&Math.sin(.079*x+.036*z)<-.75)?0:1;
   const P=(d,t)=>new V(x+d*nx,y+t,z+d*nz);
   const arm=m?1.12:.91;
   rod(P(0,-.94),P(0,h-.46),.098,0x76838c);
   rod(P(0,h-.51),P(.4,h-.08),.069,0x65717b);
   rod(P(.37,h-.095),P(arm,h),.053,0x65717b);
   if(Math.hypot(x+2164,z-2193)<610){
     rod(P(0,-.81),P(0,.45),.154,0x686970);
     for(let j=0;j<3;j++)rod(P(0,1.34+j*.147),P(0,1.48+j*.147),.119,j===1?0x3e4450:0xffbc43);
     box(P(-.095,2.27),.228,.354,.143,a);
     rod(P(arm-.18,h+.089),P(arm+.24,h+.089),.075,0xd4e3ee);
   }
   box(P(arm,h),.315,.13,.716,a);
   lens(P(arm+.034,h-.081),.27,.055,.575,a,band);
   const p=P(arm+.319,h-.079);
   sources.push(...p.toArray());optional.push(0);
   const k=(m?1.95:1.24)*(.91+.09*Math.sin(z*.69));
   colors.push(k,k*(band?.55:.92),k*(band?.19:.76));
   // An asymmetric road optic throws most light onto the near lane, with
   // a longer falloff parallel to the street than toward the houses.
   spill(p,band,m?26:15,m?.36:.29,1.4*nx,1.4*nz,nx,nz);
 }
 const steel=new T.InstancedMesh(new T.CylinderGeometry(.89,1,1,9),
   new T.MeshStandardMaterial({roughness:.67}),shafts.length);
 steel.name='Mogami roadside posts';steel.castShadow=steel.receiveShadow=true;
 shafts.forEach((a,i)=>{steel.setMatrixAt(i,a);steel.setColorAt(i,shaftColors[i]);});scene.add(steel);
 ride.stations.forEach((st,i)=>{
   const add=(a,b,c,r,k,band)=>{
     const p=st.localToWorld(new V(a,b,c));
     box(p,.74,.103,.21,st.rotation.y);
     p.y-=.058;lens(p,.65,.029,.164,st.rotation.y,band);
     p.y-=.018;head(p,band,r,k);
   };
   for(const x of [-16.43,-9.57])add(x,(i?-8:-10)+3.565,12.33,11,.57,1);
   // Match the 3.01 m Amber strip underneath the oak canopy in build_tengu.
   for(const z of [-1,0,1]){
     const p=st.localToWorld(new V(-3.41,3.872,z));
     spill(p,0,10,.20);
     spill(p,1,5,.064);
   }
   if(!i){
     const p=st.localToWorld(new V(-17.39,-7.02,16.98));
     box(p,.16,.34,.66,st.rotation.y);
     p.copy(st.localToWorld(new V(-17.30,-7.02,16.98)));
     lens(p,.045,.23,.51,st.rotation.y,1);head(p,1,17,.53);
   }
 });
 function mast(x,z,h,band,r,k,dx,dz){
   const y=terrainAt(x,z),p=new V(x,y+h,z);
   box(new V(x,y+h/2-.4,z),.17,h+.8,.17);
   const a=Math.atan2(dx,dz);
   box(p,h>9?1.45:.67,.29,.28,a);
   p.x+=.18*Math.sin(a);p.z+=.18*Math.cos(a);
   if(h>9){
     const warm=dz>0?1:0;
     // A shielded guide light remains visible below the two main reflectors.
     const guide=new V(x,y+h-.16,z);
     lens(guide,1.29,.055,.32,a,warm);
     for(const j of [-1,1]){
       const face=p.clone().add(new V(Math.cos(a)*.38*j,0,-Math.sin(a)*.38*j));
       lens(face,.58,.207,.097,a,warm);
     }
     // Guide lighting follows the slope. Full banks are optional photo lighting.
     if(band===2){
       spill(p,2,r,k*.73,dx,dz);
       head(p,warm,73,warm?.295:.346,dx*.86,dz*.86);
     }else head(p,band,r,k,dx,dz);
   }else head(p,band,r,k,dx,dz);
 }
 for(const [x,z,b] of [[-40,5,1],[35,-4,0],[-63,-56,1]])mast(x-2164,z+2193,6,b,22,.82,1,1);
 for(const [j,d] of [76,163,247,337,424,509,585,653].entries()){
   const sign=j%2?1:-1,ss=T.MathUtils.smoothstep;
   const side=-31*ss(d,35,150)*(1-ss(d,530,676))+31*sign;
   const p=ride.path.getPointAt(d/735);
   mast(p.x+.938*side,p.z+.348*side,12,d>635?0:2,d>635?61:83,d>635?.46:.72,-18*sign,-7*sign);
 }
 // Use the exact transforms of the existing chairlift floodlights.
 scene.getObjectByName('Panorama and family lifts')?.traverse(m=>{
   if(m.name!=='Flood bank')return;
   const matrix=new T.Matrix4();
   for(let i=0;i<m.count;i++){
     m.getMatrixAt(i,matrix);
     head(new V(0,10.25,.27).applyMatrix4(matrix),2,69,.71,-12,-5);
   }
 });
 const poles=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshStandardMaterial({color:0x475767}),fixtures.length);
 fixtures.forEach((m,i)=>poles.setMatrixAt(i,m));poles.castShadow=true;scene.add(poles);
 const lm=new T.MeshStandardMaterial({roughness:.47});
 lm.onBeforeCompile=s=>{
   s.uniforms.lampTime=night;
   s.fragmentShader='uniform float lampTime;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',
     '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*3.2*smoothstep(.16,.85,lampTime);');
 };
 const fixturesLit=new T.InstancedMesh(new T.BoxGeometry(),lm,lenses.length);
 fixturesLit.name='Tengu diffusers';
 lenses.forEach((m,i)=>{fixturesLit.setMatrixAt(i,m);fixturesLit.setColorAt(i,lensColors[i]);});
 scene.add(fixturesLit);
 const map=new T.DataTexture(buf,S,S);map.magFilter=map.minFilter=T.LinearFilter;map.needsUpdate=true;
 const done=new Set();
 scene.traverse(o=>{
   const m=o.material;
   if(!m?.isMeshStandardMaterial||done.has(m))return;
   done.add(m);
   const old=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.customProgramCacheKey=()=>key+' Tengu light';
   m.onBeforeCompile=(s,r)=>{
     old.call(m,s,r);
     Object.assign(s.uniforms,{alpMap:{value:map},alpNight:night,alpFill:fill,coachFrame:ride.bus.fx.inv,coachPower:ride.bus.fx.power});
     s.vertexShader='varying vec3 alpP;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
       vec4 alp=vec4(transformed,1.);
       #ifdef USE_INSTANCING
       alp=instanceMatrix*alp;
       #endif
       alpP=(modelMatrix*alp).xyz;`);
     s.fragmentShader='varying vec3 alpP;uniform sampler2D alpMap;uniform mat4 coachFrame;uniform float coachPower,alpNight,alpFill;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       if(alpNight>.16 && alpP.x< -1212. && alpP.z>1240.){
         vec4 lux=texture2D(alpMap,(alpP.xz-vec2(-3260.,1240.))/2048.);
         float altitude=1.-smoothstep(0.,3.,alpP.y-lux.a*637.5);
         vec3 light=(lux.r*vec3(1.,.89,.72)+lux.g*vec3(1.,.45,.12))*altitude+
           lux.b*alpFill*vec3(.71,.85,1.);
         vec3 nw=inverseTransformDirection(normal,viewMatrix);
         if(coachPower>.001 && distance(alpP.xz,vec2(-2164.,2140.))<186.){
           vec3 q=(coachFrame*vec4(alpP,1.)).xyz;
           float d=q.x-5.32;
           if(d>0.&&d<39.){
             vec2 off=(q.z+vec2(-.934,.934))/(.24+.227*d);
             vec2 rays=exp(-off*off);
             float cut=1.-smoothstep(.49,.78,q.y+.012*d);
             float reach=smoothstep(.49,3.6,d)*(1.-smoothstep(28.,39.,d))/(1.+.005*d*d);
             totalEmissiveRadiance+=vec3(1.06,.97,.82)*coachPower*cut*reach*
               max(rays.x,rays.y)*smoothstep(-1.-.17*d,-.67,q.y)*diffuseColor.rgb;
           }
         }
         totalEmissiveRadiance+=smoothstep(.16,.91,alpNight)*light*(.48+.61*max(0.,nw.y))*diffuseColor.rgb*1.55;
       }`);
   };
   m.needsUpdate=true;
 });
 const g=new T.BufferGeometry();
 for(const [k,a,n] of [['position',sources,3],['color',colors,3],['optional',optional,1]])g.setAttribute(k,new T.Float32BufferAttribute(a,n));
 const m=new T.PointsMaterial({vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending});
 m.onBeforeCompile=s=>{
   s.uniforms.uFill=fill;s.uniforms.dusk=night;
   s.vertexShader='attribute float optional;varying float power;uniform float dusk,uFill;\n'+s.vertexShader.replace('#include <logdepthbuf_vertex>',`
     power=smoothstep(.16,.9,dusk)*mix(1.,uFill,optional);
     power*=mix(.11,1.,smoothstep(24.,90.,-mvPosition.z));
     gl_PointSize=clamp(gl_PointSize*projectionMatrix[1][1]*1.31,12.,57.);
     mvPosition.xyz*=1.-min(.03,.062/length(mvPosition.xyz));
     gl_Position=projectionMatrix*mvPosition;
     #include <logdepthbuf_vertex>`);
   s.fragmentShader='varying float power;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 p=gl_PointCoord-.5;float r=dot(p,p);
     diffuseColor.a*=power*(exp(-r*174.)+.092*exp(-r*23.));
     #include <opaque_fragment>`);
 };
 scene.add(new T.Points(g,m));
}
export function coolRoad(x,z){return Math.sin(x*.037+z*.052)+Math.cos(z*.019)>.24;}
