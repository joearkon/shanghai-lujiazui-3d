import * as T from 'three';
// Plaza-facing clock and the back / side of a vertical traffic signal.
export function stationClock(root,B,base){
 const dial=new T.Group();dial.position.set(292.32,base+9.45,161);dial.rotation.y=Math.PI/2;root.add(dial);
 const metal=new T.MeshStandardMaterial({color:0x475258,roughness:.42});
 const brass=new T.MeshStandardMaterial({color:0xb4ada0,roughness:.36});
 const black=new T.MeshBasicMaterial({color:0x1a2734});
 function wheel(r,h,z,mat){
   const m=new T.Mesh(new T.CylinderGeometry(r,r,h,96),mat);
   m.rotation.x=Math.PI/2;m.position.z=z;dial.add(m);return m;
 }
 wheel(1.014,.21,-.123,metal);wheel(.922,.12,.024,metal);
 for(const [r,t,z,m] of [[1,.019,-.018,brass],[.891,.034,.088,metal],[.767,.024,.093,brass],[.721,.027,.118,metal]]){
   const rim=new T.Mesh(new T.TorusGeometry(r,t,8,96),m);
   rim.position.z=z;dial.add(rim);
 }
 const c=document.createElement('canvas');c.width=c.height=768;
 const g=c.getContext('2d');g.translate(384,384);
 const tint=g.createRadialGradient(0,20,20,0,-10,384);
 tint.addColorStop(0,'#fbf6e3');tint.addColorStop(.82,'#efeee0');tint.addColorStop(1,'#9faeaf');
 g.fillStyle=tint;g.fillRect(-384,-384,768,768);
 g.font='bold 95px Arial';g.fillStyle='#182430';g.textAlign='center';g.textBaseline='middle';
 for(let i=0;i<60;i++){
   const a=i*Math.PI/30,major=i%5===0;
   if(major)g.fillText(String(i/5||12),271*Math.sin(a),-271*Math.cos(a)+3);
   g.save();g.rotate(a);g.fillRect(major?-6:-3,-353,major?12:6,major?25:12);g.restore();
 }
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
 const face=new T.Mesh(new T.CircleGeometry(.719,96),new T.MeshBasicMaterial({map:tx,color:0xd9e2ea}));
 face.position.z=.124;dial.add(face);
 const hands=[.378,.562].map((r,i)=>{
   const path=new T.Shape(),w=i?.019:.031;
   path.moveTo(0,r);path.lineTo(w,r-.048);path.lineTo(w,-.052);path.lineTo(-w,-.052);path.lineTo(-w,r-.048);
   const m=new T.Mesh(new T.ShapeGeometry(path),black);m.position.z=.142+i*.015;dial.add(m);return m;
 });
 wheel(.042,.01,.169,black);wheel(.016,.01,.175,brass);
 for(let i=-7;i<=7;i++){
   const a=i*.09;
   B.orb(292.24,base+9.45+1.022*Math.cos(a),161+1.019*Math.sin(a),.136,.027+.018*Math.cos(a*2),.091,0xe7edf5);
 }
 return ()=>{
   const m=Date.now()/60000+540;
   hands.forEach((o,i)=>{const period=i?60:720;o.rotation.z=-2*Math.PI*(m%period)/period;});
 };
}
export function plazaSignal(root,B,ground,panel){
 const x=300.01,z=165.23,y=ground(x,z),grey=0x829196,dark=0x394752;
 const p=(v,h,u=0)=>[x+u,y+h,z+v],lights=[];
 const rod=(v,h,V,H,r,k=grey)=>B.beam(p(v,h),p(V,H),r,k);
 rod(0,-.12,0,6.71,.078);rod(0,.03,0,.38,.13,dark);
 for(const h of [.34,1.9,2.77,3.41,4.62,5.57,6.1])rod(0,h,0,h+.046,.088,dark);
 for(const [a,b] of [[6.39,6.1],[5.55,6.13],[5.26,5.38],[3.34,3.34],[2.75,2.75]])rod(0,a,a>4?.89:.598,b,.028);
 rod(.88,5.28,.88,6.32,.033);rod(.6,2.74,.6,3.39,.031);
 B.box(...p(0,4.11,.12),.117,.28,.154,0xa1abb0);
 B.beam(p(.075,1.67,.058),p(.075,5.65,.058),.011,dark);
 panel(root,x+.103,y+1.216,z,.267,1.344,(c,w,h)=>{
   c.fillStyle='#ffc740';c.fillRect(0,0,w,h);c.fillStyle='#322e27';c.textAlign='center';
   const msg=[...'信号を守りましょう'];
   c.font='bold '+h*.101+'px sans-serif';msg.forEach((a,j)=>c.fillText(a,w*.5,h*(j+.965)/9.18));
 },Math.PI/2);
 for(const ped of [false,true]){
   const holder=new T.Group();root.add(holder);
   holder.position.set(...p(ped?.636:.96,ped?3.05:5.85));
   holder.rotation.y=ped?1.072:.294;
   const material=new T.MeshStandardMaterial({color:grey}),shade=new T.MeshStandardMaterial({color:dark,side:T.DoubleSide});
   const W=ped?.322:.358,H=ped?.651:1.26;
   const shell=new T.Mesh(new T.BoxGeometry(W,H,.173),material);holder.add(shell);
   B.orb(...p(ped?.636:.96,(ped?3.05:5.85)+H/2),.214,.063,.151,0xe4edf7);
   for(let i=0;i<(ped?2:3);i++){
     const h=ped?.148-.294*i:.385-.385*i;
     const hood=new T.Mesh(new T.CylinderGeometry(.158,.154,.216,24,1,true,Math.PI/2,Math.PI),shade);
     hood.rotation.x=Math.PI/2;hood.position.set(0,h,.179);holder.add(hood);
     const m=new T.MeshBasicMaterial({color:0x263037});
     if(ped){
       const c=document.createElement('canvas');c.width=c.height=96;
       const a=c.getContext('2d');a.fillStyle='#091719';a.fillRect(0,0,96,96);
       a.fillStyle='white';a.beginPath();a.arc(48,16,7,0,7);a.fill();
       a.strokeStyle='white';a.lineCap='round';
       for(const [x1,y1,x2,y2,w] of [[48,29,48,53,15],[43,53,i?28:43,81,7],[53,53,i?68:53,81,7],[39,30,i?27:36,50,6],[56,30,i?68:59,47,6]]){
         a.lineWidth=w;a.beginPath();a.moveTo(x1,y1);a.lineTo(x2,y2);a.stroke();
       }
       m.map=new T.CanvasTexture(c);m.map.colorSpace=T.SRGBColorSpace;
     }
     const lamp=new T.Mesh(ped?new T.PlaneGeometry(.245,.248):new T.CircleGeometry(.124,32),m);
     lamp.position.set(0,h,.091);holder.add(lamp);
     lights.push({m,ped,i});
   }
 }
 return t=>{
    const u=T.MathUtils.euclideanModulo(t+12,17);
    // The lead vehicle pauses at the taxi stand between seconds 22 and 28.
    const stop=u>=5&&u<11;
    for(const {m,ped,i} of lights){
      const on=i===(ped?Number(stop&&u<10):stop?0:u>=3&&u<5?1:2);
      m.color.setHex(on?(i===0?0xff332b:!ped&&i===1?0xffb421:0x30ffd0):0x24303a).multiplyScalar(on?1.74:1);
    }
 };
}
