import {busService} from './otaru_bus.js?v=54';
import {stationYard} from './otaru_yard.js?v=34';
import {makeSkiers} from './otaru_skiers.js?v=21';
import {pairLifts,SupportedRope,trestle} from './otaru_lifts.js?v=47';
import {homes} from './otaru_homes.js?v=31';
import {makeExchange} from './otaru_boarding.js?v=34';
import {loadWinter,snowField,winterForest} from './otaru_winter.js?v=20';
import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
const V=T.Vector3,$=id=>document.getElementById(id);
const up=new V(0,1,0),smooth=T.MathUtils.smoothstep;
// 300 s moving, 60 s at each terminal: operator's busy-day six-minute headway.
// Acceleration time is authored, not an operator-published maximum speed.
export function run(seconds) {
  const phase=((seconds%720)+720)%720, back=phase>=360;
  const t=Math.min(300,phase%360), ramp=16, speed=735/(300-ramp);
  let d=t<ramp?speed*t*t/(2*ramp):t>300-ramp?735-speed*(300-t)**2/(2*ramp):speed*(t-ramp/2);
  return {elapsed:phase%360,d:back?735-d:d, speed:3.6*speed*Math.min(1,t/ramp,(300-t)/ramp),back,stop:t===300?Math.ceil(360-phase%360):0};
}
function texture(w,h,paint){
  const c=document.createElement("canvas");c.width=w;c.height=h;paint(c.getContext("2d"));
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;return map;
}
function winterLight(){
  const map=texture(1024,512,g=>{
    const grad=g.createLinearGradient(0,0,0,512);
    for(const [t,c] of [[0,"#577ea8"],[.36,"#bbdafa"],[.48,"#fff9e9"],[.54,"#9eabc6"],[.64,"#eef4ff"],[1,"#8797ad"]])grad.addColorStop(t,c);
    g.fillStyle=grad;g.fillRect(0,0,1024,512);
    for(let x=0;x<1024;x++){
      let n=Math.sin(x*741)*.5+.5,y=224+17*Math.sin(x*.0184)+9*Math.sin(x*.037)-n*12;
      g.fillStyle=n>.3?"#344658":"#60768b";g.fillRect(x,y,1,307-y+17*Math.sin(.057*x)+n*10);
    }
  });
  map.mapping=T.EquirectangularReflectionMapping;return map;
}
function plaque(parent,text,w,h,x,y,z,rot,col,inverse=false,flip=false){
  const map=texture(1024,256,g=>{
    g.font='900 180px Arial, "Noto Sans SC", sans-serif';
    const b=g.measureText(text),H=b.actualBoundingBoxAscent+b.actualBoundingBoxDescent;
    g.save();g.scale(1012/b.width,246/H);g.fillStyle=inverse?'#f8f6ed':col;
    g.fillText(text,2,b.actualBoundingBoxAscent+3);g.restore();
    if(inverse){g.globalCompositeOperation='source-atop';g.fillStyle=col;g.fillRect(0,128,1024,128);}
  });
  const m=new T.MeshStandardMaterial({map,alphaTest:.26,roughness:.38,emissive:0xffffff,emissiveMap:map,emissiveIntensity:.12});
  if(inverse){
    // Preserve the factory lettering over the sliding leaf as it moves.
    const key=z>0?'plus':'minus';parent.userData[key]=[];
    for(const [lo,hi] of [[-w/2,-.54],[-.54,.54],[.54,w/2]]){
      const g=new T.PlaneGeometry(hi-lo,h),uv=g.attributes.uv;
      for(let j=0;j<uv.count;j++)uv.setX(j,.5+(lo+uv.getX(j)*(hi-lo))/w);
      const part=new T.Mesh(g,m);part.position.set(x+Math.cos(rot)*(lo+hi)/2,y,z);part.rotation.y=rot;
      parent.add(part);if(lo<0&&hi>0)parent.userData[key].push(part);
    }
    return;
  }
  const label=new T.Mesh(new T.PlaneGeometry(w,h),m);
  label.position.set(x,y,z);label.rotation.y=rot;if(flip)label.scale.x=-1;parent.add(label);
}
export async function makeTengu({scene,geo,loader,terrainAt,registerColliders,state,city,trees,night,mountDay,renderer,fill}){
  const load=new T.TextureLoader();
  const [asset,ground,finish,winter,land,mogamiData]=await Promise.all([loader.loadAsync('./otaru_tengu.glb?v=55'),...['ground','finish'].map(n=>load.loadAsync('./tex/tengu_'+n+'.png?v=19')),loadWinter(loader),fetch('./otaru_slopes.json?v=19').then(r=>r.json()),fetch('./otaru_mogami.json?v=53').then(r=>r.json())]);
  land.mogami=mogamiData;
  const root=new T.Group();scene.add(root);
  const env=winterLight();finish.wrapS=finish.wrapT=T.RepeatWrapping;
  const effects=[];
  function assembly(prefix,blue=false){
    const group=new T.Group();
    asset.scene.traverse(o=>{
      if(!o.isMesh||!o.name.startsWith(prefix+'_'))return;
      const mesh=o.clone(),m=o.material.clone(),k=m.name==='Snowbank'?'Powder':m.name;
      m.envMap=env;
      if(k==='Enamel'){m.color.setHex(0xa71e33);m.roughness=.26;}
      if(k==='Basalt')m.color.setHex(0xa09c92);
      m.userData.coachWindow=prefix==='Coach'&&k==='Glaze';
      m.customProgramCacheKey=()=>m.name;
      if(m.name==='Snowbank'){
        // Bake crevice shading into vertex colour in the closed bank mesh.
        const g=mesh.geometry,P=g.attributes.position,I=g.index.array;
        const sum=new Float32Array(P.count),cnt=new Uint16Array(P.count),rgb=[];
        for(let j=0;j<I.length;j++){
          const a=I[j],b=I[j%3===2?j-2:j+1];
          const d=Math.hypot(P.getX(b)-P.getX(a),P.getZ(b)-P.getZ(a));
          if(d>.30||d<.01)continue;
          sum[a]+=(P.getY(b)-P.getY(a))/d;cnt[a]++;
        }
        for(let i=0;i<P.count;i++){
          const ao=Math.min(.335,Math.max(0,sum[i]/Math.max(1,cnt[i]))*1.87);
          rgb.push(1-ao,1-ao*.86,1-ao*.58);
        }
        g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));m.vertexColors=true;
      }
      if(k==='Pane'){m.transparent=true;m.opacity=.68;m.depthWrite=false;m.side=T.FrontSide;m.metalness=.93;m.roughness=.064;}
      if(blue&&k==='Enamel')m.color.setHex(0x134482);
      if(['Zinc','Chrome','Enamel','Pane','Basalt','Tile','Powder','Deck','Aggregate','Warning'].includes(k)){
        // Object-space finish follows the moving cabin without UV stretching.
        m.onBeforeCompile=s=>{
          if(k==='Deck')s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          vec2 grid=localP.xz/vec2(.62,.45);
          grid.x+=.5*floor(grid.y);
          float variation=fract(sin(dot(floor(grid),vec2(6.13,21.4)))*262.);
          vec2 tile=abs(fract(grid)-.5);
          float joint=smoothstep(.473,.5,max(tile.x,tile.y));
          float spill=exp(-abs(localP.x+4.4)*.72);
          diffuseColor.rgb*=mix(.93,1.17,variation)-.43*joint;
          diffuseColor.rgb*=mix(vec3(1.),vec3(1.08,.79,.57),spill*.56);`);
          if(k==='Warning')s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          vec2 dotP=fract(localP.xz/.059)-.5;
          diffuseColor.rgb*=1.+(.11-dotP.x*.75-dotP.y*.68)*(1.-smoothstep(.18,.32,length(dotP)));`);
          if(k==='Aggregate')s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          vec2 joint=abs(fract(vec2(localP.x+localP.z,localP.y)/vec2(1.8,.55))-.5);
          diffuseColor.rgb*=1.-.24*smoothstep(.486,.5,max(joint.x,joint.y));`);
          if(k==='Basalt')s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          vec2 bricks=vec2(localP.x+localP.z,localP.y)/vec2(1.45,.51);
          bricks.x+=floor(bricks.y)*.5;
          vec2 seam=abs(fract(bricks)-.5);float edge=smoothstep(.45,.50,max(seam.x,seam.y));
          diffuseColor.rgb*=.76+.14*fract(sin(dot(floor(bricks),vec2(7.13,19.33)))*115.)-.18*edge;`);
          if(k==='Pane')s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
          vec2 wp=vec2(localP.x+localP.z,localP.y);
          normal=normalize(normal+vec3(.004*sin(wp.y*13.),.008*sin(wp.x*11.+wp.y*9.)+.006*sin(wp.y*26.),0.));`);
          s.uniforms.finish={value:finish};
          s.vertexShader='varying vec3 localP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n localP=position;');
          s.fragmentShader='varying vec3 localP; uniform sampler2D finish;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',
          '#include <roughnessmap_fragment>\nvec2 q=localP.xy+localP.z*vec2(.87,.53); float pat=texture2D(finish,q*.48).r-.72; roughnessFactor=clamp(roughnessFactor+pat*.42,.052,1.); diffuseColor.rgb*=1.+pat*.54;');
        };
      }
      effects.push([m,k]);mesh.material=m;
      if(prefix==='Car'&&['Chrome','Iron','Zinc','Powder'].includes(k)){
        // Move the yoke outboard of the carrier shoes, as on a reversible tram.
        const g=o.geometry.clone(),vs=g.getAttribute('position');
        for(let j=0;j<vs.count;j++)vs.setZ(j,vs.getZ(j)+(blue?-1:1)*.39*smooth(vs.getY(j),3.7,5.72));
        mesh.geometry=g;
      }mesh.castShadow=k!=='Pane';mesh.receiveShadow=prefix==='Base'||prefix==='Summit';group.add(mesh);
    });
    return group;
  }
  const cars=[assembly('Car'),assembly('Car',true)],trucks=[assembly('Truck'),assembly('Truck')];
  const [a,b]=geo.ropeway,D=new V(b[0]-a[0],0,a[1]-b[1]);
  const L=D.length()+6;D.normalize();const N=new V(-D.z,0,D.x),angle=Math.atan2(-D.z,D.x);
  const start=new V(a[0],481,-a[1]);
  const vector=(x,y,z)=>D.clone().multiplyScalar(x).addScaledVector(N,z).setY(y);
  // Fit the sag to the official inclined length, keeping the OSM axis.
  const spline=sag=>new SupportedRope(start,start.clone().add(vector(L*.5,-135.5-2*sag,0)),start.clone().add(vector(L,-271,0)));
  let lo=0,hi=50;
  for(let i=0;i<25;i++){const mid=(hi+lo)/2;if(spline(mid).getLength()<735)lo=mid;else hi=mid;}
  const path=spline(lo);
  function point(d,index){return path.getPointAt(T.MathUtils.clamp(d/735,0,1)).addScaledVector(N,index?-3.32:3.32);}
  const steel=new T.MeshStandardMaterial({color:0x323943,roughness:.62,metalness:.33});
  function collider(g,x1,x2,z1,z2,height){
    const p=[[x1,z1],[x1,z2],[x2,z2],[x2,z1]].map(([x,z])=>{const q=g.localToWorld(new V(x,0,z));return[q.x,-q.z]});
    registerColliders([{p,top:g.position.y+height}]);
  }
  trestle(path,angle,terrainAt,scene,collider);
  const stations=[];
  for(const i of [0,1]){
    const car=cars[i],truck=trucks[i];
    const pivot=new T.Mesh(new T.CylinderGeometry(.106,.106,.54,16),steel);
    pivot.rotation.x=Math.PI/2;pivot.position.set(0,6.56,i?-.195:.195);car.add(pivot);
    root.add(car);car.add(truck);car.rotation.y=angle;
    for(const side of [-1,1]){
      plaque(car,i?'TENGU':'OTARU',4.06,.846,0,.57,side*1.218,side>0?0:Math.PI,i?'#12417f':'#bc2138',true);
      plaque(car,i?'02':'01',.22,.14,side*2.512,.825,0,side*Math.PI/2,'#fff9e7');
    }
    // Main carrying rope and a finer haul line. Keep the return on the far lane.
    for(const [height,r] of [[6.48,.028],[6.21,.016]]){
      const curve=path.clone();
      for(const v of [curve.v0,curve.v1,curve.v2])v.addScaledVector(N,i?-3.32:3.32).addScaledVector(up,height);
      root.add(new T.Mesh(new T.TubeGeometry(curve,160,r,6),steel));
    }
    const st=assembly(i?'Base':'Summit');st.position.copy(path.getPoint(i));st.rotation.y=angle;st.scale.x=i?-1:1;root.add(st);stations.push(st);
    const entrance=i?-8:-10;
    if(i){
      collider(st,-26.6,.6,19.9,28.1,-9.6);
    }
    plaque(st,'小樽天狗山ロープウエイ',7.55,.42,-13,entrance+3.95,12.564,0,'#182331',false,!!i);
    plaque(st,i?'山麓駅   BASE STATION':'山頂駅   SUMMIT STATION',9,.65,-13,3.82,8.10,0,'#213644',false,!!i);
    plaque(st,i?'SKI RENTAL':'TENGUU CAFE',7.5,.48,4.08,5.56,-13,Math.PI/2,'#35271c',false,!!i);
    collider(st,-23,-1.1,-8.6,8.6,i?9.3:12);
    collider(st,-23,4.8,-19,-5.6,8.6);
    collider(st,-18,-8,8,12.8,entrance+5.2);
    collider(st,-4,3.55,-5.8,5.8,9.22);
  }
  const updateForest=decorateValley({scene,city,ground,finish,winter,land,terrainAt,trees,night,mountDay,registerColliders,vector,path,plaque});
  const yard=stationYard(scene,stations[1],scene.getObjectByName('Mogami street').userData.parking,plaque);
  const summit=stationYard(scene,stations[0],[],plaque,true);
  const st=stations[1],motor=assembly('Motor');st.add(motor);
  // Gradient sky and distant ridge reflections on cold automotive glass.
  function reflect(o,isBus=false){
    if(!o.isMesh||o.material.name!=='Glaze')return;
    const m=o.material;m.roughness=.145;m.customProgramCacheKey=()=>'motor glass'+isBus;
    m.onBeforeCompile=s=>{
      s.uniforms.nightTone=night;
      s.vertexShader='varying vec3 autoP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nautoP=position;');
      s.fragmentShader='varying vec3 autoP;uniform float nightTone;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        bool bus=${isBus?'true':'false'};
        float h=(autoP.y+(bus?-1.47:8.7))/(bus?1.09:.56);
        float k=(autoP.x+autoP.z)*.87;
        float line=.42+.07*sin(k*2.)+.035*sin(k*6.)+.013*sin(k*16.);
        vec3 sky=mix(vec3(.023,.049,.076),vec3(.129,.199,.288),smoothstep(line-.015,line+.07,h));
        totalEmissiveRadiance+=sky*(.84+.14*sin(k*2.7))*(1.-nightTone*.94);
      `);
    };
  }
  motor.traverse(o=>reflect(o));
  // A small contact shadow stays beneath the vehicles outside the shadow frustum.
  const occlusion=texture(96,96,g=>{
    const a=g.createRadialGradient(48,48,7,48,48,47);
    a.addColorStop(0,'#24354cdd');a.addColorStop(.63,'#34476592');a.addColorStop(1,'#36476100');
    g.fillStyle=a;g.fillRect(0,0,96,96);
  });
  const soft=new T.MeshBasicMaterial({map:occlusion,transparent:true,depthWrite:false,side:T.DoubleSide});
  for(const [x,z,a,b] of [[-24.25,23,2.78,5.7],[-21.95,23,2.72,5.84],[-17.35,23,2.76,5.14]]){
    const shadow=new T.Mesh(new T.PlaneGeometry(a,b).rotateX(-Math.PI/2),soft);
    shadow.position.set(x,-9.633,z);st.add(shadow);
  }
  plaque(stations[0],'TENGUU CAFE   •   屋上展望台',6.46,.43,-18.928,-6.65,17.06,Math.PI/2,'#38485a');
  const bus=busService({night,scene,st,yard,build:assembly,plaque,soft,reflect,collider});
  collider(st,-25.2,-16.3,20.5,25.5,-7.36);
  collider(stations[0],-32.1,-15,-32.1,-16.5,7.2);
  collider(stations[0],-25.22,-18.42,7.5,23.4,3.14);
  const skiers=makeSkiers(scene);
  const lifts=pairLifts(scene,land,terrainAt,night,fill);
  const exchange=makeExchange({cars,stations,assembly,plaque});
  const query=new URLSearchParams(location.search);
  let vergeView=query.get('verge');
  const initial=query.get('car')==='tengu'?1:0;
  let time=initial?404:44,rate=1,paused=false,selected=initial,view='ride',detail=false,prev=performance.now(),sample,lastMood;
  const still=query.get('still')==='1';
  if(query.get('scene')==='arrival'){
    // Match the 715 m review shot, or allow a longer run-in if already playing.
    time=(initial?360:0)+(still?300-Math.sqrt(20*32*284/735):245);
    paused=still;
  }else if(still&&query.get('scene')==='vista'){
    time=(initial?360:0)+8+96*284/735;paused=true;
  }
  if(query.get('motion')==='1'&&query.get('scene')==='arrival'){
    time=(initial?360:0)+282;paused=false;
  }
  if(query.get('scene')==='summit'){time=680;view='top';detail=true;}
  if(query.get('scene')==='tour'){view='tour';time=724;}
  if(query.get('scene')==='lookout'){time=706;view='lookout';}
  if(query.get('scene')==='village')time=bus.epoch+24;
  if(query.get('scene')==='bus'){time=bus.epoch+19;view='bus';}
  if(query.get('scene')==='yard'){time=281;view='yard';}
  if(query.get('scene')==='gate'){time=281;view='base';detail=true;}
  if(query.get('scene')==='boarding')time=initial?660:300;
  if(['studio','slope','village','lift','vista','ski'].includes(query.get('scene')))view=query.get('scene');
  // Start ordinary mountain views during the shared outdoor visit.
  // A whole rotation preserves cable distance, bus phase and gate timing.
  if(time<360)time+=720;
  if(query.get('scene')==='foot'){time=723;view='foot';}
  function photoPose(){
    const loc=(x,h,z)=>{const p=stations[0].localToWorld(new V(x,0,z));p.y=summit.level(p.x,p.z)+h;return p;};
    return [loc(-10.81,2.52,25.56),loc(.44,1.13,27.98),14.63];
  }
  // Edited sightseeing reel. Seek the actual shared simulation, so car
  // gates, people and exterior events agree in both normal and reel views.
  const cuts=[[722,732,'foot'],[997,1009,'enter'],[1056,1072,'platform'],[1184,1189,'up'],[1189,1194,'window'],
    [1384,1395,'platform'],[1414,1426,'terrace'],[1427,1440,'photo'],[1776,1791,'platform'],
    [1931,1936,'down'],[1936,1941,'window'],[2105,2115,'platform'],[2147,2157,'enter']];
  const reelLength=cuts.reduce((n,[a,b])=>n+b-a,0);
  let lastWindow=false;let reel=0,shot='foot';
  function reelTime(){
    let t=reel;
    for(const [a,b,name] of cuts){
      if(t<b-a){
        time=a+t;shot=name;selected=time>=1600?1:0;return;
      }
      t-=b-a;
    }
  }
  function seekTour(t){
    reel=T.MathUtils.euclideanModulo(t,reelLength);view='tour';
    prev=performance.now();tick(prev);status();
  }
  function footPose(){
    const loc=(x,h,z)=>{const v=stations[1].localToWorld(new V(x,0,z));return v.setY(200.34+h);};
    return [loc(-8.36,3.06,35.3),loc(-12.43,1.12,24.36),17.5];
  }
  function pose(){
    if(view==='tour'){
      if(shot==='window'){
        const p=cars[selected].position;
        return [p.clone().add(vector(0,1.26,selected?11.85:-11.85)),p.clone().addScaledVector(up,1.367),14.42];
      }
      if(shot==='foot')return footPose();
      if(shot==='photo')return photoPose();
      if(shot==='enter'){
        const s=stations[1];return [s.localToWorld(new V(-6,-4.6,29)),s.localToWorld(new V(-13,-7.65,17)),32];
      }
      if(shot==='terrace'){
        const p=summit.positions[0].clone().lerp(summit.positions[3],.46);
        const u=smooth(time,1414,1426);
        return [p.clone().add(vector(8,6.5-2*u,9.5-3*u)),p.setY(p.y+.86),26];
      }
      if(shot==='platform'){
        const s=stations[(selected+Number(!sample.back))%2];
        const sign=selected?-1:1;
        return [s.localToWorld(new V(10,4.34,-sign*1.31)),s.localToWorld(new V(-.98,1.02,sign*.92)),25];
      }
    }
    if(view==='ski'){
      skiers.update(time,true);
      return [skiers.pose[0].clone(),skiers.pose[1].clone(),skiers.pose[2]];
    }
    if(view==='bus'){
      bus.update(time,true);
      return [bus.pose[0].clone(),bus.pose[1].clone(),bus.pose[2]];
    }
    if(view==='foot')return footPose();
    if(view==='lookout')return photoPose();
    if(view==='yard')return [new V(-2184,206.9,2206.22),new V(-2192.11,202.43,2195.33),34];
    if(view==='lift')return lifts.pose.map(v=>v.clone?v.clone():v);
    if(view==='slope')return [new V(-2326,417,2690),new V(-2293,327,2548),45];
    if(view==='studio')return [new V(-2135,196,2139),new V(-2139,192,2122),39];
    if(view==='village'&&vergeView==='high')return [new V(-2137,312,2130),new V(-2021,172,2064),31];
    if(view==='village'&&vergeView==='near')return [new V(-2052,181,2080),new V(-2024,179.2,2064),30];
    if(view==='village')return [new V(-2211,209,2147),new V(-2217,198.9,2123),44];
    if(view!=='ride'&&view!=='vista'&&view!=='tour'){
      const i=view==='top'?0:1,st=stations[i];
      if(detail&&!i&&query.get('join')==='1')return [st.localToWorld(new V(29,27,53)),st.localToWorld(new V(-10,-2,4)),36];
      if(detail&&i)return [st.localToWorld(new V(-5.75,-4.6,25.5)),st.localToWorld(new V(-13,-6.74,15.18)),34];
      if(detail){
        return [st.localToWorld(new V(-4,i?-5.5:-7,25)),st.localToWorld(new V(-13,i?-5.6:-7.6,11)),36];
      }
      return [st.localToWorld(new V(18,8,33)),st.localToWorld(new V(-8,-.6,0)),44];
    }
    const p=cars[selected].position,dist=selected?735-sample.d:sample.d;
    const upper=1-smooth(dist,4,48),lower=1-smooth(735-dist,4,48);
    const offset=vector(-9+(selected?29:22)*upper-(selected?11:6)*lower,5.32+(selected?-1:0)*(upper+lower),12.4+(selected?-7:4)*(upper+lower));
    // Lift and widen over the passing loop to keep both cars visible.
    // Three-quarter view from uphill. Lift above the roof to include the ski run.
    const open=1-upper-lower;
    offset.addScaledVector(vector(-1.25,1.60,-.76),open);
    const meet=1-smooth(Math.abs(dist-367.5),5,36);
    offset.addScaledVector(vector(-10,3,4),meet);
    const focus=p.clone().addScaledVector(up,3.35).addScaledVector(N,(selected?1:-1)*3.32*meet);
    // Bring the camera around the end of the car while clear of the canopy.
    const docking=1-smooth(Math.min(dist,735-dist),1,14);
    const end=dist<367.5?1:-1,sign=selected?1:-1;
    offset.lerp(vector(end*8.35,end===1?3.1:4.55,sign*(end===1?6.1:9.14)),docking);
    focus.lerp(p.clone().add(vector(-end*.66,1.7,sign*2.13)),docking);
    if(view==='vista'){
      const wide=smooth(dist,29,63)*(1-smooth(dist,686,720));
      offset.lerp(vector(-45,23,17),wide);
      focus.lerp(p.clone().add(vector(0,12,6)),wide);
    }
    return [p.clone().add(offset),focus,40];
  }
  const preview=query.get('motion')==='1';let previewIntro=preview;
  function tick(now){
    if(previewIntro){
      prev=now;
      if(window.otaruViewer?.ready&&!window.otaruViewer.isTransitioning())previewIntro=false;
    }
    const dt=paused?0:Math.min(preview?250:Infinity,Math.max(0,now-prev))*.001*rate;
    if(view==='tour'){reel=(reel+dt)%reelLength;reelTime();}
    else time+=dt;
    bus.update(time,state.preset==='otaru_ropeway');
    yard.update(time,state.preset==='otaru_ropeway',bus.diag.gate);summit.update(time,state.preset==='otaru_ropeway');
    prev=now;sample=run(time);exchange.tick(sample,time);skiers.update(time,state.preset==='otaru_ropeway'&&(state.tod!=='night'||fill.value===1||view==='ski'));lifts.update(time,state.preset==='otaru_ropeway');
    for(const i of [0,1]){
      const d=i?735-sample.d:sample.d;
      cars[i].position.copy(point(d,i));
      const theta=Math.asin(path.getTangentAt(d/735).y);
      trucks[i].rotation.z=theta;trucks[i].position.set(-.186*Math.sin(theta),6.48+.186*Math.cos(theta),0);
    }
    const windowShot=view==='tour'&&shot==='window';
    if(lastWindow!==windowShot){
      for(const [m,k] of effects)if(k==='Pane')m.opacity=windowShot?.22:.68;
      lastWindow=windowShot;
    }
    if(lastMood!==state.tod){
      lastMood=state.tod;
      for(const [m,k] of effects){
        m.envMapIntensity=(k==='Pane'?.94:k==='Enamel'?.29:.59)*(1-(k==='Enamel'?.51:.71)*night.value);
        if(k==='Amber'||k==='Glaze'||k==='Pane'){m.emissive.setHex(0xffb060);m.emissiveIntensity=night.value**2*(k==='Amber'?1.7:k==='Pane'?.39:m.userData.coachWindow?.017:.22);}
      }
    }
  }
  function status(){
    const en=state.lang==='en',asc=Boolean(sample.back)!==Boolean(selected),d=selected?735-sample.d:sample.d;
    const phases={opening:['开门','Opening'],alighting:['下车','Alighting'],boarding:['上车','Boarding'],closing:['关门','Closing']};
    const dir=sample.stop?phases[exchange.diagnostics.step][+en]+' '+sample.stop+'s':asc?(en?'Ascent':'上山'):(en?'Descent':'下山');
    $('ride-read').textContent=[dir,(paused?0:sample.speed).toFixed(1)+' km/h',Math.round(d)+' / 735 m'].join(' · ');
    if(view==='lift')$('ride-read').textContent=en?'Panorama · two-seat lift':'全景双人吊椅 · 循环运行';
    if(view==='tour'){
      const text={window:['车窗','On board'],foot:['山麓合影','Base photo'],enter:['站门','Entrance'],platform:['月台','Platform'],up:['上山','Up'],down:['下山','Down'],terrace:['山顶冬装组','Summit pair'],photo:['冬装组合影','Lookout']};
      $('ride-read').textContent=(en?'Tour edit · ':'往返剪辑 · ')+text[shot][+en];
    }
    if(view==='foot')$('ride-read').textContent=en?'Base · Photo spot':'山麓 · 站前合影';
    if(view==='lookout')$('ride-read').textContent=en?'Summit · Photo stop':'山顶 · 观景合影';
    if(view==='bus')$('ride-read').textContent=(en?'Route 9 · '+bus.diag.en:'中央巴士 ⑨ · '+bus.diag.zh)+' · '+Math.floor(bus.diag.t)+' s';
    if(view==='yard')$('ride-read').textContent=en?'Base station · Ski visitors':'山麓停车场 · 背板游客';
    if(view==='ski')$('ride-read').textContent=en?'Carving · 8 skiers':'雪道跟拍 · 8 位滑雪者';
    $('ride-range').disabled=view==='lift'||view==='ski';
    $('ride-range').max=view==='tour'?reelLength-.1:view==='bus'?bus.period-.1:735;
    $('ride-range').value=view==='tour'?reel:view==='bus'?bus.diag.t:d;
    $('ride-platform').classList.toggle('active',sample.stop>0&&(view==='ride'||view==='vista'));
    $('ride-read').title=en?'Simulated speed · distance from summit':'模拟时速 · 距山顶站';
    document.querySelector('[data-ride=base]').title=en?'Station · Entrance · Base photo':'切换站房、入口与站前合影';
    document.querySelector('[data-ride=top]').title=en?'Station · Entrance · Lookout':'切换站房、入口与观景合影';
    document.querySelector('[data-ride=village]').title=en?'Street corner · Glass studio':'切换街角与玻璃工坊';
    $('ride-pause').textContent=paused?'▶':'Ⅱ';$('ride-pause').title=paused?(en?'Play':'播放'):(en?'Pause':'暂停');
    $('ride-rate').textContent=rate+'×';
    document.querySelectorAll('[data-ride]').forEach(b=>b.classList.toggle('active',b.dataset.ride===(view==='ride'?String(selected):view==='foot'?'base':view==='lookout'?'top':view==='studio'?'village':view)));
  }
  function seek(d){
    // Invert the distance ramp. Resume inward from either station.
    const wanted=selected?735-d:d;
    let l=0,h=300;
    for(let i=0;i<30;i++){const x=(h+l)/2;if(run(x).d<wanted)l=x;else h=x;}
    time=Math.floor(time/720)*720+(wanted===735?360:wanted===0?0:sample.back?660-l:l);prev=performance.now();tick(prev);status();
  }
  function seekBus(t){
    view='bus';time=bus.epoch+t;prev=performance.now();tick(prev);status();
  }
  function startExchange(base,offset=0){
    time=Math.floor(time/720)*720+(Boolean(base)!==Boolean(selected)?300:660)+offset;
    view='ride';detail=false;prev=performance.now();tick(prev);status();
  }
  tick(prev);
  return {vergeLights:mogamiData.lights,seekTour,cuts,footPose,photoPose,bus,seekBus,yard,summit,skiers,exchange,startExchange,updateForest,extraBuildings:land.houses.length+(land.steep?.length||0),tick,pose,status,seek,cars,trucks,path,point,stations,
    get paused(){return paused},get sample(){return sample},get selected(){return selected},get view(){return view},get cut(){return view==='tour'?shot:view==='bus'?bus.diag.camera:''},
    opening(){
      selected=0;view='ride';detail=false;vergeView=null;
      time=44;prev=performance.now();tick(prev);status();
    },
    bind(reframe){
      $('ride-platform').onclick=()=>{
        const base=['base','foot','village','studio','bus','yard'].includes(view)||((view==='ride'||view==='vista')&&((selected?735-sample.d:sample.d)>=367.5));
        startExchange(base);reframe(false);
      };
      $('ride-range').oninput=e=>{(view==='tour'?seekTour:view==='bus'?seekBus:seek)(+e.target.value);reframe(true)};
      $('ride-rate').onclick=()=>{rate=rate===1?10:1;status()};
      $('ride-pause').onclick=()=>{paused=!paused;status()};
      document.querySelectorAll('[data-ride]').forEach(b=>b.onclick=()=>{
        const id=b.dataset.ride;
        // Ordinary cuts change only the lens. Stay on the same simulation
        // clock even during the flight to the new camera position.
        const nextDetail=(id==='base'||id==='top')&&view===id&&!detail;
        if(id==='0'||id==='1'){selected=Number(id);view='ride';}
        else if(id==='base'&&view==='base'&&detail)view='foot';
        else if(id==='top'&&view==='top'&&detail)view='lookout';
        else if(id==='village'&&view==='village')view='studio';
        else if(id==='tour')seekTour(reel);
        else view=id;
        vergeView=null;detail=nextDetail;
        status();reframe(false);
      });
    }
  };
}

function decorateValley({scene,city,ground,finish,winter,land,terrainAt,trees,night,mountDay,registerColliders,vector,path,plaque}){
  const img=ground.image,c=document.createElement('canvas');c.width=c.height=img.width;
  const g=c.getContext('2d');g.drawImage(img,0,0);const pixels=g.getImageData(0,0,c.width,c.height).data;
  ground.anisotropy=8;
  const inside=(x,z)=>x>-4800&&x<-704&&z>704&&z<4800;
  const mask=(x,z)=>pixels[(Math.floor((z-704)/2)*c.width+Math.floor((x+4800)/2))*4]/255;
  let seed=827;
  const rand=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296};
  const wood=[];
  for(let i=trees.length-1;i>=0;i--){
    const [x,,z]=trees[i];if(inside(x,z)&&(mask(x,z)<.8||Math.hypot(x+2300,z-2550)<590))trees.splice(i,1);
  }
  for(let i=0;i<87500;i++){
    const a=rand()*Math.PI*2,r=2150*Math.pow(rand(),.82),x=-2300+r*Math.cos(a),z=2520+r*Math.sin(a);
    if(!inside(x,z)||mask(x,z)<.58+rand()*.39)continue;
    const p=[x,terrainAt(x,z)-.56,z,.68+rand()*.64,rand()*6.28];
    (rand()<.035?trees:wood).push(p);
  }
  snowField({scene,city,terrainAt,ground,finish,winter,wood,mountDay});
  const updateForest=winterForest(scene,winter,wood,night);
  const detail=homes(scene,land,night,terrainAt,registerColliders,plaque);
  // Merge static chairlift frames, suspended seats, ski nets and floodlights.
  const bins=new Map();
  function put(geo,col){if(!bins.has(col))bins.set(col,[]);bins.get(col).push(geo);}
  function rod(a,b,r,col){
    const axis=b.clone().sub(a);
    put(new T.CylinderGeometry(r,r,axis.length(),6).applyQuaternion(new T.Quaternion().setFromUnitVectors(up,axis.normalize())).translate(...a.clone().lerp(b,.5).toArray()),col);
  }
  const iron=0x465267,red=0xd54538;
  for(const side of [-1,1])for(const [start,end] of [[16,92],[215,263],[590,721]]){
    let prev;
    for(let d=start;d<end;d+=4){
      const p=path.getPointAt(d/735).add(vector(0,0,side*(23+3*Math.sin(d*.034))-31*smooth(d,35,150)*(1-smooth(d,530,676))));
      p.y=terrainAt(p.x,p.z)+1.65;
      rod(p.clone().addScaledVector(up,-2.6),p,.039,red);
      if(prev)for(let h=.14;h<1.24;h+=.17)rod(prev.clone().addScaledVector(up,-h),p.clone().addScaledVector(up,-h),.018,red);
      prev=p;
    }
  }
  for(const [color,geos] of bins){
    const mat=new T.MeshStandardMaterial({color,emissive:color===0xffedd5?0xffdd99:0});
    const mesh=new T.Mesh(mergeGeometries(geos),mat);scene.add(mesh);geos.forEach(g=>g.dispose());
  }
  return camera=>{
    detail.visible=Math.hypot(camera.position.x+2164,camera.position.z-2193)<1130;
    updateForest(camera);
  };
}
