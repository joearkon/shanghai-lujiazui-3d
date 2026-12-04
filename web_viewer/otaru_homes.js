import {mogami} from './otaru_mogami.js?v=31';
import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

// A framed two-leaf sash; separate reveals, lintel, pane, meeting rail and snow sill.
function sash(){
  const parts=[];
  function block(x,y,z,w,h,d,c){
    const g=new T.BoxGeometry(w,h,d).translate(x,y,z),col=new T.Color(c);
    const colors=new Float32Array(g.attributes.position.count*3);
    for(let i=0;i<colors.length;i+=3)col.toArray(colors,i);
    g.setAttribute('color',new T.BufferAttribute(colors,3));parts.push(g);
  }
  block(0,0,.046,1.13,1.12,.082,0x58545a);
  block(0,0,.09,1,1,.047,0x416c8f);
  for(const s of [-1,1])block(.515*s,0,.118,.031,1.036,.08,0xb5a99d);
  block(0,0,.132,.026,1,.052,0xd4ceba);
  block(0,.32,.129,1,.022,.04,0xc0c3bb);
  block(0,.52,.123,1.08,.044,.08,0xafb4b6);
  block(0,-.538,.132,1.16,.072,.27,0x66676b);
  block(0,-.481,.17,1.15,.054,.255,0xe7efff);
  return mergeGeometries(parts);
}
export function homes(scene,land,night,terrainAt,registerColliders,plaque){
  const dummy=new T.Object3D(),near=new T.Group();scene.add(near);
  const pieces=[],banks=[],windows=[],palette=[0x938886,0x776159,0x939ea1,0xc9b8a2,0xdacdb8,0x526775,0xbaaa96,0x886253,0xe4ddc5,0x47617b,0x777f79];
  function make(geo,mat,n,group=scene){const mesh=new T.InstancedMesh(geo,mat,n);group.add(mesh);return mesh;}
  const wall=new T.MeshStandardMaterial();
  wall.onBeforeCompile=s=>{
    s.uniforms.night=night;
    s.vertexShader='attribute float detailSite;varying vec3 facade;varying float closeSite;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    vec3 size=vec3(length(instanceMatrix[0]),length(instanceMatrix[1]),length(instanceMatrix[2]));
    bool side=abs(normal.x)>.5;
    facade=vec3(side?position.z:position.x, (.5-position.y)*size.y,side?size.z:size.x);
    closeSite=detailSite>.5?0.:500.+length(instanceMatrix[3].xz-vec2(-2164.,2193.));`);
    s.fragmentShader='varying vec3 facade;varying float closeSite;uniform float night;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    float detail=1.-smoothstep(.04,.14,fwidth(facade.y));
    diffuseColor.rgb*=(.69+.31*smoothstep(.08,.76,facade.y))*(1.-detail*.086*smoothstep(.80,.97,fract(facade.y/.235)));
    if(closeSite>=450.){
      vec2 cell=vec2((facade.x+.5)*max(1.,floor(facade.z/3.7)),facade.y/3.1);
      vec2 a=abs(fract(cell)-.5);
      float fw=clamp(length(fwidth(cell)),.015,.36);
      float pane=1.-smoothstep(.23-fw,.25+fw,max(a.x,a.y));
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.088,.14,.19),pane);
      float lit=step(.43,fract(sin(dot(floor(cell),vec2(63.,11.))+.04*floor(closeSite))*567.));
      totalEmissiveRadiance+=lit*pane*night*night*vec3(.95,.48,.14);
    }`);
  };
  // A long, narrow hillside footprint drops almost forty metres end to end.
  // Retain the outline and follow that grade instead of inventing apartment storeys.
  for(const {outline} of land.steep||[]){
    const poly=outline.map(([x,z])=>new T.Vector2(x,z)),wall=[],cap=[];
    const v=(i,h)=>[outline[i][0],terrainAt(...outline[i])+h,outline[i][1]];
    for(let i=0;i<poly.length;i++){
      const j=(i+1)%poly.length;
      wall.push(...v(i,-4),...v(j,3.2),...v(i,3.2),...v(i,-4),...v(j,-4),...v(j,3.2));
    }
    for(const t of T.ShapeUtils.triangulateShape(poly,[]))for(const i of t)cap.push(...v(i,3.2));
    for(const [p,c] of [[cap,0xe1eaf4],[wall,0x807c74]]){
      const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.computeVertexNormals();
      scene.add(new T.Mesh(g,new T.MeshStandardMaterial({color:c,side:T.DoubleSide})));
    }
    registerColliders([{p:outline.map(([x,z])=>[x,-z]),top:Math.max(...outline.map(o=>terrainAt(...o)))+3.6}]);
  }
  const area=mogami(scene,land,terrainAt,registerColliders,plaque);
  const unit=new T.BoxGeometry(),houses=make(unit,wall,area.houses.length);
  unit.setAttribute('detailSite',new T.InstancedBufferAttribute(Float32Array.from(area.houses,r=>+!!r[8]),1));
  const gable=new T.CylinderGeometry(1,1,1,3).rotateX(-Math.PI/2).scale(.578,.667,1);
  const roofs=make(gable,new T.MeshStandardMaterial({color:0xd8e3ee,flatShading:true}),area.houses.length);
  const trims=make(unit,new T.MeshStandardMaterial(),area.houses.length);
  let roofCount=0;
  area.houses.forEach(([x,z,a,w,l,b,t,i,site],id)=>{
    const fancy=!!site,red=site?.id===636165509;
    const h=red?2.65:site?.wing?.36:i%4?Math.min(Math.min(l,w)*(.09+.053*(i%6)),2.72):.215;
    if(!fancy&&Math.hypot(x+2164,z-2193)<1100)t+=.91*Math.sin(i*53.17);
    const hue=red?0xd7be9f:palette[i%palette.length],edge=red?0x913635:[0x5d4e51,0x364652,0x89443b,0x4a645e][i%4];
    const yaw=(u,v)=>[x+u*Math.cos(a)+v*Math.sin(a),z-u*Math.sin(a)+v*Math.cos(a)];
    function trans(u,y,v,dx,dy,dz,rot=0){
      const [px,pz]=yaw(u,v);dummy.position.set(px,y,pz);dummy.rotation.y=a+rot;dummy.scale.set(dx,dy,dz);dummy.updateMatrix();return dummy.matrix;
    }
    houses.setMatrixAt(id,trans(0,(b+t)/2,0,w,t-b,l));houses.setColorAt(id,new T.Color(hue));
    trims.setMatrixAt(id,trans(0,t,0,w+.58,.28,l+.61));trims.setColorAt(id,new T.Color(edge));
    if(!fancy){
      const swap=w>l;
      roofs.setMatrixAt(roofCount++,trans(0,t+.12+h/3,0,Math.min(w,l)+.78,h,Math.max(w,l)+.78,swap?Math.PI/2:0));
    }
    const p=[[-1,-1],[-1,1],[1,1],[1,-1]].map(([u,v])=>{const [X,Z]=yaw(u*(w*.5+(red?2.7:1.35)),v*(l*.5+(red?2.7:1.35)));return [X,-Z]});
    registerColliders([{p,top:t+h+(fancy?2.04:.35)}]);
    if(!fancy)return;
    function piece(col,...args){pieces.push([trans(...args).clone(),col]);}
    for(const sign of [-1,1]){
      for(let dist=-l*.46;dist<=l*.48;dist+=2.16){
        if(red&&sign===-1&&Math.abs(dist)<3.8)continue;
        const u=sign*(w*.5+.22),floor=area.ground(...yaw(u,dist));
        banks.push(trans(u,floor-.18,dist,.89,.61+.14*Math.sin(i+dist),2.12).clone());
      }
    }
    area.roof(yaw,w,l,t+.14,h,i,hue,edge,site,piece);
    if(red||i%4===0){
      const split=t-3.12;
      if(split>b){
        piece(red?0x71544b:edge,0,(b+split)*.5,0,w+.042,split-b,l+.042);
        piece(edge,0,split,0,w+.13,.13,l+.13);
      }
    }
    // Lay out from the eaves down. Omit windows below uphill ground level.
    for(let side=0;side<4;side++){
      const rot=side*Math.PI/2,across=side%2?l:w,depth=side%2?w:l;
      const n=Math.max(1,Math.floor(across/(3.6+(i+side)%3*.35)));
      for(let j=0;j<n;j++){
        const offset=(j+.5-n/2)*across/n;
        const u=offset*Math.cos(rot)+depth*.5*Math.sin(rot),v=depth*.5*Math.cos(rot)-offset*Math.sin(rot);
        const floor=area.ground(...yaw(u,v));
        function block(k,dx,y,d,w,h,l){
          piece(k,u+dx*Math.cos(rot)+d*Math.sin(rot),y,v-dx*Math.sin(rot)+d*Math.cos(rot),w,h,l,rot);
        }
        const door=(side===site.front||(red&&side===3))&&j===Math.floor(n*.5)&&t-floor>2.35;
        if(door){
          const size=Math.min(across/n*.87,red?3.42:2.04);
          block(edge,0,floor+1.11,.41,size,2.32,.85);
          if(red){
            block(edge,0,floor+2.19,1.,size+1.1,.19,2.04);
            block(0xe5eeff,0,floor+2.4,1.,size+1.17,.24,2.07);
            for(const sign of [-1,1])block(0x68483a,sign*(size/2+.31),floor+.88,1.81,.14,2.58,.14);
            block(0x8b8179,0,floor-.32,1.36,size+.81,.74,2.27);
          }
          block(0x365472,0,floor+1.23,.87,size*.88,1.79,.053);
          block(0xc8bca5,0,floor+1.18,.92,.046,2.05,.06);
          block(0xb5b0a4,.16,floor+1.06,.973,.035,.42,.05);
          block(0x777679,0,floor-.4,.68,size+.19,1.01,1.29);
          block(edge,0,floor+2.24,.57,size+.34,.19,1.22);
          block(0xe5eeff,0,floor+2.46,.58,size+.36,.27,1.22);
        }
        for(let y=t-1.5;y>floor+.94;y-=3.06){
          if(door&&y<floor+3.3)continue;
          const living=(red||side===site.front||i%3===2)&&j%2===0;
          const width=Math.min(across/n*.73,living?2.68:(i+j+side)%4?1.62:.85);
          const hei=living?1.56:width<1?.91:1.32;
          const bay=living&&width>2.1?.25:.015;
          if(bay>.1){
            block(edge,0,y,bay*.5,width*1.14,hei*1.13,bay+.07);
            block(edge,0,y+hei*.60,.27,width*1.19,.11,.63);
            block(0xeaf2fe,0,y+hei*.60+.11,.27,width*1.19,.14,.61);
          }
          windows.push(trans(u+bay*Math.sin(rot),y,v+bay*Math.cos(rot),width,hei,1,rot).clone());
        }
      }
    }
    for(const sign of [-1,1])piece(edge,sign*(w/2+.05),(t+b)/2,l/2-.21,.095,t-b,.104);
    if(w>5)piece(0xd4d2c5,-w*.32,t-2.64,l/2+.19,.73,.44,.38);
  });
  roofs.count=roofCount;area.finish();near.add(area.group);
  near.userData.verges=land.mogami.banks.length;
  near.userData.detailed=Object.keys(land.mogami.sites).length;
  const piles=make(new T.SphereGeometry(1,10,6),new T.MeshStandardMaterial({color:0xe2ecfb,roughness:.96}),banks.length,near);
  banks.forEach((m,j)=>piles.setMatrixAt(j,m));piles.receiveShadow=true;
  const bits=make(new T.BoxGeometry(),new T.MeshStandardMaterial(),pieces.length,near);
  bits.receiveShadow=true;
  pieces.forEach(([m,k],j)=>{bits.setMatrixAt(j,m);bits.setColorAt(j,new T.Color(k));});
  const mat=new T.MeshStandardMaterial({vertexColors:true});
  mat.onBeforeCompile=s=>{
    s.uniforms.night=night;
    s.vertexShader='varying float rnd; varying vec3 trimP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      rnd=fract(dot(instanceMatrix[3].xyz,vec3(2.371,1.263,9.172)));trimP=position;`);
    s.fragmentShader='varying float rnd;varying vec3 trimP;uniform float night;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    if(vColor.b>vColor.r*2.){
      float drape=smoothstep(.29,.31,abs(trimP.x)+rnd*.21-.135);
      diffuseColor.rgb=mix(diffuseColor.rgb*(.6+trimP.y*.85),vec3(.29,.28,.254),drape*(.68+.105*sin(trimP.x*78.)));
      float sky=smoothstep(-.06,.39,trimP.y+.08*sin(trimP.x*12.+rnd*37.));
      totalEmissiveRadiance+=(1.-night)*mix(vec3(.014,.023,.034),vec3(.084,.135,.19),sky)*(.45+.69*rnd);
      totalEmissiveRadiance+=vec3(.99,.48,.15)*night*night*step(.46,rnd)*(.68+drape*.24);
    }`);
  };
  const sashMesh=make(sash(),mat,windows.length,near);
  windows.forEach((m,i)=>sashMesh.setMatrixAt(i,m));
  houses.castShadow=houses.receiveShadow=roofs.castShadow=true;
  near.name='Mogami sashes';near.userData.windows=windows.length;
  return near;
}
