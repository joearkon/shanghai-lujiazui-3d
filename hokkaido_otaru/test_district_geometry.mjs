import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('../web_viewer/',import.meta.url);
const three=new URL('vendor/three/build/three.module.js',root).href;
const T=await import(three);
const code=fs.readFileSync(new URL('otaru_district_geometry.js',root),'utf8').replace("from 'three'",`from '${three}'`);
const {districtGeometry}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const g=new T.BufferGeometry();
g.setAttribute('position',new T.Float32BufferAttribute([-2,0,0,0,0,1,2,0,0],3));
g.setAttribute('uv',new T.Float32BufferAttribute([-2,0,0,1,2,0],2));
const clipped=districtGeometry(g,new T.Matrix4(),[[0,1,-1,2]]);
const p=clipped.attributes.position,I=clipped.index.array;
let area=0;
for(let i=0;i<I.length;i+=3){const a=new T.Vector3().fromBufferAttribute(p,I[i]),b=new T.Vector3().fromBufferAttribute(p,I[i+1]),c=new T.Vector3().fromBufferAttribute(p,I[i+2]);area+=b.sub(a).cross(c.sub(a)).length()/2;}
assert.ok(Math.abs(area-1.25)<1e-6,`Boundary fragments must preserve exterior area 1.25, got ${area}`);
for(let i=0;i<p.count;i++){assert.equal(clipped.attributes.uv.getX(i),p.getX(i));assert.equal(clipped.attributes.uv.getY(i),p.getZ(i));}
assert.equal(g.index,null,'Original overview geometry must stay intact');
console.log('Geometry boundary, interpolated UV and original preservation: OK');
