import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=71';
import {route} from './otaru_walk.js?v=58';

// Plaza-facing reference: otaru.gr.jp/wp-content/uploads/2022/02/IMG_2851.jpg
// Open leaves: otaru.gr.jp/barrierfree/otarueki/ and seaside-station.com/station/otaru/
// Dimensions, vestibule depth, opening angles and timing are reconstructed.
export function stationDoors(root,B,batch,panel,wall){
 const floor=24.907,half=Math.PI/2,metal=0x433e3c,brass=0xbcab8f,ss=T.MathUtils.smoothstep;
 const leaves=[],actor=pedestrians(root),matrix=new T.Matrix4(),level=()=>floor;
 const box=(x,y,z,w,h,d,k)=>B.box(x,y+floor,z,w,h,d,k);
 box(289.746,-.215,161,3.308,.43,17.9,0x867666);
 // Brick piers and granite dado between real openings, sharing the upper wall's atlas.
 for(const [a,b] of [[-8.95,-5.87],[-3.05,-1.41],[1.41,3.05],[5.87,8.95]]){
   const d=b-a,z=161+(a+b)/2;
   box(291.41,1.14,z,.62,3.32,d,0xb49171);
   const g=new T.PlaneGeometry(d,1.71),uv=g.attributes.uv;
   for(let i=0;i<4;i++)uv.setXY(i,(8.94-b+uv.getX(i)*d)/17.88,(uv.getY(i)-1)*1.71/7.45);
   const m=new T.Mesh(g,wall.material);
   m.position.set(291.74,floor+1.938,z);m.rotation.y=half;m.receiveShadow=true;root.add(m);
   for(let i=0;i<3;i++)box(291.74,.17+i*.36,z,.1,.352,d,0x7c7670);
   box(291.77,1.08,z,.108,.057,d,0x928879);
 }
 const glow=(x,h,z,w,d,paint)=>{
   const m=panel(root,x,floor+h,z,w,d,paint,half);
   m.material.emissiveMap=m.material.map;m.material.emissive.setRGB(.61,.51,.38);
 };
 glow(288.17,1.42,161,17.87,2.85,(c,w,h)=>{
   const g=c.createLinearGradient(0,0,0,h);
   for(const [p,k] of [[0,'#483b31'],[.22,'#dec097'],[.56,'#a79472'],[1,'#534f49']])g.addColorStop(p,k);
   c.fillStyle=g;c.fillRect(0,0,w,h);
   for(let j=0;j<14;j++){
     c.fillStyle='#685647';c.fillRect(j*w/14,0,2,h);
     c.fillStyle='#fff4c0';c.fillRect(j*w/14+5,h*.14,w/18,3);
   }
 });
 for(const [z,title] of [[165.46,'きっぷうりば   Tickets'],[161,'↑  改札口   Gates'],[156.54,'観光案内所   Information']]){
   glow(288.95,1.96,z,2.63,.29,(c,w,h)=>{
     c.fillStyle='#183435';c.fillRect(0,0,w,h);c.fillStyle='#fff3cf';
     c.textAlign='center';c.font='bold '+h*.6+'px sans-serif';c.fillText(title,w*.5,h*.73);
   });
   for(const j of [-1,0,1]){
     const v=z+j*.86;
     box(288.58,.45,v,.74,.9,z===161?.24:.82,z===161?0x547466:0x816651);
     box(288.62,.9,v,.78,.07,z===161?.25:.83,0x333b40);
     if(z!==161){
       box(288.41,1.18,v,.19,.52,.68,metal);
       box(288.52,1.19,v,.03,.4,.57,[0x9da994,0x65939a,0xc9b993][j+1]);
     }
   }
 }
 const glass=new T.MeshStandardMaterial({color:0x7299ab,roughness:.18,
    transparent:true,opacity:.32,side:T.DoubleSide,depthWrite:false});
 // Fresnel reflection with a softened skyline; let the lobby show through head-on.
 glass.onBeforeCompile=shader=>{
   shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 eyeDir=normalize(vViewPosition);
    vec3 r=inverseTransformDirection(reflect(-eyeDir,normal),viewMatrix);
    float edge=pow(1.-abs(dot(normal,eyeDir)),3.);
    float az=atan(r.x,r.z);
    float skyline=.075+.088*fract(22.7*sin(floor(az*8.)+1.37));
    float skyTint=smoothstep(skyline-.012,skyline+.012,r.y);
    float whiteRoad=1.-smoothstep(-.08,-.01,r.y);
    float bands=smoothstep(.06,.16,abs(fract(r.y*33.)-.5));
    outgoingLight*=.44+.38*bands+skyTint*1.25+whiteRoad*.85;
    outgoingLight+=vec3(.02,.028,.041)*(.4+skyTint+.56*whiteRoad+edge);
    diffuseColor.a=.43+.34*edge;
    #include <opaque_fragment>
   `);
 };
 const pane=(parent,x,y,z,w,h)=>{
   const m=new T.Mesh(new T.PlaneGeometry(w,h),glass);m.position.set(x,y,z);
   m.rotation.y=half;parent.add(m);
 };
 for(const [i,z] of [165.46,161,156.54].entries()){
   const automatic=i===0,width=automatic?.663:.847;
   for(let j=0;j<3;j++){
     const offset=1.39+j*.065,k=[0x835e46,0x9e7759,0xb08869][j];
     box(291.69+.05*j,2.786+.068*j,z,.187,.066,2*offset+.06,k);
     for(const s of [-1,1])box(291.69+.05*j,1.38+.034*j,z+s*offset,.185,2.76+.068*j,.063,k);
   }
   box(291.49,2.77,z,.19,.078,2.82,metal);
   box(291.5,2.18,z,.2,automatic?.172:.093,2.82,metal);
   pane(root,291.48,floor+2.47,z,2.7,.53);
   box(291.48,2.49,z,.096,.52,.038,metal);
   box(291.5,.003,z,.39,.006,2.78,0x98918a);
   if(automatic){
     box(291.62,2.21,z,.11,.085,.34,0x201f21);
     box(291.63,2.24,z+.67,.11,.13,.195,0xd6d3bf);
     for(let k=-2;k<=2;k++)box(292.81,.004,z+.052*k,2.26,.009,.028,0xd9b15d);
   }
   for(const s of [-1,1]){
     box(291.42,1.4,z+s*1.375,.16,2.8,.07,metal);
     box(291.375,1.08,z+s*(width+.026),.075,2.16,.058,metal);
     const mid=z+s*(width+1.38)*.5;
     pane(root,291.37,floor+1.1,mid,1.38-width,2.1);
     box(291.375,.072,mid,.08,.14,1.38-width,metal);
     const pivot=new T.Group();root.add(pivot);
     const edge=z+s*width;
     pivot.position.set(291.49,floor,edge);
     const A=batch(pivot),m=-s*width*.5,height=automatic?2.086:2.127;
     for(const k of [.023,width-.023])A.box(0,height*.5,-s*k,.062,height-.024,.043,metal);
     A.box(0,height-.031,m,.063,.062,width-.028,metal);
     A.box(0,.09,m,.063,.153,width-.026,metal);
     A.box(0,.97,m,.063,.075,width-.028,metal);
     box(291.375,.97,mid,.081,.075,1.38-width,metal);
     pane(pivot,0,(height+.08)/2,m,width-.043,height-.16);
     if(automatic){
       A.box(.006,1.15,-s*(width-.17),.013,.075,.156,0xe4e1cb);
       A.box(.016,1.15,-s*(width-.17),.01,.026,.092,0x378f67);
     }else{
       const handle=-s*(width-.111);
       for(const side of [-1,1]){
         for(const y of [.695,1.47])A.box(.05*side,y,handle,.094,.037,.032,brass);
         A.box(.094*side,1.08,handle,.035,.844,.033,brass);
       }
       for(const y of [.34,1.84])A.box(.027,y,0,.04,.103,.022,brass);
     }
     A.finish();leaves.push({i,s,pivot,edge});
   }
 }
 // Patinated bell, wall bracket and pedestal visible from the forecourt.
 const zBell=158.77,pt=(x,h)=>[x,floor+h,zBell];
 B.beam(pt(291.76,2.29),pt(292.13,2.29),.028,0x357266);
 B.beam(pt(291.76,1.99),pt(292.06,2.29),.024,0x357266);
 B.beam(pt(292.11,2.29),pt(292.11,1.87),.023,metal);
 B.orb(...pt(292.11,1.985),.125,.165,.125,0x3a4039);
 B.beam(pt(292.11,1.86),pt(292.11,1.92),.171,0x535548);
 B.beam(pt(292.11,1.19),pt(292.11,1.86),.009,brass);
 B.beam(pt(292.09,0),pt(292.09,.81),.188,metal);
 B.beam(pt(292.09,.8),pt(292.09,.86),.212,0x807b61);

 const paths=[161.41,156.13].map(z=>[
   [0,293.38,165.46,-half],[5,289.79,165.46,-half],[6,289.79,165.46,Math.PI],
   [14,289.79,z,Math.PI],[15,289.79,z,half],[16.5,290.965,z,half],
   [17.65,291.32,z,half],[20.7,293.38,z,half],[21.8,293.38,z,0],
   [31,293.38,165.46,0],[33,293.38,165.46,-half]
 ]);
 function state(t){
   return paths.map((keys,j)=>{
     const a=(t+12*j)%33,p=route(keys,a);
     return {...p,a,slide:a<=5?1-ss(Math.abs(p.x-291.49),.72,1.65):0,
       swing:ss(a,16.5,17.66)*(1-ss(a,20,22)),
       push:ss(a,15.95,16.56)*(1-ss(a,17.12,17.74))};
   });
 }
 function update(t){
   const tracks=state(t);
   for(const {i,s,pivot,edge} of leaves){
     if(!i)pivot.position.z=edge+s*.65*Math.max(tracks[0].slide,tracks[1].slide);
     else pivot.rotation.y=s===(i===1?1:-1)?-1.515*s*tracks[i-1].swing:0;
   }
   actor.begin();
   tracks.forEach((p,j)=>actor.draw(j?7:2,new T.Vector3(p.x,floor,p.z),p.heading,p.walk,p.dist,
     {matrix,level,period:18,suit:j?0:2,push:p.push,pushSide:j?-1:1}));
   actor.end();
 }
 update(0);
 return {update,state,leaves};
}
