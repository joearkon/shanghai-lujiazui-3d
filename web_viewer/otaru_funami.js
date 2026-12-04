import {districtGeometry} from './otaru_district_geometry.js?v=87';
import {stationClock,plazaSignal} from './otaru_station_clock.js?v=74';
import {stationDoors} from './otaru_entrances.js?v=71b';
import {wireNetwork,spindrift,streetPowder} from './otaru_weather.js?v=61';
import {courtyards} from './otaru_yards.js?v=67';
import {frontage,shedTrim,quay} from './otaru_frontage.js?v=58';
import {actorFade,fadeTrip} from './otaru_actor_fade.js?v=51';
import {bridgeLanes,laneSurface} from './otaru_bridge_lanes.js?v=50';
import {convenience,logo} from './otaru_store.js?v=58';
import {fishShop} from './otaru_shopfront.js?v=58';
import {blocks,port} from './otaru_blocks.js?v=59';
import {localTrain} from './otaru_train.js?v=73';
import {serviceFront} from './otaru_trackside.js?v=67';
import {railwayBench,winterWoods,station,uplandHomes} from './otaru_north.js?v=67';
import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=79';
const V=T.Vector3,{lerp,clamp,smoothstep:ss}=T.MathUtils;
const snow=0xe5eef9,iron=0x393942,silver=0xabb9c1,wood=0x714336,brass=0xc29457;
const C=1/Math.hypot(1,.349),S=.349*C;
import {winterGuests} from './otaru_guests.js?v=79';
import {avenue,avenueWalk} from './otaru_avenue.js?v=73';
import {groveWalk,streetGrove} from './otaru_grove.js?v=73';
import {stationSquare} from './otaru_plaza.js?v=73';
export const streetShot=k=>k?.startsWith('funami_')||k?.startsWith('jr_')||k==='telephoto_taxi_street';
const world=(u,y,v)=>new V(-970+C*u+S*v,y,-63-S*u+C*v);
const uv=(x,z)=>[C*(x+970)-S*(z+63),S*(x+970)+C*(z+63)];
const sample=(a,t)=>{
  if(t<=a[0][0])return a[0][1];
  for(let i=1;i<a.length;i++)if(t<=a[i][0])return lerp(a[i-1][1],a[i][1],(t-a[i-1][0])/(a[i][0]-a[i-1][0]));
  return a.at(-1)[1];
};
export function batch(root){
  const points=[],colors=[],ids=[],col=new T.Color();
  const face=(pts,k,tones)=>{
    const n=points.length/3;col.setHex(k);
    pts.forEach((p,i)=>{const d=tones?.[i]??1;points.push(...p);colors.push(d*col.r,d*col.g,d*col.b);});
    for(let i=1;i<pts.length-1;i++)ids.push(n,n+i,n+i+1);
  };
  const cube=new T.BoxGeometry(),tube=new T.CylinderGeometry(1,1,1,8),ball=new T.SphereGeometry(1,12,8);
  const banks=new Map(),dummy=new T.Object3D(),up=new V(0,1,0);
  function part(g,x,y,z,a,b,c,k,angle=0,q){
    dummy.position.set(x,y,z);dummy.scale.set(a,b,c);
    if(q)dummy.quaternion.copy(q);else dummy.rotation.set(0,angle,0);
    dummy.updateMatrix();if(!banks.has(g))banks.set(g,[]);
    banks.get(g).push([dummy.matrix.clone(),k]);
  }
  const box=(...a)=>part(cube,...a),orb=(...a)=>part(ball,...a);
  const beam=(a,b,r,k)=>{
    const m=new V(...a),v=new V(...b).sub(m);m.addScaledVector(v,.5);
    part(tube,...m.toArray(),r,v.length(),r,k,0,new T.Quaternion().setFromUnitVectors(up,v.normalize()));
  };
  function finish(){
    const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(points,3));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.setIndex(ids);geo.computeVertexNormals();
    const obj=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide}));
    obj.castShadow=obj.receiveShadow=true;root.add(obj);
    const mat=new T.MeshStandardMaterial({roughness:.68});
    for(const [g,items] of banks){
      const m=new T.InstancedMesh(g,mat,items.length);m.castShadow=m.receiveShadow=true;
      items.forEach(([M,k],i)=>{m.setMatrixAt(i,M);m.setColorAt(i,col.setHex(k));});
      root.add(m);
    }
    return obj;
  }
  const rubble=new T.IcosahedronGeometry();
  return {box,orb,face,beam,finish,clod:(...a)=>part(rubble,...a)};
}
export function panel(root,u,h,v,w,H,draw,angle=-Math.PI/2){
  const cv=document.createElement('canvas');cv.width=Math.max(48,Math.round(Math.min(1024*w/H, w===8.41?1536:w>2?768:w<.56?128:384)));cv.height=Math.round(cv.width*H/w);
  const c=cv.getContext('2d');draw(c,cv.width,cv.height);
  const tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
  const obj=new T.Mesh(new T.PlaneGeometry(w,H),new T.MeshStandardMaterial({map:tex,alphaTest:.4,side:T.DoubleSide,roughness:.53}));
  obj.position.set(u,h,v);obj.rotation.y=angle;root.add(obj);return obj;
}
function text(root,u,h,v,w,H,str,bg,fg,angle){
  panel(root,u,h,v,w,H,(c,W,L)=>{
    c.fillStyle=bg;c.fillRect(0,0,W,L);c.fillStyle=fg;c.textAlign='center';c.textBaseline='middle';
    const cols=H>w?[...str]:[str];
    c.font='bold '+(L/(cols.length+.4))+'px "Noto Sans SC", sans-serif';
    cols.forEach((line,i)=>c.fillText(line,W*.5,L*(i+.7)/(cols.length+.4),W*.84));
  },angle);
}
// Replace coarse GLB street triangles only while a Funamizaka lens is active.
// The original city and its snow shaders remain available in every other view.
function cutDistrict(city,active,treeMask,root){
  // Mobile drivers must not decide whether the old city overlaps the detail layer.
  // Keep both geometries and switch references; default shadows use the same mesh.
  root.updateWorldMatrix(true,false);city.updateWorldMatrix(true,true);
  const inverse=root.matrixWorld.clone().invert(),swaps=[];
  const rectangles=[[77,805,-34,34],[-154,84,-177,177],
    [77,301,-355,615],[301,556,-422,615],[1354,1523,-33,76]];
  city.traverse(o=>{
    if(!o.isMesh)return;
    const masks=o.material.name?.endsWith('_Road')?[...rectangles,[-1800,850,-2450,978]]:rectangles;
    const original=o.geometry;
    const trimmed=districtGeometry(original,new T.Matrix4().multiplyMatrices(inverse,o.matrixWorld),masks);
    if(trimmed!==original)swaps.push([o,original,trimmed]);
  });
  const handled=new Set();
  const patch=m=>{
    if(handled.has(m))return;handled.add(m);
    const old=m.onBeforeCompile,key=m.customProgramCacheKey();
    m.customProgramCacheKey=()=>key+'funami';
    m.onBeforeCompile=function(s,r){
      old.call(this,s,r);s.uniforms.funami=active;s.uniforms.canopy={value:treeMask};
      s.vertexShader='varying vec2 streetUV;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
        vec2 ab=(modelMatrix*vec4(transformed,1.)).xz+vec2(970.,63.);
        streetUV=mat2(${C},${S},-${S},${C})*ab;`);
      s.fragmentShader='uniform sampler2D canopy;uniform bool funami;varying vec2 streetUV;\n'+s.fragmentShader;
      if(m.name?.includes('TerrainSnow'))s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        if(funami){
          vec2 st=(streetUV+vec2(2020.,2880.))/vec2(2900.,4300.);
          vec3 mk=texture2D(canopy,st).rgb;
          if(any(lessThan(st,vec2(0.)))||any(greaterThan(st,vec2(1.))))mk=vec3(0.);
          float h=smoothstep(57.,165.,vSnowWorld.y);
          float broad=.83+.071*sin(streetUV.y*.06+sin(streetUV.x*.031))+.103*sin(streetUV.x*.012);
          float coverage=max(mk.r,.88*h*broad);
          diffuseColor.rgb*=mix(vec3(1.),vec3(.061,.124,.225),coverage);
          diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.172,.226,.312),vec3(.087,.114,.144),smoothstep(.81,.95,mk.g)),smoothstep(.06,.66,mk.g));
          diffuseColor.rgb*=1.-.53*mk.b;
        }`);
      if(/TownStone|TownTimber|TownPlaster/.test(m.name))s.fragmentShader=s.fragmentShader.replace('totalEmissiveRadiance+=vec3(1.,.56,.20)*win',`
        if(funami){
          float parcel=fract(sin(floor(dot(hn,vTownPos.xz)*.19))*31.74);
          vec3 siding=mix(vec3(.128,.19,.265),vec3(.55,.405,.288),parcel);
          vec2 cell=vec2(u/(2.9+parcel),vTownPos.y/3.12+parcel);
          vec2 edge=abs(fract(cell)-.5)-vec2(.235+.121*parcel,.217);
          float a=max(fwidth(cell.x),fwidth(cell.y))+.002;
          float dist=max(edge.x,edge.y);
          win=(1.-smoothstep(-a,a,dist))*(1.-step(.42,abs(vTownNormal.y)));
          float casing=1.-smoothstep(-a,a,dist-.03);
          float line=1.-smoothstep(0.,a+.015,abs(fract(cell.x)-.5));
          if(streetUV.x>805.&&streetUV.x<866.&&streetUV.y>17.&&streetUV.y<68.)siding=vec3(.235,.116,.097);
          siding*=.94+.06*smoothstep(.0,.08,fract(cell.y));
          diffuseColor.rgb=mix(mix(siding,vec3(.6,.58,.51),casing*.63),vec3(.052,.096,.153)*(.85+g.y*.46),win*(1.-line*.32));
        }
        totalEmissiveRadiance+=vec3(1.,.56,.20)*win`);
      if(m.name?.includes('TownStone'))s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        if(funami&&streetUV.x>805.&&streetUV.x<866.&&streetUV.y>17.&&streetUV.y<68.){
          diffuseColor.rgb=mix(vec3(.305,.117,.095),vec3(.53,.406,.315),step(.944,fract(vTownPos.y/3.05)));
        }`);
    };m.needsUpdate=true;
  };
  city.traverse(o=>{if(o.isMesh)patch(o.material);});
  return on=>{for(const [mesh,original,trimmed] of swaps)mesh.geometry=on?trimmed:original;};
}
export function makeFunami({scene,data,city,terrainAt,night,presets,renderer}){
  const active={value:false};
  const root=new T.Group();root.name='Funamizaka';scene.add(root);
  root.position.copy(world(0,0,0));root.rotation.y=Math.atan(.349);
  const streets=Object.values(data.streets).flat().sort((a,b)=>a[0]-b[0]);
  const mid=u=>sample(streets,u);
  const level=u=>.5*sample(data.profile,u)+.25*(sample(data.profile,u-3)+sample(data.profile,u+3));
  const width=u=>lerp(2.91,3.51,ss(u,354,358));
  const glazing=batch(root);const B=batch(root),{box,orb,beam,face}=B;
  const {bed,edge}=railwayBench(data);
  function ground(u,v){
    const center=level(u),p=world(u,0,v);
    if(u<83)return lerp(terrainAt(p.x,p.z),center,ss(u,58,83)*(1-ss(Math.abs(v-mid(u)),9,32)));
    if(Math.abs(v-mid(u))<=5.1)return center;
    const district=lerp(center,terrainAt(p.x,p.z),ss(Math.abs(v-mid(u)),9,35));
    let field=lerp(district,24.4,(1-ss(Math.abs(u-295),9,30))*(1-ss(Math.abs(v-161),12,31)));
    if(u>299&&u<324&&v>174&&v<223){
      const apron=ss(u,299,304)*(1-ss(u,319,324))*ss(v,174,182)*(1-ss(v,215,223));
      field=lerp(field,22.3,apron);
    }
    const a=edge(v,-1),b=edge(v,1);
    // Level only the shop floor; blend back into the measured forecourt grade.
    const pad=ss(u,327,329)*(1-ss(u,340,342))*ss(v,-89,-86.6)*(1-ss(v,-64.3,-62.3));
    return lerp(lerp(field,19.28,pad),bed(v),ss(u,a-.89,a+.59)*(1-ss(u,b-.59,b+.89)));
  }
  uplandHomes(data,root,world,terrainAt,batch,night);
  const gardenTrees=data.gardens.filter(([x,z])=>!(x>338&&x<348&&z< -61&&z> -88)).map(([a,b,r])=>[a,b,1.46*r]);
  const districtTrees=[...gardenTrees],upland=[];
  for(const p of data.wood){
    const close=p[0]>80&&p[0]<440&&p[1]>-144&&p[1]<330;
    (close?districtTrees:upland).push(p);
  }
  const mask=winterWoods(root,{...data,wood:upland},ground,terrainAt,world);
  const replaceDistrict=cutDistrict(city,active,mask,root);
  const cross=[[0,83],[1,133],[1,168],[1,229],[-1,293],[1,301],[0,357],[0,422],[0,480],[0,552],[0,651],[0,725]];
  for(const [,w,line] of data.lanes)if(w<4){
    for(const [p,q] of [[line[0],line[1]],[line.at(-1),line.at(-2)]]){
      if(p[0]>83&&Math.abs(p[1]-mid(p[0]))<1)cross.push([Math.sign(q[1]-p[1]),p[0]]);
    }
  }
  const gate=(u,d)=>Math.min(...cross.filter(([k])=>!k||k===d).map(([,x])=>ss(Math.abs(u-x),x===357?12:3.1,x===357?14:5)));
  const clod=B.clod;
  const roadVerts=[],roadUV=[],roadIndex=[];
  for(let i=0,u=83;u<=806;i++,u++){
    const w=width(u),h=level(u),z=mid(u);
    for(const sign of [-1,1]){roadVerts.push(u,h,z+sign*w);roadUV.push(u,sign*w);}
    if(i){const n=i*2;roadIndex.push(n-2,n-1,n,n-1,n+1,n);}
  }
  const groundGeo=new T.BufferGeometry();groundGeo.setAttribute('position',new T.Float32BufferAttribute(roadVerts,3));groundGeo.setAttribute('uv',new T.Float32BufferAttribute(roadUV,2));groundGeo.setIndex(roadIndex);groundGeo.computeVertexNormals();
  const asphalt=new T.MeshStandardMaterial();
  asphalt.onBeforeCompile=s=>{
    s.vertexShader='varying vec2 lane;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlane=uv;');
    s.fragmentShader=`varying vec2 lane;
    float rnd(vec2 p){return fract(sin(dot(floor(p),vec2(47.8,17.37)))*3971.25);}
    float patches(vec2 p){vec2 f=smoothstep(0.,1.,fract(p));
    return mix(mix(rnd(p),rnd(p+vec2(1,0)),f.x),mix(rnd(p+vec2(0,1)),rnd(p+1.),f.x),f.y);}
    `+s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
      float x=lane.x, y=lane.y;
      float grit=patches(lane*vec2(2.,9.))*.31+patches(lane*vec2(.19,2.9))*.5+rnd(lane*81.)*.19;
      float wheel=abs(abs(abs(y+.057*sin(x*.19))-1.46)-.743);
      float wear=1.-smoothstep(.032,.503,wheel+.15*grit);
      float ice=smoothstep(154.,167.,x)*(1.-smoothstep(298.,330.,x));
      float cover=clamp(.11+ice*.8+(grit-.52)*.54-(.25+.15*ice)*wear+smoothstep(2.3,3.02,abs(y))*.67,0.,1.);
      float churn=flakes(lane*vec2(1.6,8.))*.4+flakes(lane*vec2(.28,1.6))*.6;
      float berm=smoothstep(2.25,3.03,abs(y)+(churn-.5)*.54);
      cover=clamp(cover+.48*(churn-.5)+.28*berm+.16*ice*smoothstep(.3,.6,wheel),0.,1.);
      vec3 wet=vec3(.117,.147,.179)*(.62+.61*grit-.12*wear);
      if(abs(x-357.)>15.&&abs(x-552.)>11.&&abs(y)<.054&&mod(x,9.)<4.5)wet=mix(wet,vec3(.64),.82);
      vec3 slush=mix(vec3(.48,.454,.423),vec3(.81,.873,.938),smoothstep(.12,.79,cover));
      diffuseColor.rgb=mix(wet,slush,cover);
      roughnessFactor=mix(.32-.13*wear,.92,smoothstep(.26,.87,cover));
      float junction=1.-smoothstep(83.,93.+grit*2.,x);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.31,.42,.56)*(.88+.22*grit-.085*wear),junction);
      float grooves=sin((y+.02*sin(x*.37))*190.);
      diffuseColor.rgb*=1.+.082*wear*grooves*(1.-smoothstep(.004,.02,fwidth(y)));
    `);
  };
  const road=new T.Mesh(groundGeo,asphalt);road.receiveShadow=true;root.add(road);
  for(const sign of [-1,1]){
    let prev=null;
    const ridge=[],index=[],colors=[],tone=new T.Color(),salt=new T.Color(0x7e7772);
    for(let i=0;i<=4338;i++){
      const u=83+i/6,z=mid(u),w=width(u),h=level(u),g=gate(u,sign);
      const noise=.85+.204*Math.sin(u*.178+sign*1.43)+.026*Math.sin(i*.531)+.136*Math.sin(u*.49)+.069*Math.cos(u*1.38)+.009*Math.sin(i*1.54);
      const heaps=.84+.098*Math.cos(u*.359+sign)+.132*Math.sin(u*.88+1.31*sign);
      const drift=noise*g*heaps*(u<236?(sign<0?1.17:.89):.72);
      const field=[5.18,9,16,24,35-sign*z].map(r=>[r,ground(u,z+sign*r)-h]);
      const profile=[[w-.06,-.023],[w,.091*drift],[w+.095,.74*drift],[w+.26,drift],[w+.52,.83*drift],[w+.71,.17*g],[5.06,.13*g],...field];
      const row=profile.map(([d,y])=>[u,h+y,z+sign*d]);
      // Rounded wind crust above a compressed, dirtier plough face.
      const steps=12;
      for(let j=0;j<=steps;j++){
        const t=j/steps,Taper=Math.sin(Math.PI*t);
        const footSpread=(.164+.087*Math.cos(u*.98)+.064*Math.sin(u*4.52))*g;
        const r=w-.06+.77*t-footSpread*(1-t)**2+.069*g*Math.sin(u*1.64+t*2)*Taper;
        const round=Math.max(0,1-Math.abs(2*t-1)**2.6)**1.55;
        const clods=.024*Math.sin(u*8+9*t)*Math.sin(u*2.8-16*t)+.035*Math.cos(2.1*u+5*t);
        const y=lerp(-.023,.17*g,t)+round*(drift-.085*g+g*clods);
        ridge.push(u,h+y,z+sign*r);
        tone.setHex(g<.1?(Math.abs(u-357)<7?0x516270:0x9bacbf):snow);
        if(g>.1){
          const grit=1-ss(t+.023*Math.sin(u*3.7)+.025*Math.sin(u*.71),0,.25);
          tone.lerp(salt,grit*(.72+.12*Math.sin(u*1.9))).multiplyScalar(1-.18*ss(t,.78,1));
        }
        colors.push(tone.r,tone.g,tone.b);
        if(j===1&&g>.98&&i%2===1&&Math.sin(i*41.321+sign)>.12){
          const scale=.094+.056*Math.cos(u*17.41+sign);
          clod(u,h-.012,z+sign*(r-.026),scale*1.47,scale,scale*.92,0xc8cdd1,i);
          if(scale>.094)clod(u+.12,h-.018,z+sign*(r-.123),.095,.051,.077,0xb9bbc0,u);
        }
        const a=(steps+1)*i+j;
        if(i&&j)index.push(a-steps-2,a-steps-1,a-1,a-steps-1,a,a-1);
      }
      // Broad surfaces can follow the metre grid below the sculpted banks.
      if(i%3)continue;
      if(prev)for(let j=6;j<row.length;j++){
        if((u<=557&&j>=8)||(u>236&&u<=266&&j===7))continue;
        const k=g<.1&&j>=5?(Math.abs(u-357)<7?0x516270:0x9bacbf):j===6?0xc0cedd:j===2?0xbfd0df:snow;
        face([prev[j-1],prev[j],row[j],row[j-1]],k);
      }
      prev=row;
    }
    const ridgeGeo=new T.BufferGeometry();
    ridgeGeo.setAttribute('position',new T.Float32BufferAttribute(ridge,3));
    ridgeGeo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
    ridgeGeo.setIndex(index);ridgeGeo.computeVertexNormals();
    const verge=new T.Mesh(ridgeGeo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide}));
    verge.name='Snow verge';verge.castShadow=verge.receiveShadow=true;root.add(verge);
    for(let i=0;i<407;i++){
      const u=93+i*.579;
      if(gate(u,sign)<.99||Math.sin(.091*u+sign)>.59)continue;
      const d=4.268+(i%2?.135:-.135)+.061*Math.cos(i*.128);
      const p=(off,z)=>[u+off,level(u+off)+lerp(.17,.13,(d-3.62)/1.44)+.006,mid(u+off)+sign*(d+z)];
      face([p(-.127,-.039),p(.072,-.052),p(.137,-.015),p(.127,.036),p(-.088,.044),p(-.131,.027)],0xa4b6cb);
    }
    for(let u=236;u<266;u+=2){
      const v=mid(u)+sign*4.82,a=level(u),b=level(u+2);
      box(u,a+.626,v,.165,1.39,.164,iron);
      for(const h of [.47,.9,1.24,1.32])beam([u,a+h,v],[u+2,b+h,v],.052,h>1.3?snow:iron);
    }
  }
  const blockers=[],lights=[],lamps=[],crowd=[];
  let storeUpdate,entrances;
  const artery=data.lanes.filter(([,w])=>w===14).flatMap(e=>e[2]).sort((a,b)=>a[1]-b[1]).filter((p,i,q)=>!i||p[1]!==q[i-1][1]);
  const rt=artery.map(([u,z])=>[z,u]);
  const gateKey=(x,y)=>Math.round(x*4)+':'+Math.round(y*4);
  const walkways=new Set(data.paths.map(([[u,v]])=>gateKey(u,v)));
  const hues=[0xb19983,0xdfd9bd,0xa47161,0x73909c,0xbfaca0,0xd3d6cd,0x715746,0xc09379,0xecd4ab];
  for(const [id,storeys,foot] of data.plots){
    const cen=foot.reduce((m,p)=>m.map((x,j)=>x+p[j]/foot.length),[0,0]);
    const side=Math.sign(cen[1]-mid(cen[0])),u=cen[0];
    const ring=u<83?foot:foot.map(([a,v])=>[a,mid(a)+side*Math.max(5.25,(v-mid(a))*side)]);
    // OSM station outline includes the roof over track 4. Keep the platform open below it.
    if(id===259328241)for(const q of ring)q[0]=Math.max(q[0],261.1+(q[1]-103.7)*.034);
    if(id===597595670){
      storeUpdate=convenience({root,ring,B,batch,panel,lamps,blockers,ground});
      continue;
    }
    const grades=ring.map(([a,v])=>ground(a,v));
    const n=storeys||(id===259328241?3:0)||(u>354?2+id%4:(id%11===4?1:2));
    const base=Math.max(...grades)+.17,roof=base+2.67*n+(id%19)*.046;
    const k=({259328241:0xc5ad84,611736741:0xe7e1db,611737576:0xdab3ac,611737577:0xe5aea3,611737582:0xb69583,598754563:0xc8c4ab})[id]||hues[id%hues.length];
    const roofTone={red:0x883c3e,blue:0x364e6a,green:0x3c635d,light:0x878887,dark:0x374453}[data.tones?.[id]]||iron;
    const metal=id%3?0x494442:0x76584a,near=u>=83&&u<423&&Math.abs(cen[1])<24;
    const pitched=n<=3&&u<350&&id%5<3&&ring.length===4&&Math.abs(cen[1])>8;
    blockers.push({ring,top:roof+(pitched?4.7:1.35)});
    if(pitched){
      const rise=Math.min(4.21,Math.hypot(ring[0][0]-ring[1][0],ring[0][1]-ring[1][1])*(.191+.057*(id%4)));
      const pts=ring.map(([x,y])=>[x,roof+.435,y]);
      const lerpV=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
      const A=lerpV(pts[0],pts[1],.5),D=lerpV(pts[2],pts[3],.5);
      A[1]=D[1]=roof+.444+rise;
      for(const [a,b,m] of [[0,1,A],[2,3,D]]){
        face([pts[a],pts[b],m],k);
        beam(pts[a],m,.094,metal);beam(pts[b],m,.094,metal);
      }
      for(const i of [0,1]){
        const a=pts[i],b=pts[3-i],r=roofTone;
        face([a,b,D,A],r);
        let old;
        for(let j=0;j<=14;j++){
          const t=j/14,p=lerpV(a,b,t),q=lerpV(A,D,t);
          const f=(i===id%2||id%5===1)&&id%3!==1?.81+.074*Math.sin(j*.49):.021+.014*Math.sin(j+.001*id);
          const x=lerpV(p,q,f);x[1]+=.195;q[1]+=.19;
          if(f>.4&&j%2===1)beam(p,x,.028,r);
          if(old){face([old[0],x,q,old[1]],snow);beam(old[0],x,.12,snow);}
          old=[x,q];
        }
      }
      box(cen[0],A[1]+.26,cen[1],.482,.936,.477,metal);box(cen[0],A[1]+.81,cen[1],.556,.181,.538,snow);
    }
    for(const tri of T.ShapeUtils.triangulateShape(ring.map(p=>new T.Vector2(...p)),[]))
      face(tri.map(i=>[ring[i][0],roof+.43,ring[i][1]]),snow);
    for(let j=0;j<ring.length;j++){
      const [a,v]=ring[j],l=(j+1)%ring.length;
      // The central bay has three recessed openings built by stationDoors.
      if(id===259328241&&a>290&&ring[l][0]>290)continue;
      let x=ring[l][0]-a,z=ring[l][1]-v,L=Math.hypot(x,z);
      if(!L)continue;x/=L;z/=L;
      const p=(t,h,d=0)=>[a+t*x-z*d,h,v+t*z+x*d];
      const f=(m,n,h,H,d,color,scale)=>face([p(m,h,d),p(n,h,d),p(n,H,d),p(m,H,d)],color,scale);
      const board=(t,h,d,w,y,e,k)=>box(...p(t,h,d),w,y,e,k,-Math.atan2(z,x));
      f(0,L,Math.min(grades[j],grades[l])-2,base,0,0x848582);
      f(0,L,base,roof,0,k,[.72,.72,1,1]);
      f(0,L,roof-.27,roof,0.014,k,[1,1,.51,.51]);
      board(L*.5,roof+.07,.059,L+.18,.22,.317,roofTone);
      board(L*.5,roof+.297,.087,L+.218,.272,.366,snow);
      const doorway=walkways.has(gateKey(a+x*L*.5,v+z*L*.5));
      const midrange=Math.abs(cen[1])<177;
      const [wx,,wz]=p(.5*L,0),delta=sample(rt,wz)-wx;
      if(!pitched&&z>.73&&L>22&&[259328241,259328242,311768993,311768996].includes(id))
        serviceFront(B,L,board,p,base,roof,id,lamps);
      const commercial=wx>362&&wx<508&&Math.abs(wz-159)<24&&x*(wz-159)<-8&&L>6||Math.abs(wz)<129&&Math.abs(wz)>9&&Math.abs(delta)<18&&Math.abs(delta)>8.72&&z*delta<-.79*Math.abs(delta)&&L>4.6&&id%5!==1;
      if(commercial||!near||x*side<.55||doorway){
        if((near||commercial)&&L>2.6){
          beam(p(.16,base-.23,.087),p(.16,roof,.087),.055,metal);
          if(u<227&&Math.abs(cen[1])<21){
            // A soft cornice, blown to different depths on each exposed eave.
            const rows=Math.ceil(L/.36);
            const lip=t=>p(t,roof+.353+.037*Math.sin(t*1.41+a)+.012*Math.cos(4.21*t),
              .196+.031*Math.sin(t*.734+v)+.009*Math.sin(t*5.1));
            for(let r=0;r<rows;r++)beam(lip(L*r/rows),lip(L*(r+1)/rows),.156,snow);
          }else beam(p(0,roof+.343,.178),p(L,roof+.337,.178),.146,snow);
          for(let t=.27;t<L;t+=.176)if(Math.sin(t*19)>.57)beam(p(t,roof+.23,.292),p(t,roof-.04-.13*Math.sin(t*51),.298),.0125,0xc7dfed);
          if(id%3<2||id===611736741)for(let y=base+.22;y<roof-.27;y+=.248)
            f(0,L,y,y+.016,.008,k,[.48,.48,.81,.81]);
        }
        const shop=commercial||near&&u>314&&u<415&&x*side<-.70&&L>3.9&&Math.abs(p(.5*L,0)[2]-mid(u))<7.15;
        if(shop)boutique(root,B,board,p,-Math.atan2(z,x),L,id,ground,lights,lamps,crowd);
        const twoTone=near&&n===2&&(id===611736741||id%4===2);
        if(twoTone){
          f(0,L,base-.19,roof-2.65,.012,id===611736741?0x975e48:0x847168,[.61,.61,1,1]);
          board(L*.5,roof-2.62,.059,L,.103,.14,metal);
        }
        if(near&&L>3.8&&x*side<.60&&!shop){
          const t=L-.36,H=level(p(t,0)[0]);
          // Meter box, paired service conduits and cable clips.
          board(t,H+1.86,.107,.264,.389,.207,0x987e64);
          board(t,H+1.93,.222,.213,.168,.032,0x455264);
          for(const d of [.083,-.026])beam(p(t+d,H+.1,.074),p(t+d,roof-.25,.074),.0176,silver);
          for(let h=H+.49;h<roof;h+=1.18)board(t+.03,h,.089,.196,.038,.057,metal);
          if(u<172||id%3===1){
            let ridge;
            for(let t=0;t<L;t+=.21){
              const [x0,,v]=p(t,0,.18),y=ground(x0,v);
              const edge=ss(t,0,.53)*ss(L-t,0,.49);
              const gate=x*side<-.5?ss(Math.abs(t-1.74),.85,1.26):1;
              const pile=edge*gate*(.48+.11*Math.sin(x0+v)+.04*Math.cos(t*3.84)+.025*Math.sin(t*11.2));
              const row=[p(t,y+pile,.016),p(t,y+.9*pile,.43*pile),p(t,y+.54*pile,.79*pile),p(t,y-.19,.96*pile)];
              if(ridge)for(let k=1;k<4;k++)face([ridge[k-1],ridge[k],row[k],row[k-1]],snow,k===1?[.74,1,1,.74]:undefined);
              ridge=row;
            }
          }
        }
        if(id===438945256&&j===1){
          board(L*.53,roof-.175,.118,4.12,.5,.272,0xefe8d4);
          text(root,...p(L*.53,roof-.175,.288),4.05,.435,'JR 小樽寮','#ece9d8','#135749',-Math.atan2(z,x));
        }
        if(!shop&&(!near||doorway)){
          if(midrange&&L>3.9){
            beam(p(.23,grades[j],.102),p(.23,roof,.102),.056,metal);
            if(id%3===1)f(.42,1.19,base,roof,.009,k,[.52,.52,.71,.71]);
            if(!twoTone&&id%4===0)f(0,L,base,base+2.61,.012,0x80716b,[.71,.71,.99,.99]);
            if(id%3===2)board(L*.5,base+2.634,.032,L,.092,.137,metal);
          }
          if(doorway){
            const t=L*.5,y=ground(a+x*t,v+z*t);
            board(t,y+1.046,.107,1.14,2.196,.251,metal);
            board(t,y+1.37,.245,.922,1.442,.044,0x3d4c5c);
            board(t,y+1.348,.271,.043,1.487,.03,silver);
            board(t,y+2.176,.268,1.497,.122,.745,roofTone);board(t,y+2.305,.269,1.485,.138,.728,snow);
            board(t,y+.043,.323,1.415,.148,.721,0x9a9a93);
            board(t+.826,y+1.274,.124,.302,.235,.238,id%2?0x953831:metal);
            board(t+.827,y+1.295,.251,.239,.028,.03,iron);
            board(t-.784,y+1.611,.048,.286,.14,.095,0x394e73);
          }
        }
        const slots=Math.floor(L/(near?2.59+id%5*.238:2.8+(id%6)*.238));
        for(let i=0;i<slots;i++)for(let story=0;story<n;story++){
          if(shop&&story===n-1)continue;
          const t=L*(i+.5)/slots,h=roof-.51-2.67*story;
          if(doorway&&story===n-1&&Math.abs(t-L*.5)<2.02)continue;
          const slim=(i+id)%4===0||id===611736741&&story>0;
          const r=Math.min(1.19,L/slots*.322)*(slim?.54:1),H=1.19+((id+story)%4)*.118;
          if(near&&i===0&&story===n-1&&x*side<-.5){
            const y=level(p(t,0)[0])+.17;
            text(root,...p(t+.868,y+1.48,.055),.341,.173,(id%13+1)+'−'+(id%9+1),'#173c60','white',-Math.atan2(z,x));
            board(t+.807,y+1.154,.116,.244,.224,.185,id%3?metal:0xba4135);
            board(t+.817,y+1.207,.222,.168,.025,.019,iron);
            board(t,y+1.14,.08,1.23,2.27,.17,metal);
            for(const off of [-.294,.294])board(t+off,y+1.38,.184,.495,1.514,.049,0x536777);
            board(t,y+2.41,.25,1.68,.147,.648,metal);board(t,y+2.546,.253,1.72,.17,.667,snow);
            board(t,y+1.35,.218,.045,1.51,.042,silver);
            board(t,y+.65,.229,1.12,.055,.043,silver);
            for(const off of [-.085,.085])board(t+off,y+1.12,.26,.023,.28,.04,silver);
            beam(p(t-.834,y+2.555,.573),p(t+.834,y+2.555,.573),.074,snow);
            board(t,y-.138,.273,1.43,.25,.57,0x8b847c);
            continue;
          }
          if(!near){
            if(story&&i>2&&(i+id)%7===0&&n<4)continue;
            if(midrange||!story&&n>2){
              board(t,h-H-.058,.101,r*2+.124,.098,.261,metal);
              board(t,h-H+.011,.138,r*2+.121,.058,.248,snow);
              if(!story&&(i+id)%4===0){
                board(t,h+.096,.129,r*2+.224,.12,.402,metal);
                board(t,h+.193,.133,r*2+.215,.091,.419,snow);
              }
            }
            if(!story&&midrange&&n>=2&&i===0&&id%3===1){
              board(t,h-H-.437,.169,.809,.529,.343,0xd3cebc);
              beam(p(t-.095,h-H-.421,.346),p(t-.095,h-H-.421,.374),.211,0x53606a);
            }
          }
          if(Math.abs(cen[1])>116&&id!==259328241){
            f(t-r-.06,t+r+.06,h-H-.06,h+.06,.023,0xa9a49b);
            f(t-r,t+r,h-H,h,.045,0x39526c,[.42,.41,1.25,1.26]);
            f(t-.028,t+.028,h-H,h,.07,silver);
            if((i+id)%3===2)f(t-r+.05,t-r*.34,h-H+.032,h-.026,.059,0x958a79);
            if((id+i+story)%5===0)lights.push([p(t,h-H,.062),p(t+r,h-H,.062),p(t+r,h,.062),p(t,h,.062)]);
            continue;
          }
          f(t-r-.104,t+r+.104,h-H-.092,h+.086,.023,metal);
          f(t-r-.051,t+r+.051,h-H-.041,h+.051,.041,0xc8c1ac);
          glazing.face([p(t-r,h-H,.066),p(t+r,h-H,.066),p(t+r,h,.066),p(t-r,h,.066)],0x47617a,[.32,.31,1.23,1.15]);
          f(t-r+.077,t-r*.53,h-H+.045,h-.03,.072,id%4?0x8f9390:0xb8a88e);
          f(t-.024,t+.024,h-H,h,.092,silver);
          if((id+i+story)%4===0)lights.push([p(t-r*.46,h-H+.05,.082),p(t+r,h-H+.05,.082),p(t+r,h-.01,.082),p(t-r*.46,h-.01,.082)]);
          if(near){
            for(const s of [-1,1]){
              board(t+s*(r+.011),h-H*.5,.101,.047,H+.094,.108,id%2?silver:metal);
              f(t+s*r-.06,t+s*r+.062,h-H-.57,h-H-.05,.022,twoTone&&story===1?0x906552:k,[.85,.91,.49,.57]);
            }
            board(t,h+.023,.109,r*2+.122,.052,.126,id%2?silver:metal);
            if(!story&&!shop&&(id+i)%3===1){
              board(t,h+.134,.211,2*r+.34,.079,.459,roofTone);
              board(t,h+.211,.205,2*r+.32,.093,.439,snow);
            }
            if(!story&&id%3!==2){
              for(let j=1;j<=5;j++)f(t-r+.069+r*.084*j,t-r+.082+r*.084*j,h-H+.057,h-.06,.078,0x7d766b);
            }
            board(t,h-H-.059,.084,r*2+.221,.083,.304,metal);
            board(t,h-H,.129,r*2+.214,.056,.288,snow);
            if(i<(id===611737577?2:1)&&!story&&z>.57&&u<315&&id%3!==0){
              beam(p(t+.429,h-H-.59,.19),p(t+.598,h-H-.59,.152),.035,silver);
              beam(p(t+.598,h-H-.59,.152),p(t+.598,h-H+.007,.152),.035,silver);
              board(t,h-H-.541,.221,.913,.626,.421,0xdcd5c3);
              beam(p(t-.143,h-H-.52,.43),p(t-.143,h-H-.52,.477),.231,0x536372);
              for(let j=-3;j<=3;j++)board(t-.143,h-H-.52+j*.046,.491,.413,.012,.008,silver);
              board(t,h-H-.186,.218,.96,.09,.466,snow);
            }
          }
        }
      }
    }
    if(id===259328241){
      // Raised central bay, parapets and station name on the track-facing side.
      box(277,roof+.51,161,23.1,.97,17.25,k,.03);
      box(277,roof+1.03,161,23.58,.35,17.69,0x496059,.03);
      box(277,roof+1.253,161,23.62,.237,17.68,snow,.03);
      text(root,265.39,roof+.526,161,5.14,.81,'小 樽 駅','#385249','#ffedc6',-Math.PI*.5+.03);
      for(let i=0;i<8;i++){
        const z=113+i*11.5;if(z>149&&z<173)continue;
        box(273,roof+.87,z,2.42,.902,1.35,0x798182,.03);box(273,roof+1.39,z,2.58,.22,1.5,snow,.03);
      }
      blockers.at(-1).top+=3;
      entrances=stationFront(root,B,glazing,24.4,lights);
      blockers.push({ring:[[289,151],[295,151],[295,171],[289,171]],top:36.2});
    }else if(id!==224360398&&!pitched&&Math.abs(cen[1])>100&&n>=3&&id%3!==1){
      const span=ring.reduce((a,p)=>Math.min(a,Math.hypot(p[0]-u,p[1]-cen[1])),20);
      const size=Math.min(5.9,span*.55);
      box(u,roof+1.12,cen[1],size,1.6,size*.61,metal);
      box(u,roof+2.024,cen[1],size+.22,.235,size*.61+.18,snow);
      blockers.at(-1).top+=.86;
    }
    // Rooftop service bays follow the long axis and setbacks of the mapped outline.
    if(id===224360398){
      // Nagasakiya: central dark strip, four north-end ridges and raised utility bays
      // traced from the z18 GSI mosaic. Heights and glazing are artistic estimates.
      const put=(x,z,y,w,d,h,k)=>box(x,roof+y,z,w,h,d,k,-.043);
      put(384.7,254.72,.51,4.83,39.61,.16,iron);
      put(384.7,254.72,.615,3.72,38.8,.087,0x3e5267);
      for(const s of [-1,1])put(384.7+s*2.26,254.72,.792,.44,39.9,.38,snow);
      for(let j=0;j<22;j++)put(385.45-j*.076,236+j*1.79,.695,4.09,.097,.078,silver);
      for(let i=0;i<4;i++){
        put(385.24+i*2.1,189.31,.889,1.36,16.33,.91,0x82909b);
        put(385.24+i*2.1,189.31,1.46,1.48,16.49,.258,snow);
      }
      for(const [x,z,w,d,H] of [[373,190,7,10,2.65],[403,185,6,8,3.9],[382,226,23,10,3.2],[397,228,3.2,13,2.2],[384,290,14,4,1.56]]){
        put(x,z,.4+H/2,w,d,H,0x938e7d);put(x,z,H+.513,w+.14,d+.22,.228,snow);
        for(let j=0;j<Math.floor(w/3);j++)put(x-w*.35+j*2.3,z,.84+H,1.4,1.92,.53,0x707f8a);
      }
      blockers.at(-1).top=roof+5.2;
    }
    const deck=data.deck[id];
    if(!pitched&&deck&&id!==224360398){
      const [a,sites]=deck;
      for(const [j,[x,z,r]] of sites.entries()){
        const size=Math.min(4.7,r),h=roof+.437;
        const p=(X,H,Z)=>[x+X*Math.cos(a)-Z*Math.sin(a),h+H,z+X*Math.sin(a)+Z*Math.cos(a)];
        const b=(X,H,Z,w,l,d,k)=>box(...p(X,H,Z),w,l,d,k,-a);
        const metal=0x6b777e;
        if(n>2&&size>2&&j===0){
          b(0,.089,0,size*1.28,.178,1.83,0x798895);
          const N=Math.min(3,Math.floor(size/1.22));
          for(let i=0;i<N;i++){
            const t=(i-(N-1)/2)*1.57;
            b(t,.688,0,1.29,.99,1.41,0xb3b9b5);
            for(let l=0;l<6;l++)b(t,.42+.109*l,.708,1.06,.055,.022,metal);
            b(t,1.216,0,1.34,.076,1.43,snow);
            beam(p(t,1.26,.087),p(t,1.321,.087),.411,0x3f505d);
            for(let k=-2;k<=2;k++)b(t+k*.114,1.328,.087,.021,.024,.621,metal);
          }
        }else if((id+j)%4===0){
          b(0,.212,0,size,.423,1.13,metal);b(0,.432,0,size-.17,.031,.963,0x38556a);
          b(0,.464,0,.062,.044,1.093,silver);b(0,.478,-.507,size,.113,.245,snow);
        }else if(j===0||n>2){
          b(0,.093,0,.93,.19,.791,metal);
          beam(p(0,.15,0),p(0,1.045,0),.182,0x737575);
          b(0,1.031,0,.558,.165,.54,iron);b(0,1.15,0,.584,.082,.56,snow);
        }
      }
      if(n>2)for(let i=0;i<ring.length;i++){
        const [x,z]=ring[i],[u,v]=ring[(i+1)%ring.length],l=Math.hypot(u-x,v-z),theta=-Math.atan2(v-z,u-x);
        box((x+u)/2,roof+.534,(z+v)/2,l,.376,.214,k,theta);
        box((x+u)/2,roof+.776,(z+v)/2,l+.12,.138,.298,snow,theta);
      }
      blockers.at(-1).top=Math.max(blockers.at(-1).top,roof+2);
    }
    if(!pitched&&u<370&&id%4!==1&&Math.abs(cen[1])<165){
      const [a,v]=cen;
      box(a,roof+.73,v,.46,1.29,.574,metal);box(a,roof+1.41,v,.558,.103,.682,snow);
      if(id%2)for(let i=-3;i<=3;i++){
        if(!i)beam([a-1,roof,v],[a-1,roof+2.56,v],.025,silver);
        beam([a-1+i*.17,roof+2.43,v-.46],[a-1+i*.17,roof+2.43,v+.46],.009,iron);
      }
    }
  }
  let distance=plotDistance(blockers);
  const flora={cuts:0,pinesRemoved:0,bare:0,closest:Infinity};
  const keepPine=([x,,z,s])=>{
    const [a,b]=uv(x,z);
    if(a<30||a>870||b< -428||b>628)return true;
    if(a>edge(b,-1)-6&&a<edge(b,1)+6){flora.pinesRemoved++;return false;}
    const buffer=4.6*s+1.04;
    const keep=distance(a,b,buffer)>=buffer&&Math.abs(b-mid(a))>5+buffer;
    if(!keep)flora.pinesRemoved++;
    return keep;
  };
  const wires=wireNetwork(root);
  const crossStreet=bridgeLanes({wires,data,root,B,panel,ground,edge,distance,lamps});
  corridor(data,B,root,mid,ground,level,bed,distance,edge,blockers,crossStreet,lamps);
  const shop=fishShop({B,root,ground,lamps,panel,batch}),suits=pedestrians(root);
  distance=plotDistance(blockers); // Include the service sheds in planting clearance.
  const electric=station(data,B,root,bed,edge,panel,text,blockers,lamps,batch,night);
  // Porcelain insulators, transformers, cross-street service drops, mirrored bend.
  function cable(p,q,sag,r){
    if(Math.hypot(q[0]-p[0],q[2]-p[2])>4){wires.span(p,q,sag,r);return;}
    let prev=p;
    for(let i=1;i<=9;i++){
      const t=i/9,next=p.map((n,j)=>lerp(n,q[j],t)-(j===1?4*t*(1-t)*sag:0));
      beam(prev,next,r,0x33303a);prev=next;
    }
  }
    {
    const x=346,y=ground(x,-42),z=-42;
    beam([x,y-.2,z],[x,y+4.68,z],.132,silver);
    box(x,y+5.42,z,1.51,1.64,.219,0x345348);
    box(x,y+6.31,z,1.559,.17,.281,snow);
    for(const k of [-1,1]){
      panel(root,x,y+5.42,z+k*.118,1.443,1.564,(c,W,H)=>{
        logo(c,W,H*.806);c.textAlign='center';
        c.fillStyle='#027755';c.fillRect(0,H*.807,W,H*.193);
        c.fillStyle='white';c.font='bold '+H*.125+'px sans-serif';c.fillText('ATM   酒   24h',W*.5,H*.948);
      },k>0?0:Math.PI).name='Shop sign';
    }
    lamps.push([x,y+4.54,z,8,1]);
    // Tyre stops and snow along the outside of the cleared parking bays.
    for(let j=0;j<10;j++){
      const z=-52+3*j;
      if(distance(338,z)<1)continue;
      for(const off of [-.625,.625])box(338.41,ground(338.41,z)+.08,z+off,.176,.17,.491,0x858788);
      orb(337,ground(337,z)+.07,z,.7,.49+.18*Math.sin(j*17),2.03,snow);
    }
  }
  // Roadside lamps follow the surveyed line; avoid building fronts and driveways.
  const crossesLane=(x,z)=>data.lanes.some(([,w,path])=>w!==14&&path.some(([a,b],j)=>{
    if(!j)return false;
    const dx=path[j-1][0]-a,dz=path[j-1][1]-b;
    const f=clamp(((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz||1),0,1);
    return Math.hypot(a+dx*f-x,b+dz*f-z)<w*.5+.68;
  }));
  for(const side of [-1,1])for(let anchor=-360+(side>0?21:0);anchor<615;anchor+=41){
    const z=[0,5,-5,10,-10].map(d=>anchor+d).find(v=>Math.abs(v)>=14&&v>=rt[0][0]&&v<=rt.at(-1)[0]&&distance(sample(rt,v)+side*7.62,v)>.67&&!crossesLane(sample(rt,v)+side*7.62,v));
    if(z===undefined)continue;
    const x=sample(rt,z)+side*7.62,y=ground(x,z);
    if(Math.abs(z)<14||distance(x,z)<.65)continue;
    beam([x,y-.2,z],[x,y+6.68,z],.086,0x56646a);
    beam([x,y+6.67,z],[x-side*.39,y+7.11,z],.058,0x677276);
    beam([x-side*.39,y+7.1,z],[x-side*1.62,y+7.33,z],.053,0x677276);
    orb(x-side*1.66,y+7.32,z,.44,.106,.157,0x677279);
    orb(x-side*1.65,y+7.42,z,.4,.058,.151,snow);
    lamps.push([x-side*1.74,y+7.19,z,23,(Math.floor((anchor+360)/41)+(side>0?2:0))%3===1,.91]);
  }
  for(const d of [-7,0,7])lamps.push([294,27.95,161+d,10,0]);
  const columns=[[],[]];
  for(const side of [-1,1]){
    const row=columns[(side+1)/2];
    for(const u of side<0?[117,155,199,231,270,316,340,382,441,523,611]:[104,127,159,187,218,274,313,341,391,460,533,620]){
      const v=mid(u)+side*(u<350?3.56:4.19),b=level(u),h=(side>0?11.46:9.16)+.55*Math.sin(u);
      for(let i=0;i<7;i++)
        beam([u,b-.21+h*i/7,v],[u,b+h*(i+1)/7,v],.15-.0102*i,0x94918b);
      for(const d of [-.055,.012,.057])beam([u+.131,b+.47,v+d],[u+.131,b+h*.83,v+d],.013,iron);
      for(let i=0;3.53+i*.484<h-1.15;i++)beam([u,b+3.53+i*.484,v],[u,b+3.53+i*.484,v+(i%2?.197:-.197)],.011,0x605f5b);
      for(let k=0;k<2;k++){
        const a=b+h-2.93-k*.38;
        box(u,a,v,.077,.059,.69,0x605f5b);
        if(side>0&&u%3)for(let j=0;j<14;j++){
          const loop=i=>[u+.193,a-.258+.237*Math.cos(i*.449),v-.169+.251*Math.sin(i*.449)];
          beam(loop(j),loop(j+1),.0145,iron);
        }
      }
      for(let i=0;i<h-1;i+=1.64)beam([u,b+.73+i,v],[u,b+.766+i,v],.151-.0046*i,0x626564);
      beam([u,b+.83,v],[u,b+1.56,v],.161,0x20212b);
      for(const d of [-.087,0,.087])box(u-.16,b+1.22,v+d,.023,.557,.038,0xf9b323);
      if(u<226&&side>0){
        if(u===104||u===187)text(root,u-.152,b+2.47,v,.185,1.09,u===104?'日光院':'稲穂三丁目','#dbdccb','#2e4656');
        text(root,u-.152,b+1.812,v,.167,.142,'イ '+row.length,'#243848','#fff9d8');
        if(u!==159&&u!==104&&u!==218){
        for(const d of [-.432,.372]){
          cable([u,b+h-.91,v+d],[u,b+h-.158,v+Math.sign(d)*.903],.294,.012);
          for(let j=0;j<3;j++)beam([u,b+h-1.02+j*.061,v+d],[u,b+h-1+j*.061,v+d],.066,0xd7d2be);
          beam([u,b+h-1.95,v+d],[u,b+h-1.884,v+d],.23,0x696b69);
        }
        box(u,b+h-2,v-.1,.296,.09,1.412,iron);
        for(const d of [-.432,.372]){
          beam([u,b+h-1.94,v+d],[u,b+h-1.21,v+d],.215,0x919597);
          beam([u,b+h-1.3,v+d],[u,b+h-1.24,v+d],.237,silver);
          beam([u,b+h-1.22,v+d],[u,b+h-.91,v+d],.041,iron);
        }
      }
      }
      if(side===1||row.length%2===0){
        lamps.push([u,b+5.998,v-side*1.21,18,side<0&&u%2===1]);
        beam([u,b+5.75,v],[u,b+6.13,v-side*1.045],.043,iron);
        orb(u,b+6.12,v-side*1.212,.137,.089,.328,0x596168);
        orb(u,b+6.189,v-side*1.214,.117,.039,.286,snow);
        box(u,b+6.034,v-side*1.214,.161,.048,.399,0xf4ebca);
      }
      box(u,b+h-.45,v,.091,.077,2.03,0x62686c);
      for(const k of [-1,1])beam([u,b+h-1.07,v],[u,b+h-.44,v+k*.725],.023,0x737774);
      for(const d of [-.903,0,.903])beam([u,b+h-.441,v+d],[u,b+h-.188,v+d],.061,0xe8e6cc);
      // Pole shoes, porcelain sheds, grounding conduit, splice case and wire ties.
      for(const d of [-.903,0,.903]){
        for(let j=0;j<4;j++)beam([u,b+h-.408+j*.048,v+d],[u,b+h-.382+j*.048,v+d],.083,0xc9c3b4);
        box(u,b+h-.15,v+d,.155,.037,.062,0x594f47);
      }
      if(u<443){
        box(u-.155,b+3.11,v,.156,.428,.21,0x5c6466);
        box(u-.227,b+3.11,v,.016,.381,.197,0x899292);
        box(u-.162,b+3.343,v,.169,.043,.226,snow);
        beam([u-.12,b+.06,v-.093],[u-.12,b+3.11,v-.093],.026,0x65605b);
        for(const q of [0,.065])cable([u-.127,b+3.32,v+q],[u-.126,b+h-3.29,v+q],.12,.014);
        beam([u-.42,b+h-3.18,v-.17],[u+.33,b+h-3.18,v-.17],.084,0x252728);
        for(const a of [-.27,.16])box(u+a,b+h-3.12,v-.172,.028,.244,.181,0x4d5559);
      }
      const cap=[u,b+h-.16,v],last=row.at(-1);row.push(cap);
      if(last)for(const [dy,d,r] of [[0,-.91,.009],[0,0,.009],[0,.91,.009],[-2.79,-.18,.016],[-2.94,-.21,.008],[-3.33,.026,.012]]){
        const a=([u,y,v])=>[u,y+dy,v+d];
        cable(a(last),a(cap),.115+(dy<0?.012:.006)*(u-last[0]),r);
      }
    }
  }
  columns[0].forEach(([x,y,z],i)=>{
    const [X,Y,Z]=columns[1][i+1];
    for(let j=0;j<(i%3===2?2:1);j++)cable([x,y-2.91-j*1.1,z],[X,Y-3.85-j*.99,Z],.197,.009);
  });
  wires.finish();
  const mirrors=[];for(const u of [113,168]){
    const h=level(u),z=mid(u)-3.3;
    beam([u,h,z],[u,h+2.79,z],.065,0xc95820);
    orb(u,h+2.79,z,.111,.419,.424,0xd35b1e);
    const lens=new T.Mesh(new T.SphereGeometry(1,48,28),new T.MeshStandardMaterial({metalness:1,roughness:.072,color:0xc8d5de}));
    lens.position.set(u-.071,h+2.79,z);lens.scale.set(.078,.387,.385);mirrors.push(lens);root.add(lens);
    mirrorSnow(root,u,h+2.79,z);
    for(const t of [-.73,-.57,.84]){
      const a=h+2.79+.408*Math.cos(t),b=z+.41*Math.sin(t);
      beam([u-.074,a,b],[u-.074,a-.037-.018*Math.cos(9*t),b],.0055,0xd8edf7);
    }
  }
  const marker=103,v=mid(marker)-3.28,h=level(marker);
  box(marker,h+1.57,v,.143,3.19,.148,iron);
  box(marker,h+.43,v,.25,.904,.285,0x254042);
  // Trace both ridges in metres, including the canvas's transparent margin.
  for(const [x,cy,half,slope,thick] of [[-.128,3.365,.52,1,.033],[-.117,2.284,.228,.69,.024]]){
    let prev;
    for(let i=-32;i<=32;i++){
      const t=i/32,z=t*half,w=Math.sqrt(Math.max(.00002,1-t*t));
      const depth=thick*w*(1+.19*t+.068*Math.sin(22*t)+.033*Math.cos(50*t));
      const y=h+cy-slope*Math.sqrt(z*z+.000073);
      const ring=[];
      for(let j=0;j<16;j++){
        const a=j*Math.PI/8;
        ring.push([marker+x+.006+depth*1.32*Math.cos(a),y+depth*(.55+1.02*Math.sin(a)),v+z]);
      }
      if(prev)ring.forEach((q,j)=>{const k=(j+1)%16;face([prev[j],prev[k],ring[k],q],snow);});
      prev=ring;
    }
  }
  panel(root,marker-.117,h+1.55,v,.471,1.47,(c,w,h)=>{
    c.scale(w,h);c.fillStyle='#16434b';c.strokeStyle='#f6ecce';c.lineWidth=.015;c.beginPath();
    [[.5,0],[.98,.106],[.98,.87],[.5,1],[.02,.87],[.02,.106]].forEach(([x,y])=>c.lineTo(x,y));c.closePath();c.fill();c.stroke();
    c.setTransform(1,0,0,1,0,0);c.fillStyle='#f8e2ab';c.textAlign='center';c.font='bold '+Math.round(.69*w)+'px "Noto Serif SC",serif';
    [...'船見坂'].forEach((letter,i)=>c.fillText(letter,w/2,h*(.31+i*.24)));
  });
  panel(root,marker-.128,h+2.84,v,1.08,1.08,(c,w)=>{
    c.translate(w/2,w/2);c.rotate(Math.PI/4);c.fillStyle='#f3aa12';c.fillRect(-132,-132,264,264);
    c.strokeStyle='#262126';c.lineWidth=6;c.strokeRect(-122,-122,244,244);c.rotate(-Math.PI/4);
    c.fillStyle='#14151a';c.beginPath();c.moveTo(-105,-13);c.lineTo(-105,53);c.lineTo(102,53);c.fill();
    c.rotate(.29);c.font='bold 75px Arial';c.textAlign='center';c.fillText('15%',0,-17);
    c.fillRect(-81,1,144,7);c.beginPath();c.moveTo(57,-9);c.lineTo(90,4);c.lineTo(57,16);c.fill();
  });

// Port warehouses. Fit a low snow vault along each real long axis.
  box(1438,.224,21.4,170,2.1,110,0xd4dce4);
  for(const [id,pts] of data.sheds.filter(q=>q[0]!==439098719)){
    const [p,q,r]=pts,[u,v]=p,dx=q[0]-u,dz=q[1]-v;
    const x=r[0]-q[0],z=r[1]-q[1];
    const at=(t,w,h)=>[u+t*dx+x*w,h,v+t*dz+z*w],y=w=>8.34+3.86*Math.sin(w*Math.PI);
    for(let i=0;i<18;i++){
      const a=i/18,b=(i+1)/18;
      face([at(0,a,y(a)),at(0,b,y(b)),at(1,b,y(b)),at(1,a,y(a))],snow);
      for(const t of [0,1]){
        face([at(t,a,1),at(t,b,1),at(t,b,y(b)),at(t,a,y(a))],i<3||i>14?0xdd9477:0xeecba1);
        beam(at(t,a,y(a)),at(t,b,y(b)),.413,0x398885);
      }
    }
    for(const w of [0,1])face([at(0,w,1),at(1,w,1),at(1,w,y(w)),at(0,w,y(w))],0xc9c1ad);
    for(const t of [-.0007,1.0007])for(const w of [.24,.59])
      face([at(t,w,1.1),at(t,w,6.11),at(t,w+.142,6.11),at(t,w+.142,1.1)],0x625659);
    shedTrim({B,at,id,root,panel,lamps});
  }
  quay({B,lamps});
  // North breakwater (OSM 555171302).
  const seawall=[[2317,0,-523],[2635,0,715],[2644,0,715],[2327,0,-526]];
  face(seawall.map(([x,y,z])=>[x,3,z]),snow);
  face([[2317,-1,-523],[2635,-1,715],[2635,3,715],[2317,3,-523]],0x917e65);
  const advanceShip=port(data,root,B,batch,lights);
  const local=localTrain(root,B,data,bed,batch,text,panel,night,electric.stairs);
  // Winter branches beside the lane, signals at Route 5, snow delineators.
  for(const [start,d] of [[145,-1],[161,-1],[182,-1],[209,1],[284,1]]){
    let best=-Infinity,u,z;
    for(let off=-7;off<=7;off++){
      const x=start+off,v=mid(x)+d*4.99;
      if(gate(x,d)<1||columns[(d+1)/2].some(([s])=>Math.abs(x-s)<5.7))continue;
      const score=Math.min(3.8,distance(x,v))-.13*Math.abs(off);
      if(score>best){best=score;u=x;z=v;}
    }
    if(u===undefined||distance(u,z)<1.43)continue;
    const h=level(u);
    flora.bare++;
    let seed=u;
    const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
    const branch=(a,b,size,n,i)=>{
      const reach=.5*Math.hypot(b[0]-a[0],b[2]-a[2])+size*1.5;
      const gap=distance((a[0]+b[0])*.5,(a[2]+b[2])*.5)-reach;
      const pole=columns[(d+1)/2].some(([x,,v])=>Math.hypot((a[0]+b[0])*.5-x,(a[2]+b[2])*.5-v)<1.66+reach);
      if(gap<.96||pole){flora.cuts++;return;}
      flora.closest=Math.min(flora.closest,gap);
      beam(a,b,size,n%2?0x56383c:0x684b46);
      if(n>0&&n<6&&rand()<.58)beam([a[0],a[1]+size*.86,a[2]],[b[0],b[1]+size*.91,b[2]],size*.48,snow);
      if(n)for(let j=0;j<(n===6?7:n===4?3:2);j++){
        const ang=i+(n===6?j*2.38:(j===0?-.44:.58))+(rand()-.5)*1.1;
        const f=(.12+.115*n)*(.64+rand()*.96);
        const t=j? .63+rand()*.34:1;
        const m=a.map((x,k)=>lerp(x,b[k],t));
        branch(m,[m[0]+f*Math.sin(ang),m[1]+f*(.57+rand()*1.38),m[2]+f*Math.cos(ang)],size*(n===6?.39:j?.61:.77),n-1,ang);
      }
    };
    branch([u,h,z],[u+.14,h+3.16+rand()*.38,z-.057],.098,6,u);
  }
  for(const u of [139,177,225,234,270,304]){
    const z=mid(u)+3.19,h=level(u);
    for(let j=0;j<6;j++)box(u,h+.245+j*.35,z,.08,.352,.082,j%2?0xc52f22:0xe5e3c6);
  }
  const signal=junction(root,B,mid,level);
  const guests=winterGuests(root,ground,night);
  const plaza=stationSquare(root,B,ground,lamps,panel,vehicle,blockers,batch,night);
  const signalAtStation=plazaSignal(root,B,ground,panel),clockTick=stationClock(root,B,24.4);
  const boulevard=avenue(root,B,ground,lamps,districtTrees,crossStreet.parked,panel);
  flora.street=streetGrove(root,districtTrees,ground,plotDistance(blockers),B,lamps,night);
  const main=B.finish();
  // Subtle cladding grain and wind crust, attenuated below pixel size.
  main.material.onBeforeCompile=s=>{
    s.vertexShader='varying vec3 surfaceP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsurfaceP=position;');
    s.fragmentShader=`varying vec3 surfaceP;
    float speckle(vec2 q){return fract(sin(dot(floor(q),vec2(71.02,38.91)))*1821.41);}
    float patina(vec2 q){
      vec2 t=smoothstep(0.,1.,fract(q));
      return mix(mix(speckle(q),speckle(q+vec2(1.,0.)),t.x),mix(speckle(q+vec2(0.,1.)),speckle(q+1.),t.x),t.y)-.5;
    }
    `+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      float detail=1.-smoothstep(.02,.14,length(fwidth(surfaceP)));
      float flow=surfaceP.x+surfaceP.z;
      float stains=.48*sin(flow*13.+sin(flow*28.+surfaceP.y*1.7))+.32*sin(flow*36.+sin(flow*19.))+ .20*cos(flow*2.4+surfaceP.y*2.);
      float aged=1.-smoothstep(.14,.62,diffuseColor.b);
      if(detail>0.){
        vec2 q=vec2(flow,surfaceP.y);
        float stain=patina(q*vec2(12.,.72))*.33+patina(q*2.68)*.42+patina(q*19.7)*.25;
        diffuseColor.rgb*=1.+detail*(stains*.033+stain*(.11+aged*.43));
      }
      float grain=fract(sin(dot(floor(surfaceP*80.),vec3(87.31,54.26,17.81)))*7183.);
      diffuseColor.rgb*=1.+detail*(grain-.54)*.14;`);
  };
  const panes=glazing.finish();
  panes.material.metalness=.58;panes.material.roughness=.18;panes.castShadow=false;
  const windows=roomLights(root,lights);
  const strolling=()=>{
    const start=root.children.length,p=pedestrians(root);
    for(const mesh of root.children.slice(start))actorFade(mesh,true);
    return p;
  };
  const shoppers=pedestrians(root),groups=[strolling(),strolling()];
  const heads={value:Array.from({length:6+plaza.cars.length},()=>new T.Vector4())},incline={value:Array.from({length:heads.value.length},()=>new T.Vector4())};
  const signs=root.children.filter(p=>p.name==='Shop sign'||p.material?.map&&p.position.x>85&&p.position.x<126);
  for(const p of signs){
    p.material.emissiveMap=p.material.map;
    p.material.emissive.setHex(0xffecdc);
  }
  const doorLight={value:0};
  const radiance=streetFinish(root,lamps,night,artery,road,main,heads,incline,mask,crossStreet,doorLight);
  const mist=spindrift(root,data,mid,level,ground,z=>sample(rt,z),night,radiance);
  const browsing=crowd.filter(({point:[u,h,v]})=>distance(u,v)>.89&&Math.abs(u-sample(rt,v))>7.94&&Math.abs(v-mid(u))>4.91);
  browsing.sort((a,b)=>Math.abs(a.point[2])-Math.abs(b.point[2]));
  const visits=browsing.slice(0,10);
  for(const [u,v,a,id] of [[344.4,42,1.57,4],[342.8,65.7,0,7]])
    visits.push({point:[u,ground(u,v),v],angle:a,w:4.5,id});
  const cars=[vehicle(root,true),vehicle(root,false),vehicle(root,true,0x182936,"cab"),postBike(root),vehicle(root,false,0x566d84,"estate")];
  const cab=vehicle(root,true,0xf1efdf);
  cab.position.set(298,24.421,161.64);cab.rotation.y=Math.PI/2;
  const parked=[cab];
  for(const [a,v,color] of [[121,-10,0x293641],[333,8.2,0xa43736],[336,8.3,0xb1bec5],[341,8,0x303e53]]){
    if(distance(a,v)<2.46)continue;
    const c=vehicle(root,false,color,a===333?'hatch':a===336?'van':a===341?'suv':'kei');
    c.userData.brake.color.setHex(0x781b26);
    c.traverse(m=>{if(m.material?.isMeshBasicMaterial&&m.material!==c.userData.brake)m.material.color.setHex(0xabc4d4);});
    c.position.set(a,ground(a,v)+.021,v);
    c.rotation.order='ZYX';c.rotation.z=Math.atan((ground(a+1,v)-ground(a-1,v))/2);
    c.rotation.y=Math.sign(v)*Math.PI*.515;parked.push(c);
  }
  for(const [v,k,body] of [[-84,0xa2c7ce,'kei'],[-78,0xf0e9d2,'hatch'],[-52,0x2b3647,'van'],[-49,0xdde3e5,'estate'],[-37,0x943638,'kei'],[-28,0x4c5674,'suv']]){
    const ax=v< -60?344.09:340.73;
    const car=vehicle(root,false,k,body);
    car.position.set(ax,ground(ax,v)+.03,v);
    car.traverse(o=>{if(o.material?.isMeshBasicMaterial&&o.material!==car.userData.brake)o.material.color.setHex(0xa7c5cc);});
    car.rotation.z=Math.atan((ground(ax+2,v)-ground(ax-2,v))/4);
    car.userData.brake.color.setHex(0x741421);parked.push(car);
  }
  for(const [u,v,k,body,angle] of crossStreet.parked){
    const car=vehicle(root,false,k,body);
    car.position.set(u,ground(u,v)+.045,v);
    car.rotation.order='ZXY';
    car.rotation.set(Math.atan((ground(u,v-1)-ground(u,v+1))*.5),angle,Math.atan((ground(u+1,v)-ground(u-1,v))*.5));
    car.traverse(o=>{if(o.material?.isMeshBasicMaterial&&o.material!==car.userData.brake)o.material.color.setHex(0x9eacb9);});
    car.userData.brake.color.setHex(0x751d24);parked.push(car);
  }
  const arterial=rt;
  const sides=[vehicle(root,false,0x677384,'van'),vehicle(root,false,0xd9d0ba,'suv')];
  for(const c of [...cars,...sides])actorFade(c);
  const drivers= cars.filter(c=>c.userData.lenses).concat(sides,plaza.cars);
  const powder=streetPowder(root,drivers,mid,level,ground,z=>sample(rt,z),night);
  const exhaust=winterTraffic(root,drivers,night,heads,incline);
  const sidePoint=(z,dir)=>{
    const x=sample(arterial,z)+1.71*dir;
    return new V(x,ground(x,z)+.024,z);
  };
  let capture,litAt;
  const shiny=[...mirrors,...root.children.filter(o=>o.name==='Seven glazing'),panes,...parked.concat(sides,plaza.cars,cars.filter(c=>c.userData.glass)).flatMap(c=>[c.userData.glass,c.userData.shell])];
  function reflect(){
    if(litAt===night.value)return;
    litAt=night.value;
    capture??=new T.CubeCamera(.17,15000,new T.WebGLCubeRenderTarget(128,{type:T.HalfFloatType}));
    capture.position.copy(world(113,level(113)+2.79,mid(113)-2.96));
    for(const m of shiny)m.visible=false;
    const old=renderer.shadowMap.autoUpdate;renderer.shadowMap.autoUpdate=false;
    capture.update(renderer,scene);
    renderer.shadowMap.autoUpdate=old;
    for(const m of shiny){
      m.visible=true;if(!m.material.envMap){m.material.envMap=capture.renderTarget.texture;m.material.needsUpdate=true;}
    }
  }
  const arrivals=pedestrians(root),people=strolling(),matrix=new T.Matrix4();
  function preset(key,u,v,range,aim,slope,fov,H){
    const h=level(u)+H;
    Object.assign(presets[key],{p:world(u,h,v).toArray(),t:world(u+range,h+Math.abs(range)*slope,aim).toArray(),fov});
  }
  preset('funami_harbor',91,-3.05,110,-1.27,-.105,14.3,2.62);
  preset('funami_sign',85.1,-3.48,96,-11.1,-.105,22.1,2.58);
  preset('telephoto_taxi_street',234,.04,-116,-2.13,.093,16,2.65);
  Object.assign(presets.funami_rail,{p:world(228,57,62).toArray(),t:world(250,27,5).toArray(),fov:43});
  // Shoot past the banner from the cleared shop apron. Keep the old elevated
  // view selectable even on saved links with detail=market.
  const shopEye=ground(345.76,26.65)+2.59;
  for(const [key,u,h,v,x,y,z,fov] of [
    ['funami_shops',345.76,shopEye,26.65,336,shopEye-.24,32.73,37],
    ['funami_marketwide',378,48,6,338,20,41,35],
    ['funami_ridge',313,40,8,105,53,-6,20],
    ['funami_baywide',96,65,1,370,37,1,17],
    ['funami_taxi',327,level(327)+2.58,3.19,357,level(357)-1.39,-3.12,32],
    ['funami_lane',213,111,70,228,31,-3,31],
    ['funami_seven',360.65,21.57,-24.75,334.1,21.81,-68,22],
    ['funami_backstreet',354,22,18,361,18,-68,29],
    ['jr_board',243.66,28.23,197.49,249.32,27.98,193.9,31.8],
    ['jr_cab',247.9,28.21,239.1,250.87,27.48,228.17,31.5],
    ['jr_retro',262.67,28.45,170.08,261.21,28.54,175.8,36],
    ['jr_blocks',340,ground(340,150)+2.86,150,390,23.5,169.4,26],
    ['jr_visitors',297.55,ground(297.55,144.42)+1.59,144.42,291.88,ground(291.88,145.53)+1.28,145.53,31.4],
    ['jr_buses',321.86,ground(321.86,171.36)+1.74,171.36,315.27,ground(317,182)+1.92,181.76,32.8],
    ['jr_name',243.27,28.19,187.49,247.72,29.3,187.24,40.3],
    ['jr_facade',319,27.16,161.3,291,29.71,161,27.5],
    ['jr_arrive',246.69,29.07,162,249.6,27.56,85,15.2],
    ['jr_train',247.1,28.73,134,257.68,27.61,164,11.7],
    ['jr_yard',146,74,45,245,30,199,27],
    ['jr_depot',273,66,385,241,42,153,26],
    ['jr_snow_station',259.2,29.53,158,244.6,28.57,140,13.4]
  ])Object.assign(presets[key],{p:world(u,h,v).toArray(),t:world(x,y,z).toArray(),fov});
  // Reproducible detail links for inspection without growing the preset menu.
  const detail=new URLSearchParams(location.search).get('detail');
  for(const [name,key,c,t,fov] of [
    ['street-trees','funami_marketwide',[360.4,31.8,26.9],[341.8,20.7,40.66],32],
    ['grove','jr_visitors',[310.6,ground(310.6,143.3)+3.45,143.3],[301.2,ground(301.2,142.3)+1.78,142.3],41],
    ['clock','jr_facade',[302,32.99,161.55],[292.32,33.61,161],26],
    ['doors','jr_facade',[303.6,27.15,158.15],[291.68,26.64,161],38.8],
    ['throat','jr_yard',[201,51,282],[255,30,383],31],
    ['workshops','jr_yard',[214,49,191],[287,30,270],28],
    ['passage','jr_yard',[237,40,132],[250,28,156],39],
    ['lamps','jr_blocks',[318,86,128],[347,21,296],36],
    ['gust','funami_shops',[339,32,-22],[357,level(357)+.48,0],39],
    ['bend','funami_lane',[148,100,-14],[209,30,-117],38],
    ['pier','funami_baywide',[1184,71,-92],[1413,5,19],26]
  ])if(name===detail&&presets[key])Object.assign(presets[key],{p:world(...c).toArray(),t:world(...t).toArray(),fov});
  // Padded plan outlines include the projecting gutters and entrance canopies.
  // Index by 24 m tiles so orbiting only tests the nearby buildings.
  const bins=new Map(),binKey=(a,b)=>Math.floor(a/24)+':'+Math.floor(b/24);
  for(const plot of blockers){
    const xs=plot.ring.map(p=>p[0]),zs=plot.ring.map(p=>p[1]);
    for(let x=Math.min(...xs)-2.3;x<=Math.max(...xs)+26.3;x+=24)
      for(let z=Math.min(...zs)-2.3;z<=Math.max(...zs)+26.3;z+=24){
        const key=binKey(x,z);if(!bins.has(key))bins.set(key,[]);
        bins.get(key).push(plot);
      }
  }
  function floor(x,z,platform){
    const [u,v]=uv(x,z);
    if((u<77&&(u< -155||Math.abs(v)>178))||u>805||(u<556?(v<(u>=300?-422:-355)||v>615):Math.abs(v)>=34))return null;
    // Only the walkable camera pockets may pass beneath the canopy.
    if(platform==='jr_name'&&u>243.06&&u<246.9&&v>185&&v<190||
       platform==='jr_board'&&u>243.25&&u<249&&v>193&&v<201||
       platform==='jr_cab'&&u>247.47&&u<249.95&&v>232&&v<251||
       platform==='jr_retro'&&u>260.05&&u<262.83&&v>166.5&&v<174)return bed(v)+2.34;
    let h=ground(u,v)+(platform==='jr_visitors'&&u>294&&u<299&&v>142&&v<150?1.55:platform==='jr_buses'&&v<179&&u>312&&u<324?1.60:2.5);
    if(u>250&&u<306&&v>159&&v<617)electric.cars.forEach((car,i)=>{
      const dir=new V(0,0,1).applyQuaternion(car.quaternion),dx=u-car.position.x,dz=v-car.position.z;
      if(Math.abs(dx*dir.z-dz*dir.x)<1.93&&Math.abs(dx*dir.x+dz*dir.z-i*20.24)<10.44)h=Math.max(h,bed(v)+6.64);
    });
    if(u>238&&u<259&&v> -330&&v<236)for(const car of local.cars){
      const dx=u-car.position.x,dz=v-car.position.z,dir=new V(0,0,1).applyQuaternion(car.quaternion);
      if(Math.abs(dx*dir.z-dz*dir.x)<1.8&&Math.abs(dx*dir.x+dz*dir.z)<10.2)h=Math.max(h,bed(v)+6.68);
    }
    if(v>162&&v<307&&((u>241&&u<252)||(u>259&&u<269)))h=Math.max(h,bed(v)+8.1);
    for(const {ring,top} of bins.get(binKey(u,v))||[]){
      let inside=false,dMin=3;
      for(let i=0,j=ring.length-1;i<ring.length;j=i++){
        const [a,b]=ring[i],[c,d]=ring[j];
        const f=clamp(((u-a)*(c-a)+(v-b)*(d-b))/((c-a)**2+(d-b)**2||1),0,1);
        dMin=Math.min(dMin,Math.hypot(a+f*(c-a)-u,b+f*(d-b)-v));
        if((b>v)!==(d>v)&&u<a+(c-a)*(v-b)/(d-b))inside=!inside;
      }
      if(inside||dMin<2.3)h=Math.max(h,lerp(top+2.5,ground(u,v)+2.5,inside?0:ss(dMin,1.05,2.3)));
    }
    return h;
  }
  function update(t,camera){
    const sec=t%96,q=Math.max(0,sec-22);
    // Synchronized stop, 3 s acceleration, cruise, 3 s braking.
    const dist=(q<3?q*q/6:q>71?71-(74-q)**2/6:q-1.5)*376/71;
    signal(sec);electric.update(t);local.update(t);doorLight.value=local.open;advanceShip(t);
    sides.forEach((c,i)=>{
      const dir=1-2*i;
      const z=-263+T.MathUtils.euclideanModulo(263+dir*(sec+(i?6:-4))*408/96,408);
      c.position.copy(sidePoint(z,dir));fadeTrip(c,z+263,408,17,camera);
      const axis=sidePoint(z+2,dir).sub(sidePoint(z-2,dir)).normalize().multiplyScalar(dir);
      const right=axis.clone().cross(new V(0,1,0)).normalize();
      c.quaternion.setFromRotationMatrix(matrix.makeBasis(axis,right.clone().cross(axis),right));
      c.userData.brake.color.setRGB(.42,.019,.008);
    });
    for(const p of signs)p.material.emissiveIntensity=ss(night.value,.24,.81)*(p.name==='Shop sign'?.49:.23);
    windows.material.opacity=night.value*.95;
    for(let i=0;i<cars.length;i++){
      const forward=i===4||i===2?1:-1,car=cars[i];
      const u=84+T.MathUtils.euclideanModulo([289,73,256,146,91][i]+forward*(i%2||i===4?sec*376/96:dist),376);
      if(car.userData.brake)car.userData.brake.color.setRGB((sec<22||sec>=93)&&(i===0||i===2)?3:.43,.018,.014);
      car.position.set(u,level(u)+.02,mid(u)-forward*1.39);fadeTrip(car,u-84,376,16,camera);
      const dir=new V(4,level(u+2)-level(u-2),mid(u+2)-mid(u-2)).multiplyScalar(forward).normalize();
      const right=dir.clone().cross(new V(0,1,0)).normalize();
      car.quaternion.setFromRotationMatrix(matrix.makeBasis(dir,right.clone().cross(dir),right));
    }
    people.begin();
    for(let i=0;i<6;i++){
      const sign=i%2?-1:1;
      const d=T.MathUtils.euclideanModulo(t*.91+[48,78,51,167,212,170][i],195);
      const u=125+d,z=mid(u)+sign*4.284;
      const surface=x=>level(x)+.15*gate(x,sign);
      people.draw([7,2,6,0,1,4][i],new V(u,surface(u),z),Math.PI*.5,1,d,{period:195,matrix,level:surface});
    }
    for(const k of [-1,1]){
      const u0=347+.76*k;
      const span=8.53,browse=k<0?6.14:18;
      const d=clamp(sec-1,0,span)+clamp(sec-12,0,browse)+clamp(sec-59,0,browse)+clamp(sec-82,0,span);
      const path=Math.min(d,2*(span+browse)-d);
      const u=u0-Math.max(0,path-span),v=k*(Math.min(span,path)-span*.5);
      const turn=(k===1?0:Math.PI)-k*Math.PI*.5*ss(sec,9.6,12)
        +k*Math.PI*.5*(ss(sec,12+browse,14+browse)+ss(sec,57,59)+ss(sec,59+browse,61+browse))
        +k*Math.PI*ss(sec,91,95);
      const walking=+(sec>=1&&sec<1+span||sec>=12&&sec<12+browse||sec>=59&&sec<59+browse||sec>=82&&sec<82+span);
      const height=x=>level(x)+.15*gate(x,k)*ss(Math.abs(v),2.94,4.1);
      people.draw(k<0?3:5,new V(u,height(u)+.024,mid(u)+v),turn,walking,d,{matrix,level:height,period:2*(span+browse)});
    }
    people.end();
    arrivals.begin();
    plaza.update(t,camera);guests.update(t);entrances?.update(t);boulevard(t);signalAtStation(t);clockTick();
    crossStreet.walkers(t,arrivals,matrix);
    suits.begin();storeUpdate?.(t,night.value,suits,matrix);suits.end();shop.update(t);
    arrivals.end();
    shoppers.begin();
    visits.forEach(({point:[a,h,b],angle,w,id},j)=>{
      const N=(t+j*4.62)%26,dist=(ss(N,0,6)-ss(N,16,22))*Math.min(w*.44,2.42);
      const d=dist-w*.216,xx=a+d*Math.cos(angle),zz=b-d*Math.sin(angle);
      const walk=(N<6||N>16&&N<22)?Math.abs(Math.sin((N%16)*Math.PI/6))*.62:0;
      const heading=angle+Math.PI*(.5+.5*ss(N,5,7)+.5*ss(N,15,17)+ss(N,22,26));
      shoppers.draw((id+j)%8,new V(xx,ground(xx,zz)+.034,zz),heading,walk,dist,{period:20,level:ground,matrix});
    });shoppers.end();exhaust(t);powder(t);mist();
    // Independent walkers on each side and photo groups in the wider gaps.
    const height=(u,v)=>level(u)+.132*gate(u,Math.sign(v-mid(u)));
    groups.forEach((g,k)=>{
      g.begin();
      const at=(id,u,z,dir,pace,path,photo=0)=>g.draw(id,new V(u,height(u,z),z),dir,pace,path,{matrix,period:100,level:height,photo});
      if(k===0){
        // Stagger the pair on the narrow shopping street pavement.
        for(let i=0;i<2;i++){
          const a=(t+6-i*.37)%38,f=ss(a,0,14)-ss(a,19,33);
          const u=323.94+i*1.36+12.73*f,photo=ss(a,15,16)-ss(a,17,18);
          const heading=Math.PI*(.5+.5*ss(a,13.7,15.1)+.5*ss(a,17.9,19.15)
            -.5*ss(a,32.65,34.05)-.5*ss(a,36.39,37.88));
          at(10+i,u,mid(u)-4.05-i*.19,heading,Math.min(1,Math.min(f,1-f)*18),12.73*f,photo);
        }
      }else{
      const sign=1,start=111.46,Tm=(t+12)%25;
      const step=(ss(Tm,0,3)-ss(Tm,16,19))*.8,photo=ss(Tm,3.8,5.1)-ss(Tm,13.61,15);
      const photographer=start+step,model=start+4.04;
      at(9,photographer,mid(photographer)+sign*4.64,1.44+.12*Math.sin(t*.39)*(1-photo),Math.abs(Math.sin(Math.PI*step/.8))*.46,step,photo);
      at(8,model,mid(model)+sign*4.22,-1.68+.23*Math.sin(t*.436)*(1-photo),0,0,photo);
      }
      for(let j=0;j<6;j++){
        const dir=k===0?-1:1,path=T.MathUtils.euclideanModulo(t*.91+[4,5.47,75,121.29,184,185.58][j]+k*24.6,195);
        const x=125+path,z=mid(x)+dir*4.50;
        at((3*k+j)%8,x,z,Math.PI*.5,1,path);
      }
      g.end();
    });
    reflect();
  }
  function enable(on){
    active.value=root.visible=on;replaceDistrict(on);
    const legacy=scene.getObjectByName('StationScenery');if(legacy)legacy.visible=!on;
  }
  enable(false);
  return {entrances,electric,guests,plaza,shop,visits,uv,bed,edge,sides,local,enable,update,floor,world,level,root,cars,keepPine,flora};
}
export function vehicle(root,taxi,tint,type=taxi?'saloon':'kei'){
  const car=new T.Group();root.add(car);
  const B=batch(car),{box,face,beam,orb}=B,paint=tint??(taxi?0xd9dcd9:0xf0eede);
  // Half length and width, front cowl, glasshouse height, backlight & windshield lean.
  const [L,w,b,ht,rear,lean,rake]={
    saloon:[2.34,.85,.94,1.485,-1.52,.45,.598],cab:[2.192,.847,1.231,1.742,-2.116,.218,.59],
    kei:[1.695,.738,1.196,1.65,-1.587,.163,.478],estate:[2.23,.876,1.091,1.51,-2.116,.302,.652],
    hatch:[1.936,.833,1.15,1.46,-1.771,.358,.687],suv:[2.17,.901,.973,1.68,-2.071,.393,.545],
    van:[2.254,.872,1.67,1.874,-2.141,.184,.577]
  }[type];
  car.name=type;
  // Quarter-round corners shared by successive sections of the bodywork.
  const ring=(l,r,y,w)=>{
    const points=[],R=Math.min(.241,w*.31);
    for(let i=0;i<4;i++)for(let j=0;j<=6;j++){
      const a=(i+j/6)*Math.PI*.5,x=i===0||i===3?r-R:l+R,z=i<2?w-R:R-w;
      points.push([x+R*Math.cos(a),y,z+R*Math.sin(a)]);
    }
    return points;
  };
  const glaze=batch(car);let last;
  function row(l,r,y,k,c){
    const q=ring(l,r,y,k);if(last)q.forEach((a,i)=>{const j=(i+1)%q.length;(c===0x274151?glaze.face:face)([a,q[j],last[j],last[i]],c);});last=q;
  }
  row(-L+.08,L-.08,.242,w-.093,iron);
  row(-L,L,.386,w-.035,paint);
  row(-L,L,.496,w,paint);row(-L+.017,L-.023,.758,w-.004,paint);
  row(-L+.048,L-.067,.854,w-.022,paint);
  row(-L+.092,L-.16,.907,w-.043,paint);row(rear,b,.974,w-.068,paint);
  row(rear+.012,b-.011,.992,w-.07,iron);
  row(rear+lean,b-rake,ht-.096,w-.143,0x274151);
  row(rear+lean,b-rake,ht-.056,w-.148,iron);
  row(rear+lean+.017,b-rake-.032,ht-.029,w-.175,paint);
  row(rear+lean+.043,b-rake-.064,ht,w-.209,paint);
  face(last,paint);
  const panes=glaze.finish();panes.material.metalness=.61;panes.material.roughness=.16;
  car.userData.glass=panes;
  box(-L-.018,.76,0,.044,.042,1.12,silver);
  box(-L-.02,.384,0,.034,.057,1.22,iron);
  orb(-L-.038,.699,0,.019,.028,.051,silver);
  box(rear+lean-.073,ht-.134,0,.036,.027,.297,0xa02725);
  if(type!=='saloon'){
    beam([rear-.008,1.006,.08],[rear+.035,1.12,-.216],.014,iron);
    beam([rear+.028,1.118,.094],[rear+.028,1.118,-.432],.013,iron);
  }
  box(L,.659,0,.047,.195,.74,iron);
  box(L,.322,0,.04,.073,1.087,iron);
  for(const s of [-1,1]){
    beam([b,.991,-.12+.32*s],[b-.068,1.065,.11+.32*s],.013,iron);
    beam([b-.062,1.066,-.1+.28*s],[b-.062,1.066,.297+.28*s],.009,iron);
    orb(L+.005,.415,.55*s,.025,.062,.063,silver);
  }
  orb(L+.051,.673,0,.015,.038,.07,silver);
  for(let j=0;j<4;j++)box(L+.032,.577+j*.054,0,.025,.014,.786,silver);
  for(const k of [-1,1]){
    for(const u of [-L*.62,L*.63]){
      const r=L>2?.326:.282;
      const disk=(radius,z,d,color)=>{
        const a=k*(w+z);
        for(let j=0;j<24;j++){
          const pt=(q,a)=>[u+radius*Math.cos(q*Math.PI/12),r+radius*Math.sin(q*Math.PI/12),a];
          face([[u,r,a],pt(j,a),pt(j+1,a)],color);
          face([pt(j,a),pt(j,a-k*d),pt(j+1,a-k*d),pt(j+1,a)],color);
        }
      };
      disk(r+.041,.008,.033,0x252936);
      disk(r,.031,.178,0x171921);disk(.718*r,.037,.024,0xa3b2bf);
      disk(.637*r,.04,.009,0x38404b);disk(.214*r,.053,.016,0xc2c7c9);
      for(let j=0;j<8;j++){
        const q=j*Math.PI*.25,a=k*(w+.048);
        beam([u,r,a],[u+r*.61*Math.cos(q),r+r*.61*Math.sin(q),a],.021,silver);
      }
    }
    for(const [end,offset] of [[b,-rake],[rear,lean]]){
      const edge=end-Math.sign(end)*.075;
      beam([edge,.974,(w-.14)*k],[edge+offset,ht-.053,(w-.208)*k],.045,paint);
    }
    beam([rear+.255,1,(w-.058)*k],[b-.243,1,(w-.058)*k],.015,silver);
    if(type!=='saloon')beam([rear+.61,.996,(w-.062)*k],[rear+.702,ht-.09,(w-.142)*k],.034,iron);
    if(type==='estate'||type==='suv')beam([rear+lean+.212,ht+.024,(w-.287)*k],[b-rake-.211,ht+.024,(w-.287)*k],.034,silver);
    box(-.309,.605,k*(w-.003),.012,.562,.019,iron);
    box(-L*.491,.853,k*(w-.023),.151,.035,.036,silver);
    box(.038,.35,k*(w-.014),1.804,.046,.025,silver);
    box(L-.105,.735,k*(w-.086),.116,.056,.06,0xe7a55b);
    box(-L+.082,.711,k*(w-.067),.17,.124,.059,0xb9211f);
    if(taxi){
      box(0,.803,k*(w-.003),L*1.85,.032,.014,type==='cab'?0xc69861:0x387087);
      text(car,.276,.659,k*(w+.009),.661,.137,'小樽 TAXI',type==='cab'?'#1b2934':'#d8e0da',type==='cab'?'#edd6a9':'#243642',k>0?0:Math.PI);
    }
    beam([-.29,.981,(w-.067)*k],[-.34,ht-.09,(w-.137)*k],.056,iron);
    beam([-.298,.958,(w-.051)*k],[-.363,ht-.07,(w-.131)*k],.039,iron);
    orb(b-.246,1.035,(w+.028)*k,.13,.071,.076,paint);
    orb(L-.045,.724,k*(w-.201),.078,.121,.173,iron);
    for(const d of [-.063,.058]){
      const lens=new T.Mesh(new T.SphereGeometry(1,14,9),new T.MeshBasicMaterial({color:new T.Color(1.62,1.18,.71)}));
      lens.scale.set(.051,.069,.054);lens.position.set(L+.017,.728,k*(w-.2+d));car.add(lens);(car.userData.lenses??=[]).push(lens);
    }
    const brake=car.userData.brake??=new T.MeshBasicMaterial();
    const brakeLens=new T.Mesh(new T.BoxGeometry(.02,.067,.336),brake);
    brakeLens.position.set(-L-.034,.749,k*(w-.209));car.add(brakeLens);
    box(-L+.013,.733,k*(w-.218),.086,.19,.314,0xc92216);
    box(-.107,.846,w*k,.178,.038,.025,silver);
  }
  if(taxi){
    box(-.23,ht+.027,0,.212,.054,.459,iron);
    box(-.23,ht+.104,0,.163,.128,.402,0xfbd691);
    orb(-.23,ht+.162,0,.085,.043,.204,0xffdf92);
    for(const side of [-1,1])text(car,-.23+side*.084,ht+.117,0,.375,.119,'T A X I','#ffe4a2','#323236',side*Math.PI/2);
    text(car,b-.021,1.074,.289,.311,.126,'空車','#671c29','#ff6e37',Math.PI/2);
  }
  text(car,-L-.026,.552,0,.355,.174,tint?String(tint%78+11)+'-'+(tint%53+29):taxi?'80-25':'12-08',taxi?'#244c44':type==='kei'?'#f8bb33':'#edeee9',taxi?'white':'black');
  text(car,L+.05,.426,0,.361,.184,tint?String(tint%78+11)+'-'+(tint%53+29):taxi?'80-25':'12-08',taxi?'#244c44':type==='kei'?'#f8bb33':'#edeee9',taxi?'#ffffff':'#301f0a',Math.PI/2);
  orb(0,.035,0,L*.98,.023,w*.97,0x3f5263);
  car.userData.nose=L;car.userData.spread=w-.2;
  beam([-L+.22,.32,-.446],[-L-.079,.32,-.446],.052,0x888782);
  beam([-L-.082,.32,-.446],[-L-.088,.32,-.446],.037,0x28232a);
  const shell=B.finish();
  shell.material.metalness=.32;shell.material.roughness=.27;
  car.userData.shell=shell;return car;
}

function postBike(root){
  const g=new T.Group();root.add(g);
  const B=batch(g),{box,beam,orb}=B,red=0xad2425,jacket=0x263345;
  for(const x of [-.58,.57]){
    beam([x,.298,-.056],[x,.298,.056],.298,0x15151c);
    beam([x,.298,-.067],[x,.298,.067],.211,0xb2b8ae);
    beam([x,.298,-.082],[x,.298,.082],.073,iron);
    orb(x,.567,0,.302,.093,.099,red);
  }
  orb(-.23,.495,0,.44,.261,.196,red);
  box(-.198,.772,0,.538,.108,.366,iron);
  box(-.68,.951,0,.433,.394,.518,red);
  box(-.68,1.151,0,.461,.045,.545,0xce331e);
  orb(.346,.73,0,.105,.347,.218,0xd5cbbb);
  orb(.426,.76,0,.087,.319,.152,red);
  for(const s of [-1,1]){
    beam([.57,.298,.077*s],[.389,1.023,.077*s],.032,silver);
    beam([.34,1.028,0],[.337,1.045,.36*s],.023,iron);
    beam([.35,1.024,.25*s],[.362,1.248,.441*s],.011,iron);
    orb(.369,1.25,.441*s,.028,.05,.071,silver);
    orb(.416,.988,.199*s,.055,.049,.055,0xffac18);
    beam([-.17,.9,.104*s],[.142,.68,.196*s],.083,iron);
    beam([.145,.667,.198*s],[-.006,.33,.196*s],.069,jacket);
    orb(.046,.296,.193*s,.133,.067,.063,iron);
    beam([-.054,1.285,.151*s],[.068,1.012,.29*s],.078,jacket);
    beam([.065,1.007,.297*s],[.312,1.051,.317*s],.066,jacket);
    orb(.308,1.043,.32*s,.07,.048,.06,iron);
    text(g,-.67,.962,.265*s,.24,.215,'〒','#9e1517','#fff4dc',s>0?0:Math.PI);
  }
  orb(-.122,1.109,0,.165,.292,.218,jacket);
  orb(-.069,1.315,0,.151,.142,.242,jacket);
  orb(.015,1.534,0,.14,.151,.129,0xe1ccc0);orb(.076,1.507,0,.105,.091,.127,0x313640);
  orb(-.004,1.599,0,.158,.117,.145,0x242e46);
  orb(.383,1.067,0,.134,.12,.125,red);
  B.finish();
  const lamp=new T.Mesh(new T.SphereGeometry(.086,12,8),new T.MeshBasicMaterial({color:new T.Color(2.48,1.66,.75)}));
  lamp.position.set(.476,1.068,0);lamp.scale.x=.533;g.add(lamp);
  return g;
}

// Local (along street, elevation, across street) in metres.
function corridor(data,B,root,mid,ground,level,bed,distance,edge,blockers,crossStreet,lamps){
  const {box,face,beam,orb}=B;
  // Continuous ground for the streets surrounding the cut. Mark the lanes
  // and contact shading in map space to avoid floating, intersecting ribbons.
  const cv=document.createElement('canvas');cv.width=2304;cv.height=4096;
  const g=cv.getContext('2d');g.fillStyle='#ecf3ff';g.fillRect(0,0,2304,4096);
  g.scale(2304/717,4096/1043);g.translate(158,425);g.lineJoin=g.lineCap='round';
  const draw=(q)=>{g.beginPath();q.forEach(([x,z])=>g.lineTo(x,z));};
  for(const [w,k] of [[2.3,'#d7e2ef'],[1.4,'#fcffff'],[0,'#bac9da'],[-1,'#9aafc5']])
    for(const [,r,q] of data.lanes){draw(q);g.lineWidth=r+w;g.strokeStyle=k;g.stroke();}
  // Paired wheel ruts follow the local tangent, even on short curved side streets.
  for(const [id,r,q] of data.lanes){
    if(r<3||r>10)continue;
    const lanes=r>5.5?[-r*.21,r*.21]:[0];
    for(const c of lanes)for(const tyre of [-.69,.69]){
      const line=q.map(([x,z],i)=>{
        const a=q[Math.max(0,i-1)],b=q[Math.min(i+1,q.length-1)];
        const u=b[0]-a[0],v=b[1]-a[1],off=(c+tyre+.074*Math.sin(.63*x+.84*z))/(Math.hypot(u,v)||1);
        return [x-v*off,z+u*off];
      });
      draw(line);g.lineWidth=.49;g.strokeStyle='rgba(76,88,106,.31)';g.stroke();
      g.lineWidth=.26;g.strokeStyle='rgba(88,88,95,.31)';g.stroke();
    }
  }
  g.fillStyle='#8391a1';g.fillRect(292,150,12,22);g.fillStyle='#a2b2c5';g.fillRect(337,-88,12,68);
  g.fillStyle='#e9eff3';for(let z=-85.5;z< -72;z+=3)g.fillRect(341.6,z,4.7,.135);
  g.fillStyle='#fff';for(let v=-53.5;v< -20;v+=3)g.fillRect(338,v,5,.13);
  const extra=courtyards({B,data,g,edge,ground,distance,mid,crossStreet,lamps,blockers});
  root.userData.yardProps=extra.length;
  const roadside=data.lots.filter(([kind,x,z,a])=>{
    if(x>=322&&x<425&&z>142&&z<175)return false;
    if(x>288&&x<322&&z>129&&z<214)return false;
    if(x<=346||x>=349||z<=18||z>=71)return true;
    if(kind==='car')crossStreet.parked.push([x,z,z<30?0x273946:z<40?0xf1e5ca:0xa93632,z<30?'van':z<40?'kei':'estate',-a]);
    return false;
  });
  blocks({...data,lots:[...roadside,...extra]},B,root,ground,g,blockers,text);
  frontage({B,root,panel,ground,g,lamps});
  for(const [x,v,r] of crossStreet.patches){
    const grad=g.createRadialGradient(x,v,0,x,v,r);
    grad.addColorStop(0,'#485762bf');grad.addColorStop(1,'#78879900');
    g.fillStyle=grad;g.fillRect(x-r,v-r,2*r,2*r);
  }
  for(const [x,v,,,yaw] of crossStreet.parked){
    g.save();g.translate(x,v);g.rotate(-yaw);
    g.fillStyle='#8ea0b4';g.fillRect(-2.36,-1.06,4.72,2.12);
    g.restore();
  }
  for(const [u,v,h] of data.wood){
    if(u< -156||u>556||v< -423||v>615)continue;
    const r=h*.63,k=g.createRadialGradient(u,v,0,u,v,r);
    k.addColorStop(0,'rgba(57,78,111,.59)');k.addColorStop(1,'rgba(92,132,184,0)');
    g.fillStyle=k;g.fillRect(u-r,v-r,2*r,2*r);
  }
  g.shadowBlur=15;g.shadowColor='#394968';
  for(const [, ,q] of data.plots){draw(q);g.fillStyle='#aabaca';g.fill();}
  g.shadowBlur=0;
  for(const [,q] of data.rail){
    draw(q);g.lineWidth=3.04;g.strokeStyle='#ada295';g.stroke();
    g.lineWidth=2.1;g.strokeStyle='#816453';g.stroke();
  }
  const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
  const xyz=[],uvs=[],idx=[];
  // Extend the lane surface uphill across the four-way junction.
  function patch(first,last,lo,hi,N){
    for(let u=first;u<=last;u++){
      for(let j=0;j<=N;j++){
        const v=lerp(lo,hi,j/N),n=xyz.length/3;
        xyz.push(u,ground(u,v),v);uvs.push((u+158)/717,1-(v+425)/1043);
        if(u>first&&j)idx.push(n-N-2,n-N-1,n-1,n-N-1,n,n-1);
      }
    }
  }
  patch(300,557,-424,-357,31);
  patch(-156,76,-179,179,149);
  patch(76,83,mid(83)-5.16,mid(83)+5.16,8);
  for(const sign of [-1,1]){
    const end=sign<0?-357:617,N=sign<0?156:248;
    for(let i=0;i<=481;i++){
      const u=76+i;
      for(let j=0;j<=N;j++){
        const start=mid(u)+sign*5.155,v=lerp(start,end,j/N);
        const n=xyz.length/3;
        xyz.push(u,ground(u,v),v);uvs.push((u+158)/717,1-(v+425)/1043);
        if(i&&j)idx.push(n-N-2,n-N-1,n-1,n-N-1,n,n-1);
      }
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));geo.setIndex(idx);geo.computeVertexNormals();
  const field=new T.Mesh(geo,new T.MeshStandardMaterial({map:tx,side:T.DoubleSide}));
  field.material.onBeforeCompile=s=>{
    s.vertexShader='varying vec2 lane;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlane=position.xz;');
    s.fragmentShader='varying vec2 lane;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
      float proximity=1.-smoothstep(.022,.26,length(fwidth(lane)));
      float ice=.52*flakes(lane*.67)+.33*flakes(lane*3.4)+.15*flakes(lane*12.);
      float grain=flakes(lane*48.);
      float damp=1.-smoothstep(.29,.71,diffuseColor.g);
      diffuseColor.rgb+=proximity*damp*vec3(.058*ice+.071*(grain-.35));
      float broken=smoothstep(.53,.76,ice+.10*grain);
      diffuseColor.rgb*=.86+.28*ice;
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.76,.805,.86),broken*.32*damp);
      roughnessFactor=.97-(.60-.31*broken)*damp;
      // Use the warm ballast ink as a coverage mask. Track-bound
      // stone, oil and wind-packed patches stay fixed in world space.
      float ballast=smoothstep(.008,.055,diffuseColor.r-diffuseColor.b)*step(lane.x,310.);
      if(ballast>.001){
        float drift=.48*flakes(lane*vec2(.59,.094))+.29*flakes(lane*.89)+.23*flakes(lane*4.74);
        float stones=mix(.48,flakes(lane*19.),proximity);
        vec3 rock=mix(vec3(.075,.071,.076),vec3(.216,.146,.113),flakes(lane*vec2(.27,.041)));
        rock*=.56+.89*stones;
        float cover=smoothstep(.49,.657,drift+.056*(grain-.5)+.21*(1.-ballast));
        diffuseColor.rgb=mix(diffuseColor.rgb,mix(rock,vec3(.73,.79,.89),cover),ballast);
        roughnessFactor=mix(roughnessFactor,.87,ballast);
      }
      // Salt, swept parking bays and paired tyre ruts in the store forecourt.
      vec2 q=lane;float shopLot=smoothstep(336.6,338.,q.x)*(1.-smoothstep(349.7,351.,q.x))
        *smoothstep(-89.,-87.,q.y)*(1.-smoothstep(-21.,-19.,q.y));
      if(shopLot>.001){
        float front=1.-step(-71.,q.y),crossing=step(-54.,q.y)+front;
        float dz=abs(mod(q.y+mix(53.5,85.5,front)+1.5,3.)-1.5);
        float parked=1.-smoothstep(2.01,2.61,abs(q.x-mix(340.58,343.95,front)));
        float aa=fwidth(q.y)*.6+.003;
        float mark=(1.-smoothstep(.061-aa,.061+aa,dz))*parked*crossing;
        float tire=(1.-smoothstep(.09,.29,abs(dz-.75)))*parked*crossing;
        float ais=abs(abs(q.x-347.2-.26*sin(q.y*.21))-.72);
        float scrub=.55*ice+.45*flakes(q*vec2(.22,.75));
        float white=smoothstep(.34,.74,scrub-.12*tire-.22*(1.-smoothstep(.07,.41,ais)));
        vec3 tar=mix(vec3(.12,.15,.18),vec3(.72,.72,.69),mark);
        diffuseColor.rgb=mix(diffuseColor.rgb,mix(tar,vec3(.69,.76,.84),white),shopLot);
        roughnessFactor=mix(roughnessFactor,.34+.58*white,shopLot);
      }
      float plaza=(1.-smoothstep(4.,6.,abs(lane.x-299.)))*(1.-smoothstep(9.,11.,abs(lane.y-161.)));
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.117,.135,.169)*(.75+.54*ice)+.036*grain,plaza);
      roughnessFactor=mix(roughnessFactor,.26+.14*ice,plaza);
    `);
  };
  field.name='Lane surface';field.receiveShadow=true;root.add(field);
  // Carry the cut through the bridge rather than pinching it against its deck.
  box(251.05,23.55,-.23,30.1,.63,10.45,0x89929e);
  const bridge=(u,h,z)=>[u,level(u)+h,mid(u)+z];
  for(const k of [-1,1]){
    const d=k*5.1;
    for(let a=236;a<266;a++){
      face([bridge(a,-.09,d),bridge(a+1,-.09,d),bridge(a+1,-.77,d),bridge(a,-.77,d)],0x435b68);
      box(a,level(a)-.415,mid(a)+d,.083,.658,.219,iron);
    }
    beam(bridge(236,-.737,d),bridge(266,-.737,d),.087,iron);
    beam(bridge(236,.022,d),bridge(266,.022,d),.125,snow);
    box(k<0?237.7:264.4,26.14,-.23,3.96,5.78,10.46,0x777778);
    for(let i=0;i<2;i++){
      const u=i?265:237,h=level(u);
      box(u,h+.634,d,.452,1.526,.51,0x62717a);
      box(u,h+1.434,d,.499,.149,.548,snow);
    }
    for(let j=0;j<190;j++){
      const x=236+j*30/189;
      box(x,level(x)+.927,mid(x)+4.82*k,.025,.712,.026,iron);
    }
  }
  face([bridge(236,-.78,-5.12),bridge(266,-.78,-5.12),bridge(266,-.78,5.12),bridge(236,-.78,5.12)],0x515962);
  text(root,236.75,level(237)+.97,-5.11,.393,.153,'船見橋','#283537','#ffeac0');
  // OSM turnout branches share endpoints. 1067 mm gauge, with snow between ties.
  for(const [,pts] of data.rail){
    let length=0;
    for(let i=1;i<pts.length;i++){
      const [u,z]=pts[i-1],dx=pts[i][0]-u,dz=pts[i][1]-z,L=Math.hypot(dx,dz);
      if(!L)continue;
      const p=(t,k,h)=>[u+t*dx-k*dz/L,bed(z+t*dz)+h,z+t*dz+k*dx/L];
      for(let s=Math.ceil(length/.65)*.65-length;s<L;s+=.65)
        box(...p(s/L,0,.042),2.01,.117,.202,Math.sin((s+length)*.482+u)+.47*Math.cos(s*19.61)>.75?0xa99e95:Math.sin(s*41.27)>0?0x766459:0x504643,Math.atan2(dx,dz));
      for(let s=Math.ceil(length/.65)*.65-length;s<L;s+=.65){
        const [x,_,v]=p(s/L,0,0);
        if(x>248&&x<258&&v>80&&v<265)
          for(const k of [-.561,.561])box(...p(s/L,k,.107),.272,.055,.174,0x514c48,Math.atan2(dx,dz));
      }
      const divisions=Math.ceil(L/6);
      for(let j=0;j<divisions;j++){
        const a=j/divisions,b=(j+1)/divisions;
        for(const k of [-.561,.561]){
          beam(p(a,k,.117),p(b,k,.117),.068,0x71544c);
          beam(p(a,k,.179),p(b,k,.179),.039,0xb4bac0);
        }
        if(p(a,0,0)[2]>6){
          const h=t=>6.19-.37*Math.sin((p(t,0,0)[2]-21)*Math.PI/37)**2;
          beam(p(a,0,5.48),p(b,0,5.48),.014,iron);
          beam(p(a,0,h(a)),p(b,0,h(b)),.0125,iron);
          if((b-a)*L>3)beam(p(b,0,5.48),p(b,0,h(b)),.009,iron);
        }
      }
      length+=L;
    }
  }
  // Snow-capped retaining walls and drainage along the tracks.
  for(const side of [-1,1]){
    for(let z=-355;z<615;z+=2){
      if(z>=-6&&z<=4)continue;
      const x=v=>edge(v,side);
      const a=x(z),b=x(z+2),h=bed(z),top=Math.min(ground(a+1.8*side,z),level(a))+.46;
      if(top<h+.48)continue;
      box((a+b)*.5,(top+h)/2,z+1,.584,top-h+.02,Math.hypot(2,b-a)+.024,0x74777b,Math.atan2(b-a,2));
      beam([a,top,z],[b,top,z+2],.294,snow);
      if(z%4===1)box(a,top+.43,z,.077,1,.077,iron);
      beam([a,top+.82,z],[b,top+.82,z+2],.032,iron);
    }
  }

}

function junction(root,B,mid,level){
  const {box,face,beam}=B,sets=[];
  const sphere=new T.SphereGeometry(1,16,10);
  for(const x of [357,552]){
    const lamps=Array.from({length:8},()=>new T.MeshBasicMaterial());
    sets.push(lamps);
    for(const side of [-1,1]){
      const u=x+side*(x===357?10:6),z=mid(u)-side*3.77,y=level(u);
      beam([u,y,z],[u,y+6.48,z],.085,iron);
      beam([u,y+6.21,z],[u,y+6.21,z+side*2.52],.066,silver);
      beam([u,y+5.83,z],[u,y+6.21,z+side*1.54],.045,iron);
      const mark=(a,b,r,q)=>{
        for(let j=a;j<b;j+=.5){
          const k=Math.min(b,j+.5);
          face([[j,level(j)+.018,mid(j)+r],[k,level(k)+.018,mid(k)+r],[k,level(k)+.018,mid(k)+q],[j,level(j)+.018,mid(j)+q]],0xdbe2e3);
        }
      };
      for(let i=0;i<8;i++)mark(u-1.35,u+1.35,i*.72-2.71,i*.72-2.32);
      mark(u+side*3.4,u+side*3.4+.34,side*.14,side*2.77);
      for(const lateral of [0,1]){
        const v=z+side*(lateral?0:2.2),h=y+(lateral?4.77:5.65);
        box(u,h,v,lateral?.49:.31,1.32,lateral?.31:.49,iron);
        box(u,h+.682,v,.52,.075,.52,snow);
        for(let j=0;j<3;j++){
          const a=h+(1-j)*.405,dx=lateral?0:-side,dz=lateral?side:0;
          box(u+dx*.194,a+.178,v+dz*.194,.396,.034,.395,iron);
          const lens=new T.Mesh(sphere,lamps[lateral*3+j]);
          lens.scale.set(dx?.045:.162,.162,dz?.045:.162);
          lens.position.set(u+dx*.161,a,v+dz*.161);root.add(lens);
        }
      }
      const pu=u+2*side;
      for(const k of [-1,1]){
        const v=mid(pu)+k*3.72,H=level(pu);
        beam([pu,H,v],[pu,H+3.18,v],.049,iron);
        box(pu,H+2.77,v,.394,.79,.25,iron);
        box(pu,H+3.20,v,.44,.086,.316,snow);
        for(const j of [0,1]){
          const icon=panel(root,pu,H+2.96-j*.375,v-.135*k,.318,.328,(c,w,h)=>{
            c.scale(w,h);c.fillStyle=c.strokeStyle='white';c.beginPath();c.arc(.5,.14,.08,0,Math.PI*2);c.fill();
            c.lineCap='round';c.lineWidth=.17;c.beginPath();c.moveTo(.5,.32);c.lineTo(.5,.55);c.stroke();
            for(const sign of [-1,1]){
              c.lineWidth=.073;c.beginPath();c.moveTo(.5,.32);c.lineTo(.5+sign*(j?.26:.14),.53);
              c.moveTo(.5+sign*.048,.55);c.lineTo(.5+sign*(j?.2:.064),.9);c.stroke();
            }
          },k===1?Math.PI:0);
          if(!lamps[6+j].map){lamps[6+j].map=icon.material.map;lamps[6+j].alphaTest=.35;}
          else icon.material.map.dispose();
          icon.material.dispose();icon.material=lamps[6+j];
        }
      }
    }
  }
  const rgb=[[4,.045,.018],[3,1.3,.009],[.014,2.9,1.81]];
  return function(t){
    sets.forEach((lamps,i)=>{
      const q=(t+i*17)%96,main=q<22||q>=78?0:q<74?2:1;
      const side=q>=81||q<16?2:q<19?1:0,walk=q>=81||q<13;
      lamps.forEach((m,j)=>{
        const lit=j<3?j===main:j<6?j-3===side:j===6?!walk:walk;
        if(lit)m.color.setRGB(...rgb[j===7?2:j%3]);else m.color.setHex(0x27313b);
      });
    });
  };
}
function boutique(root,B,board,p,angle,L,id,ground,lights,lamps,crowd){
  const count=Math.max(1,Math.floor(L/6.2)),w=L/count;
  const labels=['海鮮食堂','小樽硝子','珈琲','鮨処','手打そば','和菓子'];
  for(let j=0;j<count;j++){
    const t=(j+.5)*w,y=ground(p(t,0)[0],p(t,0)[2])+.13;
    const n=(id+j)%6,title=labels[n],ink=['#a82822','#235579','#733b2a','#203955','#30473f','#942c41'][n];
    const wrap=(dt,h,d,a,b,e,k)=>board(t+dt,y+h,d,a,b,e,k);
    wrap(0,1.11,.092,w-.14,2.57,.19,0x473330);
    for(const side of [-1,1]){
      wrap(side*w*.258,1.08,.198,w*.43,2.03,.068,0x314557);
      for(let k=1;k<5;k++)wrap(side*w*.094*k,1.08,.249,.039,2.03,.036,0xc19b64);
    }
    wrap(0,2.37,.27,w-.055,.16,.716,wood);
    wrap(0,2.52,.27,w-.04,.16,.712,snow);
    wrap(0,3.1,.166,w*.89,.93,.34,iron);
    panel(root,...p(t,y+3.11,.345),w*.873,.86,(c,W,H)=>{
      const bg=n%2?ink:'#ede5ce',fg=n%2?'#fff0ca':ink;
      c.fillStyle=bg;c.fillRect(0,0,W,H);c.strokeStyle=fg;c.lineWidth=1.6;
      c.strokeRect(.008*W,4,.984*W,H-8);c.textBaseline='middle';c.textAlign='center';c.fillStyle=fg;
      c.font='bold '+(H*.55)+'px "Noto Serif SC",serif';c.fillText([...title].join('  '),W*.51,H*.4,W*.62);
      c.font=(H*.12)+'px serif';c.fillText(['OTARU  •  SEAFOOD','GLASS  STUDIO','ROASTERY','SUSHI  OTARU','SOBA  •  OTARU','WAGASHI'][n],W*.51,H*.821);
      c.fillStyle='#a8322b';c.fillRect(W*.087,H*.28,H*.445,H*.445);
      c.fillStyle='#fce4be';c.font=(H*.301)+'px serif';c.fillText('樽',W*.087+H*.22,H*.522);
    },angle).name="Shop sign";
    for(let k=0;k<3;k++)wrap((k-1)*.38,2.04,.34,.354,.51,.03,parseInt(ink.slice(1),16));
    for(let k=0;k<(n===3?4:n===1||n===2?0:1);k++){
      const l=t-w*.414+k*Math.min(.34,w*.06);
      B.orb(...p(l,y+2.031,.465),.138,.216,.138,k%2?0xe9b460:0xdd3527);
      board(l,y+2.24,.465,.104,.12,.104,iron);
      board(l,y+1.832,.465,.10,.059,.10,iron);
    }
    text(root,...p(t+w*.3,y+1.24,.28),.602,.94,['丼物','工房','焙煎','寿司','そば','大福'][n],'#f7db9c',ink,angle);
        // Lit display cases behind wooden sash, bottles, price cards and the entry curtain.
    for(const hand of [-1,1]){
      const a=t+w*(hand<0?-.458:.064),b=a+w*.388;
      lights.push([p(a,y+.21,.239),p(b,y+.21,.239),p(b,y+1.96,.239),p(a,y+1.96,.239)]);
      if(hand===1)continue;
      for(let s=0;s<2;s++){
        wrap(-.26*w,.48+s*.52,.256,w*.33,.062,.057,wood);
        for(let v=0;v<5;v++){
          const ht=.13+.095*Math.sin(id+v*77);
          wrap(-.405*w+v*.059*w,.51+ht/2+s*.52,.269,.144,ht,.052,[0x967454,0x34706a,0xcf9651,0x913926,0xf1e2af][(v+s+n)%5]);
        }
      }
    }
    for(const d of [-.323,.317]){
      wrap(w*d,2.225,.469,.13,.097,.116,iron);
      lamps.push([...p(t+w*d,y+2.154,.479),4.8,n===1]);
    }
    if(w>4.5)crowd.push({point:p(t,y-.11,1.19),angle,w,id});
    if(w>4.28&&j%2===0){
      const a=t-w*.344;
      board(a,y+.446,.563,.492,.945,.081,wood);
      panel(root,...p(a,y+.514,.608),.442,.701,(c,W,H)=>{
        c.fillStyle='#283530';c.fillRect(0,0,W,H);c.textAlign='center';
        c.fillStyle='#edd9ad';c.font='bold '+W*.18+'px serif';c.fillText('本 日 の',W*.5,H*.214);
        c.fillStyle='#fff8ec';c.font=W*.21+'px serif';c.fillText(['海鮮丼','新作','深煎り','握り','天そば','栗餅'][n],W*.5,H*.48);
        c.font='italic '+W*.19+'px serif';c.fillText('OPEN',W*.5,H*.8);
      },angle).name="Shop sign";
      board(a,y+.936,.564,.495,.074,.096,snow);
    }
    if(j%3===1||id%4===0||Math.abs(Math.cos(angle))<.56)continue;
    const [a,h,v]=p(t+w*.42,y+3.74,.36);
    const wide=n===2?.73:.452,high=n===2?.61:1.21+n*.051;
    B.box(a,h,v,.139,high,wide,iron);B.box(a,h+high*.5+.052,v,.186,.091,wide+.019,snow);
    for(const s of [-1,1])text(root,a+s*.072,h,v,wide-.034,high-.05,title,n%2?ink:'#f1e3ce',n%2?'#fff4d3':ink,s*Math.PI/2);
  }
}

// Exact planar clearance from the adjusted wall outline. Bounding boxes skip
// distant plots. Use an enclosing disk per twig (incl. bark, snow & eaves).
function plotDistance(blockers){
  const bounds=blockers.map(({ring})=>[ring,Math.min(...ring.map(p=>p[0])),Math.max(...ring.map(p=>p[0])),Math.min(...ring.map(p=>p[1])),Math.max(...ring.map(p=>p[1]))]);
  return (x,y,limit=9)=>{
    let dist=limit;
    for(const [ring,a,b,c,d] of bounds){
      if(x<a-dist||x>b+dist||y<c-dist||y>d+dist)continue;
      let inside=false,last=ring.at(-1);
      for(const next of ring){
        const [u,v]=last,[p,q]=next,dx=p-u,dy=q-v;
        if((v>y)!==(q>y)&&x<u+(y-v)*dx/dy)inside=!inside;
        const t=clamp(((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy||1),0,1);
        dist=Math.min(dist,Math.hypot(x-u-t*dx,y-v-t*dy));last=next;
      }
      if(inside)return 0;
    }
    return dist;
  };
}

// The portico is level even though the blocks around the forecourt descend toward the sea.
function stationFront(root,B,glass,base,lights){
  const {box,beam}=B, z=161, tile=0xcd9872, trim=0x394854;
  const b=(a,y,d,W,H,L,k)=>box(a,base+y,z+d,W,H,L,k);
  b(290.53,7.025,0,2.38,7.45,17.9,tile);
  const wall=panel(root,291.74,base+7.025,z,17.88,7.45,(c,W,H)=>{
    c.fillStyle='#987f66';c.fillRect(0,0,W,H);
    for(let i=0;i<20;i++)for(let j=-1;j<12;j++){
      c.fillStyle='hsl(29,44%,'+(67+6*Math.sin(Math.sin(j*16+i*74)*885))+'%)';
      c.fillRect((j+i%2*.5)*W/12,i*H/20,W/12-1.64,H/20-1.65);
    }
  },Math.PI/2);
  const tx=wall.material.map;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(7,5);wall.receiveShadow=true;
  b(290.23,10.86,0,3.22,.31,18.13,snow);
  b(291.79,9.51,0,.11,2.09,4.5,0xb6b2ac);
  for(const d of [-2.23,0,2.23]){
    b(291.89,8,d,.4,7.24,.34,tile);b(291.92,11.65,d,.47,.14,.38,snow);
    for(let j=0;j<84;j++)b(292.099,4.51+j*.083,d,.026,.009,.343,0xb28768);
  }
  function pane(d,y,w,h,rows,cols){
    b(291.83,y,d,.15,h+.126,w+.13,trim);
    const quad=(x)=>[[x,base+y-h/2,z+d-w/2],[x,base+y-h/2,z+d+w/2],[x,base+y+h/2,z+d+w/2],[x,base+y+h/2,z+d-w/2]];
    glass.face(quad(291.92),0x517b96,[.44,.62,1.6,1.45]);
    if(rows>2){
      const lit=quad(291.926);
      // Warm interior below a colder reflected strip.
      lit[2][1]-=.75;lit[3][1]-=.75;lights.push(lit);
    }
    for(let i=1;i<cols;i++)b(291.953,y,d+w*(i/cols-.5),.064,h,.026,trim);
    for(let j=1;j<rows;j++)b(291.952,y+h*(j/rows-.5),d,.066,.032,w,trim);
  }
  for(let i=0;i<6;i++)pane((i-2.5)*2.23,6.28,1.54,3.75,5,3);
  for(let i=0;i<4;i++)b(293.2-i*.17,.065+i*.125,0,3.6-i*.34,.133,18.18,0x696d71);
  for(const d of [-8.72,-6.69,-2.23,2.23,6.69,8.72]){
    b(292.45,3.51,d,1.86,.42,.42,0x988573);
  }
  b(292.95,3.9,0,3.1,.49,19.26,0x495451);
  b(293,4.32,0,3.22,.39,19.3,snow);
  for(const j of [-1,0,1])b(294.23,4.7,1.72*j,.064,.55,.061,trim);
  const sign=panel(root,294.35,base+4.92,z,5.2,1,(c,W,H)=>{
    c.font='900 '+H*.9+'px "Yu Gothic",sans-serif';c.textAlign='center';c.textBaseline='middle';
    [...'小樽駅'].forEach((v,i)=>{
      c.lineWidth=H*.049;c.strokeStyle='#143c42';c.strokeText(v,W*(i+.5)/3,H*.51);
      c.fillStyle='#173d46';c.fillText(v,W*(i+.5)/3+3,H*.53);
      c.fillStyle='#14b7bd';c.fillText(v,W*(i+.5)/3,H*.51);
    });
  },Math.PI/2);
  sign.material.emissiveMap=sign.material.map;sign.material.emissive.setRGB(.22,.22,.22);
  b(296,1.44,5.98,.078,2.88,.078,0x5e6567);
  b(296,2.68,5.98,.148,.78,.65,0x345565);
  b(296,3.11,5.98,.168,.098,.67,snow);
  text(root,296.082,base+2.78,166.98,.57,.28,'TAXI','#244a5d','#ffffff',Math.PI/2);
  text(root,296.082,base+2.49,166.98,.575,.18,'のりば','#244a5d','#ffc360',Math.PI/2);
  for(const d of [-1.25,-.84,-.43,.43,.84,1.25])for(const y of [8.88,9.5,10.12]){
    const pts=[[d,y-.295],[d+.193,y],[d,y+.295],[d-.193,y],[d,y-.295]];
    for(let j=1;j<5;j++)beam([291.86,base+pts[j-1][1],z+pts[j-1][0]],[291.86,base+pts[j][1],z+pts[j][0]],.014,0xe3d8be);
  }
  b(294.522,3.734,0,.056,.057,19.3,0x92a29b);
  for(let j=-9;j<10;j++)B.orb(294.238,base+4.479,z+j,.324,.081+.033*Math.sin(j*19),.648,snow);
  return stationDoors(root,B,batch,panel,wall);
}

// A single filtered light field instead of dozens of real-time point lights.
// RGB stores irradiance; alpha stores luminaire elevation (metres / 110).
// Noise is sampled in metres, mip-filtered at grazing angles.
const frostMap=(()=>{
  let seed=3927;
  const bytes=new Uint8Array(128*128);
  for(let i=0;i<bytes.length;i++){seed=Math.imul(seed,1664525)+1013904223|0;bytes[i]=seed>>>24;}
  const t=new T.DataTexture(bytes,128,128,T.RedFormat);
  t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;
  t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true;
  return t;
})();
function crust(s,bank,road){
  s.uniforms.frostMap={value:frostMap};
  s.fragmentShader=`uniform sampler2D frostMap;
  float flakes(vec2 p){return texture2D(frostMap,p/128.).r;}
  `+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    vec2 snowUV=streetP.xz+streetP.y*vec2(.39,1.19);
    float flakesA=flakes(snowUV*4.1),flakesB=flakes(snowUV.yx*19.6),flakesC=flakes(snowUV*67.);
    float lumps=.52*flakesA+.31*flakesB+.17*flakesC;
    ${bank?`float scrape=flakes(vec2(streetP.x*.91,streetP.y*15.+.72*flakesA));
    diffuseColor.rgb*=.864+.265*lumps+.075*(scrape-.5);`:''}
    float white=${bank?'1.':'smoothstep(.27,.74,diffuseColor.b)'};
    float relief=(.032*flakesA+.010*flakesB+.0027*flakesC)*${bank?'1.':'(.13+.43*white)'};
    // Surface gradient, in view space. Keep distant grain below pixel resolution.
    vec3 ax=dFdx(-vViewPosition),ay=dFdy(-vViewPosition);
    vec3 rx=cross(ay,normal),ry=cross(normal,ax);
    float det=dot(ax,rx);
    normal=normalize(normal-sign(det)*(rx*dFdx(relief)+ry*dFdy(relief))/max(abs(det),1.e-9));
    diffuseColor.rgb*=mix(vec3(1.),mix(vec3(.76,.83,.92),vec3(1.052),smoothstep(.18,.62,lumps)),white);
  `);
  if(road)s.fragmentShader=s.fragmentShader.replace('rnd(lane*81.)','flakes(lane*80.)');
}
// A windward lip that follows the convex housing. The return sits inside the rim.
function mirrorSnow(root,u,cy,z){
  const xyz=[],ix=[],n=60,rings=16;
  for(let i=0;i<=n;i++){
    const t=i/n,a=-1.06+2.01*t,weight=Math.pow(Math.max(.00001,Math.sin(Math.PI*t)),.52);
    for(let j=0;j<rings;j++){
      const b=2*Math.PI*j/rings,grain=.005*Math.sin(22*a+2*b)+.003*Math.cos(49*a-b)+.009*Math.cos(7*a+b);
      const r=.408+weight*(.022+(.052+grain)*Math.cos(b));
      xyz.push(u+weight*(-.013+(.092+grain)*Math.sin(b)),cy+r*Math.cos(a),z+r*Math.sin(a));
      if(i){const k=i*rings+j,l=i*rings+(j+1)%rings;ix.push(k-rings,k,l,l,l-rings,k-rings);}
    }
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));g.setIndex(ix);g.computeVertexNormals();
  const cap=new T.Mesh(g,new T.MeshStandardMaterial({color:0xe4effa,side:T.DoubleSide}));
  cap.name='Mirror snow';cap.castShadow=cap.receiveShadow=true;root.add(cap);
}

function streetFinish(root,lamps,night,artery,road,main,heads,incline,mask,crossStreet,doorLight){
 const n=1280,rows=1152,bytes=new Uint8Array(n*rows*4),pos=[],tints=[];
 for(const [x,h,z,r,cool,power=1] of lamps){
   const x0=x>1300?x-276:x+180,z0=z+490,rgb=cool?[.79,.89,1]:[1,.498,.173];
   pos.push(x,h,z);tints.push(...rgb.map(c=>c*power));
   for(let a=Math.max(0,Math.floor(x0-r));a<=Math.min(x0+r,n-1);a++)for(let b=Math.max(0,Math.floor(z0-r));b<=Math.min(z0+r,rows-1);b++){
     const t=((a+.5-x0)**2+(b+.5-z0)**2)/r**2;if(t>=1)continue;
     const value=208*power*(1-t)**2/(1+t*5.3),i=(a+b*n)*4;
     if(value>bytes[i]||bytes[i+3]===0)bytes[i+3]=Math.round(h*255/110);
     rgb.forEach((c,j)=>bytes[i+j]=Math.min(255,bytes[i+j]+c*value));
   }
 }
 const tex=new T.DataTexture(bytes,n,rows);tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('color',new T.Float32BufferAttribute(tints,3));
 const halos=new T.PointsMaterial({vertexColors:true,size:2.8,transparent:true,blending:T.AdditiveBlending,depthWrite:false});
 halos.onBeforeCompile=s=>{
   s.uniforms.dusk=night;s.vertexShader=s.vertexShader.replace('#include <logdepthbuf_vertex>','gl_PointSize=clamp(gl_PointSize*1.65,4.,72.);\n#include <logdepthbuf_vertex>');
   s.fragmentShader='uniform float dusk;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 p=gl_PointCoord-.5;float d=dot(p,p);
      outgoingLight*=smoothstep(.17,.77,dusk)*(12.*exp(-d*350.)+.48*exp(-d*24.));
      #include <opaque_fragment>`);
 };
 root.add(new T.Points(geo,halos));
 const line=artery.map(([x,z])=>new T.Vector2(x,z)),done=new Set();
 for(const o of root.children){
   const m=o.material;
   if(!m?.isMeshStandardMaterial||done.has(m)||o.position.lengthSq()>.001)continue;
   done.add(m);
   const finish=o===road||o.name==='Lane surface'||o.name==='Snow verge'||o===main;
   const prev=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.customProgramCacheKey=()=>key+' lamp '+(o.name==='Market attire')+(o.name==='Mirror snow'||o.name==='Snow verge')+finish+(o===main?'base':'');
   m.onBeforeCompile=(s,r)=>{
     prev.call(m,s,r);s.uniforms.radianceGrid={value:tex};s.uniforms.dusk=night;s.uniforms.doorLight=doorLight;
     s.vertexShader='varying vec3 streetP;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
       streetP=transformed;
       #ifdef USE_INSTANCING
       streetP=(instanceMatrix*vec4(streetP,1.)).xyz;
       #endif`);
     if(o.name==='Market attire'){
       s.uniforms.itemLocal={value:o.matrix};
       s.vertexShader='uniform mat4 itemLocal;\n'+s.vertexShader.replace('streetP=transformed;','streetP=(itemLocal*vec4(transformed,1.)).xyz;');
     }
     s.fragmentShader='varying vec3 streetP; uniform float dusk,doorLight;uniform sampler2D radianceGrid;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       if(streetP.z>86.&&streetP.z<360.&&streetP.x>240.&&streetP.x<269.&&abs(streetP.y-26.885)<.004){
         vec2 slab=vec2((streetP.x-.026*streetP.z)*1.28,streetP.z);
         vec2 dist=abs(fract(slab+.5)-.5);
         float edge=1.-smoothstep(.002,.009,min(dist.x,dist.y));
         float dirt=fract(sin(dot(floor(slab*92.),vec2(38.74,46.2)))*994.);
         float m=sin(dot(floor(slab),vec2(67.8,24.64)));
         diffuseColor.rgb*=.84+(.046*m-.25*edge+.22*(dirt-.5))*(1.-smoothstep(.025,.16,length(fwidth(slab))));
       }
       if(streetP.z>95.&&streetP.z<354.&&streetP.x>239.&&streetP.x<269.&&streetP.y<26.79&&streetP.y>25.56){
         float wash=.65+.16*sin(streetP.z*11.)+.19*sin(streetP.z*26.5);
         diffuseColor.rgb*=.71+.23*wash*smoothstep(25.6,26.75,streetP.y);
       }
       float lx=streetP.x>1300.?streetP.x-276.:min(streetP.x+180.,1023.);
       vec4 spill=texture2D(radianceGrid,vec2(lx,streetP.z+490.)/vec2(1280.,1152.));
       if(doorLight>0.&&streetP.x>244.&&streetP.x<253.&&streetP.z>191.&&streetP.z<231.){
         float dx=streetP.x-249.43-(streetP.z-193.89)*.0309;
         float dz=min(abs(abs(streetP.z-200.93)-7.03),abs(abs(streetP.z-221.05)-7.03));
         float cone=exp(-.165*dx*dx-1.2*dz*dz/(.46+.34*dx*dx));
         float level=1.-smoothstep(28.54,29.44,streetP.y);
         totalEmissiveRadiance+=doorLight*dusk*cone*level*vec3(1.,.77,.51)*(.031+.51*diffuseColor.rgb);
       }
       if(distance(streetP.xz,vec2(338.,31.))<7.){
         vec3 n=inverseTransformDirection(normal,viewMatrix);
         float bounce=.46+.34*max(0.,dot(n,normalize(vec3(-.64,.77,-.14))));
         spill.rgb*=mix(bounce,1.,smoothstep(4.5,7.,distance(streetP.xz,vec2(338.,31.))));
       }
       totalEmissiveRadiance+=spill.rgb*smoothstep(.14,.91,dusk)*(1.-smoothstep(-.7,1.2,streetP.y-110.*spill.a))*(.041+diffuseColor.rgb*.78);`);
     if(finish||o.name==='Mirror snow')crust(s,o.name==='Mirror snow'||o.name==='Snow verge',o===road);
     if(!finish)return;
     laneSurface(s,crossStreet,o===main||o.name==='Snow verge');
     s.uniforms.heads=heads;s.uniforms.incline=incline;
     s.fragmentShader=`uniform vec4 heads[${heads.value.length}]; uniform vec4 incline[${heads.value.length}];\n`+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       if(dusk>.15&&streetP.x>48.&&streetP.x<498.&& (abs(streetP.z)<12.||abs(streetP.x-361.)<25.||(streetP.x>289.&&abs(streetP.z-161.)<37.))){
         float roadLight=0.;
         for(int i=0;i<${heads.value.length};i++){
           vec2 dir=heads[i].zw,delta=streetP.xz-heads[i].xy;
           float l=dot(dir,delta);
           if(l>0.&&l<36.){
             float y=streetP.y-incline[i].x-incline[i].y*l;
             float w=abs(dot(delta,vec2(dir.y,-dir.x)))-incline[i].z;
             float radius=.25+l*.242;
             float pool=exp(-w*w/(radius*radius));
             float cutoff=(1.-smoothstep(-.12,.06,y+.008*l))*smoothstep(-1.3-.23*l,-.66-.11*l,y);
             roadLight+=incline[i].w*pool*smoothstep(.05,2.46,l)*(1.-smoothstep(17.,36.,l))*cutoff/(1.+.0058*l*l);
           }
         }
         totalEmissiveRadiance+=vec3(1.23,1.27,1.29)*roadLight*(.059+diffuseColor.rgb*.84)*smoothstep(.15,.87,dusk);
       }`);
     if(o.name==='Lane surface'){
       s.uniforms.roadMask={value:mask};
       s.fragmentShader='uniform sampler2D roadMask;\n'+s.fragmentShader.replace('#include <metalnessmap_fragment>',`
         ${groveWalk}
         ${avenueWalk}
         if(streetP.z>178.&&streetP.z<218.&&streetP.x>303.&&streetP.x<315.4){
           float rut=min(abs(abs(streetP.x-312.8)-.99),abs(abs(streetP.x-307.)-.99));
           float slush=flakes(streetP.xz*8.);
           float edge=min(min(streetP.z-178.,218.-streetP.z),min(streetP.x-303.,315.4-streetP.x));
           diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.162,.193,.231)*(.78+.37*slush),
             smoothstep(.04,.82,edge)*(.51+.36*(1.-smoothstep(.14,.33,rut))));
         }
         if(streetP.x>=291.&&streetP.x<348.&&abs(streetP.z-160.43)<19.){
           vec2 p=vec2(min(streetP.x-313.57,0.),streetP.z-160.43);
           float r=length(p),dt=abs(r-7.19);
           float tire=1.-smoothstep(.039,.32,abs(dt-.78));
           float grit=flakes(streetP.xz*42.)*.49+flakes(streetP.xz*2.1)*.51;
           float ice=smoothstep(.4,.79,grit+.046*dt-.081*tire);
           float asphalt=(1.-smoothstep(2.54,3.05,dt+.31*grit))*(1.-smoothstep(340.,348.,streetP.x));
           vec3 wet=mix(vec3(.129,.15,.183)*(.78+.44*grit-.28*tire),vec3(.6,.65,.77),.48*ice);
           float line=1.-smoothstep(.034,.075,abs(dt-2.31));
           float stripe=step(.47,fract(streetP.z*1.25))*(1.-smoothstep(1.1,1.17,abs(streetP.x-322.67)))*step(dt,2.08);
           wet=mix(wet,vec3(.79,.82,.81),max(line,stripe)*(.54+.41*grit));
           diffuseColor.rgb=mix(diffuseColor.rgb,wet,asphalt);
           roughnessFactor=mix(roughnessFactor,.36+.38*ice-.08*tire,asphalt);
         }
         float rim=min(556.-streetP.x,615.-streetP.z);
         rim=min(rim,streetP.z+(streetP.x>=300.?422.:355.));
         if(streetP.x<76.)rim=min(rim,min(streetP.x+155.,178.-abs(streetP.z)));
         if(rim<38.){
           float path=texture2D(roadMask,(streetP.xz+vec2(2020.,2880.))/vec2(2900.,4300.)).g;
           vec3 outer=mix(vec3(.172,.226,.312),vec3(.087,.114,.144),smoothstep(.81,.95,path));
           diffuseColor.rgb=mix(diffuseColor.rgb,outer,(1.-smoothstep(1.,38.,rim))*smoothstep(.06,.66,path));
         }
         #include <metalnessmap_fragment>`);
     }
     s.uniforms.r5={value:line};
     // Evaluate the markings in metres at fragment resolution. The underlying
     // map is only used for secondary lanes and parcel contact shadows.
     s.fragmentShader='uniform vec2 r5['+line.length+'];\n'+s.fragmentShader.replace('#include <metalnessmap_fragment>',`
       if(streetP.x>338.&&streetP.x<387.&&streetP.z>=r5[0].y&&streetP.z<r5[${line.length-1}].y ${o===main?'&& abs(streetP.z)<6. && abs(streetP.x-357.)<7.8':''}){
         float z5=streetP.z,c5=r5[0].x;
         for(int i=1;i<${line.length};i++){
           c5+=(r5[i].x-r5[i-1].x)*clamp((z5-r5[i-1].y)/(r5[i].y-r5[i-1].y),0.,1.);
         }
         float dx=streetP.x-c5,d=abs(dx),aa=max(.003,fwidth(dx)*.64),az=abs(z5);
         vec3 h5=fract(floor(streetP.xzx*94.)*vec3(.1031,.1030,.0973));h5+=dot(h5,h5.yzx+33.33);float grit5=mix(fract((h5.x+h5.y)*h5.z),.5,smoothstep(.015,.064,length(fwidth(streetP.xz))));
         float storm=sin(z5*.37+2.*dx+sin(z5*1.86))*.44+sin(5.*dx-z5*.21)*.35+grit5*.42;
         float wheel=abs(abs(mod(d+.049*sin(.46*z5),3.46)-1.71)-.71);
         float track=1.-smoothstep(.078,.39,wheel);
         float salt=smoothstep(6.04,7.12,d+storm*.22)*smoothstep(4.,7.,az);
         vec3 pave=vec3(.085,.103,.125)*(.82+.31*grit5-.165*track+.082*storm)+salt*.39;
         float cross5=min(abs(z5-153.2),min(abs(z5-497.81),abs(z5+363.)));
         az=min(az,cross5);
         float axial=step(14.,az)*(1.-smoothstep(.072-aa,.072+aa,d));
         float dash=step(14.,az)*step(mod(z5+3.,8.4),3.45)*(1.-smoothstep(.077-aa,.077+aa,abs(d-3.46)));
         float bars=step(8.42,az)*step(az,11.35)*step(d,6.41)*(1.-smoothstep(.205-aa,.205+aa,abs(mod(dx+.365,.73)-.365)));
         float stop5=step(abs(az-13.14),.17)*step(0.,-dx*(z5>330.?z5-497.81:z5>75.?z5-153.2:z5< -333.?z5+363.:z5))*step(d,6.49);
         pave=mix(pave,vec3(.89,.52,.084),axial*.89);
         pave=mix(pave,vec3(.72,.765,.78),max(max(dash,bars),stop5)*(.75+.24*grit5));
         float churn5=flakes(vec2(dx*5.,z5*.76))*.42+flakes(vec2(dx*2.1,z5*.26))*.58;
         // Turning traffic breaks longitudinal ruts into short slushy patches.
         float junction=1.-smoothstep(6.,15.,az);
         churn5=mix(churn5,.63*flakes(streetP.xz*1.21)+.37*flakes(streetP.xz*4.7),.86*junction);
         float powder5=smoothstep(.52,.74,churn5+.29*salt-.16*track)*(1.-.66*junction);
         pave=mix(pave,vec3(.69,.724,.765),powder5*(.13+.11*storm+.59*salt));
         float road5=(1.-smoothstep(6.92,7.12,d))*(1.-smoothstep(563.,616.,z5));
         diffuseColor.rgb=mix(diffuseColor.rgb,pave,road5);
         roughnessFactor=mix(roughnessFactor,.45+.31*salt-.154*track,road5);
       }
       #include <metalnessmap_fragment>`);
   };
 }
 return tex;
}

function roomLights(root,lights){
 const lit=batch(root),uv=[];
 lights.forEach((p,i)=>{
   const station=p[0][0]>291.9&&p[0][0]<291.94;
   const s=(1+Math.sin(i*125.34))*.5, v=station?.84+.18*s:.17+1.46*s*s;
   const k=station?0xffc582:[0xffc177,0xffdeb0,0xff995c,0xd8ebff,0xffdda5,0xfdd493,0xfde7b8][(i*13)%7];
   lit.face(p,k,[v*.49,v*.62,v*1.31,v*1.5]);
   for(const [x,y] of [[0,0],[1,0],[1,1],[0,1]])uv.push(x,y,station?-1:s);
 });
 const mesh=lit.finish();mesh.castShadow=false;
 mesh.geometry.setAttribute('room',new T.Float32BufferAttribute(uv,3));
 mesh.material=new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:T.DoubleSide});
 mesh.material.onBeforeCompile=s=>{
   s.vertexShader='attribute vec3 room;varying vec3 pane;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npane=room;');
   s.fragmentShader='varying vec3 pane;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
     float x=pane.x,y=pane.y,k=pane.z;
     if(k<0.){
       vec2 bulb=fract(vec2(x*3.,y*4.))-.5;
       float fall=dot(bulb,bulb*vec2(1.,1.82));
       diffuseColor.rgb*=.062+3.15*exp(-35.*fall)+.47*exp(-5.*fall);
     }
     float folds=.38+.18*sin(x*75.);
     float open=step(.05+k*.21,x)*step(x,.82+k*.12)*step(y,.84+k*.15);
     float furniture=step(y,.15+.087*sin(k*775.))*step(x,.47+.11*sin(k*17.));
     if(k>=0.)diffuseColor.rgb*=mix(.79,mix(folds,1.-.73*furniture,open),1.-smoothstep(.022,.18,fwidth(x)));`);
 };
 return mesh;
}

// Each plume is a short history of emissions in district space. Puffs stay
// behind a moving car and disperse upwards in the same crosswind at idle.
function winterTraffic(root,vehicles,night,heads,incline){
  const N=16,geo=new T.BufferGeometry(),points=new Float32Array(vehicles.length*N*3),ages=new Float32Array(vehicles.length*N);
  geo.setAttribute('position',new T.BufferAttribute(points,3));geo.setAttribute('age',new T.BufferAttribute(ages,1));
  const vapor=new T.PointsMaterial({transparent:true,depthWrite:false,size:1.16,opacity:.21});
  vapor.onBeforeCompile=s=>{
    s.vertexShader='attribute float age; varying float puff;\n'+s.vertexShader.replace('#include <logdepthbuf_vertex>',`
        puff=age;gl_PointSize=clamp(gl_PointSize*projectionMatrix[1][1]*(.14+age*1.27),1.,145.);
        #include <logdepthbuf_vertex>`);
    s.fragmentShader='varying float puff;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
       vec2 p=gl_PointCoord-.5;p.y+=.034*sin(p.x*14.+7.*puff);
       float curl=.77+.23*sin(28.*p.y+sin(18.*p.x+puff*4.));
       diffuseColor.a*=exp(-dot(p,p)*17.)*curl*(1.-smoothstep(.43,1.,puff))*smoothstep(0.,.085,puff);`);
  };
  const cloud=new T.Points(geo,vapor);cloud.frustumCulled=false;root.add(cloud);
  const history=vehicles.map(()=>Array.from({length:N},()=>({time:-1e6,p:new V(),dir:new V()})));
  const forward=new V(),lamp=new V(),tail=new V(),day=new T.Color(0xcbd5df),late=new T.Color(0x8895ac);
  let last=-Infinity,head=0;
  return t=>{
    const emit=t-last>=.092||t<last;
    const dusk=ss(night.value,.12,.84);
    vapor.color.lerpColors(day,late,dusk);
    vehicles.forEach((c,i)=>{
      const state=c.userData,trail=history[i];
      forward.set(1,0,0).applyQuaternion(c.quaternion);
      lamp.set(state.nose,.746,0).applyQuaternion(c.quaternion).add(c.position);
      const l=Math.hypot(forward.x,forward.z);
      heads.value[i].set(lamp.x,lamp.z,forward.x/l,forward.z/l);
      incline.value[i].set(lamp.y,forward.y/l,state.spread,state.coverage.value);
      for(const bulb of state.lenses)bulb.material.color.setRGB(1.6+9*dusk,1.16+8*dusk,.72+6.5*dusk);
      tail.set(-state.nose-.077,.32,-.446).applyQuaternion(c.quaternion).add(c.position);
      if(emit){
        if(t<last||tail.distanceToSquared(trail[(head+N-1)%N].p)>180)for(const puff of trail)puff.time=-1e6;
        const puff=trail[head];puff.time=t;puff.p.copy(tail);puff.dir.copy(forward);
      }
      trail.forEach(({time,p,dir},j)=>{
        const age=clamp((t-time)/1.48,0,1),idx=i*N+j;
        ages[idx]=lerp(1,age,state.coverage.value);
        const rear=1.57*(1-Math.exp(-age*2.3));
        points[idx*3]=p.x-dir.x*rear+.18*Math.sin(age*5+time*8)*age;
        points[idx*3+1]=p.y-dir.y*rear+age*(.66+.142*Math.cos(time*16));
        points[idx*3+2]=p.z-dir.z*rear+age*(.42+.19*Math.sin(time*9+i));
      });
    });
    if(emit){head=(head+1)%N;last=t;}
    geo.attributes.age.needsUpdate=geo.attributes.position.needsUpdate=true;
  };
}
