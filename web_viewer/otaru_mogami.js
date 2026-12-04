import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import * as T from 'three';
import {patchSampler} from './otaru_skiers.js?v=21';
import {assembly} from './otaru_lifts.js?v=20';
const snow=0xe5effc,blue=0xa9bdd2;
const {sin,cos,min,max,abs,hypot}=Math;

export function mogami(scene,land,terrainAt,registerColliders,plaque){
  const sample=patchSampler(scene.getObjectByName('Tengu powder').geometry);
  const ground=(x,z)=>x>-2758&&x<-1802&&z>1802&&z<2998?sample(x,z):terrainAt(x,z);
  const {sites,banks,studio}=land.mogami;
  const houses=[];
  land.houses.forEach((row,i)=>{
    const [x,z,a,w,l,b,t]=row;
    const site=sites[i];
    if(!site){houses.push([...row,i,null]);return;}
    const [id,front,levels,parts]=site;
    if(id===260293583)return; // bespoke glass studio
    parts.forEach(([left,back,right,end],j)=>{
      const u=(left+right)*.5,v=(back+end)*.5;
      const X=x+u*cos(a)+v*sin(a),Z=z-u*sin(a)+v*cos(a);
      const small=(!levels&&w*l<35)||j===1;
      const eaves=t-(small?2.77:0)+(levels?0:.64*sin(i*39.412));
      houses.push([X,Z,a,right-left,end-back,b,max(ground(X,Z)+2.38,eaves),i,{id,front,wing:j===1}]);
    });
  });
  const xyz=[],rgb=[],ix=[],color=new T.Color();
  function vertex(p,k,shade=1){
    const n=xyz.length/3;xyz.push(...p);
    color.setHex(k).multiplyScalar(shade);rgb.push(color.r,color.g,color.b);return n;
  }
  function face(points,k){
    const ids=points.map(p=>vertex(p,k));
    for(let j=1;j<points.length-1;j++)ix.push(ids[0],ids[j],ids[j+1]);
  }
  function connect(prev,row){
    if(!prev)return;
    for(let j=1;j<row.length;j++)ix.push(prev[j-1],row[j-1],prev[j],prev[j],row[j-1],row[j]);
  }
  // Profiled metal roofs with a separately rolled snow cornice. The wind
  // scours one eave, exposing the original coloured folded sheet beneath.
  function roof(yaw,w,l,y,h,seed,hue,edge,site,piece){
    const red=site.id===636165509;
    const swap=w>l,half=min(w,l)/2+.36,len=max(w,l)/2+.39;
    const point=(u,d,v)=>{
      const [x,z]=yaw(swap?v:u,swap?-u:v);return [x,y+d,z];
    };
    const off=red?0:site.wing?.76:.24*sin(seed*11);
    const ridge=half*off;
    const high=(u)=>h*(u<ridge?(u+half)/(ridge+half):(half-u)/(half-ridge));
    for(const s of [-1,1]){
      const v=s*(len-.39);
      face([point(-half+.28,0,v),point(half-.28,0,v),point(ridge,h,v)],hue);
      for(const t of [-1,1]){
        face([point(t*half,0,s*len),point(ridge,h,s*len),point(ridge,h-.16,s*len),point(t*half,-.16,s*len)],edge);
      }
      face([point(s*half,0,-len),point(s*half,0,len),point(ridge,h,len),point(ridge,h,-len)],edge);
      if(h>1.4){
        const inset=s*(len-.35);
        piece(0x534846,swap?inset:ridge,y+h*.34,swap?-ridge:inset,swap?.09:.60,.33,swap?.60:.09);
      }
    }
    const n=Math.min(24,Math.max(7,Math.ceil(len*1.6))),depth=.30+.14*(1+sin(seed));
    let prev;
    for(let j=-1;j<=n+1;j++){
      const end=j<0||j>n,v=(2*min(n,max(0,j))/n-1)*(len-.075)+(end?(j<0?-.15:.15):0);
      const wave=.52+.29*sin(v*.65+seed)+.15*sin(v*1.9);
      const edgeGap=min(half*.15,(red?.95:(seed%4===0?.56:.09))*wave);
      const left=-half+edgeGap,right=half-.06*sin(v+seed);
      const shoulder=min(.22,(right-ridge)*.42,(ridge-left)*.42);
      const us=[left-.01,left-.055,left+shoulder,(left+ridge)*.5,ridge-shoulder*.56,ridge,ridge+shoulder*.54,(right+ridge)*.5,right-shoulder,right+.052,right];
      const ds=[.04,.55,.93,1.04,1,.92,1,1.13,.98,.60,.03];
      const row=us.map((u,i)=>{
        const thick=(depth+.076*sin(v*.87+u*.48+seed)+.065*wave)*ds[i];
        return vertex(point(u,high(u)+(end?.024:thick),v),end||!i||i===10?blue:snow);
      });
      connect(prev,row);prev=row;
    }
    if(!site.wing&&(red||seed%3!==1)){
      const u=half*.25,v=len*.47,d=y+high(u)+depth;
      const U=swap?v:u,V=swap?-u:v;
      piece(edge,U,d+.04,V,.51,1.74,.49);
      piece(0x465464,U,d+.88,V,.72,.14,.70);
      piece(snow,U,d+.99,V,.69,.11,.68);
    }
  }
  for(const pts of banks){
    const points=[];
    for(let j=1;j<pts.length;j++){
      const [x,z]=pts[j-1],dx=pts[j][0]-x,dz=pts[j][1]-z;
      const steps=Math.ceil(hypot(dx,dz)/.87);
      for(let i=0;i<steps;i++)points.push([x+dx*i/steps,z+dz*i/steps]);
    }
    points.push(pts.at(-1));
    let prev;
    points.forEach(([x,z],i)=>{
      const a=points[max(i-1,0)],b=points[min(i+1,points.length-1)];
      const dx=b[0]-a[0],dz=b[1]-a[1],L=hypot(dx,dz)||1;
      const f=min(1,i*.46,(points.length-1-i)*.46);
      const w=.94+.20*sin(x*.35+z*.53)+.10*cos(x-z);
      const ax=x+2164.351,az=z-2193.369;
      const along=-ax*.34784+az*.93756,side=ax*.93756+az*.34784;
      // Plough the approach immediately in front of the bus and parking bays.
      const aisle=(side>19&&side<34.7)?T.MathUtils.smoothstep(abs(along+13),14,17):1;
      const ploughed=az<-46&&az>-111?T.MathUtils.smoothstep(Math.abs(ax+29),24,26):1;
      const h=f*aisle*ploughed*(.93+.25*sin(x*.27+z*.39)+.17*cos(x*.7-z*.85)+.073*sin(4*z+x));
      const row=[-1.14,-.77,-.52,-.11,.36,.64,1.04].map((u,j)=>{
        const X=x+dz/L*u*w,Z=z-dx/L*u*w;
        const d=[0,.46,.81,1,.93,.57,0][j];
        return vertex([X,ground(X,Z)+h*d-.14,Z],j===0||j===6?blue:snow,.88+.108*d+.022*sin(X*8+Z*5));
      });
      connect(prev,row);prev=row;
    });
  }
  // OSM 260293583. The workshop has linked, chamfered footprints, two
  // raised lanterns and a semicircular glazed transom above its entrance.
  const outline=studio.slice(0,-1),heights=outline.map(q=>ground(...q));
  const top=max(...heights)+3.45,wall=0x87979f,steel=0x536776;
  const at=(p,y)=>[p[0],y,p[1]];
  for(let i=0;i<outline.length;i++){
    const p=studio[i],q=studio[i+1];
    for(const [a,b,k] of [[min(...heights)-1,top,wall],[top,top+.14,steel],[top+.14,top+.41,snow]])
      face([at(p,a),at(p,b),at(q,b),at(q,a)],k);
    const dx=q[0]-p[0],dz=q[1]-p[1],l=hypot(dx,dz);
    const pt=(d,y)=>[p[0]+(dx*d-dz*.04)/l,y,p[1]+(dz*d+dx*.04)/l];
    const pos=(u,h,a)=>[p[0]+(u*dx-a*dz)/l,h+top,p[1]+(u*dz+a*dx)/l];
    function tile(u,h,w,H,a,k){
      face([pos(u,h,a),pos(u+w,h,a),pos(u+w,h+H,a),pos(u,h+H,a)],k);
    }
    // Jointed metal cladding, mullions, sills and independently shaded panes.
    tile(0,-.091,l,.065,.023,0x5a6a78);
    for(let h=-1.7;h>=-7;h-=1.47)tile(0,h,l,.028,.011,0x647783);
    for(let u=1.6;u<l;u+=1.59)tile(u,-5,.025,5,.011,0x6b7c86);
    if(i===1)continue;
    for(let d=1;d<l-.83;d+=2.65){
      tile(d-.053,-3.06,.845,2.59,.041,0xd1d0c5);
      tile(d,-3,.74,2.48,.054,0x263e4a);
      tile(d+.051,-2,.632,1.415,.063,i%2?0x355775:0x45657a);
      tile(d+.054,-2.94,.632,.84,.063,i%2?0x8a7660:0x30526a);
      tile(d-.017,-2.08,.771,.045,.084,0xd5d8cb);
      tile(d-.089,-3.09,.91,.093,.109,snow);
    }
  }
  for(const ids of T.ShapeUtils.triangulateShape(outline.map(p=>new T.Vector2(...p)),[]))
    face(ids.map(i=>at(outline[i],top+.41)),snow);
  const o=new T.Mesh(assembly((box,beam)=>{
    for(let i=0;i<outline.length;i++){
      const p=studio[i],q=studio[i+1];
      beam(at(p,top+.316),at(q,top+.309),.138,snow);
      if(i%4===2)beam(at(p,heights[i]),at(p,top+.11),.083,steel);
    }
    for(const [x,z] of [[-2141,2120],[-2133,2098]]){
      box(x,top+1.7,z,4.86,2.82,4.18,wall);
      box(x,top+3.21,z,5,.22,4.31,snow);
      const center=[x,top+.57,z+2.12],ring=[];
      for(let j=0;j<=16;j++)ring.push([x+1.76*cos(j*Math.PI/16),top+.57+1.76*sin(j*Math.PI/16),z+2.12]);
      face([center,...ring],0x355778);
      for(let j=1;j<ring.length;j++)beam(ring[j-1],ring[j],.046,snow);
      for(const d of [-.48,.48])beam([x+d,center[1],center[2]],[x+d,top+2.23,center[2]],.042,snow);
      beam([x-.48,top+1.402,center[2]],[x+.48,top+1.402,center[2]],.039,snow);
      for(const dz of [-.26,.26])beam([x-2.52,top+.435,z+dz],[x-2.52,top+3.78,z+dz],.028,steel);
      for(let j=0;j<10;j++)beam([x-2.52,top+.54+j*.304,z-.26],[x-2.52,top+.54+j*.304,z+.26],.021,steel);
      box(x+2.95,top+.913,z+.69,.88,.94,.48,0xbfbcac);
      box(x+2.95,top+1.42,z+.69,.94,.107,.512,snow);
      for(let j=0;j<7;j++)box(x+2.95,top+.637+j*.089,z+.944,.71,.034,.029,steel);
    }
  }),new T.MeshStandardMaterial({vertexColors:true}));
  o.castShadow=true;scene.add(o);
  const porch=new T.Group();scene.add(porch);
  porch.position.set(-2138.47,top,2125.36);porch.rotation.y=Math.atan2(1.94,4.2);
  const finishY=-3.285,sill=0xcad3d9,bronze=0x645341;
  const entrance=new T.Mesh(assembly((box,b)=>{
    box(0,-2.052,.037,2.412,2.466,.087,0x244858);
    for(const x of [-1.204,-.594,.594,1.204])box(x,-2.052,.104,.057,2.481,.114,sill);
    for(const y of [-.794,-2.65,-3.245])box(0,y,.096,2.445,.054,.106,sill);
    box(-.445,-2.098,.183,.029,.531,.062,bronze);
    box(0,finishY-1.3,2.244,2.718,2.6,4.46,0x929598);
    box(0,finishY+.014,2.25,2.721,.031,4.5,snow);
    for(const k of [-1,1]){
      const x=k*1.263;
      for(let j=0;j<=6;j++)box(x,finishY+.47,.132+j*.72,.051,.991,.052,bronze);
      for(const h of [.451,.742,.96])box(x,finishY+h,2.292,.058,.044,4.347,bronze);
      box(x,finishY+.997,2.292,.084,.045,4.372,snow);
    }
    for(let j=0;j<6;j++){
      const z=4.665+j*.342,h=finishY-.161*(j+1);
      box(0,h-.612,z,2.684,1.235,.354,0x8896a2);
      box(0,h+.017,z,2.68,.023,.335,snow);
    }
    box(1.87,finishY-.92,4.6,1.09,3.21,.86,0x32414e);
    box(1.87,finishY+1.356,4.6,1.06,1.32,.851,0xe9e4d6);
    box(1.87,finishY+2.06,4.6,1.16,.117,.933,snow);
  }),new T.MeshStandardMaterial({vertexColors:true}));entrance.castShadow=true;porch.add(entrance);
  plaque(porch,'The Glass Studio in Otaru',3.99,.309,0,-.379,.079,0,'#fff7de');
  plaque(porch,'手造りガラス工房',.951,.151,1.87,finishY+1.39,5.047,0,'#303d57');
  plaque(porch,'おたる',.778,.159,1.87,finishY+1.106,5.047,0,'#344c5b');
  plaque(porch,'◆',.41,.254,1.87,finishY+1.73,5.047,0,'#366082');
  registerColliders([{p:outline.map(([x,z])=>[x,-z]),top:top+3.68}]);
// Winter parking bays on the west and north sides of the terminal.
  const group=new T.Group();group.name='Mogami street';scene.add(group);
  const bays=[[-35,-2],[-31,-1],[-26,0],[-31,-20],[-27,-20],[-24,-19],[-18,-19],[-27,-40],[-20,-39],[-17,-39],[-11,-38],[-7,-38],[1,-38],[4,-37]];
  group.userData.parking=bays;
  const tones=[0xece9db,0x444956,0xcfd3da,0x6b899f,0x842939,0xe0e4e8];
  // Rounded fenders and tapered greenhouse, with separate painted pillars.
  const parts=[];
  function profile(rings,colour){
    const pts=[],indices=[],cols=[],c=new T.Color(colour);
    rings.forEach(([y,w,lo,hi,r],layer)=>{
      const path=[[-w+r,hi],[w-r,hi],[w,hi-r],[w,lo+r],[w-r,lo],[-w+r,lo],[-w,lo+r],[-w,hi-r]];
      const k=8*layer;
      for(let j=0;j<8;j++){
        pts.push(path[j][0],y,path[j][1]);cols.push(c.r,c.g,c.b);
        if(layer){const m=k+j,n=k+(j+1)%8;indices.push(m-8,n-8,n,m-8,n,m);}
      }
      if(layer===rings.length-1)for(let j=1;j<7;j++)indices.push(k,k+j,k+j+1);
    });
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(pts,3));
    g.setAttribute('color',new T.Float32BufferAttribute(cols,3));
    g.setIndex(indices);g.computeVertexNormals();parts.push(g);
  }
  const details=assembly((box,beam,sphere)=>{
    const shell=0xffffff,glass=0x33475b;
    profile([[.263,.76,-1.84,1.89,.16],[.421,.82,-1.94,2.01,.19],[.715,.836,-1.93,1.96,.21],[.814,.78,-1.91,1.81,.19],[.946,.778,-1.84,1.052,.115]],shell);
    profile([[.943,.77,-1.826,1.044,.118],[1.498,.675,-1.56,.429,.116]],glass);
    profile([[1.49,.69,-1.57,.446,.122],[1.568,.652,-1.56,.37,.165],[1.604,.53,-1.41,.224,.14]],shell);
    profile([[1.598,.501,-1.40,.056,.173],[1.643,.442,-1.28,-.015,.168]],0xdce8ef);
    box(0,.56,1.991,.71,.14,.045,0x242732);
    box(0,.48,2.028,.35,.155,.043,0xffdf92);
    for(const k of [-1,1]){
      beam([k*.74,.93,.966],[k*.64,1.522,.341],.045,shell);
      beam([k*.754,.93,-1.717],[k*.651,1.516,-1.47],.068,shell);
      beam([k*.765,.93,-.31],[k*.671,1.50,-.38],.049,0x26303b);
      for(const z of [-.212,-1.247])box(k*.795,.878,z,.029,.043,.161,steel);
      sphere(.536*k,.729,1.917,.191,.103,.072,0xe8f6ff);
      box(.616*k,.69,-1.922,.136,.258,.075,0xe4371e);
      sphere(.838*k,1.003,.78,.13,.068,.10,shell);
      for(const z of [-1.18,1.18]){
        beam([.705*k,.303,z],[.85*k,.303,z],.309,0x17202e);
        beam([.85*k,.303,z],[.857*k,.303,z],.182,0x83909c);
      }
    }
  });
  details.deleteAttribute('uv');parts.push(details);
  const car=mergeGeometries(parts);parts.forEach(p=>p.dispose());
  const paint=new T.MeshStandardMaterial({vertexColors:true,roughness:.34});
  paint.onBeforeCompile=s=>s.vertexShader=s.vertexShader.replace('#include <color_vertex>',
    '#include <color_vertex>\nif(color.r<.99||color.g<.99||color.b<.99)vColor.rgb=color.rgb;');
  const parked=new T.InstancedMesh(car,paint,bays.length);
  parked.castShadow=parked.receiveShadow=true;group.add(parked);
  const V=T.Vector3;
  bays.forEach(([u,v],i)=>{
    const x=-2164+u,z=2193+v;
    const norm=new V((ground(x-1,z)-ground(x+1,z))*.5,1,(ground(x,z-1.5)-ground(x,z+1.5))/3).normalize();
    const obj=new T.Object3D();
    obj.position.set(x,ground(x,z)-.046,z);
    obj.quaternion.setFromUnitVectors(new V(0,1,0),norm);
    obj.rotateY((i%3===1?Math.PI:0)-.135+.034*sin(i));
    obj.scale.set(1,1.03+.09*sin(i*7),1+.11*sin(i*11));obj.updateMatrix();
    parked.setMatrixAt(i,obj.matrix);parked.setColorAt(i,new T.Color(tones[i%tones.length]));
  });
  // Utility line on the downhill side. Sag each span between its insulators.
  const poles=assembly((box,beam)=>{
    let last;
    for(const [u,v] of [[-86,-68],[-54.4,-62.3],[-6,-61],[18,-58],[43,-62]]){
      const x=u-2164,z=v+2193,h=ground(x,z)+9.3,p=[x,h,z];
      beam([x,h-10,z],p,.15,0x817f7b);
      box(x,h-.44,z,.11,.125,2.31,steel);
      beam([x+.29,h-2.48,z],[x+.29,h-1.44,z],.24,0x868e95);
      for(const k of [-1,0,1]){
        const tip=[x,h-.23,z+.94*k];
        beam([x,h-.39,tip[2]],tip,.049,snow);
        if(!last)continue;
        let a=tip;
        for(let j=1;j<=8;j++){
          const t=j/8;
          const b=[x+(last[0]-x)*t,tip[1]+(last[1]-h)*t-2.84*t*(1-t),tip[2]+(last[2]-z)*t];
          beam(a,b,.018,0x283947);a=b;
        }
      }
      last=p;
    }
    for(const [u,v] of [[-40,-14],[-40,-27],[-34,-52],[-43,3],[-49,6],[-63,-57],[35,-2],[34,-49]]){
      const x=u-2164,z=v+2193,h=ground(x,z);
      for(let k=0;k<7;k++)beam([x,h-.17+.35*k,z],[x,h+.18+.35*k,z],.042,k%2?snow:0xc93530);
    }
  });
  const utilities=new T.Mesh(poles,new T.MeshStandardMaterial({vertexColors:true}));group.add(utilities);utilities.castShadow=true;

  function finish(){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
    g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));g.setIndex(ix);g.computeVertexNormals();
    const mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.89}));
    mesh.name='Mogami winter roofs and banks';mesh.receiveShadow=mesh.castShadow=true;scene.add(mesh);
  }
  return {houses,roof,finish,ground,group};
}
