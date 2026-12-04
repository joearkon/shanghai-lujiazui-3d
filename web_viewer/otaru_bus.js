import * as T from 'three';
import {assembly} from './otaru_lifts.js?v=20';
import {pedestrians} from './otaru_boarding.js?v=34';
import {rack} from './otaru_yard.js?v=34';
import {patchSampler} from './otaru_skiers.js?v=21';

const V=T.Vector3,up=new V(0,1,0),{clamp,smoothstep,euclideanModulo:mod}=T.MathUtils;
const pt=(x,z)=>new V(x-2164,0,z+2193);
const path=a=>{const p=new T.CatmullRomCurve3(a);p.arcLengthDivisions=800;return p;};
const period=144, epoch=173;
const wood=0x583936,steel=0x536575,cream=0xf1ece0,snow=0xe6f1ff;
function prop(group,draw){
  const obj=new T.Mesh(assembly(draw),new T.MeshStandardMaterial({vertexColors:true}));
  obj.castShadow=obj.receiveShadow=true; group.add(obj);return obj;
}
function shelter(stop,plaque){
  // Negative local Z is the left of a bus heading along positive X.
  prop(stop,(box,b,sphere)=>{
    box(0,.033,-3.57,14,.19,4.16,0x8a8c8d);
    box(0,.137,-3.57,14,.035,4.16,0xc2d0dd);
    box(0,.161,-1.724,13.75,.018,.192,0xddae43);
    for(const x of [-5.6,-3.48,-1.36]){
      box(x,1.47,-5.46,.13,2.67,.13,wood);
      b([x,2.64,-5.46],[x,2.67,-3.77],.065,wood);
      b([x,2.01,-5.46],[x,2.67,-4.54],.044,wood);
    }
    box(-3.48,1.36,-5.47,4.2,2.315,.091,0x77604c);
    box(-3.48,2.78,-4.70,4.65,.245,2.071,wood);
    box(-3.48,2.952,-4.69,4.70,.15,2.09,snow);
    sphere(-3.4,3,-4.67,2.22,.148,.956,snow);
    for(const x of [-4.85,-2.14])box(x,.34,-4.897,.08,.418,.395,steel);
    for(let i=0;i<4;i++)box(-3.48,.563,-5.067+i*.116,3.25,.071,.105,0x986740);
    box(-3.48,1.71,-5.403,3.8,1.095,.042,0x345362);
    // Rounded Chuo Bus flag and route card, visible from both approaches.
    box(6.55,1.403,-3.28,.57,2.5,.095,cream);
    b([6.55,2.52,-3.349],[6.55,2.52,-3.208],.284,0xb8202f);
    box(6.55,2.357,-3.28,.571,.342,.145,0xb8202f);
    box(6.55,2.268,-3.28,.571,.194,.158,0xf4be31);
    box(6.55,2.958,-3.28,.71,.351,.099,0xf7cd3d);
    box(6.55,.21,-3.28,.774,.211,.478,steel);
    for(let i=0;i<16;i++)box(6.55,1.91-i*.046,-3.28,.399,.013,.104,i%4?0x808979:wood);
  });
  plaque(stop,'天狗山ロープウエイ',3.14,.304,-3.48,1.86,-5.377,0,'#fff1d3');
  plaque(stop,'⑨   小樽駅前   /   OTARU STATION',3.04,.159,-3.48,1.475,-5.373,0,'#f3c46d');
  for(const side of [-1,1]){
    const a=side>0?0:Math.PI;
    for(const [title,y,w,h,k] of [['中央バス',2.476,.487,.105,'#ffffff'],['天狗山ロープウエイ',2.27,.529,.078,'#201b27'],['⑨ 小樽駅前',2.99,.633,.113,'#1b2737'],['For Otaru Sta.',2.862,.618,.076,'#1b2737']])
      plaque(stop,title,w,h,6.55,y,-3.28+side*.087,a,k);
  }
}
function coachDoors(car,x){
  // Inward folding leaves, with the outer hinges pinned to the jambs.
  const leaves=[-1,1].map(k=>{
    const pair=[];
    for(const j of [0,1]){
      const p=prop(car,(box)=>{
        box(0,1.452,0,.301,2.195,.041,0x313942);
        box(0,1.531,-.024,.251,1.891,.021,0x44617a);
        box(0,.593,-.036,.263,.043,.012,0xbab0a4);
        box(0,1.218,-.037,.276,.036,.014,0xffba4e);
      });
      pair.push(p);
    }
    return o=>pair.forEach((p,j)=>{
      const a=1.475*o;
      p.position.set(x+k*(.607-(j+.5)*.304*Math.cos(a)),0,-1.235+.152*Math.sin(a));
      p.rotation.y=k*a*(j?-1:1);
    });
  });return v=>leaves.forEach(f=>f(v));
}
import {actorFade} from './otaru_actor_fade.js?v=51';
// Local +X is the front of the coach. Share its inverse transform with the
// snow shader, so the two beams follow pitch and steering on the approach.
function coachFX(coach,root,night){
  const white=new T.MeshBasicMaterial(),red=new T.MeshBasicMaterial();
  const cube=new T.BoxGeometry();
  function lens(x,y,z,w,h,d,m){
    const part=new T.Mesh(cube,m);part.position.set(x,y,z);part.scale.set(w,h,d);coach.add(part);
  }
  for(const i of [-1,1]){
    for(const h of [.624,.782])lens(5.323,h,.934*i,.015,.088,.164,white);
    for(const h of [.542,.773])lens(-5.275,h,1.068*i,.025,.133,.118,red);
  }
  const pipe=new T.Mesh(new T.CylinderGeometry(.054,.054,.33,12),new T.MeshStandardMaterial({color:0x252931}));
  pipe.rotation.z=Math.PI/2;pipe.position.set(-5.18,.273,.87);coach.add(pipe);
  actorFade(coach);
  const inv={value:new T.Matrix4()},power={value:0};
  const N=22,g=new T.BufferGeometry(),pos=new Float32Array(N*3),ages=new Float32Array(N);
  g.setAttribute('position',new T.BufferAttribute(pos,3));
  g.setAttribute('age',new T.BufferAttribute(ages,1));
  const m=new T.PointsMaterial({transparent:true,depthWrite:false,size:1});
  m.onBeforeCompile=s=>{
    s.vertexShader='attribute float age; varying float life;\n'+s.vertexShader.replace('#include <logdepthbuf_vertex>',`
      life=age;gl_PointSize=min(210.,gl_PointSize*projectionMatrix[1][1]*(.18+1.88*life));
      #include <logdepthbuf_vertex>`);
    s.fragmentShader='varying float life;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      vec2 p=gl_PointCoord-.5;p.x+=.045*sin(18.*p.y+life*9.);
      diffuseColor.a*=exp(-17.*dot(p,p))*(.81+.19*sin(p.x*29.+life*17.))
        *smoothstep(0.,.081,life)*(1.-smoothstep(.28,1.,life));`);
  };
  const cloud=new T.Points(g,m);cloud.name='Bus exhaust';cloud.frustumCulled=false;root.add(cloud);
  const old=new V(),tail=new V(),fwd=new V();
  const samples=Array.from({length:N},()=>({origin:new V(),axis:new V(),time:-1e6}));
  let last=-1;
  function light(t,visible){
    const amount=visible?smoothstep(t,0,2.1)*(1-smoothstep(t,96,99)):0;
    coach.userData.coverage.value=amount;
    const dusk=smoothstep(night.value,.15,.81);
    power.value=amount*dusk;
    white.color.setRGB(.91+10*dusk,.86+8.93*dusk,.73+7.32*dusk);
    const brake=smoothstep(t,25,27)*(1-smoothstep(t,56,57));
    red.color.setRGB(.48+1.54*dusk+3.4*brake,.023,.009);
    m.opacity=amount*.27;m.color.setHex(dusk>.4?0xb6c2cb:0xe0e5ed);
    cloud.visible=amount>0;
  }
  function update(t){
    coach.updateWorldMatrix(true,false);inv.value.copy(coach.matrixWorld).invert();
    tail.set(-5.34,.273,.87).applyMatrix4(coach.matrixWorld);fwd.set(1,0,0).applyQuaternion(coach.quaternion);
    // Emit in world space at fixed intervals. Flush on seeking or looping.
    const dt=t-last,step=.082;
    if(last<0||dt<0||dt>1.8){
      samples.forEach(q=>q.time=-1e6);last=t-step;old.copy(tail);
    }
    for(let j=Math.floor(last/step)+1;j<=Math.floor(t/step);j++){
      const q=samples[(j+N)%N];q.time=j*step;q.axis.copy(fwd);
      q.origin.lerpVectors(old,tail,(q.time-last)/(t-last));
    }
    samples.forEach(({time,origin,axis},i)=>{
      const a=ages[i]=clamp((t-time)/1.78,0,1),d=1.63*(1-Math.exp(-2.25*a));
      pos[i*3]=origin.x-axis.x*d+.22*Math.sin(i+a*4)*a;
      pos[i*3+1]=origin.y-axis.y*d+.88*a*a+.11*a;
      pos[i*3+2]=origin.z-axis.z*d+.38*a;
    });
    g.attributes.position.needsUpdate=g.attributes.age.needsUpdate=true;
    last=t;old.copy(tail);
  }
  return {inv,power,light,update};
}

export function busService({night,scene,st,yard,build,plaque,soft,reflect,collider}){
  const ground=patchSampler(scene.getObjectByName('Tengu powder').geometry);
  const root=new T.Group();scene.add(root);
  const coach=build('Coach'),stop=new T.Group();root.add(coach);scene.add(stop);
  coach.traverse(o=>reflect(o,true));
  // Interior walls behind the openings keep daylight from washing out the
  // vestibules. Leave an aisle between the two sets of inward-folding leaves.
  prop(coach,(box,b)=>{
    box(0,1.38,1.115,9.94,2.12,.047,0x273041);
    for(const x of [4.327,.22]){
      box(x,.369,-1.045,1,.043,.071,0xf2bb51);
      box(x,.803,.762,.55,.147,.55,0x244c64);
      box(x-.225,1.06,.762,.124,.505,.56,0x315470);
      b([x+.474,.4,.28],[x+.474,2.53,.28],.022,0xe0a151);
    }
  });
  const wheels=[];
  for(const ax of [-2.779,2.64])for(const side of [-1,1]){
    const hub=build('Hub');hub.position.set(ax,.507,1.169*side);hub.scale.z=side;
    coach.add(hub);wheels.push(hub);
  }
  const out=coachDoors(coach,4.327),enter=coachDoors(coach,.22);
  const toHill=new T.Group(),toCity=new T.Group();coach.add(toHill,toCity);
  for(const sign of [-1,1]){
    for(const [g,label] of [[toCity,'⑨   小 樽 駅 前'],[toHill,'⑨  天狗山ロープウエイ']])
      plaque(g,label,1.806,.178,sign*5.281,2.779,0,sign*Math.PI/2,'#ffa943');
    plaque(coach,'CHUO BUS',1.307,.131,1.655,1.307,sign*1.257,sign>0?0:Math.PI,'#253445');
  }
  plaque(coach,'入口',.331,.162,1.105,1.08,-1.251,Math.PI,'#fff4db');
  plaque(coach,'出口',.343,.162,3.432,1.08,-1.251,Math.PI,'#fff4db');
  const ao=new T.Mesh(new T.PlaneGeometry(12,3.85).rotateX(-Math.PI/2),soft);
  ao.position.y=.039;coach.add(ao);

  stop.position.copy(pt(-43.35,-76.1));stop.position.y=ground(stop.position.x,stop.position.z);
  stop.rotation.y=Math.atan2(.91,.4146);stop.updateMatrixWorld(true);
  const local=(x,y,z)=>stop.localToWorld(new V(x,y,z));
  const q=(x,z)=>local(x,0,z).setY(0);
  const base=(x,z)=>st.localToWorld(new V(x,0,z)).setY(0);
  shelter(stop,plaque);collider(stop,-5.98,-1.03,-5.78,-3.49,3.29);
  const approach=path([pt(110,-109),pt(85,-93),pt(58,-63),pt(45,-54),pt(27,-51),pt(4,-51),pt(-34,-54.62),pt(-42.7,-57.9),pt(-46.4,-64.8),q(-5,0),q(0,0)]);
  const depart=path([q(0,0),q(7.5,0),pt(-34,-91.39),pt(-25,-93),pt(-17.5,-87.91),pt(-15.82,-80.1),pt(-20.06,-69.1),pt(-18.81,-60.98),pt(-11,-56.95),pt(15,-54.27),pt(37,-56.4),pt(53,-63.8),pt(83,-96),pt(108,-113)]);
  const walks=path([
    q(3.024,0),q(4.26,-.44),q(4.327,-1.315),q(4.237,-2.16),q(3.37,-2.39),
    q(-1.79,-2.3),q(-6.96,-2.42),pt(-49.97,-67.14),pt(-51,-60),
    pt(-47,-51),pt(-42.45,-42),pt(-44.5,-30),pt(-47,-14),pt(-46,-5.6),
    pt(-42,-4),pt(-39,1.09),pt(-33.2,1.94),pt(-27,3.31),pt(-22,4.04),
    base(8,-14),base(6.8,-8),base(6.65,4),base(5.4,15),base(1,18.43),base(-8.3,18.4),
    base(-11.75,18.22),base(-12.45,17.1),base(-12.45,14.23),base(-12.45,10.01)
  ]);
  neighbourhood(scene,ground,approach,depart,walks,plaque);
  const queue=[0,1].map(i=>path([q(-.18-i*1.37,-3.64),q(.21,-2.48),q(.22,-1.65),q(.22,-.54),q(.17,0),q(-1,.08)]));
  const people=pedestrians(root),ski=rack(root,2),positions=Array.from({length:4},()=>new V());
  const worldInverse=stop.matrixWorld.clone().invert(),tmp=new V();
  function level(x,z){
    tmp.set(x,0,z).applyMatrix4(worldInverse);
    if(Math.abs(tmp.x)<7&&tmp.z<1&&tmp.z>-5.59)
      return stop.position.y+(tmp.z> -1.33?.346:.158);
    return yard.level(x,z);
  }
  const pose=[new V(),new V(),43],diag={},p=new V(),right=new V(),fwd=new V(),m=new T.Matrix4();
  const stages=['approach','open','alight','board','close','turn','depart','walk','away'];
  const starts=[0,32,34,44,54,57,77,99,140];
  const zh=['进站','开门','下客','上客','关门','掉头','返程','步行进站','下一班'];
  const en=['Arrive','Open','Exit','Board','Close','Turn','Depart','To station','Next bus'];
  const fx=coachFX(coach,root,night);
  let previous=null;
  function update(seconds,visible){
    root.visible=visible;fx.light(mod(seconds-epoch,period),visible);
    if(!visible||seconds===previous)return;
    previous=seconds;
    const t=mod(seconds-epoch,period),stage=starts.findLastIndex(x=>x<=t);
    const inbound=t<32,departing=t>=57,road=departing?depart:approach;
    const d=inbound?1-Math.pow(1-t/32,1.50):departing?Math.pow(clamp((t-57)/42,0,1),1.57):1;
    road.getPointAt(d,p);road.getTangentAt(d,fwd);right.crossVectors(fwd,up);
    const contact=(a,b)=>ground(p.x+fwd.x*a+right.x*b,p.z+fwd.z*a+right.z*b);
    const fl=contact(2.64,-1.17),fr=contact(2.64,1.17),bl=contact(-2.779,-1.17),br=contact(-2.779,1.17);
    coach.position.set(p.x,(fl+fr+bl+br)/4,p.z);
    const a=road.getTangentAt(clamp(d-1/road.getLength(),0,1)),b=road.getTangentAt(clamp(d+1/road.getLength(),0,1));
    const steer=clamp(Math.atan(2.71*a.cross(b).y),-.65,.65);
    fwd.y=(fl+fr-bl-br)/10.838;right.y=(fr+br-fl-bl)/4.68;
    fwd.normalize();const y=right.clone().cross(fwd).normalize();right.crossVectors(fwd,y);
    coach.quaternion.setFromRotationMatrix(m.makeBasis(fwd,y,right));
    const traveled=(departing?approach.getLength():0)+d*road.getLength();
    wheels.forEach(w=>w.rotation.set(0,w.position.x>0?steer:0,-traveled/.505,'YXZ'));
    coach.visible=t<99;fx.update(t);toHill.visible=t<44;toCity.visible=!toHill.visible;
    const front=smoothstep(t,32.45,33.79)*(1-smoothstep(t,42.5,44));
    const middle=smoothstep(t,43,44.58)*(1-smoothstep(t,54.16,55.8));
    out(front);enter(middle);
    Object.assign(diag,{stage:stages[stage],zh:zh[stage],en:en[stage],t,traveled,front,middle,gate:0});
    people.begin();ski.count=0;
    for(let j=0;j<4;j++){
      const leaving=j<2,route=leaving?walks:queue[j-2];
      const time=t-(leaving?34+j*3.55:44.65+(j-2)*3.77);
      const pace=leaving?1.74:1.18,length=route.getLength();
      const dist=clamp(time*pace,0,length),pos=positions[j];
      route.getPointAt(dist/length,pos);
      const dir=route.getTangentAt(dist/length),x=dir.x*.187,z=dir.z*.187;
      pos.y=.5*level(pos.x,pos.z)+.25*(level(pos.x+x,pos.z+z)+level(pos.x-x,pos.z-z));
      if(leaving?time<0||dist>=length:dist>=length)continue;
      if(leaving)diag.gate=Math.max(diag.gate,1-smoothstep(Math.abs(length-dist-2.28),1.3,2.26));
      people.draw([2,1,0,4][j],pos,Math.atan2(dir.x,dir.z),smoothstep(dist,0,.24),dist,{level,matrix:m,period:length});
      if(leaving)ski.setMatrixAt(ski.count++,m);
    }
    people.end();ski.instanceMatrix.needsUpdate=true;
    diag.camera=t<29?1:t<57?2:t<99?3:t<122?4:t<140?5:6;
    if(t<29||t>=57&&t<99){
      pose[0].copy(coach.position).add(new V(-12,19+Math.max(0,Math.min(11,(coach.position.x+2134)*.48)),20));
      pose[1].copy(coach.position).y+=1.03;
    }else if(t<57||t>=140){
      pose[0].copy(local(4.75,4.27,-11.64));pose[1].copy(local(.6,1.16,-.91));
    }else if(t<122){
      pose[0].copy(positions[1]).add(new V(-10,6.12,8));pose[1].copy(positions[1]).y+=1;
    }else{
      pose[0].copy(st.localToWorld(new V(-5.75,-4.6,25.5)));
      pose[1].copy(st.localToWorld(new V(-13,-6.74,15.18)));
    }
  }
  return {fx,update,diag,approach,depart,walks,positions,coach,stop,pose,epoch,period,level};
}
function neighbourhood(scene,ground,approach,depart,walks,plaque){
  // Keep the residents' existing footprints. Detail only the verges, a
  // garden fence, letter box and the edge of the terminal's OSM lot.
  const at=(x,z,h=0)=>{const v=pt(x,z);v.y=ground(v.x,v.z)+h;return v;};
  const post=new T.Group();post.position.copy(at(-54.5,-65.2));scene.add(post);
  prop(post,box=>{
    box(0,.62,0,.23,1.34,.2,0x887d6b);
    box(0,.93,0,.44,.34,.21,0x913332);
    box(0,.99,.116,.31,.032,.02,steel);
    box(0,1.142,0,.48,.098,.29,snow);
  });
  prop(scene,(box,b,sphere)=>{
    for(const ends of [[-66,-65.9,-59.6,-65.68],[-64.73,-65.78,-64.92,-73.66],[-53.9,-68.65,-53.9,-72.93]]){
      const [x,z,X,Z]=ends,n=Math.ceil(Math.hypot(x-X,z-Z)/1.44);
      let last;
      for(let j=0;j<=n;j++){
        const p=at(x+(X-x)*j/n,z+(Z-z)*j/n);
        box(p.x,p.y+.43,p.z,.124,1.13,.122,wood);
        box(p.x,p.y+1.053,p.z,.143,.12,.14,snow);
        if(last)for(const [dy,k] of [[.465,wood],[.844,wood],[.901,snow]]){
          b([p.x,p.y+dy,p.z],[last.x,last.y+dy,last.z],.044,k);
        }
        last=p;
      }
    }
    for(const [x,z] of [[-56,-62.2],[-64.4,-66.3],[-63.2,-64.7],[-54.3,-71.1],[-51.4,-69.3]]){
      const p=at(x,z);sphere(p.x,p.y-.12,p.z,.85,.58,.95,snow);
    }
    for(const [x,z] of [[-11,-76],[-10,-69],[-16,-98],[-21,-103],[-37,-102],[-42,-94],[-53,-65]]){
      const p=at(x,z);
      for(let j=0;j<6;j++)b([p.x,p.y+j*.31-.05,p.z],[p.x,p.y+j*.31+.26,p.z],.041,j%2?0xd3221e:cream);
    }
    // Yukigakoi: timber tripods protecting the smaller garden shrubs.
    for(const [x,z,h] of [[-64,-69,1.51],[-63.7,-72.4,1.82],[-54.8,-72,1.43],[-55,-74.1,1.63],[-52.2,-73.5,1.17]]){
      const p=at(x,z);
      for(let i=0;i<3;i++){
        const a=i*2.094+.4,u=Math.cos(a),v=Math.sin(a);
        b([p.x+.71*u,p.y-.12,p.z+.71*v],[p.x-.13*u,p.y+h,p.z-.13*v],.036,0xad7d4c);
        sphere(p.x+.19*u,p.y+.22,p.z+.19*v,.335,.38,.33,0x394941);
        sphere(p.x+.18*u,p.y+.428,p.z+.18*v,.35,.247,.352,snow);
      }
      sphere(p.x,p.y+h*.84,p.z,.107,.061,.105,wood);
    }
    // A snow shovel and stacked kerosene cans by the street-side entrance.
    const p=at(-59.45,-65.9);
    box(p.x,p.y+.27,p.z,.42,.51,.09,0xf3ae26);
    b([p.x,p.y+.4,p.z],[p.x,p.y+1.35,p.z-.38],.019,steel);
    box(p.x,p.y+1.38,p.z-.38,.18,.066,.044,0xe89226);
    for(const x of [-62.27,-61.85]){
      const o=at(x,-66.22);box(o.x,o.y+.22,o.z,.32,.44,.256,0x882b27);
      box(o.x,o.y+.451,o.z,.242,.067,.176,snow);
    }
  });
  const sign=new T.Group();scene.add(sign);sign.position.copy(at(-39.94,-48.21));sign.rotation.y=-2.29;
  prop(sign,box=>{
    for(const x of [-.85,.85])box(x,.99,0,.109,2.21,.112,wood);
    box(0,1.89,0,2.38,.78,.139,0x204457);box(0,2.31,0,2.41,.09,.162,snow);
  });
  plaque(sign,'小樽天狗山   →',2.04,.258,0,2.029,.079,0,'#fff1dd');
  plaque(sign,'TENGUYAMA ROPEWAY',2.03,.122,0,1.723,.079,0,'#facd6a');
  const cv=document.createElement('canvas');cv.width=1536;cv.height=2048;
  const g=cv.getContext('2d');
  g.fillStyle='black';g.fillRect(0,0,1536,2048);g.scale(16,16);g.translate(2236,-2081);
  g.strokeStyle=g.fillStyle='white';g.lineCap=g.lineJoin='round';
  function band(route,side,w,a){
    g.lineWidth=w;g.globalAlpha=a;g.beginPath();
    for(let i=0;i<=320;i++){
      const p=route.getPointAt(i/320),v=route.getTangentAt(i/320);
      const x=p.x-side*v.z,z=p.z+side*v.x;
      if(i)g.lineTo(x,z);else g.moveTo(x,z);
    }
    g.stroke();
  }
  g.globalAlpha=.14;g.beginPath();
  for(const [u,v] of [[-51,-64],[-52,-78],[-37,-100],[-28,-104],[-18,-98],[-7,-67],[-12,-59]])g.lineTo(u-2164,v+2193);
  g.fill();
  for(const route of [approach,depart]){
    band(route,0,5.7,.13);band(route,0,4,.097);
    for(const side of [-1,1]){
      band(route,side*1.12,.32,.25);band(route,side*.88,.245,.127);
      band(route,side*1.61,.30,.106);
    }
  }
  for(const route of [walks,path([pt(-57,-66),pt(-55.5,-64),pt(-51,-63),pt(-49,-68)])]){
    band(route,0,.88,.075);
    for(let d=0,i=0;d<route.getLength();d+=.462,i++){
      const p=route.getPointAt(d/route.getLength()),f=route.getTangentAt(d/route.getLength()),s=i%2?.108:-.108;
      g.globalAlpha=.537+.15*Math.sin(i*19);
      g.beginPath();g.ellipse(p.x-f.z*s,p.z+f.x*s,.146,.071,Math.atan2(f.z,f.x),0,6.29);g.fill();
    }
  }
  const tex=new T.CanvasTexture(cv);tex.flipY=false;tex.anisotropy=8;
  const m=scene.getObjectByName('Tengu powder').material,old=m.onBeforeCompile,key=m.customProgramCacheKey();
  m.customProgramCacheKey=()=>key+'/bus';
  m.onBeforeCompile=(shader,r)=>{
    old.call(m,shader,r);
    shader.uniforms.terminal={value:tex};
    shader.fragmentShader='uniform sampler2D terminal;\n'+shader.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    vec2 busUV=(yardPos.xz-vec2(-2236.,2081.))/vec2(96.,128.);
    if(all(greaterThan(busUV,vec2(.0)))&&all(lessThan(busUV,vec2(1.)))){
      float t=texture2D(terminal,busUV).r;
      float n=.93+.075*sin(yardPos.x*19.+sin(yardPos.z*13.7));
      t*=n*(1.-smoothstep(.80,1.,busUV.x))*(1.-smoothstep(.78,.92,busUV.y));
      diffuseColor.rgb*=mix(vec3(1.),vec3(.167,.23,.35),t);
      roughnessFactor=mix(roughnessFactor,.5,t);
    }`);
  };m.needsUpdate=true;
}
