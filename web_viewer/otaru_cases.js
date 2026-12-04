import * as T from 'three';

// One instanced draw for the case shells, piping, wheels and telescopes.
// Coordinates in the rider's frame; sample the floor again at the axle
// so the bag reaches a step later than its owner.
export function cases(group){
 const g=new T.BoxGeometry(1,1,1,4,4,4);
 const v=new T.Vector3(),c=new T.Vector3();
 for(let i=0;i<g.attributes.position.count;i++){
   v.fromBufferAttribute(g.attributes.position,i);
   for(const a of ['x','y','z'])if(Math.abs(v[a])===.25)v[a]*=1.64;
   c.copy(v).clampScalar(-.41,.41);v.sub(c).normalize();
   g.attributes.normal.setXYZ(i,v.x,v.y,v.z);v.multiplyScalar(.09).add(c);
   g.attributes.position.setXYZ(i,v.x,v.y,v.z);
 }
 const mesh=new T.InstancedMesh(g,new T.MeshStandardMaterial({roughness:.47}),128);
 mesh.name='Rolling luggage';mesh.frustumCulled=false;mesh.castShadow=true;mesh.count=0;group.add(mesh);
 const p=new T.Object3D(),q=new T.Matrix4(),m=new T.Matrix4(),col=new T.Color();
 const axles=[];
 function draw(person,hand,walk,opts){
   const x=hand.x,z=-.295-.265*walk;
   v.set(x,0,z).applyMatrix4(person.matrix);
   const y=(opts.level(v.x,v.z)-person.position.y)/person.scale.y+.04;
   axles.push([v.x,v.y+y*person.scale.y,v.z]);
   // If the owner is already on lower ground, lift the wrist until
   // the handle clears the top of the case.
   hand.y=Math.max(hand.y,y+.555);hand.z=-.172;
   const dy=hand.y-.032-y,dz=hand.z-z,len=Math.hypot(dy,dz);
   p.scale.set(1,1,1);p.position.set(x,y,z);p.rotation.x=Math.atan2(dz,dy);p.updateMatrix();
   q.multiplyMatrices(person.matrix,p.matrix);p.rotation.x=0;
   function part(x,y,z,w,h,d,k){
     p.position.set(x,y,z);p.scale.set(w,h,d);p.updateMatrix();
     mesh.setMatrixAt(mesh.count,m.multiplyMatrices(q,p.matrix));mesh.setColorAt(mesh.count++,col.setHex(k));
   }
   const black=0x2c3039,white=0xf2e6cd,metal=0xabbccd,tone=opts.bag;
   part(0,.268,-.064,.291,.467,.205,tone);
   part(0,.266,-.068,.295,.468,.017,black);
   for(let j=-2;j<=2;j++)part(j*.046,.259,-.167,.019,.371,.012,tone);
   for(const s of [-1,1]){
     part(.104*s,0,0,.042,.078,.069,black);
     part(.104*s,.013,-.126,.043,.064,.057,black);
     part(.059*s,(.44+len)/2,0,.014,len-.44,.015,metal);
   }
   part(0,len,0,.149,.025,.034,black);
   part(.084,.403,-.178,.077,.051,.008,white);
   part(.084,.413,-.183,.061,.015,.005,0xc14337);
 }
 return {draw,axles,begin(){mesh.count=axles.length=0},end(){mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true}};
}
