import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

const smooth=T.MathUtils.smoothstep, sin=Math.sin;
function axes(x,z){
  x+=2401.559;z-=2832.72;
  return [x*.34784-z*.93756,x*.93756+z*.34784];
}
// The same snow relief moves the surface, fences, trees and camera floor.
// Keep the terminal benches and building sites on their original datum.
export function drifts(x,z){
  if(x<-2760||x>-1800||z<1800||z>3000)return 0;
  const [s,cross]=axes(x,z),t=cross+31*smooth(s,35,140)*(1-smooth(s,485,615));
  const w=smooth(s,44,78)*(1-smooth(s,578,642))*(1-smooth(Math.abs(t),141,204));
  if(w===0)return 0;
  const rolls=.95*sin(.093*s+.06*t+1.2*sin(t*.117))+.67*sin(.11*t-.046*s+sin(.052*s));
  const bumps=.27*sin(.33*s+1.36*sin(.19*t))+.19*sin(.45*t-.37*s);
  const edge=Math.abs(t)-26-2.6*sin(s*.07);
  return w*(rolls+bumps+1.46*Math.exp(-edge*edge/14));
}
export async function loadWinter(loader){
  const tl=new T.TextureLoader();
  const [branches,lanes,carves,a,b]=await Promise.all([
    loader.loadAsync('./otaru_branches.glb?v=14'),...['lanes','carves','twigs_31','twigs_87'].map(n=>tl.loadAsync('./tex/tengu_'+n+'.png'))
  ]);
  for(const t of [lanes,carves,a,b])t.anisotropy=8;
  return {branches,lanes,carves,cards:[a,b]};
}
const surfaces=`
 vec2 p=vSnowWorld.xz;
 vec2 uvGround=vec2(p.x+4800.,4800.-p.y)/4096.;
 vec2 site=vec2((p.x+2760.)/960.,(3000.-p.y)/1200.);
 bool inSite=all(greaterThan(site,vec2(0.)))&&all(lessThan(site,vec2(1.)));
 bool inValley=all(greaterThan(uvGround,vec2(0.)))&&all(lessThan(uvGround,vec2(1.)));
`;
const shadeGround=`
 vec3 cover=inValley?texture2D(coverMap,uvGround).rgb:vec3(smoothstep(106.,203.,vSnowWorld.y),0.,0.);
 float dist=length(vSnowWorld-cameraPosition);
 float grain=texture2D(rollNoise,p*.006).r-.72;
 vec3 firn=vec3(.17,.21,.275)*(1.+2.*grain);
 diffuseColor.rgb*=mix(vec3(1.),firn,cover.r*(.29+.68*smoothstep(160.,1100.,dist)));
 if(mountDay>.5){
   // Preserve pale fields while shifting the wooded shoulders into blue shade.
   float falloff=smoothstep(280.,980.,dist);
   float aspect=.5+.5*dot(normalize(vSnowNormal),normalize(vec3(-.8,.08,.5)));
   float ridge=smoothstep(49.,145.,vSnowWorld.y+grain*58.);
   float woods=inValley?max(cover.r,.41*ridge):ridge;
   vec3 shade=vec3(.072,.218,.395)*(.64+.66*aspect+grain*1.6);
   diffuseColor.rgb*=mix(vec3(1.),shade,woods*falloff);
   // Exposed snow breaks up the most distant wooded ridge. Patches follow
   // elevation and aspect, without flattening the underlying DEM silhouette.
   vec2 contour=vec2(p.x*.00048+vSnowWorld.y*.0011,p.y*.00033-vSnowWorld.y*.0019);
   float coverVariation=texture2D(rollNoise,contour).r*.68+texture2D(rollNoise,p*.00012).r*.32;
   float openings=smoothstep(.71,.80,coverVariation+.055*(aspect-.5)+grain*.37);
   diffuseColor.rgb+=smoothstep(1800.,3900.,dist)*woods*openings*vec3(.22,.32,.40);
 }
 diffuseColor.rgb*=1.-.52*cover.b;
 if(!inSite)diffuseColor.rgb*=1.-.40*cover.g;
 if(inSite){
   vec3 lanes=texture2D(trailMap,site).rgb;
   vec2 delta=p-vec2(-2401.559,2832.72);
   float s=dot(delta,vec2(.34784,-.93756)),t=dot(delta,vec2(.93756,.34784));
   t+=31.*smoothstep(35.,140.,s)*(1.-smoothstep(485.,615.,s));
   float ski=(1.-smoothstep(29.,36.,abs(t)))*smoothstep(20.,50.,s)*(1.-smoothstep(600.,659.,s));
   float secondary=lanes.b*(1.-ski);
   float n=texture2D(rollNoise,p*.043).r-.72;
   float driftShade=mix(.92,1.04,smoothstep(-.9,.9,sin(.33*s+1.36*sin(.19*t))+.4*sin(.45*t-.37*s)));
   diffuseColor.rgb*=mix(1.,driftShade+n*.32, .4+.6*ski);
   diffuseColor.rgb*=mix(vec3(1.),vec3(.36,.43,.55)*(1.+grain+n*.4),lanes.r*.87);
   diffuseColor.rgb*=1.-lanes.g*.25;
   diffuseColor.rgb*=mix(vec3(.39,.53,.70),vec3(1.),texture2D(aoMap,site).r);
   // Blue occlusion inside the grooves and a glint along their raised banks.
   vec2 uvTrack=vec2(.5+t/80.,1.-s/682.);
   float h=texture2D(cuts,uvTrack).r-.502;
   float light=texture2D(cuts,uvTrack+vec2(.001,0)).r-texture2D(cuts,uvTrack-vec2(.001,0)).r;
   float second=texture2D(cuts,vec2(fract(t/68.),clamp(1.-s/700.,0.,1.))).r-.502;
   diffuseColor.rgb*=vec3(1.)+vec3(1.54,1.24,.88)*(ski*min(h,0.)+secondary*second*.86)+ski*(max(0.,h)*.9+light*.35);
 }
`;
function contactMap(wood){
  const c=document.createElement('canvas');c.width=1536;c.height=1920;
  const g=c.getContext('2d');g.fillStyle='white';g.fillRect(0,0,c.width,c.height);
  const drop=document.createElement('canvas');drop.width=drop.height=64;
  const d=drop.getContext('2d'),gr=d.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba(0,0,0,.61)');gr.addColorStop(.28,'rgba(0,0,0,.32)');gr.addColorStop(1,'rgba(0,0,0,0)');
  d.fillStyle=gr;d.fillRect(0,0,64,64);
  for(const [x,,z,h] of wood){
    if(x<-2760||x>-1800||z<1800||z>3000)continue;
    g.setTransform(h*1.6,0,0,h*1.6,(x+2760)*1.6,(z-1800)*1.6);
    g.drawImage(drop,-2,-2,4,4);g.rotate(-.57);g.drawImage(drop,-2,-4,14,8);
  }
  return new T.CanvasTexture(c);
}
export function snowField({scene,city,terrainAt,ground,finish,winter,wood,mountDay}){
  const aoMap=contactMap(wood);
  let original;
  const done=new Set();
  function material(m,base,kind){
    m.needsUpdate=true; m.customProgramCacheKey=()=>kind;
    m.onBeforeCompile=s=>{
      base(s);
      Object.assign(s.uniforms,{mountDay,aoMap:{value:aoMap},coverMap:{value:ground},cuts:{value:winter.carves},trailMap:{value:winter.lanes},rollNoise:{value:finish}});
      s.fragmentShader='uniform float mountDay;uniform sampler2D coverMap,cuts,trailMap,rollNoise,aoMap;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',
        surfaces+(kind==='road'?'if(inValley)discard;':(kind==='old'?'if(inSite)discard;':'')+shadeGround)+'\n#include <roughnessmap_fragment>');
    };
  }
  city.traverse(o=>{
    const m=o.material;if(!m||done.has(m)||!/(Road|Sidewalk|TerrainSnow)$/.test(m.name))return;
    done.add(m);
    const base=m.onBeforeCompile;
    if(m.name.endsWith('TerrainSnow')){
      original=m.clone();material(original,base,'powder');material(m,base,'old');
    }else{material(m,base,'road');o.castShadow=false;}
  });
  // A 2.5-m heightfield replaces the coarse render mesh within the site only.
  // A recessed perimeter overlaps the city by one cell to seal Draco rounding.
  const positions=[],uv=[],index=[],nx=387,nz=483;
  for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){
    const x=-2760+(i-1)*2.5,z=1800+(j-1)*2.5;
    const edge=Math.min(i,j,nx-i-1,nz-j-1);
    positions.push(x,terrainAt(x,z)+(edge===0?-2:edge===1?.65:0),z);
    uv.push(x*.2,-z*.2);
    if(i&&j){const a=j*nx+i;index.push(a,a-nx,a-1,a-1,a-nx,a-nx-1);}
  }
  const g=new T.BufferGeometry();g.setIndex(index);
  g.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
  const patch=new T.Mesh(g,original);patch.name='Tengu powder';patch.receiveShadow=true;scene.add(patch);
}
export function winterForest(scene,winter,wood,night){
  const obj=new T.Object3D(),pos=new T.Vector3(Infinity,0,0),groups=[];
  const p=new T.PlaneGeometry(16,17).translate(0,7.5,0);
  const cards=mergeGeometries([p,p.clone().rotateY(Math.PI/2)]);
  for(const [i,seed] of [31,87].entries()){
    const trees=wood.filter((_,j)=>j%2===i),map=winter.cards[i];map.colorSpace=T.SRGBColorSpace;
    const far=new T.InstancedMesh(cards,new T.MeshBasicMaterial({map,alphaTest:.115,side:T.DoubleSide}),trees.length);
    far.material.onBeforeCompile=s=>{
      s.vertexShader='varying float treeRange;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ntreeRange=length(mvPosition.xyz);');
      s.fragmentShader='varying float treeRange;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
        float snow=smoothstep(.20,.68,sampledDiffuseColor.g);
        vec3 rime=mix(vec3(.82,.73,.72),vec3(1.25,1.24,1.25),snow);
        float blue=smoothstep(450.,1550.,treeRange);
        diffuseColor.rgb*=mix(rime,vec3(.21,.38,.61)*(1.+.60*snow),blue);
      `);
    };
    const src=winter.branches.scene.getObjectByName('Rime_'+seed);
    const near=new T.InstancedMesh(src.geometry,src.material,68);
    near.material.emissive.setHex(0x261711);
    near.material.onBeforeCompile=s=>{
      s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        // Blue-white vertex paint marks loaded upper boughs. Retain russet wood underneath.
        float ice=smoothstep(-.05,.058,vColor.b-vColor.r);
        diffuseColor.rgb*=mix(vec3(.93,.79,.71),vec3(1.13,1.14,1.16),ice);
      `);
    };
    near.count=0;near.frustumCulled=false;near.receiveShadow=false;near.castShadow=true;
    near.name='Branches '+seed;far.name='Winter forest '+seed;
    scene.add(near,far);
    const cells=new Map();
    trees.forEach(([x,y,z,h,angle],j)=>{
      obj.position.set(x,y,z);obj.rotation.y=angle;obj.scale.set(h*(.87+.2*sin(j)),h,h);obj.updateMatrix();
      far.setMatrixAt(j,obj.matrix);
      // Drifts collect on the windward faces. Cold lee-side groves retain darker bark.
      const rime=.5+.23*sin(x*.032+sin(z*.023))+.17*sin(z*.063)+.10*sin(j*8.73);
      far.setColorAt(j,new T.Color().setRGB(.22+.85*rime,.26+.81*rime,.37+.73*rime));
      const key=Math.floor(x/120)+','+Math.floor(z/120);
      if(!cells.has(key))cells.set(key,[]);cells.get(key).push(j);
    });
    groups.push({far,near,cells,trees,selected:new Map()});
  }
  const hide=new T.Matrix4().makeTranslation(0,-25000,0);
  let prev=-1;
  return camera=>{
    const eye=camera.position;
    if(prev!==night.value){
      prev=night.value;
      for(const {far} of groups)far.material.color.setRGB(.39,.416,.49).lerp(new T.Color(.042,.073,.145),night.value);
    }
    if(eye.distanceToSquared(pos)<36)return;
    pos.copy(eye);
    for(const {far,near,cells,trees,selected} of groups){
      const gx=Math.floor(eye.x/120),gz=Math.floor(eye.z/120),nearby=[];
      for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
        for(const k of cells.get((gx+i)+','+(gz+j))||[]){
          const [x,y,z]=trees[k],dist=(x-eye.x)**2+(y+7-eye.y)**2+(z-eye.z)**2;
          if(dist<96**2)nearby.push([k,dist]);
        }
      }
      if(!nearby.length&&!selected.size)continue;
      for(const [k,m] of selected)far.setMatrixAt(k,m);
      selected.clear();near.count=0;
      for(const [k] of nearby.sort((a,b)=>a[1]-b[1]).slice(0,near.instanceMatrix.count)){
        const m=new T.Matrix4();far.getMatrixAt(k,m);selected.set(k,m);
        near.setMatrixAt(near.count++,m);far.setMatrixAt(k,hide);
      }
      near.instanceMatrix.needsUpdate=far.instanceMatrix.needsUpdate=true;
    }
  };
}
