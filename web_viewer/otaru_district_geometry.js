import * as T from 'three';

// Subtract rectangular street footprints from legacy triangles once at load time.
// Keep boundary fragments and interpolate every attribute so the city outside the
// replacement district retains its textures, normals and original silhouette.
export function districtGeometry(source, localMatrix, rectangles) {
 const attributes=Object.entries(source.attributes);
 const values=new Map(attributes.map(([name,a])=>[name,Array.from(a.array)]));
 const position=source.attributes.position,point=new T.Vector3();
 const vertices=Array.from({length:position.count},(_,i)=>{
   point.fromBufferAttribute(position,i).applyMatrix4(localMatrix);
   return {i,x:point.x,z:point.z};
 });
 const indices=[],input=source.index?.array, count=input?.length??position.count;
 let changed=false;
 function between(a,b,t){
   if(t<=0)return a;if(t>=1)return b;
   const i=values.get('position').length/position.itemSize;
   for(const [name,attr] of attributes){
     const data=values.get(name),n=attr.itemSize;
     for(let j=0;j<n;j++)data.push(data[a.i*n+j]+t*(data[b.i*n+j]-data[a.i*n+j]));
   }
   return {i,x:a.x+t*(b.x-a.x),z:a.z+t*(b.z-a.z)};
 }
 function split(poly,axis,edge,sign){
   const inside=[],outside=[];
   for(let j=0;j<poly.length;j++){
     const a=poly[j],b=poly[(j+1)%poly.length];
     const da=sign*(a[axis]-edge),db=sign*(b[axis]-edge);
     if(da>=0)inside.push(a);if(da<=0)outside.push(a);
     if((da<0&&db>0)||(da>0&&db<0)){
       const v=between(a,b,da/(da-db));inside.push(v);outside.push(v);
     }
   }
   return [inside,outside];
 }
 function subtract(poly,[left,right,bottom,top]){
   if(poly.every(v=>v.x<=left)||poly.every(v=>v.x>=right)||
      poly.every(v=>v.z<=bottom)||poly.every(v=>v.z>=top))return [poly];
   changed=true;
   const result=[];
   for(const [axis,edge,sign] of [['x',left,1],['x',right,-1],['z',bottom,1],['z',top,-1]]){
     const [inside,outside]=split(poly,axis,edge,sign);
     if(outside.length>=3)result.push(outside);
     poly=inside;if(poly.length<3)break;
   }
   return result;
 }
 for(let i=0;i<count;i+=3){
   let pieces=[[0,1,2].map(j=>vertices[input?input[i+j]:i+j])];
   for(const rectangle of rectangles){
     pieces=pieces.flatMap(poly=>subtract(poly,rectangle));
     if(!pieces.length)break;
   }
   for(const poly of pieces)for(let j=1;j<poly.length-1;j++)indices.push(poly[0].i,poly[j].i,poly[j+1].i);
 }
 if(!changed)return source;
 const geometry=source.clone();
 for(const [name,attr] of attributes)
   geometry.setAttribute(name,new T.BufferAttribute(new attr.array.constructor(values.get(name)),attr.itemSize,attr.normalized));
 geometry.setIndex(indices);
 // These GLB meshes have one material each; no material groups need remapping.
 geometry.computeBoundingBox();geometry.computeBoundingSphere();
 return geometry;
}
