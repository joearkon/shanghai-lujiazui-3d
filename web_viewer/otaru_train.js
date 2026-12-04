import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=66';
const snow=0xe4effa,steel=0x455260,dark=0x242d38;
const colors=[0xc2b39f,0x459396,0x913535,0x72858a,0x434c59];
import {route} from './otaru_walk.js?v=58';
const half=Math.PI*.5,ss=T.MathUtils.smoothstep;
// Platform is on the negative X side. Each guest keeps the same identity on
// the return leg. The person waiting on the island never follows the train.
const out=[[0,.29,0,-half],[58,.29,0,-half],[62,-3.07,0,-half],[62.6,-3.07,0,-Math.PI],[64.6,-3.07,-1.65,-Math.PI],[66,-3.07,-1.65,half],[78,-3.07,-1.65,half],[79,-3.07,-1.65,0],[83.3,-3.07,1.66,0],[84.5,-3.07,1.66,half],[143,-3.07,1.66,half]];
const board=[[0,-3.07,1.66,half],[63,-3.07,1.66,half],[64,-3.07,1.66,Math.PI],[66,-3.07,0,Math.PI],[66.6,-3.07,0,half],[70.8,.29,0,half],[72,.29,0,-half],[143,.29,0,-half]];
export function exchange(t){
 const time=T.MathUtils.euclideanModulo(t,142);
 return {time,flip:Math.floor(t/142)&1,open:ss(time,56.35,57.8)*(1-ss(time,72.5,74.3)),actors:[route(out,time),route(board,time)]};
}
export function localTrain(root,B,data,bed,batch,text,panel,night,stairs){
  const links=new Map(data.rail);
  const flight=[[0,0,1.73,Math.PI],[10.3,0,-5.9,Math.PI],[11.5,0,-5.9,half],[17.5,0,-5.9,half],[18.5,0,-5.9,0],[28.8,0,1.73,0],[30,0,1.73,Math.PI]];
  const tread=(x,z)=>stairs.y+.183+Math.min(1.217,Math.max(0,(stairs.z-.559-z)*.498));
  const q=links.get(640426766).slice().reverse().concat(links.get(24371860).slice(0,-1).reverse());
  const run=q.filter(([,z])=>z<239).concat([[252.03,233]]);
  const points=run.map(([u,z])=>new T.Vector3(u,bed(z),z));
  const curve=new T.CurvePath();
  for(let j=1;j<points.length;j++)curve.add(new T.LineCurve3(points[j-1],points[j]));
  const len=curve.getLength(),cars=[],lamps=[],doors=[],glows=[];
  for(let i=0;i<2;i++){
    const cab=new T.Group();root.add(cab);cars.push(cab);
    const b=batch(cab),{box,face,beam}=b;
    let last;
    const green=0x30bc67,gold=0xf5c32c,aluminium=0xbbc7c9;
    for(const [h,w,d,k] of [[.72,1.25,9.52,steel],[1.14,1.374,9.72,steel],[1.83,1.374,9.72,aluminium],[3.41,1.364,9.69,aluminium],[3.71,1.21,9.59,steel],[3.85,.938,9.51,snow]]){
      const r=[[-w,h,-d+.335],[-w+.316,h,-d],[w-.316,h,-d],[w,h,-d+.335],[w,h,d-.335],[w-.316,h,d],[-w+.316,h,d],[-w,h,d-.335]];
      if(last)r.forEach((p,j)=>{
        if(j===7&&h>1.14&&h<=3.41){
          for(const [a,b] of [[-9.39,-7.6],[-6.46,6.46],[7.6,9.39]])
            face([[...last[j].slice(0,2),b],[-w,h,b],[-w,h,a],[...last[j].slice(0,2),a]],k,[.77,1,1,.77]);
        }else face([last[j],p,r[(j+1)%8],last[(j+1)%8]],k);
      });last=r;
    }
    face(last,snow);box(0,3.954,0,1.68,.283,4.44,0x909ea4);
    for(let j=0;j<14;j++)box(0,4.098,-2.03+.31*j,1.328,.02,.154,steel);
    for(const d of [-1,1]){
      box(0,.634,d*6.34,2.236,.621,2.76,steel);
      for(const e of [-.98,.98])beam([-.737,.61,d*6.34+e],[.737,.61,d*6.34+e],.399,dark);
      for(const side of [-1,1]){
        for(const j of [-.98,.98]){
          beam([side*.91,.61,d*6.34+j],[side*1.16,.61,d*6.34+j],.167,0x626571);
          for(let r=0;r<4;r++)box(side*1.14,.71+r*.048,d*6.34+j*.58,.13,.031,.29,dark);
        }
        for(let j=0;j<3;j++)box(side*(.36+j*.23),3.85,d*5.78,.032,.06,6.39,snow);
      }
      for(const [a,b] of [[-9.33,-7.64],[-6.42,6.42],[7.64,9.33]]){
        for(const [h,th,tone] of [[1.92,.225,green],[1.776,.055,0xb6df47],[1.725,.036,snow],[1.25,.018,steel],[3.383,.023,steel]])
          box(d*1.382,h,(a+b)/2,.029,th,b-a,tone);
      }
      for(const z of [-5.27,-3.15,-1.033,1.033,3.15,5.27,-8.49,8.49]){
        const W=Math.abs(z)>8?.8:1.922,x=d*1.414;
        box(d*1.38,2.613,z,.044,1.056,W,dark);
        // Reflected sky above a darker seating line.
        face([[x,2.13,z-W*.47],[x,2.13,z+W*.47],[x,3.097,z+W*.47],[x,3.097,z-W*.47]],0x698797,[.19,.28,1.18,1.02]);
        if(W>1){
          box(x,2.62,z+.29,.032,.975,.028,steel);
          box(x,3.044,z,.016,.019,W*.77,0xbad8cf);
          for(const s of [-.58,.08,.63])box(x,2.218,z+s,.014,.16,.235,0x344e5d);
        }
        box(x,2.106,z,.035,.021,W,aluminium);
      }
      for(const z of [-7.03,7.03]){
        if(d<0){
          const label=panel(cab,-1.428,2.92,z-.733,.182,.27,(c,w,h)=>{
            c.fillStyle='#134967';c.fillRect(0,0,w,h);c.fillStyle='white';
            c.font='bold '+h*.54+'px Arial';c.textAlign='center';c.fillText(i+1,w*.5,h*.53);
            c.font=h*.23+'px sans-serif';c.fillText('号車',w*.5,h*.87);
          },-half);label.material.emissiveMap=label.material.map;label.material.emissive.setRGB(.38,.38,.38);
        }
        const leaf=new T.Group();cab.add(leaf);
        const db=batch(leaf),x=d<0?-1.261:1.404;
        // The pocket-side tail stays behind the jamb even on a grazing sightline.
        const tail=d<0?.16:0;
        db.box(x,2.39,z-Math.sign(z)*tail/2,.078,2.05,1.166+tail,aluminium);
        db.box(x+d*.044,2.625,z,.022,.942,.703,dark);
        db.box(x+d*.058,2.625,z,.014,.852,.626,0x577788);
        db.box(x+d*.058,1.92,z,.015,.227,1.135,green);
        db.box(x+d*.063,2.3,z,.018,.104,.198,0xffcd53);
        db.box(x+d*.064,1.458,z,.018,.079,1.115,steel);
        db.box(x+d*.054,2.39,z+Math.sign(z)*.559,.026,2.02,.032,dark);
        if(d<0)db.box(-1.268,2.386,z+Math.sign(z)*.578,.096,2.042,.015,dark);
        db.finish();
        for(const edge of [-1,1]){
          box(d*1.387,2.39,z+edge*.585,.076,2.11,.047,steel);
          box(d*1.413,2.39,z+edge*.62,.035,2.11,.019,snow);
        }
        box(d*1.394,3.403,z,.084,.051,1.27,steel);
        box(d*1.435,2.263,z+.725,.051,.165,.115,steel);
        beam([d*1.46,2.275,z+.725],[d*1.48,2.275,z+.725],.037,gold);
        if(d>0)continue;
        doors.push([leaf,-Math.sign(z)]);
        // Close the 30 cm gap between shell and vestibule. Only the pocket
        // side needs a channel; the leaf and trim sweep x=-1.334 .. -1.222.
        const sign=Math.sign(z);
        for(const side of [-1,1]){
          const pocket=side!==sign,edge=z+side*.642;
          box(-1.133,2.396,edge,.164,2.06,.12,0x879396);
          box(-1.146,2.396,z+side*.579,.128,2.06,.014,0xbcc4c4);
          if(!pocket)box(-1.292,2.396,edge,.157,2.06,.113,dark);
          else{
            box(-1.354,2.394,edge,.034,2.064,.112,dark);
            box(-1.203,2.396,z+side*1.31,.033,2.057,1.46,dark);
            box(-1.285,2.396,z+side*2.016,.15,2.057,.053,dark);
          }
        }
        // Inner header below the outer track.
        box(-1.096,3.398,z,.21,.054,1.18,steel);
        text(cab,-1.433,2.464,z+.725,.145,.093,'開','#eff4e5','#21454c',-half);
        box(-.04,1.258,z,2.74,.279,1.28,steel);
        box(-1.366,1.4,z,.091,.009,1.13,gold);
        box(-1.238,1.403,z,.124,.008,1.14,aluminium);
        box(.04,3.422,z,2.62,.05,2.43,0xf4ead4);
        for(const s of [-1,1]){
          box(.07,2.42,z+s*.69,2.28,2.04,.068,0xdad3bc);
          beam([-.862,1.41,z+s*.523],[-.862,3.38,z+s*.523],.018,gold);
          box(.4,2.48,z+s*.65,.98,.926,.016,0x48595b);
        }
        box(1.23,2.39,z,.078,2.04,1.45,0xdcd8bd);
        box(1.18,2.63,z,.033,.905,.647,0x425666);
        box(1.174,1.616,z,.067,.31,1.32,0x819294);
        box(1.151,2.971,z,.029,.014,.62,0xb8cccc);
        box(-.53,2.64,z-.651,.412,.562,.025,0x3c675e);
        for(let j=0;j<3;j++)box(-.54,2.67+j*.072,z-.633,.286,.016,.015,0xffedce);
        for(let j=0;j<11;j++)box(-1.01+j*.197,1.401,z,.014,.005,1.07,0x313839);
        box(1.14,2.3,z,.041,.074,.31,gold);
        const strip=new T.Mesh(new T.BoxGeometry(2.1,.026,.135),new T.MeshBasicMaterial({color:0xffebbf}));
        strip.position.set(0,3.379,z);cab.add(strip);
      }
      text(cab,d*1.411,1.482,3.94,1.39,.19,'DECMO   H100-'+(i+1),'#abbac1','#273942',d*half);
      // Wind-packed rim and two little snow shelves below the windscreens.
      for(let j=-10;j<=10;j++){
        const x=j*.089,r=Math.sin(j*19.71+i+d);
        b.orb(x,3.826-.025*x*x,d*(9.382-Math.max(0,Math.abs(x)-.59)),.14,.066+.023*r,.205+.031*r,snow);
      }
      for(const s of [-1,1])for(let j=0;j<8;j++){
        const h=.02+.008*Math.sin(j*11.3+s);
        b.orb(s*(.605+.045*j),1.10,d*9.79,.052,h,.049,snow);
      }
      box(0,2.33,d*9.714,2.118,2.29,.074,0x17232e);
      box(0,1.728,d*9.757,2.117,.37,.029,gold);
      box(0,2.16,d*9.782,.81,2.086,.071,0x111d29);
      box(0,2.55,d*9.827,.609,1.03,.023,steel);box(0,2.55,d*9.844,.547,.958,.021,0x344c5e);
      box(0,1.729,d*9.821,.697,.288,.013,gold);
      box(0,.949,d*9.687,2.18,.316,.169,steel);
      box(0,.919,d*9.938,.368,.258,.223,dark);box(0,.919,d*10.031,.295,.194,.039,steel);
      text(cab,d*.766,1.366,d*9.772,.461,.088,'H100-'+(i+1),'#17232e','#f8eee1',d>0?0:Math.PI);
      for(const side of [-1,1]){
        for(const y of [1.411,1.525,2.976,3.051])box(.422*side,y,d*9.85,.052,.023,.024,steel);
        box(side*.774,1.08,d*9.787,.384,.03,.078,aluminium);
        box(side*.741,2.15,d*9.796,.551,.046,.013,0x29363b);
        beam([side*.277,1.79,d*9.85],[side*.277,1.983,d*9.85],.012,aluminium);
      }
      const dest=panel(cab,0,3.319,d*9.787,.832,.199,(c,w,h)=>{
        c.fillStyle='#0b151b';c.fillRect(0,0,w,h);c.textBaseline='middle';
        c.fillStyle='#74d58f';c.font='bold '+h*.61+'px sans-serif';c.fillText('普通',w*.03,h*.5);
        c.fillStyle='#ffc559';c.font='bold '+h*.78+'px sans-serif';c.fillText(d>0?'小 樽':'倶知安',w*.393,h*.5);
      },d===1?0:Math.PI);
      dest.material.emissiveMap=dest.material.map;dest.material.emissive.setRGB(.74,.74,.74);
      for(const side of [-1,1]){
        const Q=(x,y,z=9.78)=>[side*x,y,d*z];
        face([Q(.44,1.54),Q(1.056,1.54),Q(1.056,1.92),Q(.88,1.92)],green);
        face([Q(.458,2),Q(1.024,2),Q(1.024,3.071),Q(.458,3.071)],0x7995a4,[.14,.21,1.13,.7]);
        face([Q(0,.34,9.96),Q(1.15,.433,9.6),Q(1.11,.695,9.56),Q(0,.608,9.9)],aluminium);
        beam(Q(.52,2.007,9.8),Q(.925,2.28,9.81),.013,dark);
        beam(Q(.965,2.04,9.82),Q(.843,2.61,9.82),.016,dark);
        beam(Q(.416,1.36,9.833),Q(.416,3.208,9.833),.014,aluminium);
        beam(Q(.248,1.02,9.87),Q(.42,.731,9.77),.037,dark);
        box(side*.779,3.19,d*9.77,.475,.146,.035,steel);
        if(d===(i?-1:1)){
          for(const dx of [-.112,.112]){
            const lens=new T.Mesh(new T.BoxGeometry(.174,.076,.03),new T.MeshBasicMaterial());
            lens.position.set(side*(.78+dx),3.199,d*9.807);cab.add(lens);lamps.push([d,lens.material]);
          }
        }
      }
    }
    b.finish();
    // Local ambient light in the vestibules, plus warm reflection behind glass.
    cab.traverse(obj=>{
      const m=obj.material;if(!m?.isMeshStandardMaterial||m.map||glows.includes(m))return;
      glows.push(m);
      m.onBeforeCompile=s=>{
        s.uniforms.dusk=night;
        s.vertexShader='varying vec3 cabinP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
          cabinP=position;
          #ifdef USE_INSTANCING
            cabinP=(instanceMatrix*vec4(position,1.)).xyz;
          #endif`);
        s.fragmentShader='varying vec3 cabinP; uniform float dusk;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
          vec3 q=abs(cabinP);
          float flakes=fract(sin(dot(floor(cabinP*118.),vec3(13.32,29.13,81.57)))*2191.);
          float ice=step(9.70,q.z)*step(.29,q.x)*smoothstep(.78,.91,q.y)*(1.-smoothstep(.92,1.29,q.y));
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.79,.85,.92),ice*smoothstep(.48,.86,flakes+.18*sin(q.x*21.)));
          float inner=step(q.x,1.217)*step(abs(q.z-7.03),.721)*step(1.39,q.y)*step(q.y,3.425);
          float glass=step(abs(q.x-1.414),.0002)*step(2.14,q.y)*step(q.y,3.10)*step(q.z,6.25);
          float detail=1.-smoothstep(.014,.075,length(fwidth(cabinP)));
          if(glass>.5){
            // Reflections, silhouettes and hanging straps at carriage scale.
            float dx=mod(cabinP.z+.19,.38)-.19;
            float hoop=abs(length(vec2(dx,q.y-2.798))-.054);
            float strap=min(hoop,q.y>2.848?abs(dx):1.);
            float people=0.;
            vec2 p=vec2(mod(cabinP.z+.34,.68)-.34,q.y-2.27);
            float n=sin(floor((cabinP.z+.34)/.68)*24.1);
            if(n>.06){
              p.y-=n*.065;
              people=1.-smoothstep(.92,1.07,min(length(p/vec2(.089,.11)),length((p+vec2(0.,.178))/vec2(.18,.113))));
            }
            diffuseColor.rgb*=1.-people*(.43+.35*dusk)-.43*(1.-smoothstep(.005,.014,strap))*detail;
            float strip=1.-smoothstep(.008,.016,abs(q.y-2.989));
            totalEmissiveRadiance+=vec3(.91,.74,.52)*dusk*strip*detail;
          }
          float shine=smoothstep(.73,.89,sin((q.z+.54*q.y+q.x)*4.2));
          float cloud=.53+.16*sin(q.z*1.77)+.31*shine;
          float fine=fract(sin(dot(floor(cabinP*vec3(14.,153.,29.)),vec3(18.91,42.16,12.23)))*4182.);
          diffuseColor.rgb*=.92+.138*cloud+.109*detail*(fine-.5);
          totalEmissiveRadiance+=diffuseColor.rgb*(.14*dusk+inner*vec3(.65,.52,.32)*(.46+.46*smoothstep(1.41,2.96,q.y))+glass*dusk*vec3(1.85,.94,.51)*(.56+.44*cloud));`);
      };
    });
  }
  const people=pedestrians(root),matrix=new T.Matrix4();
  // Waiting room fittings and vending machines on the island platform.
  for(const z of [184,257]){
    const x=245.34+(z-163)*.024,h=bed(z)+1.4;
    B.box(x,h+.912,z,1.02,1.826,.695,0xb0322b);
    B.box(x,h+1.27,z-.355,.881,.774,.023,0xdfecf0);
    B.box(x,h+.326,z-.367,.664,.205,.046,steel);
    for(let j=0;j<21;j++)B.box(x-.33+j%7*.11,h+.998+Math.floor(j/7)*.239,z-.373,.07,.16,.019,colors[j%5]);
  }
  // Stop smoothly, reverse the lead cab and re-enter the cutting on the same track.
  function move(time){
    const reverse=time>76;
    const q=reverse?(132-time)/56:time/56;
    const f=T.MathUtils.smoothstep(q,0,1),a=32+(len-44)*f;
    const at=d=>{const p=curve.getPoint(d/len);p.y=bed(p.z);return p;};
    cars.forEach((car,i)=>{
      const d=a-i*20.12,p=at(d-6.34),front=at(d+6.34);
      car.position.lerpVectors(p,front,.5);
      const dir=front.sub(p).normalize(),x=new T.Vector3(0,1,0).cross(dir).normalize();
      car.quaternion.setFromRotationMatrix(matrix.makeBasis(x,dir.clone().cross(x),dir));
    });
    for(const [d,m] of lamps)m.color.setRGB(...((d>0)!==reverse?[1.9,1.48,.89]:[1.25,.038,.029]));
  }
  move(56);
  const dock=cars.map(c=>({position:c.position.clone(),quaternion:c.quaternion.clone()}));
  const start=new URLSearchParams(location.search).get('preset');
  let offset=['jr_board','jr_cab'].includes(start)?52:32,clock=0;
  function update(t){
    clock=t;
    const {time,actors,open,flip}=exchange(t+offset);
    move(time);
    for(const [door,sign] of doors)door.position.z=1.18*sign*open;
    people.begin();
    const visitors=[];
    for(const [i,z] of [[0,7.03],[1,-7.03]])actors.forEach((g,j)=>{
      const anchor=g.x>-.9?cars[i]:dock[i];
      const p=new T.Vector3(g.x,1.408,g.z+z).applyQuaternion(anchor.quaternion).add(anchor.position);
      const id=[[2,9],[8,3]][i][j^flip];
      const yaw=g.heading+2*Math.atan2(anchor.quaternion.y,anchor.quaternion.w);
      // Keep the family within one doorway, slightly staggered. Both
      // step onto the same dock, and stay with the car after boarding.
      if(id===8){
        const settle=.13*ss(g.x,-.62,.29);
        const child=new T.Vector3(-.23,0,.268+settle).applyQuaternion(anchor.quaternion).add(p);
        p.add(new T.Vector3(.015,0,-.197+settle).applyQuaternion(anchor.quaternion));
        api.child=child;
        people.draw(0,child,yaw,g.walk,g.dist,{matrix,level:()=>child.y,period:142,child:true});
      }
      visitors.push(p);
      people.draw(id,p,yaw,g.walk,g.dist,{matrix,level:()=>p.y,period:142,
        suit:id===3?1:0,bag:id===2?0x158493:id===9?0xd77372:id===3?0x51678c:0});
    });
    api.axles=people.axles;api.open=open;api.time=time;api.visitors=visitors;
    [120,148,155,177,160,207,209,251].forEach((z,i)=>{
      if(i===2){
        const g=route(flight,(t+5.22)%30),p=stairs.z+g.z;
        const point=new T.Vector3(stairs.x+.026*g.z,tread(0,p),p);
        people.draw(i,point,g.heading+.026,g.walk,g.dist,{matrix,period:15.26,level:tread});
        api.stairWalker=point;
        return;
      }
      const moving=i===3||i===4;
      const p=z+(moving?5.3*Math.sin(t*.14):0),y=bed(p)+1.401;
      const x=245.34+(p-163)*.026+(i%2?1.62:-1.61);
      const yaw=moving?Math.PI*T.MathUtils.smoothstep(-Math.cos(t*.14),-.24,.24):Math.PI*.5;
      people.draw(i,new T.Vector3(x,y,p),yaw,moving?Math.abs(Math.cos(.14*t)):0,p,{matrix,period:142,level:()=>y});
    });
    people.end();
  }
  const api={cars,doors,update,exchange,time:0,seek(phase){offset=phase-clock;update(clock);}};
  return api;
}

