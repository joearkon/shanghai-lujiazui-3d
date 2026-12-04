import {cases} from './otaru_cases.js?v=66';
import {winterHead,winterCoat} from './otaru_visitors.js?v=31';
import * as T from "three";

const V=T.Vector3, smooth=T.MathUtils.smoothstep;
// Four 720-second rotations. Each pair boards on two successive trips,
// then visits its own outdoor photo spot while the other pair travels.
// Trip 0: winter up, 1: students up, 2: students down, 3: winter down.
export const trips=[
  {car:0,first:8},{car:0,first:10},{car:1,first:10},{car:1,first:8}
];
export const guestPeriod=720*trips.length;
const seats=[.73,-.79,1.64,-1.68];
const coats=[0x96343b,0x21577a,0xda9242,0x3d6e64,0xb99e8c,0x703e62,0x323b55,0x5e5951];
const wool=[0xf4dac1,0xd45231,0x244b54,0xd39b47];
export function exchangePhase(sample){
  const t=sample.elapsed-300;
  const openness=smooth(t,1.3,3.5)*(1-smooth(t,55,58));
  return {t,openness,step:t<0?'moving':t<4?'opening':t<27?'alighting':t<55?'boarding':'closing'};
}

// A two-link leg solves a fixed stance foot and a raised swing foot per cycle.
// Baking the pose from travelled distance makes the animation seekable.
export function pedestrians(car){
  const geo=new T.SphereGeometry(1,10,8);
  const mesh=new T.InstancedMesh(geo,new T.MeshStandardMaterial({roughness:.87}),680);
  mesh.name='Winter passengers';mesh.frustumCulled=false;mesh.castShadow=true;
  const ao=new T.InstancedMesh(geo,new T.MeshBasicMaterial({color:0x293043,transparent:true,opacity:.22,depthWrite:false}),18);
  ao.name="Winter guest shadow";ao.frustumCulled=false;car.add(mesh,ao);
  const person=new T.Object3D(),obj=new T.Object3D(),m=new T.Matrix4(),col=new T.Color(),up=new V(0,1,0);
  let phone,bags;const clothes=[];
  function part(x,y,z,a,b,c,color,q){
    obj.position.set(x,y,z);obj.scale.set(a,b,c);
    if(q)obj.quaternion.copy(q);else obj.rotation.set(0,0,0);
    obj.updateMatrix();m.multiplyMatrices(person.matrix,obj.matrix);
    mesh.setMatrixAt(mesh.count,m);mesh.setColorAt(mesh.count++,col.setHex(color));
  }
  function bone(p0,p1,w,color){
    const axis=p1.clone().sub(p0),mid=p0.clone().lerp(p1,.5);
    part(mid.x,mid.y,mid.z,w,axis.length()*.5+w*.6,w*.96,color,new T.Quaternion().setFromUnitVectors(up,axis.normalize()));
  }
  return {
    get axles(){return bags?.axles??[]},
    begin(){bags?.begin();if(phone)phone.visible=false;mesh.count=ao.count=0;clothes.forEach(c=>c.visible=false)},
    end(){bags?.end();mesh.instanceMatrix.needsUpdate=ao.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;},
    draw(id,pos,heading,walk,dist,visitor=null){
      const suit=visitor?.suit,dressed=id>=8,blue=dressed&&id%2===1,school=id>=10;
      const h=visitor?.child?.696:visitor?.suit?1.019:dressed?(blue?.973:1.015):[1,.91,1.035,.82,.95,1.02,.89,.98][id%8];
      const jacket=visitor?.child?0xf3a53b:suit?[0,0x263349,0x393742,0x56626a][suit]:school?(blue?0x504453:0x293448):dressed?0xffebd7:coats[id%8],hat=wool[id%4],
            pants=suit?jacket:school?0x3a3441:dressed?(blue?0xf5dfcc:0xe4b09a):0x293444,boot=school?0x262331:dressed?(blue?0xe5d4bb:0x342b36):0x322b2e;
      person.position.copy(pos);person.scale.setScalar(h);person.rotation.y=heading;person.updateMatrix();
      const step=visitor?visitor.period/Math.round(visitor.period/(h*.94)):h*.94;
      const phase=T.MathUtils.euclideanModulo(dist/step,1),hip=(dressed?.852:.818)+walk*.014*Math.cos(4*Math.PI*phase);
      if(dressed){
        const coat=clothes[id-8]??=winterCoat(car,blue,school);
        coat.name="Winter guest coat";coat.visible=true;coat.matrix.copy(person.matrix);coat.matrix.elements[13]+=h*hip;coat.matrixWorldNeedsUpdate=true;
        winterHead(part,hip,blue,school,bone);
      }else{
      part(0,hip+.228,0,.214,.325,.166,jacket);
      part(0,hip+.077,0,.217,.149,.17,jacket);
      part(0,hip+.39,0,.244,.147,.155,jacket);
      if(visitor){
        visitor.matrix.copy(person.matrix);
        visitor.matrix.elements[13]+=h*(hip-.818);
      }
      if(visitor?.child){
        part(0,hip+.227,-.159,.176,.211,.094,0xd64d39);
        for(const s of [-1,1])part(s*.093,hip+.798,.001,.053,.056,.041,hat);
      }
      if(visitor?.longHair)for(const s of [-1,1])part(.094*s,hip+.588,0,.035,.115,.066,0x48282c);
      if(!visitor&&id%3!==0)part(0,hip+.263,-.158,.151,.205,.093,0x624838);
      part(0,hip+.64,.012,.106,.136,.099,0xdeb08f);
      if(suit){
        const tie=[0,0x9b3042,0x286e9a,0x624862][suit];
        part(0,hip+.72,-.018,.109,.077,.11,0x37241e);
        part(0,hip+.666,-.059,.103,.101,.063,0x37241e);
        part(0,hip+.422,.133,.086,.12,.03,0xecedf2);
        part(0,hip+.445,.164,.022,.021,.011,tie);
        part(0,hip+.352,.166,.018,.083,.011,tie);
        for(const d of [-1,1]){
          bone(new V(.106*d,hip+.465,.118),new V(.02*d,hip+.226,.171),.021,0x555768);
          part(.105*d,hip+.68,0,.012,.058,.048,0x30282b);
        }
        for(const a of [.187,.102])part(0,hip+a,.167,.011,.011,.007,0x9b9a9b);
      }else{
      part(0,hip+.722,.002,.126,.113,.12,hat);
      part(0,hip+.688,.007,.129,.048,.121,hat);
      if(id%2===0)part(.015,hip+.847,0,.039,.04,.037,hat);
      part(0,hip+.534,.008,.146,.081,.149,wool[(id+1)%4]);
      part(.065,hip+.38,.142,.044,.13,.024,wool[(id+1)%4]);
      }
      }
      for(const s of [-1,1]){
        if(!dressed)part(s*.043,hip+.636,.101,.009,.009,.008,0x422b28);
        const u=(phase+(s>0?.5:0))%1;
        const foot=walk*.235*(u<.5?1-4*u:2*smooth(u,.5,1)-1);
        let ankle=.11+walk*(u>.5?.11*Math.sin((u-.5)*Math.PI*2):0);
        if(visitor){
          const p=new V(s*.103,0,foot+.036).applyMatrix4(person.matrix);
          ankle+=(visitor.level(p.x,p.z)-pos.y)/h;
          if(u>.5)ankle+=walk*.058*Math.sin((u-.5)*Math.PI*2);
        }
        const delta=hip-ankle,len=Math.hypot(foot,delta);
        const kneeBend=Math.sqrt(Math.max(.0001,.38**2-(len/2)**2));
        const x=s*.103,pelvis=new V(x,hip,0),end=new V(x,ankle,foot);
        const knee=new V(x,(hip+ankle)/2+kneeBend*foot/len,foot/2+kneeBend*delta/len);
        bone(pelvis,knee,dressed?.069:.077,pants);bone(knee,end,dressed?.055:.065,pants);
        if(dressed&&!school){
          bone(pelvis.clone().lerp(knee,.86),end,.06,0xffead9);
          const rim=knee.clone().lerp(end,blue?.54:.18);
          bone(rim,end,blue?.086:.072,boot);
          part(x,rim.y,rim.z,.078,blue?.066:.028,.078,blue?0xfff6e6:boot);
          part(x,ankle-.085,foot+.039,.074,.025,.135,blue?0xb7a592:0x271e28);
        }
        part(x,ankle-.032,foot+.036,.072,.078,.142,boot);
        const shoulder=new V(s*.195,hip+.408,0),elbow=new V(s*.238,hip+.17,-.055-foot*.41),hand=new V(s*.227,hip-.022,.04-foot*.71);
        if(visitor?.photo&&(visitor.shooter??blue)){
          const p=visitor.photo;
          elbow.lerp(new V(.29*s,hip+.294,.185),p);
          hand.lerp(new V(.081*s,hip+.601,.338),p);
          if(s>0){
            phone??=new T.Mesh(new T.BoxGeometry(.082,.165,.015),new T.MeshStandardMaterial({color:0x172333}));
            if(!phone.parent)car.add(phone);phone.matrixAutoUpdate=false;
            phone.matrix.copy(person.matrix).multiply(m.makeTranslation(hand.x-.061,hand.y+.048,hand.z+.013));
            phone.matrixWorldNeedsUpdate=phone.visible=true;
          }
        }
        if(dressed&&visitor?.photo&&!(visitor.shooter??blue)){
          elbow.lerp(new V(.25*s,hip+.215,.133),visitor.photo);
          hand.lerp(new V(.093*s,hip+(s>0?.57:.51),.151),visitor.photo);
        }
        if(visitor?.push&&s===visitor.pushSide){
          elbow.lerp(new V(s*.22,hip+.24,.19),visitor.push);
          hand.lerp(new V(s*.27,hip+.31,.44),visitor.push);
        }
        if(visitor?.bag&&s===(visitor.side??-1)){
          hand.x=s*.262;elbow.z=-.085;
          (bags??=cases(car)).draw(person,hand,walk,visitor);
        }
        if(suit&&s===1&&suit!==2){
          hand.x+=.062;hand.z*=.42;
          const k=suit===1?0x544036:0x232738;
          for(const q of [-1,1])bone(hand,new V(hand.x,hand.y-.115,hand.z+.095*q),.012,k);
          for(const q of [-.106,0,.106])part(hand.x,hand.y-.226,hand.z+q,.058,.154,.108,k);
          part(hand.x+.054,hand.y-.173,hand.z,.007,.017,.023,0xbe9054);
        }
        bone(shoulder,elbow,dressed?.073:.089,jacket);bone(elbow,hand,.073,jacket);
        if(dressed){
          const cuff=elbow.clone().lerp(hand,.8);
          part(cuff.x,cuff.y,cuff.z,.076,blue?.055:.024,.076,school?0x675465:blue?0xfff5ed:0xad2138);
        }
        part(hand.x,hand.y-.032,hand.z,.053,.071,.051,dressed?(blue?0x9fcfdd:0x7d2633):0x523a36);
      }
      obj.rotation.set(0,0,0);obj.position.set(0,.013,0);obj.scale.set(.33,.012,.215);obj.updateMatrix();
      ao.setMatrixAt(ao.count++,m.multiplyMatrices(person.matrix,obj.matrix));
    }
  };
}
function lobby(st,i,plaque){
  function box(parent,color,x,y,z,w,h,d){
    const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color}));
    mesh.position.set(x,y,z);parent.add(mesh);
  }
  plaque(st,i?'山麓駅   出口  ›':'山頂駅   出口  ›',2.89,.32,-3.77,3.5,0,Math.PI/2,'#ffe3a9',false,!!i);
  plaque(st,'小樽天狗山',1.02,.225,3.453,.55,0,Math.PI/2,'#f1dfb0',false,!!i);
  const leaves=[-1,1].map(side=>{
    const g=new T.Group();st.add(g);g.position.x=-3.81;
    box(g,0x89929b,0,1.4,0,.061,2.77,1.55);
    box(g,0x324456,.041,1.53,0,.036,2.34,1.42);
    box(g,0x9f8872,.076,.182,0,.017,.18,1.405);
    box(g,0xca9850,.072,1.243,0,.017,.025,1.39);
    box(g,0xb2bfc9,.093,1.03,-side*.56,.035,.48,.045);
    plaque(g,'天 狗 山',.56,.13,.078,1.88,0,Math.PI/2,'#e9ddbb',false,!!i);
    box(g,0xf6d599,.071,1.33,0,.019,.083,1.39);
    return g;
  });
  // A short return at the back hides the handoff to the station interior.
  box(st,0x7b7773,-7.73,1.42,-.64,.18,2.82,1.9);
  return amount=>leaves.forEach((leaf,j)=>leaf.position.z=(j?1:-1)*(.775+1.39*amount));
}
export function makeExchange({cars,stations,assembly,plaque}){
  const halls=stations.map((s,i)=>lobby(s,i,plaque));
  const crowns=cars.map((car,i)=>{
    const sign=i?1:-1; // facing the island platform
    const doors=[-1,1].map(side=>{
      const group=assembly(side>0?'DoorPlus':'DoorMinus',!!i);
      car.add(group);car.userData[side>0?'plus':'minus'].forEach(p=>group.add(p));return group;
    });
    const bridge=new T.Mesh(new T.BoxGeometry(1.04,.034,.27),new T.MeshStandardMaterial({color:0xbba37a}));
    bridge.position.set(0,.054,sign*1.265);car.add(bridge);
    const people=pedestrians(car);
    const routes=[1,-1].map(end=>seats.map((x,j)=>{
      const v=(a,z,y=.038)=>new V(end*a,y,sign*3.32+z);
      return new T.CatmullRomCurve3([
        new V(x,.112,-sign*.17),new V(Math.sign(x)*.245,.112,sign*.12),
        new V(0,.112,sign*.59),new V(0,.112,sign*1.18),new V(0,.038,sign*1.62),
        v(-.67,-sign*.48),v(-3,.3),v(-5.85,.73),v(-7.85,1),v(-8.95,.71),v(-9.04,-.94)
      ]);
    }));
    return {sign,door:doors[i?1:0],bridge,people,routes};
  });
  let previous=-1;
  const diagnostics={open:0,step:'moving',aboard:[4,4],walking:[0,0],guests:[[],[]]};
  function tick(sample,seconds=0){
    const {t,openness,step}=exchangePhase(sample);
    const leg=T.MathUtils.euclideanModulo(Math.floor(seconds/720),trips.length);
    const frame=leg*20000+sample.back*10000+(t<0?-5:Math.floor(t*35));
    if(frame===previous)return;
    previous=frame;
    diagnostics.open=openness;diagnostics.step=step;
    for(let i=0;i<2;i++){
      const {sign,door,bridge,people,routes}=crowns[i];
      const terminal=(i+Number(!sample.back))%2;
      halls[terminal](openness);
      door.position.set(1.13*smooth(openness,.13,1),0,sign*.15*smooth(openness,0,.15));
      bridge.visible=openness>.35;
      diagnostics.aboard[i]=diagnostics.walking[i]=0;people.begin();
      diagnostics.guests[i]=[];
      for(let j=0;j<4;j++){
        const route=routes[terminal][j],incoming=t>=27;
        const start=incoming?28+(3-j)*3.92:4+j*3.65;
        const duration=11.82;
        const u=T.MathUtils.clamp((t-start)/duration,0,1);
        const f=incoming?1-u:u;
        if(f===1)continue;
        const pos=route.getPointAt(f),dir=route.getTangentAt(f);
        if(incoming)dir.negate();
        const walk=smooth(f,0,.038)*(1-smooth(f,.972,1));
        const gaze=sign>0?0:Math.PI,turn=Math.atan2(dir.x,dir.z)-gaze;
        const heading=gaze+Math.atan2(Math.sin(turn),Math.cos(turn))*walk;
        // During the uphill leg of OTARU and downhill leg of TENGU,
        // reserve two adjacent traveller identities through both exchanges.
        const tourists=j<2&&i===trips[leg].car&&(sample.back!==incoming);
        const id=tourists?trips[leg].first+j:(j+i*3+((Number(sample.back)+Number(incoming))%2)*4)%8;
        if(tourists)diagnostics.guests[i].push(id);
        people.draw(id,pos,heading,walk,u*route.getLength());
        if(Math.abs(pos.z)<1.21)diagnostics.aboard[i]++;
        if(walk>0)diagnostics.walking[i]++;
      }
      people.end();
    }
  }
  return {tick,diagnostics};
}
