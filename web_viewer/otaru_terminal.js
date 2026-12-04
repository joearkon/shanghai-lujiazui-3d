import * as T from 'three';
import {route} from './otaru_walk.js?v=58';
const pi=Math.PI,ss=T.MathUtils.smoothstep;
const steel=0x424956,black=0x1a212a,white=0xeeeada,snow=0xe4edf8;
export function terminal(root,ground,batch,panel,lamps,blockers,night){
 const doors=[],lights=[],X=312.78,Z=186.4;
 const c=document.createElement('canvas');c.width=c.height=96;
 const ctx=c.getContext('2d'),grad=ctx.createRadialGradient(48,48,0,48,48,47);
 for(const [r,a] of [[0,1],[.13,.43],[.51,.1],[1,0]])grad.addColorStop(r,'rgba(255,232,175,'+a+')');
 ctx.fillStyle=grad;ctx.fillRect(0,0,96,96);
 const glow=new T.SpriteMaterial({map:new T.CanvasTexture(c),transparent:true,blending:T.AdditiveBlending,depthWrite:false});
 const slope=(x,z)=>(ground(x,z+3)-ground(x,z-3))/6;
 const skin=g=>g.traverse(o=>{
   const m=o.material;if(!m?.isMeshStandardMaterial||m.map||m.transparent)return;
   m.onBeforeCompile=s=>{
    s.uniforms.busNight=night;
    s.vertexShader='varying vec3 busP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      busP=position;
      #ifdef USE_INSTANCING
      busP=(instanceMatrix*vec4(position,1.)).xyz;
      #endif`);
    s.fragmentShader='varying vec3 busP;uniform float busNight;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      float inside=step(.062,abs(busP.x))*step(abs(busP.x),1.14)*step(abs(busP.z),5.154)*step(.38,busP.y)*step(busP.y,2.72);
      float lamp=inside*step(2.62,busP.y)*step(abs(abs(busP.x)-.54),.052);
      totalEmissiveRadiance+=diffuseColor.rgb*busNight*mix(vec3(.27,.28,.32),vec3(.81,.62,.42)*(1.+lamp*1.24),inside);`);
   };
 });
 for(let i=0;i<2;i++){
   const x=i?306.4:X,z=i?201.1:Z,h=ground(x,z),tint=i?0xea9430:0x268469;
   const bus=new T.Group();root.add(bus);bus.position.set(x,h,z);bus.rotation.x=-Math.atan(slope(x,z));
   const B=batch(bus),{box,beam,orb,face}=B,glass=batch(bus);
   function label(u,y,v,w,a,str,bg,fg,dir=pi,light=.45){
     const sign=panel(bus,u,y,v,w,a,(c,W,H)=>{
       c.fillStyle=bg;c.fillRect(0,0,W,H);c.fillStyle=fg;c.font='bold '+H*.79+'px sans-serif';
       c.textAlign='center';c.textBaseline='middle';c.fillText(str,W*.5,H*.53,W*.94);
       if(light>1){c.fillStyle='#0209173a';for(let j=0;j<H;j+=6)c.fillRect(0,j,W,1)}
     },dir);
     sign.material.emissiveMap=sign.material.map;sign.material.emissive.setRGB(light,light,light);
   }
   box(0,.27,0,2.22,.232,10.34,steel);box(0,.41,0,2.41,.05,10.36,0x675f57);
   box(0,2.811,0,2.438,.254,10.41,white);
   box(0,2.973,0,2.302,.134,10.286,snow);
   box(0,3.113,0,1.64,.238,3.59,0xadb6bd);
   for(let a=-10;a<=10;a++)box(0,3.24,a*.147,1.38,.025,.062,steel);
   for(const s of [-1,1]){
    for(let j=-9;j<=9;j++)orb(s*1.086,2.985,j*.54,.138,.075+.022*Math.sin(j*11+s),.398,snow);
    box(.54*s,2.653,0,.098,.061,9.81,white);
    const slots=s===1?[[-5.14,-4.999],[-3.76,-.201],[1.061,5.14]]:[[-5.14,5.14]];
    for(const [a,b] of slots){
      const length=b-a,center=(a+b)*.5;
      box(s*1.21,.875,center,.084,1.09,length,i?tint:white);
      for(const [y,w,k] of [[.604,.23,tint],[.773,.035,tint],[1.37,.11,i?white:tint],[2.635,.123,black]])
        box(s*1.248,y,center,.029,w,length,k);
      glass.face([[1.233*s,1.407,a],[1.233*s,2.611,a],[1.233*s,2.611,b],[1.233*s,1.407,b]],0x426079);
      const n=Math.ceil(length/1.37);
      for(let j=0;j<=n;j++)box(s*1.219,2.03,a+j*length/n,.073,1.255,.054,steel);
      box(s*1.22,2.338,center,.07,.023,length,steel);
    }
    for(const a of [-3.07,3.097]){
      for(const [r,X,k] of [[.55,1.27,black],[.489,1.292,0x28282c],[.308,1.317,0x989dab],[.182,1.33,steel]])
        beam([s*(X-.08),.507,a],[s*X,.507,a],r,k);
      for(let j=0;j<8;j++)orb(s*1.336,.507+.218*Math.sin(j*pi/4),a+.218*Math.cos(j*pi/4),.012,.021,.021,white);
    }
    for(let j=-3;j<=5;j++){
      if(s>0&&Math.abs(j*.82-.43)<1.17)continue;
      box(s*.816,1.06,.82*j,.601,.134,.432,0x3f5277);
      box(s*.816,1.316,.82*j+.183,.619,.543,.101,0x3f5277);
      if((j+i+7)%3===1){
        orb(s*.782,1.384,j*.82,.19,.228,.166,[0x6e4256,0x745045][i]);
        orb(s*.782,1.725,j*.82,.113,.134,.104,0xd99674);
        orb(s*.782,1.796,j*.82,.115,.094,.108,black);
      }
    }
    beam([s*.52,2.29,-3.51],[s*.52,2.29,4.8],.022,0xc19050);
    for(let j=0;j<12;j++){
      const v=j*.642-3.37;
      box(s*.52,2.147,v,.031,.273,.017,white);
      for(let l=0;l<8;l++){
        const q=a=>[s*.52,1.96+.058*Math.sin(a*pi/4),v+.058*Math.cos(a*pi/4)];
        beam(q(l),q(l+1),.009,white);
      }
    }
    label(s*1.267,1.078,2.167,1.74,.252,i?'北海道中央バス':'JR 北海道バス',i?'#efa62c':'#f4f1dc','#184555',s*pi/2);
    beam([s*1.16,2.591,-5.1],[s*1.474,2.42,-5.67],.028,steel);
    orb(s*1.453,2.279,-5.676,.092,.194,.052,black);
    beam([s*.85,1.269,-5.301],[s*.158,1.806,-5.286],.013,black);
    beam([s*.204,1.525,-5.295],[s*.152,2.047,-5.292],.012,black);
    box(s*.924,.886,-5.27,.499,.202,.091,steel);
    for(const dx of [-.105,.083]){
      const lamp=new T.Mesh(new T.SphereGeometry(.077,16,10),new T.MeshBasicMaterial());
      lamp.position.set(s*(.898+dx),.893,-5.326);lamp.scale.z=.396;bus.add(lamp);lights.push(lamp);
    }
    const halo=new T.Sprite(glow);halo.position.set(s*.9,.89,-5.399);bus.add(halo);halo.scale.setScalar(.912);
    lamps.push([x+s*.906,h+.875,z-5.38,6.84,1,.41]);
    label(1.077*s,.883,5.267,.119,.43,'','#da2615','#fff',0,1.9);
    for(let j=0;j<7;j++)box(1.261*s,.536+j*.068,4.38,.012,.021,.76,steel);
   }
   box(0,1.523,5.194,2.411,2.448,.122,i?tint:white);
   box(0,1.956,5.261,2.15,1.17,.012,steel);
   box(0,.826,-5.191,2.412,.953,.133,i?tint:white);
   box(0,1.205,-5.263,2.392,.131,.018,tint);
   for(const s of [-1,1]){
     for(let j=0;j<4;j++)box(s*.413,.659+j*.034,-5.273,.271,.013,.01,steel);
     box(s*1.149,1.003,-5.266,.132,.09,.052,0xed7821);
     box(s*1.16,1.151,-5.274,.046,.157,.011,black);
     orb(s*1.192,1.806,-5.203,.057,.613,.071,steel);
     box(s*.99,.53,-5.306,.128,.071,.014,0xeac25d);
   }
   label(.915,1.354,-5.271,.251,.202,'♿','#194980','#fff');
   label(.636,1.34,-5.271,.231,.182,'IC','#28847a','#fff');
   for(let j=0;j<16;j++){
     const p=a=>[-.669+.201*Math.cos(a*pi/8),1.362+.128*Math.sin(a*pi/8),-4.84-.142*Math.sin(a*pi/8)];
     beam(p(j),p(j+1),.018,black);
   }
   box(0,.519,-5.263,2.413,.131,.058,steel);
   for(const a of [-1.17,0,1.17])box(a,1.838,-5.207,a?.099:.023,1.117,.099,steel);
   glass.face([[-1.165,1.284,-5.253],[1.165,1.284,-5.253],[1.165,2.36,-5.253],[-1.165,2.36,-5.253]],0x395b79);
   box(0,2.523,-5.191,2.393,.388,.13,black);box(0,1.258,-4.927,2.307,.156,.507,steel);
   orb(-.669,1.407,-4.46,.209,.285,.139,0x28354b);
   orb(-.669,1.733,-4.46,.107,.14,.099,0xe0ab8d);
   orb(-.669,1.808,-4.475,.118,.068,.134,0x1c2941);
   label(0,2.52,-5.265,1.989,.286,i?'小 樽 駅 前':'手65　手稲駅南口','#11171c','#ffac39',pi,1.42);
   label(0,.679,-5.288,.444,.209,i?'75-91':'38-24','#14483c','#fff');
   label(0,.999,-5.269,.859,.116,i?'中央バス':'JR 北海道バス',i?'#eda72f':'#fffdea','#183944');
   label(1.257,2.166,-1.16,1.23,.284,i?'小樽駅前':'手65 手稲駅南口','#151823','#ffa43b',pi/2,1.3);
   for(const v of [-4.38,.43]){
     const front=v<0;
     const door=new T.Group();bus.add(door);door.position.set(1.281,0,v);
     const D=batch(door);D.box(0,1.536,0,.04,2.262,1.223,black);
     for(const s of [-1,1]){
       D.box(.021,1.869,.303*s,.012,1.341,.528,0x516875);
       D.box(.021,.79,.303*s,.015,.557,.528,i?tint:white);
       beam([.992,.472,v+.567*s],[.992,2.68,v+.567*s],.021,0xec9f2f);
     }
     D.box(.034,1.098,0,.008,.035,1.189,tint);
     for(const s of [-1,1]){
       D.box(.035,1.441,s*.326,.009,.042,.311,0xa2b2b4);
       D.box(.035,1.585,s*.326,.009,.112,.213,0xd8953a);
       D.box(.036,1.586,s*.326,.011,.03,.161,white);
     }
     D.finish();skin(door);if(!i)doors.push([door,v]);
     box(1.247,.271,v,.142,.096,1.216,steel);
     box(1.31,.323,v,.039,.017,1.201,0xffce4d);
     box(1.246,2.718,v,.114,.071,1.246,steel);
     label(1.281,1.246,v+(front?.883:-.836),.351,.154,front?'出口':'入口','#19293c','#fff',pi/2);
   }
   B.finish();const panes=glass.finish();panes.castShadow=false;
   Object.assign(panes.material,{transparent:true,opacity:.54,depthWrite:false,roughness:.24});
   skin(bus);
   blockers.push({ring:[[x-1.3,z-5.3],[x+1.3,z-5.3],[x+1.3,z+5.3],[x-1.3,z+5.3]],top:h+3.36});
 }
 // One continuous loop per rider. A second rider is offset by half a
 // loop, so identities alternate without teleporting between doors.
 const keys=[[0,0,-4.38,pi/2],[3,0,-4.38,pi/2],[7,2.61,-4.38,pi/2],[8,2.61,-4.38,0],[15,2.61,2.23,0],[16,2.61,2.23,-pi/2],[18,2.01,2.23,-pi/2],[25,2.01,2.23,-pi/2],[26,2.01,2.23,-pi],[29,2.01,.43,-pi],[30,2.01,.43,-pi/2],[33.8,0,.43,-pi/2],[35,0,.43,-pi],[42,0,-4.38,-pi],[44,0,-4.38,pi/2]];
 let offset=0,clock=0;
 const floor=(x,z)=>T.MathUtils.lerp(ground(X,Z)+slope(X,Z)*(z-Z)+.438,ground(x,z)+.029,ss(x-X,1.08,1.59));
 const api={doors,seek(t){offset=t-clock},update(t,people,matrix){
   clock=t;const u=T.MathUtils.euclideanModulo(t+offset,44),v=u%22;
   api.time=v;api.open=ss(v,.6,2.5)*(1-ss(v,12,13.7));
   for(const [door,z] of doors){
     door.position.z=z+1.199*api.open;door.position.x=1.281+.102*ss(api.open,0,.15);
   }
   const light=night.value;
   glow.opacity=.11+.84*light;for(const lamp of lights)lamp.material.color.setRGB(1+3*light,.99+2.24*light,.72+light);
   api.riders=[u,(u+22)%44].map((phase,i)=>{
     const g=route(keys,phase),x=X+g.x,z=Z+g.z;
     people.draw(i?5:7,new T.Vector3(x,floor(x,z),z),g.heading,g.walk,g.dist,{matrix,level:floor,period:44,suit:i?1:0,bag:i?0:0xd27550,longHair:!i});
     api.axles=people.axles;
     return g;
   });
 }};
 return api;
}
