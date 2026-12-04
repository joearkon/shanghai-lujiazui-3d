import * as T from 'three';
import {actorFade,fadeTrip} from './otaru_actor_fade.js?v=51';
import {pedestrians} from './otaru_boarding.js?v=66';
import {route} from './otaru_walk.js?v=58';
const {smoothstep:ss}=T.MathUtils,V=T.Vector3,steel=0x3c484d,snow=0xe4effa;
import {stationGifts} from './otaru_station_gifts.js?v=70';
import {stationGrove} from './otaru_grove.js?v=73';
import {terminal} from './otaru_terminal.js?v=66';
export function stationSquare(root,B,ground,lamps,panel,vehicle,blockers,batch,night){
 const {box,orb,beam}=B,pi=Math.PI;
 const sign=(x,h,z,w,H,str,bg,fg,angle=pi/2)=>{
   const board=panel(root,x,h,z,w,H,(c,W,L)=>{
     c.fillStyle=bg;c.fillRect(0,0,W,L);c.fillStyle=fg;c.font='bold '+L*.66+'px sans-serif';
     c.textAlign='center';c.textBaseline='middle';c.fillText(str,W/2,L*.51,W*.94);
   },angle);
   board.name='Shop sign';
 };
 stationGifts(root,B,ground,lamps,blockers,night);
 // Station wings: winter display windows at shop level below the masonry.
 for(const [x,z,title,bg] of [[287.56,138.62,'ベーカリー    BAKERY','#6b573e'],[284.5,176.5,'珈 琲　　COFFEE','#3f5145'],[284.79,185.38,'観 光 案 内　 i　 OTARU','#225572']]){
   const h=ground(x,z);
   box(x,h+1.59,z,1.35,3.65,7.55,0xc0a57b);
   box(x+.73,h+1.36,z,.1,2.42,7.14,steel);
   for(let i=-2;i<=2;i++){
     const v=z+i*1.397;
     const pane=panel(root,x+.8,h+1.375,v,1.34,2.26,(c,w,H)=>{
       const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#ecd4a4');g.addColorStop(.37,'#795744');g.addColorStop(1,'#1c2428');
       c.fillStyle=g;c.fillRect(0,0,w,H);
       c.fillStyle='#fff9db';c.fillRect(w*.09,H*.09,w*.83,H*.018);
       if(i)for(let j=0;j<3;j++){
         const y=(.39+j*.162)*H;c.fillStyle='#c89057';c.fillRect(0,y,w,H*.021);
         for(let a=0;a<7;a++){
           c.fillStyle=['#a95836','#eac790','#ebd2ab','#658789','#e0ae65'][(a*a+j*3+4+i)%5];
           const dh=H*(.072+.018*Math.cos(a+i));c.fillRect(a*w/7,y-dh,w*.122,dh);
           c.fillStyle='#faf2e3';c.fillRect((a+.2)*w/7,y-H*.04,w*.062,H*.02);
         }
       }
       c.fillStyle='#29414b48';c.fillRect(0,0,w,H);
     },pi/2);pane.name='Shop sign';
   }
   box(x+.84,h+1.35,z,.08,2.33,.066,steel);
   box(x+.93,h+3.326,z,1.37,.192,7.71,0x4a4c50);
   box(x+.94,h+3.481,z,1.39,.148,7.72,snow);
   sign(x+.801,h+2.881,z,7.13,.545,title,bg,'#fff5cf');
   for(const k of [-1,1]){
     box(x+.872,h+1.17,z+.09*k,.077,.45,.02,0xb6ac96);
     lamps.push([x+1.3,h+3.2,z+k*2.39,5,0,.63]);
   }
 }
 sign(292.17,26.66,168.17,1.65,.41,'駅なか  タルシェ  →','#982e35','#fff7e9');
 stationGrove(root,B,ground,lamps,night);
 for(const [x,a,b] of [[296.58,151,156],[296.58,169.5,174],[310.59,157.6,163.34]]){
   for(let z=a;z<b;z+=1.36){
     const v=Math.min(b,z+1.36),y=ground(x,z),h=ground(x,v);
     for(const s of [.51,.87])beam([x,y+s,z],[x,h+s,v],.027,0xbcbcb4);
     beam([x,y,z],[x,y+.92,z],.038,steel);
     orb(x,y+.04,z,.299,.145,.96,snow);
   }
 }
 for(const [x,z] of [[302.5,152],[300.35,175.2],[322,164.47],[292,180],[329,156.3]]){
   const h=ground(x,z);
   beam([x,h,z],[x,h+4.33,z],.054,steel);
   beam([x,h,z],[x,h+.798,z],.12,0x617473);
   orb(x,h+4.26,z,.246,.188,.247,0xffe8b7);
   orb(x,h+4.41,z,.32,.097,.323,steel);orb(x,h+4.47,z,.335,.099,.31,snow);
   lamps.push([x+.12,h+4.23,z+.125,11,z>160?0:1,.93]);
 }
 // Bus island on the south side, sited on the canopy in GSI imagery.
 const hx=317,base=ground(hx,182);
 box(hx,base+3.56,198,3.76,.401,36,steel);
 box(hx,base+3.88,198,3.785,.298,36.03,snow);
 for(let j=0;j<=8;j++){
   const z=180.49+4.352*j,h=ground(hx,z);
   box(hx,(h+base+3.41)*.5,z,.168,base+3.47-h,.185,0xad8058);
   for(const s of [-1,1])beam([hx,base+2.9,z],[hx+s*1.49,base+3.4,z],.034,steel);
   if(j%2===0)lamps.push([hx-.39,base+3.32,z,7,1,.72]);
   for(let i=0;i<4;i++)orb(hx+1.792,h+.008,z+i-.88,.477,.44+.127*Math.sin(z+i*2),1.43,snow);
 }
 for(const x of [315.08,318.92])for(let j=0;j<35;j++){
   box(x,base+3.56,180.5+j,.051,.362,.049,0x617880);
   orb(x,base+3.788,180.52+j,.091,.09+.048*Math.cos(j),.66,snow);
 }
 const bx=315.79,bz=179.04,bh=ground(bx,bz);
 beam([bx,bh,bz],[bx,bh+2.418,bz],.028,steel);
 orb(bx,bh+2.383,bz,.26,.152,.032,0x298862);orb(bx,bh+2.49,bz,.212,.066,.046,snow);
 box(bx,bh+1.786,bz,.494,1.18,.052,0xe2e4e1);
 sign(bx,bh+2.219,bz-.031,.474,.234,'小樽駅前','#19586f','#fffdeb',pi);
 sign(bx,bh+1.3,bz-.031,.473,.193,'JHB','#17467d','#ffffff',pi);
 sign(bx,bh+2.013,bz-.031,.476,.122,'時 刻 表','#b32627','#ffffff',pi);
 for(let j=0;j<14;j++)box(bx,bh+1.474+.032*j,bz-.032,.392,.008,.006,0x686b66);
 for(let j=0;j<4;j++)box(bx+.09*j-.139,bh+1.706,bz-.033,.007,.48,.008,0x576772);
 for(let i=0;i<11;i++)orb(hx-1.65+i*.33,base+4.019,180.13,.425,.106+.05*Math.cos(i*.72),.318,snow);
 box(hx,base+3.43,180,3.78,.745,.232,0xb48054);
 const fascia=panel(root,hx,base+3.444,179.871,3.71,.691,(c,w,h)=>{
   c.scale(w/1072,h/200);c.fillStyle='#eee8d9';c.fillRect(0,0,1072,200);
   c.fillStyle='#137d61';c.font='bold 58px sans-serif';
   c.fillText('小樽',17,72);c.fillText('札幌',179,177);
   for(let i=0;i<5;i++){const x=38+i*45;c.beginPath();c.moveTo(x,115);c.lineTo(x+20,86);c.lineTo(x+60,86);c.lineTo(x+40,115);c.fill()}
   c.font='bold 97px sans-serif';c.fillText('JR北海道バス',331,134,717);
   c.strokeStyle='#ad845e';c.lineWidth=5;c.strokeRect(3,3,1066,194);c.strokeRect(3,3,310,194);
 },pi);fascia.name='Shop sign';
 for(let j=0;j<4;j++){
   sign(hx,base+1.67,180.382+4.352*j,.151,.592,'JR','#137759','#fff',pi);
   box(hx,base+3.344,182.45+4.352*j,.106,.078,1.721,0xfff4e0);
 }
 sign(hx,base+2.22,180.38,.389,.51,'1','#f4f6ee','#275282',pi);
 blockers.push({ring:[[315,180],[319,180],[319,216],[315,216]],top:base+4.1});
 const terminalBus=terminal(root,ground,batch,panel,lamps,blockers,night);
 // Short trails from the shelter and photo spot, clear of the vehicle lanes.
 for(const [x,z,dx,dz,n] of [[316.16,181,.015,.43,37],[317.73,181.6,.024,.44,20],[298.34,171.88,-.023,.43,14],[300.5,173.07,-.21,.39,13],[292.24,173.02,.015,.43,34],[290.73,142,.045,.43,19]]){
   for(let j=0;j<n;j++){
     const u=x+j*dx+.106*(-1)**j+.074*Math.sin(j*.431),v=z+j*dz;
     if(x!==290.73)orb(u,ground(u,v)+.014,v,.056,.016,.127,0x9eafbf,Math.atan2(dx,dz));
     else for(const [d,w,l] of [[-.073,.039,.044],[.047,.049,.072]])
       orb(u+d*.13,ground(u,v+d)+.003,v+d,w,.009,l,0xc2d0de,.13+.12*Math.cos(j));
   }
 }
 // Wheeled overnight bags beside waiting travellers.
 for(const [x,z,col] of [[299.95,158.09,0xaf6250],[300.25,156.41,0x747e86],[317.96,188.52,0x387083]]){
   const h=ground(x,z);
   box(x,h+.358,z,.298,.578,.415,col);
   for(const d of [-1,1]){
     for(const i of [-1,1])orb(x+i*.104,h+.044,z+d*.161,.03,.044,.039,steel);
     box(x+.11,h+.814,z+d*.122,.016,.361,.02,0xb0a390);
   }
   box(x+.11,h+.988,z,.032,.026,.27,steel);
   for(let j=-3;j<=3;j++)box(x+.149,h+.37,z+j*.053,.012,.502,.026,col);
 }
 const cars=[vehicle(root,true,0x233543,'cab'),vehicle(root,false,0xa9c2ca,'estate'),vehicle(root,true,0xfff9ed,'saloon')];
 cars.forEach(c=>actorFade(c));
 const curve=new T.CatmullRomCurve3([[345,167.36],[329,167.79],[313,167.57],[308.62,166.43],[306.32,162],[306.48,158],[308.59,154.54],[313,153.33],[329,153.16],[345,153.09]].map(([x,z])=>new V(x,0,z)));
 const get=q=>{const p=curve.getPointAt(T.MathUtils.clamp(q,0,1));p.y=ground(p.x,p.z);return p;};
 const people=pedestrians(root),matrix=new T.Matrix4(),up=new V(0,1,0);
 // Separate lanes for the two pedestrians beside the stairs.
 function update(t,camera){
   cars.forEach((c,i)=>{
     const u=T.MathUtils.euclideanModulo(t+17*i+12,51);
     const q=.5*(ss(u,0,22)+ss(u,28,50));
     const a=get(q-.015),b=get(q+.015),p=get(q);
     const dir=b.clone().sub(a).normalize(),side=dir.clone().cross(up).normalize();
     side.y=(ground(p.x+side.x*.84,p.z+side.z*.84)-ground(p.x-side.x*.84,p.z-side.z*.84))/1.68;
     const normal=side.clone().cross(dir).normalize();side.crossVectors(dir,normal);
     c.position.copy(p);c.position.y+=.036;
     c.quaternion.setFromRotationMatrix(matrix.makeBasis(dir,normal,side));
     fadeTrip(c,q,1,.075,camera);
     c.userData.brake.color.setRGB(.44+2.8*ss(u,17,21)*(1-ss(u,28,29)),.03,.017);
   });
   people.begin();
   const draw=(i,x,z,angle,step=0,d=0,opts={})=>people.draw(i,new V(x,ground(x,z)+.035,z),angle,step,d,{matrix,level:ground,period:18,...opts});
   for(const [i,x,a,b,phase,suit] of [[2,295.37,146,177,8,1],[6,296.18,156.55,165.81,17,0],[7,290.57,134,148.6,4,0],[4,291,172,189,19,0],[1,316.22,190,201,7,0],[3,301.46,154,167,12,0]]){
     const d=b-a,period=2*d+10;
     const p=route([[0,x,a,0],[d,x,b,0],[d+5,x,b,pi],[2*d+5,x,a,pi],[period,x,a,0]],(t+phase)%period);
     draw(i,x,p.z,p.heading,p.walk,p.dist,{suit});
   }
   const a=(t+3)%21,photo=ss(a,2,3.8)*(1-ss(a,10,12));
   draw(8,298.24,171.72,1.08,0,0,{photo,shooter:false});
   draw(9,300.58,172.97,1.08-pi,0,0,{photo,shooter:true});
   draw(0,300.36,157.82,-1.1);draw(5,300.39,156.91,-.35);
   draw(6,317.66,188.12,-1.57);draw(7,317.74,189.24,-1.16);
   terminalBus.update(t,people,matrix);
   people.end();
 }
 return {cars,terminalBus,update};
}
