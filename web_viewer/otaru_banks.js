import * as T from 'three';
import {batch, vehicle} from './otaru_funami.js?v=79';
import {pedestrians} from './otaru_boarding.js?v=79';

const {lerp,smoothstep}=T.MathUtils;
function canvas(w,h){
  const c=document.createElement('canvas');
  c.width=w;c.height=h;
  return c.getContext('2d');
}
function texture(c){
  const map=new T.CanvasTexture(c.canvas);
  map.flipY=false;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
  return map;
}
function trace(g,poly){
  g.beginPath();
  for(const [x,z] of poly)g.lineTo(x,z);
}
export function riverside({root,data,terrain,plots,g,p,rot,pool,style,points,U,state,presets,halo}){
  let seed=432;
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const pick=a=>a[Math.floor(rand()*a.length)];
  const B=batch(root), lights=[], obstacles=[],snow=0xe2e9ef;
  const samples=Array.from({length:34},(_,i)=>p(i*20,0,0));
  const grades=plots.map(([,x,z,r,h])=>[x,z,Math.cos(r),Math.sin(r),h]);
  function ground(x,z){
    let y=terrain(x,z);
    for(const [a,,b] of samples){
      const d2=(x-a)**2+(z-b)**2;
      if(d2<4900)y=lerp(x>a?1.29:2.72,y,smoothstep(d2,2600,4900));
    }
    // Smooth the surveyed street grade across block boundaries.
    if(z>100){
      let sum=0,total=0,nearest=Infinity;
      for(const [a,b,h] of data.street){
        const radius=(a-x)**2+(b-z)**2;
        if(radius>22500)continue;
        nearest=Math.min(nearest,radius);
        const weight=1/(1+radius/5500)**2;
        total+=weight;sum+=weight*h;
      }
      if(total)y=lerp(sum/total,y,smoothstep(nearest,625,2304));
    }
    for(const [a,b,c,s,h] of grades){
      const dx=x-a,dz=z-b;
      const dist=Math.max(Math.abs(dx*c-dz*s)-26,Math.abs(dx*s+dz*c)-19);
      if(dist<16)y=lerp(h-.03,y,smoothstep(dist,0,16));
    }
    return y;
  }
  // Mask the coarse city only where the replacement mesh is present.
  g.fillStyle='#590000';
  for(const poly of data.region){trace(g,poly);g.fill()}
  const mask=g.getImageData(0,0,1024,2048).data;
  const zone=(x,z)=>Math.abs(x-78)<511&&Math.abs(z-204)<1023?mask[(Math.floor(z+820)*1024+Math.floor(x+434))*4]:0;
  const ink=canvas(2048,3408);
  ink.fillStyle='#e5eaf1';ink.fillRect(0,0,2048,3408);
  ink.scale(2,2);ink.translate(434,820);
  ink.lineJoin=ink.lineCap='round';
  for(const pass of [0,1,2])for(const [width,poly,id] of data.roads){
    const wide=width>=8&&id!==205065353;
    trace(ink,poly);
    ink.lineWidth=pass===0?width+1:pass===1?width:width*.55;
    ink.strokeStyle=pass===0?'#b4c1ce':pass===1?(wide?'#6e7580':'#c0c9d3'):(wide?'#545966':'#adb6c0');
    ink.stroke();
  }
  const land=new T.PlaneGeometry(1024,1704,256,426);
  const pos=land.attributes.position;
  for(let i=0;i<pos.count;i++){
    const x=78+pos.getX(i),z=32-pos.getY(i);
    pos.setXYZ(i,x,ground(x,z),z);
    land.attributes.uv.setY(i,(z+820)/1704);
  }
  land.computeVertexNormals();
  const road=new T.Mesh(land,new T.MeshStandardMaterial({map:texture(ink)}));
  style(road.material,'streets');road.receiveShadow=true;root.add(road);

  // Shared facade atlas. Dark rooms, drawn curtains and display windows are lit independently.
  const art=canvas(2048,2048),coords=[],panes=[],intensities=[];
  const names=['海の幸','珈琲と焼菓子','小樽硝子','北海道銘菓','洋菓子店','雪あかり','陶 芸','菓子工房','北の土産','茶 房','地酒','手打ち蕎麦'];
  const rect=(x,y,w,h,color)=>{art.fillStyle=color;art.fillRect(x,y,w,h)};
  for(let i=0;i<64;i++){
    art.save();art.translate(i%8*256,Math.floor(i/8)*256);
    const shop=i>=32, dark=i<14;
    rect(0,0,256,256,'#30292b');
    const glare=art.createLinearGradient(0,0,48,256);
    glare.addColorStop(0,dark?'#8194a3':pick(['#fff5ce','#fbdda4','#fff1e2','#c6dee9']));
    glare.addColorStop(1,dark?'#233549':'#947660');
    rect(9,9,238,238,glare);
    if(shop){
      for(let y of [151,184,217]){
        for(let x=13;x<166;x+=14)rect(x,y-14-rand()*9,12,23,pick(['#a45231','#eac77c','#47636b','#cf9976']));
        rect(7,y,162,6,'#533929');
      }
      rect(0,0,256,61,pick(['#6d3336','#274653','#375450','#67543b']));
      art.font='bold 33px serif';art.textAlign='center';art.fillStyle='#ffe5af';art.fillText(names[i%names.length],128,43,217);
      rect(174,59,7,190,'#473231');rect(192,151,3,42,'#f0c590');
      rect(11,68,232,7,'#ffeece');
    }else{
      for(let x=9;x<238;x+=8)if(x<27+i*2||x>226-i)rect(x,9,5,238,'#44455440');
      rect(8,62,240,4,'#414652');
    }
    rect(shop?94:127,shop?59:4,6,shop?193:245,'#3b3840');
    art.restore();
  }
  for(const [,poly,rawH,,pitched,spot] of data.buildings){
    const shape=poly.map(([x,z])=>new T.Vector2(x,z));
    if(!T.ShapeUtils.isClockWise(shape))shape.reverse();
    const bbox=new T.Box2().setFromPoints(shape);
    const {x,y:z}=bbox.getCenter(new T.Vector2());
    const base=ground(x,z),height=Math.max(3,rawH),top=base+height;
    obstacles.push({bbox,poly,top});
    const tone=pick([0x926858,0xd4bf98,0x806357,0xa8a398,0xb09a7b,0x6b7383,0x70584e]);
    const floors=Math.max(1,Math.round(height/3.18)),pitch=height/floors;
    for(const tri of T.ShapeUtils.triangulateShape(shape,[]))
      B.face(tri.map(i=>[shape[i].x,top+.14,shape[i].y]),snow);
    const activity=.26+rand()*.47;
    const cornice=pick([0x755546,0x635854,0x505968,0xa5967a]);
    const gable=pitched&&shape.length===4&&height<=10&&rand()<.74;
    if(gable){
      const pts=shape.map(a=>[a.x,top+.18,a.y]);
      const width=shape[0].distanceTo(shape[1]),depth=shape[1].distanceTo(shape[2]);
      if(width>depth)pts.push(pts.shift());
      const ridge=Math.min(width*.22,depth*.22,2.4);
      const peak=(a,b)=>[(a[0]+b[0])/2,a[1]+ridge,(a[2]+b[2])/2];
      const [a,b,c,d]=pts,first=peak(a,b),last=peak(c,d);
      B.face([a,b,first],tone);B.face([c,d,last],tone);
      B.face([a,first,last,d],snow);B.face([first,b,c,last],snow);
      B.beam(first,last,.094,snow);
      obstacles.at(-1).top+=ridge;
    }
    for(let i=0;i<shape.length;i++){
      const a=shape[i],b=shape[(i+1)%shape.length],len=a.distanceTo(b);
      if(len<.03)continue;
      const dx=(b.x-a.x)/len,dz=(b.y-a.y)/len,yaw=Math.atan2(-dz,dx);
      const at=(u,h,n=0)=>[a.x+u*dx-n*dz,h,a.y+u*dz+n*dx];
      const block=(u,h,n,w,H,d,k)=>B.box(...at(u,h,n),w,H,d,k,yaw);
      B.face([at(0,base-8),at(len,base-8),at(len,top),at(0,top)],tone,[.56,.56,1,1]);
      block(len/2,top,0,len+.07,.17,.31,0x4a484a);
      block(len/2,top+.13,0,len+.09,.13,.38,snow);
      if(len<2.36)continue;
      block(.22,base+height/2,.065,.076,height,.09,0x656164);
      const retail=-(spot[0]-a.x)*dz+(spot[1]-a.y)*dx>1&&len>3.15;
      if(len>5.8){
        if(!retail)block(len/2,base+.26,.037,len,.48,.11,cornice);
        for(let f=1;f<floors;f++)
          block(len/2,base+pitch*f,.056,len,.125,.17,cornice);
        const count=Math.max(1,Math.round(len/3.24));
        for(let j=0;j<=count;j+=3)
          block(.05+(len-.1)*j/count,top-(height-pitch)*.5,.05,.245,Math.max(.16,height-pitch),.23,cornice);
      }
      if(retail){
        block(len/2,base+pitch-.18,.34,len-.18,.2,.83,pitched?0x5a4141:0x384550);
        block(len/2,base+pitch-.049,.34,len-.18,.08,.82,snow);
      }
      for(let f=0;f<floors;f++){
        const shop=retail&&!f, bays=Math.max(1,Math.round(len/(shop?6.1:3.24)));
        const step=len/bays;
        for(let j=0;j<bays;j++){
          const mid=(j+.5)*step,half=step*(shop?.448:.31);
          const lo=base+f*pitch+(shop?.09:pitch*.27),hi=base+(f+1)*pitch-(shop?.32:pitch*.22);
          const occupied=rand()<activity*(.71+.35*Math.sin(f*1.83+x));
          const tile=shop?32+Math.floor(rand()*32):occupied?14+Math.floor(rand()*18):Math.floor(rand()*14);
          const power=tile<14?.009:shop?.34+rand()*.58:.16+rand()**2*.87;
          for(const [u,v] of [[0,0],[0,1],[1,0],[1,0],[0,1],[1,1]]){
            panes.push(...at(mid+(2*u-1)*half,v?lo:hi,.043));
            coords.push((tile%8+u*.984+.008)/8,(Math.floor(tile/8)+v*.984+.008)/8);
            intensities.push(power);
          }
          if(shop){
            pool(at(mid,base,1),4.2,'0,174,0');
            if(step>3.4 && rand()<.53){
              const u=mid-half+.16;
              B.beam(at(u,hi,.48),at(u,hi-.20,.48),.022,0x232934);
              B.orb(...at(u,hi-.39,.48),.157,.237,.157,pick([0xebc180,0xb92b22]));
              lights.push(...at(u,hi-.40,.60));
              block(u,hi-.63,.48,.115,.042,.115,0x32272a);
            }
          }
          else {
            block(mid,lo,.08,half*2+.13,.085,.23,snow);
            block(mid,hi,.079,half*2+.14,.11,.192,cornice);
            if(f>0&&j%4===1&&height>8){
              block(mid,lo-.35,.219,.774,.45,.382,0xb1aca5);
              block(mid,lo-.35,.416,.6,.31,.02,0x5f676c);
              block(mid,lo-.107,.215,.806,.06,.4,snow);
            }
          }
        }
      }
    }
    if(!gable&&inside(poly,x,z)){
      B.box(x,top+.57,z,1.44,.9,.94,0x64707a);
      B.box(x,top+1.07,z,1.53,.13,1.04,snow);
      B.beam([x-.43,top+.1,z],[x-.43,top+2.15,z],.069,0x514e54);
    }
  }
  const geo=new T.BufferGeometry();
  for(const [attr,values,n] of [['position',panes,3],['uv',coords,2],['power',intensities,1]])
    geo.setAttribute(attr,new T.Float32BufferAttribute(values,n));
  geo.computeVertexNormals();
  const glass=new T.MeshStandardMaterial({map:texture(art),side:T.DoubleSide});
  glass.onBeforeCompile=s=>{
    s.uniforms.dusk=U.night;
    s.vertexShader='attribute float power;varying float room;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nroom=power;');
    s.fragmentShader='varying float room;uniform float dusk;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*room*dusk;diffuseColor.rgb*=.62;');
  };
  root.add(new T.Mesh(geo,glass));
  for(const [x,z,a,b] of data.lamps){
    if(zone(x,z)>180)continue;
    const y=ground(x,z), head=[x+a,y+5.54,z+b];
    B.beam([x,y-.27,z],[x,y+5.32,z],.066,0x424851);
    B.beam([x,y+5.3,z],head,.045,0x424851);
    B.orb(...head,.32,.099,.19,0x576269,Math.atan2(-b,a));
    lights.push(head[0],head[1]-.1,head[2]);
    pool(head,12);
  }
  // Poles sit on the cleared outer shoulder, facing into the traffic lanes.
  for(let d=16;d<644;d+=29){
    if(Math.abs(d-70)<11||Math.abs(d-350)<12)continue;
    B.beam(p(d,-33.52,2.61),p(d,-33.52,8.82),.068,0x494953);
    B.beam(p(d,-33.52,8.81),p(d,-32.05,9.05),.058,0x5f6065);
    B.box(...p(d,-32.05,9.06),.31,.164,.77,0x626876,rot(d));
    lights.push(...p(d,-32.05,8.96));
    pool(p(d,-31.5,2.74),15,'0,189,0');
  }
  const parking=[...data.parking];
  for(const [x,z,dx,dz] of data.bays??[]){
    if(zone(x,z)>180)continue;
    const yaw=Math.atan2(-dz,dx);
    ink.save();ink.translate(x,z);ink.rotate(-yaw);
    ink.fillStyle='#acb6c1';ink.fillRect(-5.8,-2.6,11.6,5.2);
    for(let j=0;j<4;j++){
      const u=j*2.9-4.35;
      ink.fillStyle='#f6f0dd';ink.fillRect(u-1.45,-2.55,.19,5.1);
      const a=x+u*dx,b=z+u*dz;
      B.box(a+1.68*dz,ground(a,b)+.065,b-1.68*dx,1.32,.156,.2,0x777370,yaw);
      if(rand()<.72)parking.push([a,b,-dz,dx]);
    }
    ink.restore();
  }
  const palette=[0xd9d7cc,0x36516a,0x812f2f,0x262938,0xeceae6];
  for(const [x,z,a,b] of parking){
    if(zone(x,z)>180||Math.abs(ground(x+2*a,z+2*b)-ground(x-2*a,z-2*b))>.2)continue;
    const y=ground(x,z)-.06,r=Math.atan2(-b,a);
    B.box(x,y+.545,z,3.45,.68,1.52,pick(palette),r);
    B.box(x,y+1.12,z,2.25,.53,1.38,0x344353,r);
    B.box(x,y+1.43,z,2.34,.13,1.43,snow,r);
    for(let s of [-1,1])for(let n of [-.68,.68])
      B.orb(x+s*a-b*n,y+.27,z+s*b+a*n,.29,.29,.12,0x272630,r);
  }
  // Surveyed gaps clear of roads, parking and doorways.
  for(const [x,z,r] of data.courts??[]){
    const y=ground(x,z);
    if(zone(x,z)>172||Math.abs(ground(x+3,z)-y)+Math.abs(ground(x,z+3)-y)>.46)continue;
    const c=Math.cos(r),s=Math.sin(r);
    const at=(u,h,v)=>[x+u*c+v*s,y+h,z-u*s+v*c];
    const put=(u,h,v,w,hgt,depth,k)=>B.box(...at(u,h,v),w,hgt,depth,k,r);
    const stone=pick([0x726661,0x716d64,0x5b6268]),width=2.4+rand()*3.55;
    put(0,.19,1.76,width,.91,.42,stone);
    B.orb(...at(0,.68,1.76),width*.51,.085,.254,snow,r);
    for(let j=0;j<4;j++)B.orb(...at(width*(j-1.57)*.23,.024,1.34),.83,.16+rand()*.24,.38,snow,r);
    if(rand()<.38){
      put(1.4,.13,-.6,1.8,.65,.56,stone);
      for(let i=0;i<4;i++)put(1.4,.47,-.805+i*.14,1.89,.057,.123,0x875337);
      put(1.4,.659,-.334,1.89,.347,.065,0x754329);
    }
    if(rand()<.43){
      put(2.9,.31,1.02,.22,1.22,.22,0x29303a);
      put(2.9,.84,1.02,.224,.164,.224,0xeed599);
      lights.push(...at(2.9,.81,.888));pool(at(2.9,.81,1),3.35);
    }
    const tree=(u,h,v)=>at(-1.48+u,h,-.2+v);
    const bark=0x51463f,height=2.05+rand()*2.74;
    put(-1.48,.07,-.2,1.21,.48,1.28,stone);
    B.orb(...tree(0,.34,0),.708,.185,.727,snow);
    B.beam(tree(0,0,0),tree(0,height*.83,0),.069,bark);
    for(let j=0;j<9;j++){
      const angle=j*2.399+rand()*.41, spread=1.22-j*.058;
      const a=spread*Math.cos(angle),b=spread*Math.sin(angle);
      const h=height*(.28+.061*j);
      const fork=tree(a*.6,h+.39,b*.6);
      B.beam(tree(0,h,0),fork,.032,bark);
      B.beam(tree(0,h+.031,0),[fork[0],fork[1]+.03,fork[2]],.018,snow);
      for(let k of [-1,0,1])B.beam(fork,tree(a+b*.28*k,h+.76+rand()*.67,b-a*.32*k),.014,bark);
    }
  }
  const first=root.children.length;
  B.finish();
  for(const part of root.children.slice(first))style(part.material,'town');
  const amber=points(lights,2.32,0xffdbac);
  const cars=palette.map((color,j)=>{
    const car=vehicle(root,j===1,color);
    const {nose,spread}=car.userData;
    const lamp=new T.SpriteMaterial({map:halo,transparent:true,depthWrite:false,color:0xfff3cb,blending:T.AdditiveBlending});
    const tail=lamp.clone();tail.color.setHex(0xff3015);
    for(const side of [-1,1])for(const end of [-1,1]){
      const glow=new T.Sprite(end>0?lamp:tail);
      glow.position.set((nose+.07)*end,.68,side*spread);
      glow.scale.setScalar(end>0?1.45:.7);car.add(glow);
    }
    const beam=new T.Mesh(new T.PlaneGeometry(12,3.2),new T.MeshBasicMaterial({map:halo,depthWrite:false,transparent:true,blending:T.AdditiveBlending}));
    beam.rotation.x=-Math.PI/2;beam.position.set(5.6,.012,0);car.add(beam);
    const mats=new Set();
    car.traverse(o=>{if(o.material){o.material.transparent=true;mats.add(o.material)}});
    return {car,mats,lamp,tail,beam};
  });

  const curve=new T.CatmullRomCurve3(data.street.map(([x,z])=>new T.Vector3(x,0,z)));
  const length=curve.getLength(), strip=document.createElement('div');
  strip.id='walk-strip';strip.hidden=true;
  strip.innerHTML='<button type="button">Ⅱ</button><input type="range" min="0" step=".1"><button type="button">1×</button><output></output>';
  document.querySelector('#local-shots').after(strip);
  const [pause,seek,speed,read]=strip.children;
  let distance=length*.549,playing=true,rate=1,last=0,prior;
  seek.max=length;
  pause.onclick=()=>{if(distance>=length)distance=0;playing=!playing};
  seek.oninput=()=>distance=+seek.value;
  speed.onclick=()=>{rate=rate===4?1:rate*2;speed.textContent=rate+'×'};
  function sample(d,side=0){
    const u=T.MathUtils.clamp(d/length,0,1),v=curve.getPointAt(u),dir=curve.getTangentAt(u);
    v.x-=dir.z*side;v.z+=dir.x*side;
    v.y=ground(v.x,v.z);
    return {v,dir};
  }
  function pose(){
    const {v,dir}=sample(distance,-1.3);
    v.y+=1.79;
    const aim=v.clone().addScaledVector(dir,11).add(new T.Vector3(-dir.z*4.1,.47,dir.x*4.1));
    aim.y=ground(aim.x,aim.z)+2.29;
    return {v,aim};
  }
  // Flattened snow tracks follow the local tangent on either side of the walk.
  const tracks=batch(root);
  for(let i=5;i<length/.56-3;i++){
    for(const side of [-3,-.38,2.9]){
      if(rand()<.28)continue;
      const {v,dir}=sample(i*.56,side+.39*Math.sin(i*.032+side)+(i%2?.098:-.098));
      const poly=[];
      for(let j=0;j<7;j++){
        const u=.137*Math.cos(j*2*Math.PI/7),w=.053*Math.sin(j*2*Math.PI/7);
        const x=v.x+u*dir.x-w*dir.z,z=v.z+u*dir.z+w*dir.x;
        poly.push([x,ground(x,z)+.016,z]);
      }
      tracks.face(poly,0x9099a7);
    }
  }
  const prints=tracks.finish();
  prints.castShadow=false;
  style(prints.material,'streets');
  const parties=Array.from({length:6},()=>pedestrians(root));
  return {
    enter(key){
      strip.hidden=key!=='place_walk';
      if(strip.hidden)return;
      prior=pose();last=0;
      Object.assign(presets.place_walk,{p:prior.v.toArray(),t:prior.aim.toArray()});
    },
    tick(now,camera,controls,fly){
      if(strip.hidden)return;
      if(last&&playing&&!fly)distance=Math.min(length,distance+1.45*rate*Math.min(.1,(now-last)/1000));
      if(distance>=length)playing=false;
      last=now;
      const next=pose();
      if(fly){fly.p1.copy(next.v);fly.t1.copy(next.aim)}
      else{
        camera.position.sub(prior.v).add(next.v);
        controls.target.sub(prior.aim).add(next.aim);
      }
      presets.place_walk.t=next.aim.toArray();
      prior=next;seek.value=distance;
      seek.setAttribute('aria-label',state.lang==='en'?'Street position':'商街进度');
      pause.textContent=playing?'Ⅱ':'▶';
      read.textContent=Math.round(distance)+' / '+Math.round(length)+' m';
    },
    floor(x,z){
      const pixel=zone(x,z);
      if(pixel<32)return null;
      let y=pixel>180?null:ground(x,z)+1.34;
      for(const {bbox,poly,top} of obstacles){
        if(x<bbox.min.x||x>bbox.max.x||z<bbox.min.y||z>bbox.max.y)continue;
        if(inside(poly,x,z))y=Math.max(y,top+2.46);
      }
      return y;
    },
    update(t){
      const night=U.night.value;
      amber.opacity=night*1.5*state.glow/100;
      cars.forEach(({car,mats,lamp,tail,beam},j)=>{
        const direction=j%2?1:-1;
        const d=((j*137+direction*t*7)%650+650)%650;
        car.position.set(...p(d,-28-2.26*direction,2.74));
        car.rotation.y=rot(d)+(direction<0?Math.PI:0);
        const fade=smoothstep(Math.min(d,650-d),0,26);
        for(const m of mats)m.opacity=fade;
        lamp.opacity=tail.opacity=fade*night*2;
        beam.material.opacity=fade*night*.55;
      });
      if(!state.preset.startsWith('place_'))return;
      parties.forEach((crowd,j)=>{
        crowd.begin();
        for(let i=0;i<7;i++){
          const phase=t*.049+j+i*.54;
          const d=19+((j*7+i)*18)+Math.sin(phase)*12;
          const {v,dir}=sample(d,i%2?-3.1:2.96);
          const pace=Math.cos(phase);
          crowd.draw(i,v,Math.atan2(dir.x,dir.z)+(pace<0?Math.PI:0),Math.abs(pace),d);
        }
        crowd.end();
      });
    }
  };
}
function inside(poly,x,z){
  let hit=false;
  for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    const [a,b]=poly[i],[c,d]=poly[j];
    if((b>z)!==(d>z)&&x<(c-a)*(z-b)/(d-b)+a)hit=!hit;
  }
  return hit;
}
