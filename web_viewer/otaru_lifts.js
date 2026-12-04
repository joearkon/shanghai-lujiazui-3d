import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

const V=T.Vector3,up=new V(0,1,0),navy=0x2c455b,steel=0x8295a4,snow=0xe8f4ff;
export function assembly(build){
  const parts=[];
  function add(g,c){
    const col=new T.Color(c),arr=new Float32Array(g.attributes.position.count*3);
    for(let i=0;i<arr.length;i+=3)col.toArray(arr,i);
    g.setAttribute('color',new T.BufferAttribute(arr,3));
    parts.push(g);
  }
  const box=(x,y,z,w,h,d,c)=>add(new T.BoxGeometry(w,h,d).translate(x,y,z),c);
  const sphere=(x,y,z,w,h,d,c)=>add(new T.SphereGeometry(1,9,7).scale(w,h,d).translate(x,y,z),c);
  function beam(a,b,r,c){
    const p=new V(...a),q=new V(...b),dir=q.clone().sub(p);
    add(new T.CylinderGeometry(r,r,dir.length(),8).applyQuaternion(new T.Quaternion().setFromUnitVectors(up,dir.normalize())).translate(...p.lerp(q,.5).toArray()),c);
  }
  build(box,beam,sphere);
  const model=mergeGeometries(parts);parts.forEach(p=>p.dispose());return model;
}
const chair=assembly((box,beam)=>{
  box(0,0,0,.23,.12,.29,steel);
  beam([0,-.04,0],[.31,-.16,0],.039,steel);
  beam([.31,-.16,0],[.31,-1.07,-.05],.046,steel);
  beam([.31,-1.07,-.05],[0,-1.4,-.12],.046,steel);
  for(const s of [-1,1]){
    const x=.68*s;
    beam([0,-1.4,-.12],[x,-1.59,-.15],.04,navy);
    beam([x,-1.59,-.15],[x,-2.76,-.15],.034,navy);
    beam([x,-2.35,-.15],[x,-2.38,.41],.027,navy);
    box(s*.327,-2.68,.04,.632,.083,.43,0x215475);
    box(s*.327,-2.438,-.195,.63,.37,.07,0x275a78);
    box(s*.327,-2.241,-.20,.66,.033,.09,snow);
  }
  box(0,-2.75,0,1.43,.074,.55,steel);
  beam([-.68,-2.38,.41],[.68,-2.38,.41],.026,steel);
  beam([0,-2.38,.41],[0,-3.13,.44],.025,navy);
  beam([-.53,-3.13,.44],[.53,-3.13,.44],.027,steel);
});
const passengers=assembly((box,beam,sphere)=>{
  for(const s of [-1,1]){
    const x=s*.32,c=s===1?0xd36234:0x2598bc;
    sphere(x,-2.35,.027,.206,.29,.16,c);
    sphere(x,-1.989,.08,.12,.14,.122,s===1?navy:0xfed887);
    box(x,-1.99,.19,.19,.08,.052,0x1c385d);
    for(const t of [-1,1]){
      const l=x+t*.10;
      beam([l,-2.54,.07],[l,-2.55,.4],.085,navy);
      beam([l,-2.55,.4],[l,-3,.37],.068,navy);
      box(l,-3.018,.44,.129,.11,.24,0x634640);
      box(l,-3.09,.43,.087,.03,1.51,c);
      beam([x+.17*t,-2.19,0],[x+.216*t,-2.38,.16],.068,c);
      beam([x+.216*t,-2.38,.16],[x+.165*t,-2.34,.39],.06,c);
    }
  }
});
const tower=assembly((box,beam)=>{
  beam([0,-12,0],[0,-.62,0],.255,steel);
  box(0,-.61,0,4.83,.28,.28,navy);
  box(0,-.44,0,4.76,.09,.34,snow);
  for(const s of [-1,1]){
    beam([s*1.97,-.61,0],[s*1.28,.66,0],.069,steel);
    beam([s*1.28,.66,0],[s*.05,-.44,0],.062,steel);
    beam([s*1.79,-.64,0],[0,-1.63,0],.052,navy);
  }
  box(0,.68,0,3.22,.13,.16,steel);
  for(const d of [-1,1])beam([.22*d,-6.7,-.27],[.22*d,-.39,-.27],.023,steel);
  for(let i=0;i<20;i++)beam([-.22,-6.65+.32*i,-.27],[.22,-6.65+.32*i,-.27],.017,steel);
});
const sheaves=assembly((box,beam)=>{
  box(0,-.31,0,.115,.19,2.58,steel);
  for(let j=0;j<6;j++){
    const z=.43*(j-2.5);
    beam([-.08,-.20,z],[.08,-.20,z],.179,navy);
    beam([-.09,-.20,z],[.09,-.20,z],.10,steel);
  }
});
const flood=assembly((box,beam)=>{
  beam([0,-2,0],[0,11,0],.116,steel);
  for(const j of [-1,0,1])for(const i of [0,1]){
    box(.54*j,10+i*.5,0,.45,.38,.46,navy);
    box(.54*j,10+i*.5,.235,.39,.32,.032,0xffdd94);
  }
});

export function pairLifts(scene,land,terrainAt,night,fill){
  const root=new T.Group();root.name='Panorama and family lifts';scene.add(root);
  const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.67});
  const lampMat=mat.clone();
  lampMat.onBeforeCompile=s=>{
    s.uniforms.fill=fill;s.uniforms.night=night;s.fragmentShader='uniform float night,fill;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=step(.94,vColor.r)*smoothstep(.16,.9,night)*fill*vec3(2.4,2.8,3.);');
  };
  const updates=[],metal=new T.MeshStandardMaterial({color:navy});
  let pose;
  for(const [id,line] of land.lifts.entries()){
    // OSM 279654415 (Panorama), 967692895 (summit family line, suspended).
    const running=line.length>10;
    const posts=line.map(([x,z],i)=>new V(x,terrainAt(x,z)+(i&&i<line.length-1?8.3:5.2),z));
    const along=posts.at(-1).clone().sub(posts[0]).setY(0).normalize(),side=up.clone().cross(along),radius=2.4;
    const yaw=Math.atan2(along.x,along.z),obj=new T.Object3D();
    function batch(geo,n,material=mat){
      const m=new T.InstancedMesh(geo,material,n);root.add(m);m.castShadow=true;return m;
    }
    const towers=batch(tower,posts.length-2),wheels=batch(sheaves,towers.count*2);
    const lights=batch(flood,posts.length,lampMat);lights.count=0;lights.name='Flood bank';
    const loop=[];
    for(const sign of [1,-1]){
      const lane=sign===1?posts:posts.slice().reverse();
      for(let j=0;j<lane.length-1;j++){
        const l=lane[j],r=lane[j+1],sag=l.distanceTo(r)**2*.00017;
        for(let k=0;k<12;k++){
          const f=k/12,p=l.clone().lerp(r,f).addScaledVector(side,radius*sign);
          p.y-=4*sag*f*(1-f);loop.push(p);
        }
      }
      const turn=lane.at(-1);
      for(let k=0;k<22;k++){
        const a=Math.PI*k/22;
        loop.push(turn.clone().addScaledVector(side,sign*radius*Math.cos(a)).addScaledVector(along,sign*radius*Math.sin(a)));
      }
      const wheel=new T.Mesh(new T.CylinderGeometry(radius-.018,radius-.018,.21,32),metal);
      wheel.position.copy(turn);root.add(wheel);
      const base=new T.Mesh(new T.CylinderGeometry(.34,.54,7,9),metal);
      base.position.copy(turn).y-=3.5;root.add(base);
    }
    for(let j=1;j<posts.length-1;j++){
      obj.position.copy(posts[j]);obj.rotation.set(0,yaw,0);obj.updateMatrix();towers.setMatrixAt(j-1,obj.matrix);
      const tangent=posts[j+1].clone().sub(posts[j-1]).normalize();
      for(const k of [0,1]){
        obj.position.copy(posts[j]).addScaledVector(side,k?radius:-radius);
        obj.rotation.set(-Math.asin(tangent.y),yaw,0,'YXZ');obj.updateMatrix();wheels.setMatrixAt((j-1)*2+k,obj.matrix);
      }
      if(j%3===1){
        obj.position.copy(posts[j]).addScaledVector(side,8);obj.position.y=terrainAt(obj.position.x,obj.position.z);
        obj.rotation.set(0,yaw-Math.PI/2,0);obj.updateMatrix();lights.setMatrixAt(lights.count++,obj.matrix);
      }
    }
    const cable=new T.CatmullRomCurve3(loop,true,'centripetal');cable.arcLengthDivisions=loop.length*5;
    const length=cable.getLength(),count=Math.round(length/17.4);
    const seats=batch(chair,count),riders=batch(passengers,count);
    seats.name=running?'Panorama pairs':'Family pairs';riders.count=0;
    seats.frustumCulled=riders.frustumCulled=false;
    root.add(new T.Mesh(new T.TubeGeometry(cable,Math.round(length*1.55),.027,5,true),metal));
    function update(t){
      riders.count=0;
      for(let j=0;j<count;j++){
        const u=(j/count+t*1.75/length)%1;
        cable.getPointAt(u,obj.position);const dir=cable.getTangentAt(u);
        obj.rotation.set(0,Math.atan2(dir.x,dir.z),0);obj.updateMatrix();
        seats.setMatrixAt(j,obj.matrix);
        if(running&&u>.009&&u<.486&&j%3!==0)riders.setMatrixAt(riders.count++,obj.matrix);
      }
      riders.instanceMatrix.needsUpdate=seats.instanceMatrix.needsUpdate=true;
    }
    update(0);
    if(running){
      updates.push(update);
      const p=posts[9],eye=p.clone().addScaledVector(side,-15).addScaledVector(along,-28);
      eye.y=terrainAt(eye.x,eye.z)+5;
      pose=[eye,p.clone().addScaledVector(up,-2.93),40];
    }
  }
  let last=-1;
  return {pose,update(t,visible){
    root.visible=visible;
    if(!visible||Math.abs(t-last)<1/40)return;
    for(const cb of updates)cb(t);last=t;
  }};
}

// One trestle is visible on the sightseeing ropeway. Its chainage is an
// estimate from the summit view: OSM gives only the two terminals.
const stationing=.366;
export class SupportedRope extends T.QuadraticBezierCurve3 {
  getPoint(t,out){
    const p=super.getPoint(t,out),c=stationing;
    const delta=Math.hypot(t-c,.009)-.009;
    p.y+=4.2*Math.exp(-delta*10)*Math.sin(Math.PI*t);
    return p;
  }
}
export function trestle(path,angle,terrainAt,scene,collider){
  const p=path.getPoint(stationing),base=terrainAt(p.x,p.z);
  const H=p.y+6.48-base;
  const incline=path.getTangent(stationing);
  const slope=incline.y/Math.hypot(incline.x,incline.z);
  const head=x=>H+x*slope,green=0x38535a,dark=0x263940;
  const lattice=assembly((box,beam)=>{
    const N=Math.ceil(H/3.6);
    function pt(i,j,k){const f=k/N;return [i*(2.71-1.81*f),-1+(H-.81)*f,j*(2.31-1.36*f)]}
    for(const i of [-1,1])for(const j of [-1,1]){
      const a=pt(i,j,0);box(a[0],-1.37,a[2],1.39,4.55,1.39,0x93928c);
      box(a[0],.95,a[2],1.42,.14,1.4,snow);
      beam(a,pt(i,j,N),.145,green);
      for(let k=1;k<=N;k++){
        beam(pt(i,j,k-1),pt(i,-j,k),.056,green);
        beam(pt(i,j,k-1),pt(-i,j,k),.064,green);
        if(i>0)beam(pt(i,j,k),pt(-i,j,k),.077,green);
        if(j>0)beam(pt(i,j,k),pt(i,-j,k),.077,green);
      }
    }
    for(let k=0;k<H-2;k+=.32)beam([-.218,k,.18],[.218,k,.18],.016,steel);
    for(const d of [-.22,.22])beam([d,0,.18],[d,H-1.5,.18],.025,steel);
    box(0,H-1.64,0,2.36,.38,5.84,green);
    box(0,H-1.421,0,2.36,.078,5.85,snow);
    for(const s of [-1,1]){
      for(const x of [-.79,.79]){
        beam([x,H-3.06,s],[x,H-1.72,s*2.7],.123,dark);
        beam([x,H-1.41,s*.91],[x,H+1.78,s*2.92],.086,green);
        beam([x,H-1.41,s*2.54],[x,H+1.78,s*2.92],.076,green);
        beam([x,H-1.45,0],[x,H+1.71,0],.084,green);
        beam([x,H-1.57,s*2.4],[x,head(x)-.43,s*3.04],.14,steel);
      }
      box(s*.79,H+1.75,0,.184,.19,7.58,green);
      box(s*.79,H+1.86,0,.19,.058,7.62,snow);
      beam([-2.29,head(-2.29)-.31,s*3.08],[2.29,head(2.29)-.31,s*3.08],.107,green);
      for(let j=-5;j<=5;j++){
        const x=j*.417;
        beam([x,head(x)-.172,s*3.07],[x,head(x)-.172,s*3.36],.147,dark);
        beam([x,head(x)-.172,s*3.36],[x,head(x)-.172,s*3.38],.082,steel);
      }
    }
  });
  const tower=new T.Mesh(lattice,new T.MeshStandardMaterial({vertexColors:true,roughness:.56,metalness:.18}));
  tower.name='Tenguyama trestle';tower.rotation.y=angle;tower.position.set(p.x,base,p.z);tower.castShadow=true;scene.add(tower);
  collider(tower,-3,3,-3.95,3.95,H+2);
  return tower;
}
