import * as T from 'three';

// Use the same coverage pattern on all layers of an actor (glass, body, bulbs).
// This avoids sorting transparent body panels and keeps the depth pass intact.
export function actorFade(group,walkers=false){
 const amount={value:1},materials=new Set();
 group.traverse(o=>{
   if(!o.isMesh)return;
   materials.add(o.material);
   if(o.castShadow){
     o.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});
     materials.add(o.customDepthMaterial);
   }
 });
 for(const m of materials){
   const old=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.customProgramCacheKey=()=>key+' actor fade '+walkers;
   m.onBeforeCompile=(s,r)=>{
     old.call(m,s,r);s.uniforms.actorAlpha=amount;
     s.vertexShader='varying float coverageA;uniform float actorAlpha;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
       coverageA=actorAlpha;
       ${walkers?`float x=instanceMatrix[3].x;
       // The two photo groups and crossing shoppers never wrap this route.
       if(x>122. && x<322.){
         coverageA=smoothstep(.7,5.,min(x-125.,320.-x));
         if(projectionMatrix[3][3]==0.)
           coverageA*=1.-smoothstep(200.,380.,length(mvPosition.xyz)/max(1.,projectionMatrix[1][1]));
       }`:''}`);
     s.fragmentShader='varying float coverageA;\n'+s.fragmentShader.replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
       if(coverageA<1. && coverageA<=fract(52.982*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))))discard;`);
   };
   m.needsUpdate=true;
 }
 group.userData.coverage=amount;
}
const world=new T.Vector3();
export function fadeTrip(c,d,L,width,camera){
 const s=T.MathUtils.smoothstep;
 const far=camera?c.getWorldPosition(world).distanceTo(camera.position)/Math.max(1,camera.projectionMatrix.elements[5]):0;
 c.userData.coverage.value=s(Math.min(d,L-d),0,width)*(1-s(far,280,510));
}
