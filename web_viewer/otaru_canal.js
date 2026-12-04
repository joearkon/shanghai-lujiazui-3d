import {lightVisitors} from './otaru_people_light.js?v=79';
import {visitor} from './otaru_guests.js?v=79';
import {riverside} from './otaru_banks.js?v=81';
import {otaruShops,blocks} from './otaru_places.js?v=79';
import {voyage} from './otaru_voyage.js?v=79';
import * as T from 'three';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {streetGrove} from './otaru_grove.js?v=73';
import {batch,panel} from './otaru_funami.js?v=79';
import {pedestrians} from './otaru_boarding.js?v=79';

// Metres from the south end of the surveyed water centreline. Positive offset is the warehouse bank.
export function makeCanal(scene,city,curve,presets,state,U,terrain,data){
 const root=new T.Group();root.visible=false;scene.add(root);
 const B=batch(root), masonry=batch(root), L=batch(root), length=curve.getLength(), end=658;
 const path=Array.from({length:end+2},(_,i)=>curve.getPointAt(i/length));
 const norm=path.map((_,i)=>{let v=curve.getTangentAt(i/length);return [-v.z,v.x]});
 function p(d,n,h){
   const i=Math.min(end,Math.max(0,Math.floor(d))),[a,b]=norm[i];
   return [path[i].x+a*n+b*(d-i),h,path[i].z+b*n-a*(d-i)];
 }
 const rot=d=>Math.atan2(norm[Math.floor(d)][0],norm[Math.floor(d)][1]);
 const box=(d,n,h,w,H,D,k)=>B.box(...p(d,n,h),w,H,D,k,rot(d));
 function near(x,z){
   let k=0,ds=Infinity;
   for(let i=0;i<=end;i++){const q=(path[i].x-x)**2+(path[i].z-z)**2;if(q<ds){ds=q;k=i}}
   return [k,(x-path[k].x)*norm[k][0]+(z-path[k].z)*norm[k][1]];
 }
 // OSM ways 38939135 and 640179884.
 const A=near(120,-15)[0],C=near(-19,-257)[0];
 const active={value:false},gas={value:1},blue={value:1};
 const cv=document.createElement('canvas');cv.width=1024;cv.height=2048;
 const g=cv.getContext('2d');g.translate(434,820);g.fillStyle='red';g.beginPath();
 for(let i=0;i<=end;i++){const [x,,z]=p(i,-34,0);g.lineTo(x,z)}
 for(let i=end;i>=0;i--){const [x,,z]=p(i,47,0);g.lineTo(x,z)}
 g.closePath();g.fill();g.globalCompositeOperation='lighter';
 function pool([x,,z],r,k='0,255,0'){
   const v=g.createRadialGradient(x,z,0,x,z,r);
   for(const [s,a] of [[0,1],[.25,.64],[.55,.24],[1,0]])v.addColorStop(s,'rgba('+k+','+a+')');
   g.fillStyle=v;g.fillRect(x-r,z-r,r*2,r*2);
 }
 const tex=new T.CanvasTexture(cv);tex.flipY=false;tex.generateMipmaps=false;tex.minFilter=T.LinearFilter;
 const done=new Set();
 function style(m,type){
   if(!m||done.has(m))return;done.add(m);
   const old=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.customProgramCacheKey=()=>key+'/otaru-quay/'+type;
   m.onBeforeCompile=function(s,r){
     old.call(this,s,r);
     Object.assign(s.uniforms,{quay:{value:tex},quayOn:active,qc:U.snowCover,qn:U.night,qg:gas,qb:blue});
     s.vertexShader='varying vec3 qp;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
       vec4 q=vec4(transformed,1.);
       #ifdef USE_INSTANCING
        q=instanceMatrix*q;
       #endif
       qp=(modelMatrix*q).xyz;`);
     s.fragmentShader='varying vec3 qp;uniform sampler2D quay;uniform bool quayOn;uniform float qc,qn,qg,qb;\n'+s.fragmentShader;
     const sample='texture2D(quay,(qp.xz+vec2(434.,820.))/vec2(1024.,2048.))';
     if(type==='cut')s.fragmentShader=s.fragmentShader.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(quayOn && '+sample+'.r>.14)discard;');
     else s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       ${type==='hotel'?'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.34,.20,.095)*qn;':''}
       vec3 lux=${sample}.rgb;
       ${type==='streets'?'if(lux.r<.10||lux.r>.65)discard;':''}
       float grain=fract(sin(dot(floor(qp*67.),vec3(.183,.279,1.169)))*7846.31);
       diffuseColor.rgb*=.954+.092*grain;
       if(abs(qp.y-1.31)<.002){
         vec2 q=mat2(.866,.5,-.5,.866)*qp.xz;
         float edge=.48+.34*sin(q.x*1.9+sin(q.y*.66))+.19*sin(q.y*1.2+q.x*3.)+.14*sin(q.x*7.+q.y*6.)+.32*(grain-.5);
         vec2 uv=q*vec2(3.2,1.72);uv.y+=.5*mod(floor(uv.x),2.);
         vec2 a=fwidth(uv)*.53+.001,f=abs(fract(uv)-.5),line=smoothstep(vec2(.478)-a,vec2(.502)+a,f);
         float tile=fract(sin(dot(floor(uv),vec2(.823,1.721)))*654.);
         diffuseColor.rgb*=1.02-smoothstep(.48,.81,edge+(.9-qc)*.67)*(.25+.09*tile+.24*max(line.x,line.y));
       }
       ${type==='stone'?`
       vec3 wallN=cross(dFdx(qp),dFdy(qp));
       vec2 uv=vec2(abs(wallN.z)>abs(wallN.x)?qp.x-.53*qp.z:-qp.z-.53*qp.x,qp.y*2.86);
       uv.x+=mod(floor(uv.y),2.)*.5;
       float wear=fract(sin(dot(floor(uv),vec2(.94,4.7)))*6781.);
       vec2 aa=max(vec2(.002),fwidth(uv)),f=abs(fract(uv)-.5);
       float run=pow(abs(sin(uv.x*4.+sin(uv.x*1.7))),10.)*(.8+.2*sin(uv.x*16.));
       diffuseColor.rgb*=1.-.17*run*(smoothstep(4.,7.,qp.y)+1.-smoothstep(.1,1.9,qp.y));
       vec2 seam=smoothstep(vec2(.48)-aa*.45,vec2(.5)+aa*.4,f);
       diffuseColor.rgb*= (.82+.31*wear-.35*max(seam.x,seam.y))*(.57+.43*smoothstep(-.26,1.,qp.y));`:''}
       ${type==='brick'?`
        vec2 u=vec2(qp.x*3.7-qp.z*3.96,qp.y*11.5);
        u.x+=.5*mod(floor(u.y),2.);
        vec2 a=fwidth(u)*.4+.001,g=smoothstep(.48-a,.49+a,abs(fract(u)-.5));
        diffuseColor.rgb*=.78+.36*fract(835.7*sin(dot(floor(u),vec2(.8,9.2))));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.33,.24,.18),.47*max(g.x,g.y));`:''}
       totalEmissiveRadiance+=diffuseColor.rgb*qn*(vec3(1.16,.72,.34)*lux.g*qg*${type==='front'||type==='brick'?'.68':'1.'}*(1.-.96*smoothstep(5.4,8.,${type==='front'||type==='brick'||type==='streets'?'1.2':'qp.y'}))+vec3(.025,.045,.72)*qb*lux.b);
     `);
   };
   m.needsUpdate=true;
 }
 city.traverse(o=>{if(o.isMesh){style(o.material,'cut');style(o.customDepthMaterial,'cut')}});
 const snow=0xe1eaf2,iron=0x293438,stone=0x898278,wood=0x543e32,lights=[],led=[];
 let seed=19;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const strip=(d,d1,n,y,N,Y,k,b=B)=>b.face([p(d,n,y),p(d,N,Y),p(d1,N,Y),p(d1,n,y)],k);
 for(let i=0;i<end;i++){
   for(let s of [-1,1]){
     strip(i,i+1,10*s,-1,10*s,1.29,stone,masonry);
     strip(i,i+1,10*s,1.29,s<0?-36:49,1.29,snow);
     const hat=j=>1.43+.054*Math.sin(j*.71)+.03*Math.cos(j*2.1);
     B.face([p(i,s*9.98,1.24),p(i,s*10.22,hat(i)),p(i+1,s*10.22,hat(i+1)),p(i+1,s*9.98,1.24)],snow);
     B.face([p(i,s*10.22,hat(i)),p(i,s*11.4,1.3),p(i+1,s*11.4,1.3),p(i+1,s*10.22,hat(i+1))],snow);
   }
   strip(i,i+1,-11.5,1.31,-16.55,1.31,0xc7c5bf);
   for(let j=0;j<3;j++){
     const n=-12.15-j*1.1+Math.sin(i*.14+j)*.35;
     for(let t of [0,.48])if(rand()>.32)B.orb(...p(i+t,n+(t?.1:-.1),1.308),.134,.012,.053,0xa8a9ac,rot(i)+rand()*.19);
   }
   strip(i,i+1,-17,1.3,-17,2.72,stone,masonry);
   strip(i,i+1,-17,2.72,-35,2.72,snow);
   strip(i,i+1,-23,2.732,-33,2.732,0x777981);
   if(i%3===0){
     const k=i%4;
     const mark=[0x465149,0x655945,0x706858,0x574b41][k];
     for(let n of [-9.988,9.988])strip(i,i+3,n,-.69,n,-.31+.04*k,mark,masonry);
   }
   if(i>A+5&&i<C-5){
     if(i%3===0)pool(p(i,-10,1),4,'0,0,135');
     for(let j=0;j<8;j++)for(let r=0;r<4;r++)
       led.push(...p(i+j/8,-9.94,1.12+.07*Math.cos((i+j/8)*2.09)-.094*r));
   }
 }
 function lamp(d,n,y){
   const pole=(l,H,r,k=iron)=>B.beam(p(d,n,y+l),p(d,n,y+H),r,k);
   if(d>=A&&d<=C)for(let r=0;r<3;r++)for(let k=-13;k<=13;k++){
      const a=k*Math.PI/26;
      led.push(...p(d-.09,n+.56*Math.sin(a),y+3.35-(.58+.38*r)*Math.cos(a)));
   }
   pole(0,.21,.24);pole(.19,.88,.137);pole(.8,3.65,.072);
   for(let h of [.25,.76,.89,3.14,3.53])pole(h,h+.05,.151);
   B.orb(...p(d,n,y+3.72),.091,.16,.091,iron);pool(p(d,n,y),9);
   for(let s of [-1,1]){
     let a=n+s*.59;
     B.beam(p(d,n,y+3.39),p(d,a,y+3.39),.045,iron);
     B.beam(p(d,n,y+3.12),p(d,a-s*.14,y+3.39),.021,iron);
     B.beam(p(d,a,y+3.31),p(d,a,y+3.61),.07,iron);
     const v=(j,r,h)=>p(d+r*Math.cos(j*Math.PI/3),a+r*Math.sin(j*Math.PI/3),y+h);
     for(let j=0;j<6;j++){
       L.face([v(j,.13,3.6),v(j+1,.13,3.6),v(j+1,.226,4.02),v(j,.226,4.02)],0xffda8e);
       B.beam(v(j,.13,3.6),v(j,.226,4.02),.014,iron);
       B.face([v(j,.29,4),v(j+1,.29,4),v(0,0,4.19)],iron);
       B.face([v(j,.266,4.035),v(j+1,.266,4.035),v(0,0,4.218)],snow);
     }
     B.orb(...p(d,a,y+4.22),.034,.089,.034,iron);
     lights.push(...p(d,a,y+3.82));
   }
 }
 for(const d of [A,C]){
   box(d,0,2.29,9,.68,39,0x655f59);box(d,0,2.665,9,.09,39,snow);
   for(let s of [-1,1]){
     let x=d+4.38*s;
      // Keep the centre clear above the winter canopy. Stone haunches deepen at the banks.
      const edge=d+s*4.515;
      for(let j=-10;j<10;j+=.5){
        const bottom=n=>1.932-.84*Math.pow(Math.abs(n)/10,5);
        masonry.face([p(edge,j,bottom(j)),p(edge,j+.5,bottom(j+.5)),p(edge,j+.5,2.62),p(edge,j,2.62)],d===A?0xb4a694:0x969597);
        B.beam(p(edge,j,bottom(j)),p(edge,j+.5,bottom(j+.5)),.055,iron);
        box(x,j+.25,3.22,.042,.57,.04,iron);
        box(x,j+.25,3.564,.112,.058+.02*Math.sin(j),.51,snow);
      }
      for(let j=0;j<=200;j++){
        const n=j*.1-10, top=3.38+.09*Math.cos(n*Math.PI*.77);
        for(let r=0;r<6;r++)led.push(...p(edge+s*.09,n,top-.104*r));
        if(j%20===0)pool(p(x,n,3),3,'0,0,154');
      }
      const plaque=panel(root,...p(edge+s*.13,0,2.31),1.53,.36,(c,w,h)=>{
        c.fillStyle='#233034';c.fillRect(0,0,w,h);c.strokeStyle='#b7a478';c.strokeRect(5,5,w-10,h-10);
        c.fillStyle='#e7d6ab';c.textAlign='center';c.font='bold '+h*.72+'px serif';c.fillText(d===A?'浅 草 橋':'中 央 橋',w/2,h*.76);
      },rot(d)+s*Math.PI/2);
      plaque.material.emissiveMap=plaque.material.map;plaque.material.emissive.setHex(0xa79066);

     for(let j=-10;j<=10;j+=2){
       box(x,j,3.16,.3,.91,.31,stone);box(x,j,3.64,.38,.08,.38,snow);
     }
     for(let y of [2.95,3.5]) box(x,0,y,.085,.079,20,iron);
     for(let i=0;i<8;i++)box(d+s*(4.66+i*.35),-14,1.31+(8-i)*.081,.37,(8-i)*.162,4.66,0xc6c3bb);
   }
   for(let k=-4;k<=4;k+=2)box(d+k,0,1.89,.19,.12,20,iron);
   for(let n of [-9.9,9.9])lamp(d,n,2.71);
 }
 for(let d=A+18;d<end-7;d+=22){
   if(Math.abs(d-C)<10)continue;
   lamp(d,-10.93,1.3);
   for(let j of [-1,1])box(d+4+j*.69,-16.11,1.52,.067,.45,.48,iron);
   for(let j=0;j<4;j++)box(d+4,-15.94-j*.12,1.76,1.97,.07,.105,wood);
   box(d+4,-16.36,2,1.97,.34,.059,wood);
   box(d+4,-16.36,2.18,2,.05,.085,snow);
 }
 const spans=[[A+8,142],[143,195],[198,256],[257,282],[284,C-9],[C+13,433],[437,513],[517,581],[584,640]];
 spans.forEach(([lo,hi],i)=>{
   const a=p(lo,11.36,0),b=p(hi,11.36,0),w=Math.hypot(b[0]-a[0],b[2]-a[2]),c=(b[0]-a[0])/w,s=(a[2]-b[2])/w,R=Math.atan2(s,c);
   const q=(x,h,z)=>[a[0]+c*x+s*z,h,a[2]-s*x+c*z];
   const cube=(x,h,z,X,H,Z,k)=>B.box(...q(x,h,z),X,H,Z,k,R);
   const H=[7.3,6.7,7,8.25,7.6][i%5], wall=[0xb1a18e,0xbeb4a4,0x968674,0x955643,0xa18e78][i%5],roof=i%3===0?0x315953:0x49494a;
   masonry.box(...q(w/2,H/2,9),w,H,18,wall,R);
   for(let x of [0,w])masonry.face([q(x,H,0),q(x,H,18),q(x,H+3,9)],wall);
   cube(w/2,H-.16,-.31,w+.56,.28,.85,roof);
   for(let z of [-.72,18.72]){
     B.face([q(-.3,H,z),q(w+.3,H,z),q(w+.3,H+3.13,9),q(-.3,H+3.13,9)],roof);
     let last=.23;
     for(let x=0;x<w;x+=.85){
       const u=Math.min(w,x+.85),h=.24+.04*Math.sin(u*.67)+rand()*.05;
       B.face([q(x,H,z),q(u,H,z),q(u,H+h,z),q(x,H+last,z)],snow);
       B.face([q(x,H+last,z),q(u,H+h,z),q(u,H+3.37,9),q(x,H+3.37,9)],snow);
       last=h;
       if(z<0&&rand()<.34)for(let j=0;j<6;j++){
         const v=x+j*.052;
         B.face([q(v,H+.11,z-.015),q(v+.033,H+.11,z-.015),q(v+.017,H-.08-rand()*.53,z-.018)],0xc2d6dc);
       }
     }
   }
   for(let x=.84;x<w-.77;x+=1.23){
     cube(x,H-.264,-.28,.137,.174,.51,0x61473a);
     if(x%6.15<1.23)B.beam(q(x,H-.84,-.055),q(x,H-.25,-.55),.053,wood);
   }
   for(let x of [.27,w-.27])for(let j=0;j<(H-1.65)*2.6;j++){
     cube(x,1.72+j*.381,-.048,j%2?.54:.37,.35,.142,i%3===0?0x928372:0xb6a691);
   }
   cube(w/2,1.49,-.06,w,.38,.16,0x675e53);
   for(let x=3;x<w-2;x+=7.8){
     const door=Math.floor(x/7.8)%4===2, Y=door?3.08:H-2.13, X=door?2.87:1.06,J=door?3.43:1.56;
     cube(x,Y,-.12,X+.36,J+.34,.32,0x685b4f);
     cube(x,Y,-.305,X,J,.09,door?wood:iron);
     if(door){
       for(let l=-6;l<=6;l++)cube(x+l*.216,Y,-.359,.018,J,.03,iron);
       for(let y of [-1,1])cube(x,Y+y,-.39,X,.093,.05,iron);
     }else for(let r of [-1,1]){
       cube(x+r*.78,Y,-.13,.38,J,.14,roof);
       for(let j=-1;j<=1;j++){
         const u=x+r*.235,y=Y+j*.47;
         const arr=[q(u-.202,y-.208,-.36),q(u+.202,y-.208,-.36),q(u+.202,y+.208,-.36),q(u-.202,y+.208,-.36)];
         if(Math.floor(x+i)%3===1)L.face(arr,j===1?0xc88d46:0xa96832);else B.face(arr,0x384654);
       }
     }
     if(!door&&i%3===2){
       for(let j=0;j<13;j++){
         const a=j*Math.PI/12;
         cube(x+.69*Math.cos(a),Y+.8+.43*Math.sin(a),-.08,.168,.21,.22,0x935e48);
       }
     }
     if(door){
       for(let s of [-1,1]){
         cube(x+s*.13,Y-.24,-.43,.048,.28,.067,iron);
         for(let y of [-1,1])B.orb(...q(x+s*1.28,Y+y,-.423),.043,.043,.043,0x897864);
         B.beam(q(x+s*1.2,Y+.9,-.13),q(x+s*1.2,Y+1.88,-.66),.04,iron);
       }
     }
     cube(x,Y+J*.5+.22,-.34,X+.64,.14,.77,roof);
     cube(x,Y+J*.5+.326,-.36,X+.65,.08,.76,snow);
     if(x+3<w){
       const u=x+2.77;
       pool(q(u,4,0),6.1);cube(u,H-.58,-.42,.49,.2,.31,iron);
       L.face([q(u-.18,H-.69,-.56),q(u+.18,H-.69,-.56),q(u+.18,H-.69,-.29),q(u-.18,H-.69,-.29)],0xffdaa0);
     }
   }
   for(let x=1;x<w;x+=15.6){
     B.beam(q(x,1.3,-.19),q(x,H,-.19),.072,iron);
     for(let y=2;y<H;y+=1.7)cube(x,y,-.15,.19,.047,.3,wood);
     if(x<5)continue;
     cube(x,H+2,4,2,1.46,2.35,roof);
     for(let j=0;j<5;j++)cube(x,H+1.98+j*.105,2.8,1.54,.046,.1,iron);
     for(let sign of [-1,1])B.face([q(x+sign*1.19,H+2.74,2.53),q(x+sign*1.19,H+2.74,5.45),q(x,H+3.49,5.45),q(x,H+3.49,2.53)],snow);
     B.face([q(x-1,H+2.7,2.82),q(x+1,H+2.7,2.82),q(x,H+3.46,2.82)],roof);
   }
 });
 // Sheltered drifts catch on the retaining walls. The central worn path stays open.
 // Low interpretive boards face the towpath. Bronze frames, route diagrams and snowy caps.
 for(const d of [A+26,165,248,C-15]){
   for(let s of [-1,1])box(d+s*.756,-16.37,1.841,.085,1.04,.085,iron);
   box(d,-16.37,2.45,1.912,.843,.094,iron);
   box(d,-16.36,2.928,2.01,.109,.232,snow);
   let m=panel(root,...p(d,-16.306,2.45),1.807,.745,(g,w,h)=>{
     g.fillStyle='#243f46';g.fillRect(0,0,w,h);
     g.fillStyle='#fbe8ba';g.textAlign='center';g.font='bold '+.21*h+'px serif';g.fillText('小 樽 運 河     OTARU  CANAL',w/2,h*.291);
     g.fillStyle='#82becf';g.fillRect(w*.073,h*.52,w*.854,h*.08);
     for(let [x,title] of [[.14,'浅草橋'],[.86,'中央橋']]){
       g.fillStyle='#eee4c9';g.fillRect(w*x,h*.422,w*.014,h*.246);g.font=.14*h+'px sans-serif';g.fillText(title,x*w,h*.871);
     }
     g.fillStyle='#ff8166';g.beginPath();g.arc(w*(.146+.72*(d-A)/(C-A)),h*.544,h*.066,0,2*Math.PI);g.fill();
   },rot(d));
   m.material.emissiveMap=m.material.map;m.material.emissive.setHex(0x7f7356);
 }
 for(let d=A+13;d<C-16;d+=9.2){
   for(let i=0;i<3;i++){
     const x=d+i*2.05;
     B.beam(p(x,-21.7,2.71),p(x,-21.7,3.56),.048,iron);
     B.orb(...p(x,-21.7,3.562),.063,.046,.061,snow);
     if(i<2)for(let y of [3.01,3.46])B.beam(p(x,-21.7,y),p(x+2.05,-21.7,y),.027,iron);
   }
   strip(d,d+4.63,-27.913,2.748,-28.087,2.748,0xe1d4b6);
 }

 const sites=[];
 for(let d=A+13;d<C+77;d+=9+rand()*8){
   if(Math.abs(d-C)<9)continue;
   const [x,,z]=p(d,-19.5-rand(),0);sites.push([x,z,4.85+rand()*2.28]);
 }
 streetGrove(root,sites,()=>2.72,()=>5,B,[],U.night);
 for(let d=A+8;d<C+78;d+=1.63){
   if(Math.abs(d-C)<8)continue;
   for(let [n,h] of [[10.7,1.3],[-10.44,1.31],[-17.35,2.66],[-16.75,1.25]]){
     const r=rand(),v=.55+.47*Math.cos(d*.42+n);
     B.orb(...p(d,n+r*.15,h),1.46+r,.13+v*r*.46,.24+v*.45,snow,rot(d));
   }
 }
 // Central Bridge landing, on the north side. Low winter canopy, fenders and mooring lines.
 const D=C+22;
 box(D,-9,-.18,20,.36,2.35,wood);
 for(let j=-39;j<=39;j++)box(D+j*.25,-9,.015,.233,.03,2.33,j%3?0x967456:0x735947);
 for(let j=0;j<8;j++)box(D-8,-8.12-j*.267,.08*(j+1),1.7,.16*(j+1),.28,stone);
 // Winter path: coping stones, snow lanterns, cast mooring rings and access ladders.
 const votives=[],candleB=batch(root);
 for(let d=A+9;d<C-7;d+=1.39){
   const h=2.17+rand()*.08;
   box(d,-16.94,h,1.373,.29,.17,rand()<.45?0x888176:0x746c61);
   if(Math.floor(d)%3!==0)continue;
   let n=-16.38;
   if(Math.abs(((d-A)%22)-.4)<2.3||(d-A)%22>20)continue;
   for(let j=0;j<11;j++){
     const a=.88+j*.454;
     B.orb(...p(d+.161*Math.sin(a),n+.161*Math.cos(a),1.52),.095,.224,.09,snow);
   }
   B.orb(...p(d,n,1.7),.205,.09,.22,snow);
   const v=p(d,n+.11,1.455);votives.push(...v);
   candleB.orb(...v,.043,.084,.041,0xffcc78);
 }
 for(let d=A+18;d<C-9;d+=18.2){
   for(let s of [-1,1]){
     box(d,s*9.98,.77,.33,.35,.07,iron);
     const ring=a=>p(d+.127*Math.cos(a),s*9.90,.63+.147*Math.sin(a));
     for(let j=0;j<16;j++)B.beam(ring(j*Math.PI/8),ring((j+1)*Math.PI/8),.023,0x674538);
   }
   if(d%55<18){
     for(let z of [-.24,.24])B.beam(p(d+2+z,9.82,-.86),p(d+2+z,9.82,1.57),.032,iron);
     for(let y=-.5;y<1.5;y+=.3)B.beam(p(d+1.76,9.82,y),p(d+2.24,9.82,y),.021,iron);
   }
 }
 for(let d of [A+14,A+14.66,176,178,C-19]){
   const h=1.43,n=-16.19,s=d%1?.78:1;
   const v=(x,y,z,r,j,k,c)=>B.orb(...p(d+x*s,n+z*s,h+y*s),r*s,j*s,k*s,c,rot(d));
   v(0,.21,0,.31,.33,.3,snow);v(0,.58,0,.232,.221,.224,snow);
   v(0,.435,0,.259,.075,.26,d%1?0x497386:0xaf3e2e);
   v(-.15,.324,.21,.064,.161,.052,d%1?0x497386:0xaf3e2e);
   for(let j of [-1,1])v(-.116+j*.056,.619,.155+j*.044,.024,.023,.023,iron);
   v(-.15,.565,.182,.038,.028,.051,0xe57823);
 }
 const start=root.children.length;candleB.finish();
 const lanterns=root.children.slice(start);
 for(let o of lanterns){o.material=new T.MeshBasicMaterial({color:0xffcc85});o.castShadow=false}
 const shops=otaruShops(root,g,pool,style,presets,U);
 const trip=voyage(root,p,rot,A,C,state,U,presets);
 for(let s of [-1,1]){
   const d=D-8+s*.75;
   for(let j of [0,4,7])B.beam(p(d,-8.12-j*.267,.16*j),p(d,-8.12-j*.267,1+.16*j),.031,iron);
   B.beam(p(d,-8, .93),p(d,-10.13,2.22),.043,iron);
 }
 for(let j=0;j<=10;j++)B.beam(p(D-5.8+j*1.5,-9.86,0),p(D-5.8+j*1.5,-9.86,.86),.036,wood);
 B.beam(p(D-5.8,-9.86,.86),p(D+9.2,-9.86,.86),.047,wood);
 const quayGuests=pedestrians(root);quayGuests.begin();
 for(let [id,x,n,h] of [[4,2,-9,.032],[6,-9.5,-12,1.315],[1,-8.8,-12.28,1.315],[3,-9,-13,1.315]])
   quayGuests.draw(id,new T.Vector3(...p(D+x,n,h)),rot(D+x)+(id===4?-1.1:.55),0,0);
 quayGuests.end();
 pool(p(D,-8,1),6.7);
 function finish(batch,type){
   const first=root.children.length;batch.finish();
   for(let o of root.children.slice(first))style(o.material,type);
 }
 finish(B,'objects');finish(masonry,'stone');
 const bulbs=L.finish();bulbs.castShadow=false;
 bulbs.material=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});
 const glowCv=document.createElement('canvas');glowCv.width=glowCv.height=96;
 const gc=glowCv.getContext('2d'),gradient=gc.createRadialGradient(48,48,0,48,48,48);
 for(let [r,a] of [[0,1],[.14,.71],[.38,.16],[1,0]])gradient.addColorStop(r,'rgba(255,255,255,'+a+')');
 gc.fillStyle=gradient;gc.fillRect(0,0,96,96);const halo=new T.CanvasTexture(glowCv);
 function points(array,size,k){
   const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(array,3));
   const mat=new T.PointsMaterial({size,color:k,map:halo,transparent:true,depthWrite:false,blending:T.AdditiveBlending});
   root.add(new T.Points(geo,mat));return mat;
 }
 const amber=points(lights,3.3,0xffbc5c),ice=points(led,.253,0x405bff);
 const crowds=[pedestrians(root),pedestrians(root),pedestrians(root)],matrix=new T.Matrix4();
 const travellers=[[[A+14,-12],[A+17,-12.3],[119,-15],[120,-15],[134,-12],[149,-12.44]],[[174,-12.12],[177,-12.5],[199,-15],[200,-15],[212,-11.9],[213,-12.3]],[[C-24,-12],[C-21,-12.4],[C-40,-15],[C-39,-15],[265,-12],[266,-12]]];
 const town=riverside({root,data,terrain,plots:blocks,g,p,rot,pool,style,points,U,state,presets,halo});
 const flashOn=!matchMedia('(prefers-reduced-motion: reduce)').matches;
 const photographers=pedestrians(root);
 const flashes=[];
 photographers.begin();
 for(let j=0;j<2;j++){
   const d=j?C-2:A+2, yaw=rot(d)+(j?-Math.PI/2:Math.PI/2);
   for(let i=0;i<3;i++){
     const pos=new T.Vector3(...p(d,-6.25+i*.79,2.711));
     photographers.draw(i+3*j,pos,yaw,0,0,{matrix,period:24,level:()=>2.711,photo:i===0?1:0,shooter:i===0});
     if(i===0)flashes.push(points([pos.x+.36*Math.sin(yaw),pos.y+1.48,pos.z+.36*Math.cos(yaw)],1.4,0xe5f5ff));
   }
 }
 photographers.end();
 for(const party of travellers){
   const [d,n]=party[0];
   flashes.push(points(p(d+.36,n,2.74),1.35,0xe5f5ff));
 }
 // An arc-length parameter gives both feet a travelled distance, even in the bends.
 const loops=[119,199,C-40].map(d=>{
   const knots=[[-15,-14.48],[-14.1,-13.70],[-9,-13.7],[9,-13.7],[14.1,-13.7],
                [15,-14.48],[14.1,-15.25],[9,-15.25],[-9,-15.25],[-14.1,-15.25]];
   return new T.CatmullRomCurve3(knots.map(([u,n])=>new T.Vector3(...p(d+u,n,1.314))),true);
 });
 const outfits=new T.MeshStandardMaterial({vertexColors:true,roughness:.82});
 const guests=[
   [1,A+22,-16.10,0], [2,A+17,-12.30,-1.46], [3,177,-12.5,-1.46]
 ].map(([id,d,n,yaw])=>{
   const guest=visitor(id,root,outfits);
   guest.mesh.position.set(...p(d,n,1.314));
   guest.mesh.rotation.y=rot(d)+yaw;
   return guest;
 });
 const wanderers=pedestrians(root);
 function drawCrowd(t){
   guests.forEach((guest,j)=>guest.pose(t+1.3*j));
   crowds.forEach((c,j)=>{
     c.begin();
     const loop=loops[j],period=loop.getLength();
     travellers[j].forEach(([d,n],i)=>{
       if(i===1&&j<2)return;
       const opts={matrix,period,level:()=>1.314};
       if(i===2||i===3){
         const dist=(t*(.85+j*.043)+8*j+i*1.54)%period;
         const dir=loop.getTangentAt(dist/period),pos=loop.getPointAt(dist/period);
         c.draw((i+j*3)%8,pos,Math.atan2(dir.x,dir.z),1,dist,opts);
       }else{
         const yaw=rot(d)+(i===0?1.68:i===1?-1.46:0);
         c.draw((i+j*3)%8,new T.Vector3(...p(d,n,1.314)),yaw,0,0,
           {...opts,photo:i===0?.95+.04*Math.sin(t+j):0,shooter:i===0,child:i===5&&j===1});
       }
     });
     c.end();
   });
   wanderers.begin();
   for(const [i,d,n,yaw] of [[8,157,-12,1.57],[9,159.4,-12.1,-1.52],
                              [10,238,-12.2,.26],[11,238.8,-12.32,-.34]]){
     wanderers.draw(i,new T.Vector3(...p(d,n,1.314)),rot(d)+yaw,0,0,
       {matrix,period:24,level:()=>1.314,photo:i<10?.95:0,shooter:i===9});
   }
   wanderers.end();
 }
 drawCrowd(0);
 lightVisitors(root,tex,U.night,gas,blue);
 const wp=[],idx=[];
 for(let i=0;i<=end;i++){
   for(let n of [-10,10]){const [x,,z]=p(i,n,0);wp.push(x,-z,0)}
   if(i<end){const j=2*i;idx.push(j,j+1,j+2,j+1,j+3,j+2)}
 }
 const wg=new T.BufferGeometry();wg.setAttribute('position',new T.Float32BufferAttribute(wp,3));wg.setIndex(idx);
 const shader=Reflector.ReflectorShader;
 const water=new Reflector(wg,{textureWidth:960,textureHeight:640,multisample:0,shader:{
   ...shader,vertexShader:'varying vec2 surf;\n'+shader.vertexShader.replace('vUv =','surf=position.xy; vUv ='),
   fragmentShader:'varying vec2 surf; uniform vec4 ship; uniform float wake,tick,shine,dusk;\n'+shader.fragmentShader.replace('vec4 base = texture2DProj( tDiffuse, vUv );',`
     vec2 p=surf;
     float a=sin(p.y*13.+sin(p.x*3.-tick)*2.+tick);
     float b=sin(dot(p,vec2(1.8,6.8))+sin(dot(p,vec2(3.,-1.3))+tick*.55)*1.4-tick*.9);
     float c=sin(p.y*27.-p.x*9.+tick*2.);
     vec2 ripple=vec2(.0012*(b+c*.44),.011*(a*.54+b+c*.34));
     vec2 delta=p-ship.xy;
     float tail=dot(delta,ship.zw),edge=abs(dot(delta,ship.wz*vec2(1.,-1.)));
     float r=edge-1.5-.27*(tail+3.);
     float trail=wake*smoothstep(-5.,-1.,tail)*(1.-smoothstep(10.,29.,tail))*exp(-1.65*abs(r));
     float wave=sin(15.*r-tick*1.7+.43*a);
     ripple.y+=.045*trail*wave;
     vec3 base=texture2D(tDiffuse,vUv.xy/vUv.w+ripple).rgb+vec3(.22,.34,.4)*max(wave,0.)*trail;
   `).replace('blendOverlay( base.rgb, color )','mix(vec3(.012,.059,.074),vec3(.003,.007,.015),dusk)+base*vec3(.51,.59,.65)*shine') }});
 water.rotation.x=-Math.PI/2;water.position.y=-.636;root.add(water);
 const shine={value:1};Object.assign(water.material.uniforms,{ship:trip.hull,wake:trip.speed,shine,tick:U.time,dusk:U.night});
 const capture=water.onBeforeRender,eye=new T.Vector3(),angle=new T.Quaternion();
 let scale;
 let prev=-Infinity;
 water.onBeforeRender=function(r,sc,cam,...args){
   const now=performance.now();
   if(sc.overrideMaterial)return;
   const moved=eye.distanceToSquared(cam.position)>.018||angle.angleTo(cam.quaternion)>.011||scale!==cam.projectionMatrix.elements[0];
   if(now-prev<(moved?32:100))return;
   eye.copy(cam.position);angle.copy(cam.quaternion);scale=cam.projectionMatrix.elements[0];
   prev=now;capture.call(this,r,sc,cam,...args);
 };
 const view=(id,a,b,fov)=>Object.assign(presets[id],{p:p(...a),t:p(...b),fov});
 view('asakusa_classic',[A+4,-2,4.39],[A+68,-1,2.5],40);
 view('canal_cruise',[D+14,2.6,4.42],[D+1,-6.39,.78],35);
 view('canal_chuo',[C-4,0,4.33],[C-76,0,2.54],38);
 view('promenade_walk',[A+9,-15.3,2.94],[A+28,-10,3.34],44);
 view('snow_light_path',[154,-10.21,2.94],[174,.15,.19],38);
 view('warehouse_icicles',[192,-11.4,3.06],[207,12,4.15],31);
 const floats=Array.from({length:180},(_,i)=>p(A+32+(i+.5)*(C-A-41)/180,(i%2?1:-1)*(4.1+Math.sin(i*.31)*.23),0));
 const lanternGlow=points(votives,1.28,0xff8c28);
 const wick=points(floats.flatMap(([x,,z])=>[x,-.483,z]),.96,0xff921b);
 return {
   root,get active(){return root.visible},bridges:[A,C],floats,trip,town,
   enable(v,k){trip.enter(k);town.enter(k);root.visible=active.value=v;prev=-Infinity},
   floor(x,z){
     const shop=shops.floor(x,z),street=town.floor(x,z);
     if(shop!==null||street!==null)return Math.max(shop??-Infinity,street??-Infinity);
     const [d,n]=near(x,z);
     if(d===0||d===end||n<-29||n>42)return null;
     if(n>10&&n<34&&spans.some(([l,h])=>d>=l-2&&d<=h+2))return 13;
     if(Math.min(Math.abs(d-A),Math.abs(d-C))<=5||n<-16.6)return 4.26;
     return 2.83;
   },
   update(t){
     shops.update();town.update(t);const night=U.night.value;
     flashes.forEach((m,i)=>m.opacity=flashOn?Math.max(0,1-((t+i*4.9)%(17+i*2.71))/.19)*4:0);
     gas.value=state.glow/100;blue.value=Number(state.blue);shine.value=state.reflect/100;
     for(let o of lanterns)o.visible=state.festival;lanternGlow.opacity=night*Number(state.festival)*1.76;
     wick.opacity=night*2.3*Number(state.festival);amber.opacity=night*gas.value;ice.opacity=night*blue.value*1.9;
     bulbs.material.color.setScalar(.64+3.6*night*gas.value);
     drawCrowd(t);
   }
 };
}
