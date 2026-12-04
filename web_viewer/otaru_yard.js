import * as T from 'three';
import {assembly} from './otaru_lifts.js?v=20';
import {patchSampler} from './otaru_skiers.js?v=21';
import {pedestrians,guestPeriod,trips} from './otaru_boarding.js?v=34';

const V=T.Vector3, {smoothstep,euclideanModulo}=T.MathUtils;
const lot=(x,z)=>new V(x-2164,0,z+2193);

// An unsigned compression field in world metres. Render it on the actual snow
// triangles so neither footprints nor tyre tracks float on the graded approach.
function snowPrints(route,local,bays,top,paths){
  const c=document.createElement('canvas'),scale=top?21:28;
  c.width=84*scale;c.height=74*scale;
  const g=c.getContext('2d');
  g.fillStyle='#000';g.fillRect(0,0,c.width,c.height);
  g.scale(scale,scale);g.translate(top?2426:2212,top?-2816:-2148);
  g.lineCap=g.lineJoin='round';g.strokeStyle=g.fillStyle='white';
  let seed=45;
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  function line(points,offset,width,alpha){
    g.lineWidth=width;g.globalAlpha=alpha;g.beginPath();
    points.forEach((p,i)=>{
      const v=points[Math.min(i+1,points.length-1)].clone().sub(points[Math.max(0,i-1)]).normalize();
      const x=p.x-v.z*offset,z=p.z+v.x*offset;
      if(i)g.lineTo(x,z);else g.moveTo(x,z);
    });
    g.stroke();
  }
  function tracks(points,age=1){
    const curve=new T.CatmullRomCurve3(points),ps=curve.getSpacedPoints(Math.ceil(curve.getLength()*6));
    line(ps,0,3.14,.026*age);line(ps,0,2.34,.07*age);
    for(const j of [-1,1]){
      const off=.738*j;
      line(ps,off,.39,.13*age);line(ps,off,.205,.36*age);
      g.setLineDash([.063,.135]);line(ps,off,.16,.27*age);g.setLineDash([]);
      for(const v of [-.075,.066])line(ps,off+v,.037,.36*age);
    }
  }
  // West lot: wheel pairs fan out from two opened gaps along the side road.
  for(const [x,z] of bays){
    if(z<-32){
      tracks([lot(-35,-42),lot(x-5,-43),lot(x-.5,z-2),lot(x+.16,z+1.3)],.72);
    }else{
      const south=z>-5,dx=south?-42:-39,dz=south?-4:-20;
      const row=south?(x+35)*.15-5.78:-25+(x+32)*.08;
      tracks([lot(dx-2,dz+(rand()-.5)*.57),lot(dx,dz),lot(x-3.65,row),lot(x-.03,z-2.34),lot(x-.17,z+1.25)],.81);
      tracks([lot(dx,dz),lot(x-3.1,z+2.64),lot(x-.27,z+1.41),lot(x+.18,z-1.5)],.52);
    }
  }
  for(let j=0;!top&&j<4;j++){
    const n=j*.34;
    tracks([lot(-44,-5+n),lot(-40,-4+n),lot(-35,1.5+n),lot(-29,3.42+n),lot(-24,3.98+n),lot(-20,1+n),lot(-22,-3+n)],.31);
  }
  // The compacted walking lanes meet the stairs and entrance mat.
  const path=route.getSpacedPoints(420);
  if(!top){line(path,0,1.24,.062);line(path,0,.89,.072);}
  function prints(curve,pass){
    const L=curve.getLength();
    for(let i=0,d=.14;d<L;i++,d+=.405+rand()*.12){
      const p=curve.getPointAt(d/L),t=curve.getTangentAt(d/L);
      const sign=i%2?1:-1;
      const offset=.107*sign+(pass?.24*Math.sin(d*.51)+.087:0)+.055*(rand()-.5);
      g.save();g.translate(p.x-t.z*offset,p.z+t.x*offset);
      g.rotate(Math.atan2(t.z,t.x)+sign*.082+(rand()-.5)*.17);
      g.globalAlpha=(pass?.42:.74)*(.68+.32*rand());
      g.beginPath();g.ellipse(.041,0,.117,.071,0,0,7);g.fill();
      g.fillRect(-.137,-.047,.092,.094);
      g.restore();
    }
  }
  if(top)for(const [p] of paths.slice(0,3)){
    line(p.getSpacedPoints(80),0,1.63,.046);prints(p,0);
  }else {
    prints(route,0);prints(route,1);
    for(const [x,z] of [[-11.14,23.42],[-13.69,25.49]])
      prints(new T.CatmullRomCurve3([local(-13.55,17),local(-13.55,20.16),local(x,z)]),0);
  }
  for(const [x,z] of bays.slice(0,3))
    prints(new T.CatmullRomCurve3([lot(x+1.16,z),lot(x+1.07,z+2.44),lot(-22,4.96)]),0);
  if(!top)for(const x of [-24.25,-21.95,-17.35]){
    tracks([local(0,26.4),local(x+3,26.6),local(x+.05,25),local(x,21.8)],.70);
    prints(new T.CatmullRomCurve3([local(x+1,22),local(x+1.22,20.3),local(-13.36,19.55),local(-13.42,13)]),0);
  }

  const texture=new T.CanvasTexture(c);
  texture.flipY=false;texture.anisotropy=8;return texture;
}

function surface(mesh,tex,snow,carve,top){
  const m=mesh.material,old=m.onBeforeCompile,cache=m.customProgramCacheKey();
  m.customProgramCacheKey=()=>cache+'/yard/'+top+snow+'/'+carve;
  m.onBeforeCompile=(s,r)=>{
    old.call(m,s,r);
    const sampler=top?'summitPrints':'packedSnow';
    if(!s.vertexShader.includes('varying vec3 yardPos;')){
    s.vertexShader='varying vec3 yardPos;varying vec3 gateP;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nyardPos=(modelMatrix*vec4(position,1.)).xyz;gateP=position;');
    s.fragmentShader='varying vec3 yardPos;varying vec3 gateP;\n'+s.fragmentShader;
    }
    s.fragmentShader='uniform sampler2D '+sampler+';\n'+s.fragmentShader;
    if(carve)s.fragmentShader=s.fragmentShader.replace('#include <clipping_planes_fragment>',
      `#include <clipping_planes_fragment>\nif(abs(gateP.x+13.)<1.19&&gateP.z>11.81&&gateP.z<12.55&&gateP.y> ${top?-9.956:-7.956}&&gateP.y< ${top?-7.54:-5.54})discard;`);
    if(!snow)return;
    s.uniforms[sampler]={value:tex};
    s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    { vec2 yardUV=(yardPos.xz-${top?'vec2(-2426.,2816.)':'vec2(-2212.,2148.)'})/vec2(84.,74.);
    if(all(greaterThan(yardUV,vec2(0.)))&&all(lessThan(yardUV,vec2(1.)))&&yardPos.y<${top?'472.':'203.'}){
      vec2 texel=1./vec2(${tex.image.width}.,${tex.image.height}.);
      float h=texture2D(${sampler},yardUV).r;
      vec2 grad=vec2(texture2D(${sampler},yardUV+vec2(texel.x,0)).r-h,
                     texture2D(${sampler},yardUV+vec2(0,texel.y)).r-h);
      vec2 seed=fract(floor(yardUV*vec2(2660.,2240.))*vec2(.1271,.1817));
      float grit=fract(dot(seed,seed.yx+37.9)*18.);
      float soft=${top?'1.':'smoothstep(-2209.,-2204.,yardPos.x)'};
      float slush=.073*sin(dot(yardPos.xz,vec2(5.1,1.6)))+.055*cos(dot(yardPos.xz,vec2(13.,4.)));
      float packed=clamp(pow(h,.78)*(.74+.38*grit+slush)*soft,0.,1.);
      grad*=soft;
      diffuseColor.rgb*=mix(vec3(1.),vec3(.24,.30,.394),packed);
      normal=normalize(normal+mat3(viewMatrix)*vec3(grad.x,0.,grad.y)*1.24);
      roughnessFactor=mix(roughnessFactor,.46,packed); }
    }`);
  };
  m.needsUpdate=true;
}

function entrance(st,plaque,top){
  const metal=0xb5bdc2;
  const shell=new T.Mesh(assembly(box=>{
    box(-13,-6.74,8.88,3,2.59,.12,0x372b29);
    for(const k of [-1,1]){
      box(-13+1.23*k,-6.72,10.57,.14,2.57,3.23,0x94785e);
      box(-13+1.19*k,-6.77,12.216,.074,2.47,.164,metal);
    }
    box(-13,-7.961,10.69,2.47,.057,3.4,0x817873);
    box(-13,-7.942,12.69,2.34,.046,.97,0x414852);
    box(-13,-5.514,12.24,4.68,.113,.23,metal);
    box(-13,-5.295,12.275,2.67,.366,.105,0x263744);
    for(let i=-6;i<=6;i++)box(-13+i*.17,-6.69,8.96,.097,2.46,.065,0x7d5945);
  }),new T.MeshStandardMaterial({vertexColors:true}));
  st.add(shell);plaque(st,'ようこそ 天狗山へ',2.31,.24,-13,-5.28,12.342,0,'#ffdf9d',false,!top);
  const leaf=assembly(box=>{
    box(0,0,0,1.158,2.36,.054,0x3c5162);
    for(const sign of [-1,1]){
      box(sign*.564,0,.038,.051,2.36,.046,metal);
      box(0,sign*1.16,.038,1.15,.048,.046,metal);
    }
    box(0,-.21,.049,1.145,.068,.04,metal);
    box(0,-1.08,.062,1.16,.13,.04,metal);
    box(0,.102,.052,.61,.03,.02,0xedc592);
  });
  const doors=[-1,1].map(k=>{
    const mesh=new T.Mesh(leaf,new T.MeshStandardMaterial({vertexColors:true,roughness:.42}));
    st.add(mesh);mesh.position.set(-13,-6.735,12.302);
    return t=>mesh.position.x=-13+k*(.58+t*1.135);
  });
  return amount=>doors.forEach(d=>d(amount));
}

export function rack(root,count){
  const navy=0x193243,white=0xfff4d4;
  // Vertex white selects the individual ski paint. Rucksacks cinch the two
  // boards to diagonal straps, with raised bindings, curled tips and poles.
  const g=assembly((box,beam,sphere)=>{
    sphere(0,1.07,-.173,.174,.242,.114,navy);
    for(const side of [-1,1]){
      beam([side*.13,.91,.129],[side*.153,1.26,.101],.018,navy);
      beam([side*.146,1.262,.1],[side*.115,1.25,-.22],.019,navy);
      const x=.056*side,z=-.301;
      box(x,1.205,z,.094,1.66,.032,0xffffff);
      sphere(x,.38,z,.047,.06,.017,navy);
      sphere(x,2.042,z-.014,.05,.092,.029,0xffffff);
      for(const v of [1.89,1.94,.57,.62])box(x,v,z-.02,.096,.029,.011,white);
      box(x,1.616,z-.019,.018,.358,.008,navy);
      for(const v of [.99,1.27]){
        box(x,v,z-.038,.077,.11,.052,navy);
        box(x,v+.025,z-.069,.031,.045,.022,white);
      }
      beam([side*.15,.533,z],[side*.139,1.706,z],.011,navy);
      sphere(side*.15,.611,z,.047,.012,.047,0xf6af29);
      box(side*.14,1.688,z,.036,.108,.033,navy);
    }
  });
  // Tilt only the equipment, keeping the rucksack and straps on the shoulders.
  const p=g.attributes.position;
  for(let j=0;j<p.count;j++)if(p.getZ(j)<-.28){
    const x=p.getX(j),y=p.getY(j)-1.1;
    p.setXY(j,x*.9659+y*.2588,1.1+y*.9659-x*.2588);
  }
  g.computeVertexNormals();
  const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.49});
  mat.onBeforeCompile=s=>s.vertexShader=s.vertexShader.replace('#include <color_vertex>',
    '#include <color_vertex>\nif(min(color.b,min(color.g,color.r))<.99)vColor.rgb=color.rgb;');
  const mesh=new T.InstancedMesh(g,mat,count);
  [0xffb226,0xf45028,0x13b0c7,0xe34157,0xeaad29,0x32b4bd].slice(0,count).forEach((k,j)=>mesh.setColorAt(j,new T.Color(k)));
  mesh.castShadow=true;mesh.frustumCulled=false;root.add(mesh);return mesh;
}

// Reconstruct the last eight planted boots from distance, including when
// scrubbing or playing faster. Older imprints blend into the packed path.
function recentSteps(root,curve,ground,inv,count,top){
  const keep=8,geo=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2);
  const weight=new T.InstancedBufferAttribute(new Float32Array(count*keep),1);
  geo.setAttribute('stepWeight',weight);
  const mat=new T.MeshBasicMaterial({color:0x385173,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
  mat.onBeforeCompile=s=>{
    s.vertexShader='attribute float stepWeight;varying vec3 sole;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nsole=vec3(position.xz*2.,stepWeight);');
    s.fragmentShader='varying vec3 sole;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      float toe=length(vec2(sole.x/.94,(sole.y-.24)/.74));
      float heel=length(vec2(sole.x/.81,(sole.y+.61)/.36));
      float tread=.86+.14*sin(sole.y*33.+abs(sole.x)*4.);
      diffuseColor.a*=sole.z*tread*(1.-smoothstep(.78,1.,min(toe,heel)));`);
  };
  const mesh=new T.InstancedMesh(geo,mat,count*keep);
  mesh.frustumCulled=false;root.add(mesh);
  const p=new V(),f=new V(),right=new V(),q=new V(),up=new V(0,1,0),m=new T.Matrix4(),size=new V();
  return (id,h,t,L)=>{
    const steps=Math.round(L/(.94*h))*2;
    for(let j=0;j<keep;j++){
      const n=Math.floor(t*steps)-j,progress=euclideanModulo(n/steps,1);
      const age=t*steps-n;
      curve.getPointAt(progress,p);curve.getTangentAt(progress,f);
      right.crossVectors(up,f);p.addScaledVector(right,(n%2?.103:-.103)*h).addScaledVector(f,.271*h);
      q.copy(p).applyMatrix4(inv);
      const k=id*keep+j;
      if(top?q.z<21.9:(q.z>15||q.x<3)){weight.setX(k,0);continue;}
      p.y=ground(p.x,p.z)+.012;
      for(const v of [right,f])v.y=(ground(p.x+v.x*.12,p.z+v.z*.12)-ground(p.x-v.x*.12,p.z-v.z*.12))/.24;
      m.makeBasis(right,up,f).setPosition(p).scale(size.set(.149*h,1,.301*h));
      mesh.setMatrixAt(k,m);weight.setX(k,.58*smoothstep(age,0,.15)*(1-smoothstep(age,3,keep)));
    }
    weight.needsUpdate=mesh.instanceMatrix.needsUpdate=true;
  };
}

// Local illustrated boards on timber posts. The map is a schematic, not
// navigational data. Both stations use the same route and a different pin.
function visitorGuide(scene,top,local,level){
  const [x,z]=top?[-7.3,22.9]:[-4.39,21.2],g=new T.Group(),p=local(x,z);
  p.y=level(p.x,p.z);g.position.copy(p);g.lookAt(local(x-1.3,z+4).setY(p.y));scene.add(g);
  const material=new T.MeshStandardMaterial({vertexColors:true});
  const support=new T.Mesh(assembly((box,beam)=>{
    for(const s of [-1,1]){
      box(s*.893,.971,0,.103,2.415,.114,0x624437);
      box(s*.893,.126,0,.155,.296,.162,0x354251);
    }
    box(0,1.391,0,2.154,1.423,.141,0x634438);
    box(0,2.14,0,2.302,.114,.421,0x35404d);
    box(0,2.229,0,2.331,.097,.446,0xe2f1fc);
  }),material);support.castShadow=true;g.add(support);
  const cv=document.createElement('canvas');cv.width=512;cv.height=320;
  const c=cv.getContext('2d');c.fillStyle='#163449';c.fillRect(0,0,512,320);
  c.fillStyle='#ffedc5';c.font='bold 32px serif';c.fillText('小樽天狗山',23,49);
  c.font='14px sans-serif';c.fillText('O T A R U    T E N G U Y A M A',277,46);
  for(let k=0;k<3;k++){
    c.fillStyle=['#8bb3c6','#deeafb','#a8c6d2'][k];c.beginPath();c.moveTo(0,320);
    for(let i=0;i<=512;i+=4)c.lineTo(i,107+k*32+i*.25+18*Math.sin(i*.023+k));
    c.lineTo(512,320);c.fill();
  }
  c.strokeStyle='#aa302c';c.lineWidth=4;c.beginPath();c.moveTo(96,118);c.lineTo(414,224);c.stroke();
  for(const [x,y,name,active] of [[96,118,'山頂駅',top],[414,224,'山麓駅',!top]]){
    c.fillStyle=active?'#b43125':'#163449';c.beginPath();c.arc(x,y,10,0,Math.PI*2);c.fill();c.fillRect(x-50,y+19,100,40);
    c.fillStyle='#fff9e1';c.font='bold 21px sans-serif';c.fillText(name,x-32,y+47);
  }
  c.fillStyle='#163449';c.font='bold 18px sans-serif';c.fillText('ROPEWAY    /    735 m',23,294);
  const map=new T.CanvasTexture(cv);map.colorSpace=T.SRGBColorSpace;
  const board=new T.Mesh(new T.PlaneGeometry(2.048,1.28),new T.MeshBasicMaterial({map}));g.add(board);board.position.set(0,1.39,.076);
  if(!top)return;
  const scope=new T.Mesh(assembly((box,b,s)=>{
    const iron=0x344559,alloy=0x8e9fae;
    b([0,-.16,0],[0,.122,0],.204,iron);b([0,.11,0],[0,1.114,0],.086,alloy);
    box(0,1.148,0,.207,.175,.189,iron);
    for(const sign of [-1,1]){
      b([0,1.13,0],[sign*.153,1.42,0],.038,iron);
      const x=.081*sign;
      b([x,1.45,-.207],[x,1.38,.284],.087,alloy);
      b([x,1.38,.281],[x,1.376,.303],.078,0x20384c);
      b([x*.66,1.45,-.209],[x*.59,1.454,-.275],.039,iron);
    }
    s(0,1.49,.095,.129,.04,.21,0xe2ebf9);
  }),material);
  const s=local(2.04,31.53);s.y=level(s.x,s.z);scope.position.copy(s);scope.lookAt(local(5,31.53).setY(s.y));scope.castShadow=true;scene.add(scope);
}

function stationTrim(st,plaque,top){
  const ink=0x223d47,cedar=0x724936,snow=0xebf2ff,amber=0xffc576;
  const mesh=new T.Mesh(assembly((box,b,s)=>{
    // Timber-backed guide panels on the blank return walls beside the vestibule.
    for(const x of [-9.37,-16.63]){
      box(x,-6.31,11.991,1.24,2.76,.082,ink);
      for(let j=0;j<13;j++)box(x-.558+j*.093,-6.31,12.052,.071,2.74,.074,cedar);
      box(x,-6.31,12.115,1.032,1.38,.077,ink);
      box(x,-6.28,12.16,.908,.016,.01,amber);
      box(x,-5.20,12.192,.188,.438,.191,0xffd9a1);
      for(const y of [-5.43,-4.97])box(x,y,12.194,.232,.041,.239,ink);
      box(x,-4.921,12.194,.245,.067,.237,snow);
      for(const d of [-.091,.091])box(x+d,-5.2,12.294,.014,.44,.014,ink);
    }
    for(let j=0;j<26;j++){
      const x=-17.24+j*.327,h=.14+.151*Math.abs(Math.sin(j*7.08));
      if(j<3||j>22)b([x,-4.374,12.48],[x,-4.37-h,12.48],.014,0xccdeed);
      s(x,-3.648,12.509,.264,.067+.038*Math.sin(x*2.4),.101,snow);
    }
    // Staggered eave supports, recessed downlights and downpipes.
    for(const x of [-16.81,-15.86,-10.14,-9.19]){
      b([x,-4.73,12.04],[x,-4.411,12.491],.036,ink);
      box(x,-4.415,12.29,.272,.03,.18,amber);
    }
    for(const x of [-17.34,-8.66]){
      b([x,-7.96,11.72],[x,-3.52,11.72],.058,0x623634);
      for(let j=0;j<4;j++)box(x,-7.85+j,11.715,.14,.053,.141,ink);
    }
    // A pair of poles beside each rack, with baskets, grips and tips.
    for(let j=0;j<4;j++){
      const x=-10.28+j*.119;
      b([x,-7.96,12.99],[x+.07,-6.72,12.76],.012,0x899198);
      s(x,-7.86,12.971,.042,.017,.042,ink);
      b([x+.06,-6.88,12.79],[x+.07,-6.72,12.76],.025,ink);
    }
  }),new T.MeshStandardMaterial({vertexColors:true,roughness:.81}));
  mesh.castShadow=mesh.receiveShadow=true;st.add(mesh);
  for(const [x,ja,en,num] of [[-9.37,top?'展望台':'乗車券',top?'LOOKOUT':'TICKETS','01'],
                               [-16.63,top?'カフェ':'スキー',top?'TENGUU CAFE':'RENTAL','02']]){
    for(const [label,y,w,h,k] of [[num,-5.96,.52,.395,'#fbc881'],[ja,-6.511,.87,.198,'#fff9f1'],[en,-6.777,.864,.094,'#d6ecff']])
      plaque(st,label,w,h,x,y,12.169,0,k,false,!top);
  }
}
function summitPaths(local){
  return Array.from({length:6},(_,j)=>{
    const branch=j%3,peer=j>=3?1:0;
    // Out-and-back paths to separate destinations. Both directions use
    // the same compacted trail outside, with passing space on the stairs.
    const end=[[1.66-2.18*peer,27.16+1.67*peer],[-9.28-peer*1.73,40.22],[-23.02+peer*2.18,32.36]][branch];
    const elbow=[[-5.83,26.15],[-11.12,31.11],[-17.47,28.82]][branch];
    return [0,1].map(back=>{
      const x=-12.45-1.10*back;
      const p=new T.CatmullRomCurve3([local(x,9.67),local(x,13),local(x,18.4),local(x,22),
        local(elbow[0]-back*.76,elbow[1]+back*.63),local(...end)]);
      p.arcLengthDivisions=300;return p;
    });
  });
}
function summitProps(scene,local,ground,plaque){
  // Short lookout railing and a rest bench, clear of the downhill route.
  const foot=(x,z,h=0)=>{const p=local(x,z);p.y=ground(p.x,p.z)+h;return p;};
  const g=assembly((box,beam)=>{
    const line=(a,b,d,k)=>beam(a.toArray(),b.toArray(),d,k);
    for(let j=0;j<5;j++){
      const z=24+j*2;
      line(foot(2.96,z,-.15),foot(2.96,z,1.15),.061,0x523e39);
      if(j)for(const [h,d,k] of [[.51,.044,0x566378],[1.04,.065,0x653d31],[1.10,.058,0xe5efff]])
        line(foot(2.96,z-2,h),foot(2.96,z,h),d,k);
    }
    for(const x of [-23.32,-20.1])for(const z of [33.25,33.61])
      line(foot(x,z,-.12),foot(x,z,z>33.5?.84:.41),.048,0x3c4b5b);
    for(let j=0;j<6;j++){
      const z=33.25+Math.min(j,3)*.12,h=.42+Math.max(j-3,0)*.16;
      line(foot(-23.51,z,h),foot(-19.89,z,h),.057,0x94694a);
    }
  });
  const mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true}));
  mesh.castShadow=true;scene.add(mesh);
  const post=new T.Group();post.position.copy(foot(-9.95,42.1));post.lookAt(foot(-12.4,18.8).setY(post.position.y));scene.add(post);
  post.add(new T.Mesh(assembly((box)=>{
    for(const x of [-.68,.68])box(x,1,0,.091,2.52,.1,0x63463a);
    box(0,1.63,0,2.25,.657,.156,0x273c4e);
    box(0,2.005,0,2.31,.11,.19,0xe9f3ff);
  }),new T.MeshStandardMaterial({vertexColors:true})));
  plaque(post,'ダイナミックコース',1.95,.17,0,1.758,.086,0,'#ffe6aa');
  plaque(post,'◆   DYNAMIC COURSE',1.8,.121,0,1.503,.086,0,'#ffffff');
}
function summitMotion(seconds,j,paths,local,base=false){
  const friend=j%3===0;
  const start=base?(j?27:23):[0,12,18,3.7,58,76][j];
  // Reappear only after leaving the platform at the home terminal.
  const arrived=680+(base?guestPeriod/2:0);
  const age=euclideanModulo(seconds-arrived-start,friend?guestPeriod:120);
  const [out,back]=paths[j],dur=out.getLength()/(1.08+.046*(j%3));
  const dwell=(friend?guestPeriod/2:0)+(base?(j?279:274):j===0?265.7:[260.7,17.8,26.2][j%3]);
  const inbound=age>dur+dwell;
  const u=inbound?(age-dur-dwell)/dur:age/dur;
  const curve=inbound?back:out;
  const ramp=x=>x<.07?x*x/.14:x>.93?.93-(1-x)**2/.14:x-.035;
  const f=ramp(Math.min(1,u))/.93;
  const pos=curve.getPointAt(inbound?1-f:f),dir=curve.getTangentAt(inbound?1-f:f);
  if(inbound)dir.negate();
  let angle=Math.atan2(dir.x,dir.z),photo=0;
  if(!inbound&&u>=1){
    const look=j%3===0?paths[3-j][0].getPointAt(1).sub(pos):local(1,0).sub(local(0,0)),a=age-dur;
    const to=Math.atan2(look.x,look.z)+(j%3===2?.71:0);
    const mix=(a,b,w)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*w;
    angle=mix(angle,to,smoothstep(a,0,2));
    const r=back.getTangentAt(1);
    angle=mix(angle,Math.atan2(-r.x,-r.z),smoothstep(a,dwell-2,dwell));
    if(friend){
      const cycle=euclideanModulo(age+start-(base?43:28),36);
      const ready=smoothstep(a,1,2)*(1-smoothstep(a,dwell-5,dwell-3));
      photo=ready*smoothstep(cycle,1,2.23)*(1-smoothstep(cycle,10.2,11.4));
      // Look towards the bay (or ropeway) between portraits.
      const sight=local(base?-7:8,base?-3:0).sub(local(0,0));
      angle=mix(angle,Math.atan2(sight.x,sight.z),ready*smoothstep(cycle,15,18)*(1-smoothstep(cycle,32,35)));
    }
  }
  return {pos,angle,photo,walk:smoothstep(u,0,.07)*(1-smoothstep(u,.93,1)),dist:f*curve.getLength(),hidden:inbound&&u>=1};
}

export function stationYard(scene,st,bays,plaque,top=false){
  const root=new T.Group();scene.add(root);root.name=top?'Summit visitors':'Mountain visitors';
  st.updateWorldMatrix(true,true);
  const inv=st.matrixWorld.clone().invert();
  const local=(x,z)=>new V(x,0,z).applyMatrix4(st.matrixWorld).setY(0);
  // Cross below the cable, outside the retaining walls and ski fence.
  // Use adjacent lanes on the stair and turn around inside the vestibule.
  const paths=top?summitPaths(local):null;
  const curve=top?paths[0][0]:new T.CatmullRomCurve3([
    lot(-35,1.44),lot(-32,2.10),lot(-27,3.31),lot(-22,4.04),
    local(8,-14),local(6.8,-8),local(6.65,4),local(5.4,15),
    local(1,18.43),local(-8.3,18.4),local(-11.75,18.22),local(-12.45,17.1),
    local(-12.45,14.23),local(-12.45,11),local(-12.45,10),local(-13,9.65),
    local(-13.55,10),local(-13.55,11),local(-13.55,14.23),local(-13.55,17.1),
    local(-12.55,19.25),local(-8.3,19.69),local(1,19.7),
    local(6.64,15.54),local(7.99,4),local(8.14,-8),local(9.38,-14),
    lot(-22,5.36),lot(-27,4.65),lot(-32,3.46),lot(-35,2.81),lot(-35.69,2.10)
  ],true);
  curve.arcLengthDivisions=1400;
  const length=curve.getLength(),powder=scene.getObjectByName('Tengu powder');
  const ground=patchSampler(powder.geometry),q=new V();
  function level(x,z){
    let h=ground(x,z);q.set(x,0,z).applyMatrix4(inv);
    if(!top&&q.x> -26.6&&q.x<.6&&q.z>=19.93&&q.z<=28.07)h=Math.max(h,200.346);
    if(Math.abs(q.x+13)<2.395&&q.z>9&&q.z<21.68){
      const step=Math.max(0,Math.floor((q.z-14.20)/.34));
      h=Math.max(h,(top?471.03:202.03)-step*.17+(q.z<13.17?.039:0));
    }
    return h;
  }
  const prints=snowPrints(curve,local,bays,top,paths);
  surface(powder,prints,true,false,top);
  st.traverse(o=>{
    if(o.isMesh&&['Glaze','Chrome','Tile','Zinc','Iron','Powder'].includes(o.material.name))
      surface(o,prints,o.material.name==='Powder',true,top);
  });
  const portal=new T.Group();st.add(portal);
  if(top)portal.position.y=-2;
  const open=entrance(portal,plaque,top);stationTrim(portal,plaque,top);
  const offsets=[4.2,8.36,length-14.3,length*.48-4.5,length*.5+2.1,length*.72];
  const street=[];
  if(!top)for(const j of [0,3])street[j]=[0,1].map(back=>{
    const x=-13.55+1.1*back;
    return new T.CatmullRomCurve3([local(x,9.67),local(x,13),local(x,18.35),local(x,20.16),j?local(-13.69,25.49):local(-11.14,23.42)]);
  });
  const first=trips[top?0:2].first;
  const ids=top?[first,2,1,first+1,4,7]:[0,2,1,5,4,7,first,first+1],ski=rack(root,ids.length),people=pedestrians(root);
  if(top)summitProps(scene,local,ground,plaque);
  visitorGuide(scene,top,local,level);
  const fresh=top?null:recentSteps(root,curve,ground,inv,ids.length,top);
  const positions=ids.map(()=>new V()),direction=new V(),matrix=new T.Matrix4();
  const paint=ids.map((_,i)=>new T.Color().fromBufferAttribute(ski.instanceColor,i));
  let prev=null,openness=0;
  function update(seconds,visible,busGate=0){
    root.visible=visible;
    if(!visible||seconds===prev)return;
    prev=seconds;openness=busGate;ski.count=0;
    people.begin();
    for(let j=0;j<ids.length;j++){
      const f=euclideanModulo((seconds-284.27)/144+offsets[j]/length,1);
      const pos=positions[j];
      let angle,photo=0,walk=1,dist=f*length;
      if(top||j>=6){
        const activity=top?summitMotion(seconds,j,paths,local):summitMotion(seconds,j===6?0:3,street,local,true);
        if(activity.hidden){pos.set(0,-100-j*3,0);continue;}
        pos.copy(activity.pos);
        ({angle,photo,walk,dist}=activity);
        direction.set(Math.sin(angle),0,Math.cos(angle));
      }else{
        curve.getPointAt(f,pos);curve.getTangentAt(f,direction);
        angle=Math.atan2(direction.x,direction.z);
      }
      const dx=direction.x*.198,dz=direction.z*.198;
      pos.y=(level(pos.x,pos.z)*2+level(pos.x+dx,pos.z+dz)+level(pos.x-dx,pos.z-dz))/4;
      q.copy(pos).applyMatrix4(inv);
      if(Math.abs(q.x+13)<1.12)
        openness=Math.max(openness,1-smoothstep(Math.abs(q.z-12.30),1.26,2.28));
      // End the loop on an integral number of strides, including after seeking.
      const friend=top?j%3===0:j>=6;
      people.draw(ids[j],pos,angle,walk,dist,{level,period:length,matrix,photo});
      if(friend)continue;
      ski.setMatrixAt(ski.count,matrix);ski.setColorAt(ski.count++,paint[j]);
      fresh?.(j,matrix.elements[5],f,length);
    }
    ski.instanceMatrix.needsUpdate=ski.instanceColor.needsUpdate=true;people.end();open(openness);
  }
  return {update,positions,ids,level,curve,street,get openness(){return openness;}};
}
