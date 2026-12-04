// Station throat fittings in the same metric frame as the rail splines.
const steel=0x687075,rust=0x865b44,snow=0xd9e6f4,dark=0x39414b;
export function gantry(B,lo,hi,h,z,lamps){
 const {box,beam,orb}=B;
 const ix=Math.round((z-21)/37);
 for(const [x,d] of [[lo,1],[hi,-1]]){
   const p=(u,y,v=0)=>[x+d*u,h+y,z+v];
   box(...p(0,.30),.63,.76,.67,0x8a877f);
   box(...p(0,.687),.51,.055,.559,rust);
   for(const a of [-1,1])for(const b of [-1,1])beam(p(.19*a,.71,b*.2),p(.19*a,.764,b*.2),.032,dark);
   for(const y of [1.87,3.11,5.65,6.97,7.61])beam(p(0,y),p(0,y+.076),.166,y>6?rust:steel);
   beam(p(0,5.62),p(1.71,6.91),.054,steel);
   box(...p(.01,7.24,.112),.328,.872,.069,steel);
   for(const y of [6.96,7.57])for(const u of [-.094,.094])orb(...p(u,y,.154),.026,.026,.023,rust);
   box(...p(0,2.62,-.142),.224,.365,.022,0xe3dbc0);
   box(...p(0,2.749,-.155),.224,.082,.009,0x3d5460);
   for(let j=0;j<11;j++)beam(p(0,3.42+.28*j),p((j%2-.5)*.53,3.42+.28*j),.012,steel);
   // Utility lights only on the approaches; keep the platform lamps dominant.
   if((z<156||z>313)&&((ix+(d>0?0:2))%3===0)){
     beam(p(0,5.21),p(.89,5.46),.035,steel);
     box(...p(.94,5.452),.483,.147,.235,dark);
     orb(...p(.946,5.543),.241,.059,.128,snow);
     lamps.push([...p(.957,5.358),16,ix%3===0,.71]);
   }
 }
 // A second chord gives the old lattice depth at oblique angles.
 beam([lo,h+7.59,z+.399],[hi,h+7.59,z+.399],.051,steel);
 for(let x=lo;x<hi;x+=2){
   const b=Math.min(hi,x+2),seed=Math.sin(z+17.1*x);
   beam([x,h+6.918,z],[b,h+7.59,z+.4],.031,steel);
   beam([x,h+7.631,z],[x,h+7.59,z+.4],.036,steel);
   box(x,h+6.975,z-.033,.223,.182,.074,seed>.16?steel:rust);
   if(seed>-.51)beam([x,h+7.696,z],[x+(b-x)*(.64+.34*seed),h+7.699,z],.042,snow);
 }
}
export function serviceFront(B,L,board,p,base,roof,id,lamps){
 const {beam,orb}=B;
 const slots=Math.floor(L/12);
 for(let j=0;j<slots;j++){
   const t=L*(j+.48)/slots;
   beam(p(t,base+.12,.122),p(t,roof+.054,.122),.073,steel);
   for(let y=base+1;y<roof;y+=1.75)board(t,y,.124,.226,.065,.194,rust);
   if((id+j)%2===1){
     board(t+.42,base+2.57,.191,.361,.145,.392,dark);
     lamps.push([...p(t+.42,base+2.474,.294),8,!!(j%2),.62]);
   }
   if(id===259328241||j%2)continue;
   const r=roof+.445;
   board(t,r+.169,-1.82,2.37,.336,1.18,steel);
   board(t,r+.57,-1.82,2.24,.654,1.127,0x95a0a2);
   for(let k=0;k<6;k++)board(t,r+.342+k*.085,-1.241,2.13,.036,.044,dark);
   board(t,r+.937,-1.82,2.324,.137,1.2,snow);
   beam(p(t+1,r+.353,-1.81),p(t+3.19,r+.353,-1.81),.152,steel);
   beam(p(t+3.19,r,-1.81),p(t+3.19,r+1.251,-1.81),.186,steel);
   orb(...p(t+3.19,r+1.29,-1.81),.259,.11,.26,snow);
 }
}
// Concrete cable troughs, ploughed shoulders and relay groups. Only
// use unoccupied strips outside the outermost track and island platforms.
export function trackside(B,edge,bed,tracks,lamps){
 const {box,beam,orb}=B;
 // Short switch-drive cases and granular snow shoulders in the wider
 // gaps. Check clearance at both ends as well as the middle of a turnout.
 for(let z=80;z<483;z+=13){
   const row=tracks(z),space=[...tracks(z-3),...row,...tracks(z+3)];
   for(let j=1;j<row.length;j++){
     const x=(row[j]+row[j-1])*.5,h=bed(z),n=Math.sin(z*11+j*21.73);
     if((z<369&&x>239)||space.some(u=>Math.abs(u-x)<2.12)||x>edge(z,1)-3||Math.abs(((z-21+18)%37)-18)<4)continue;
     if(n<-.712){
       box(x,h+.155,z,.512,.307,1.155,steel);
       box(x,h+.34,z,.562,.083,1.18,snow);
       box(x,h+.326,z+.855,.12,.625,.109,dark);
       box(x,h+.676,z+.855,.224,.085,.167,0xe9ab32);
       for(const s of [-1,1])beam([x,h+.059,z+.22*s],[row[j]-.63,h+.061,z+.22*s],.024,rust);
     }else if(n>.17)orb(x,h+.01,z,.49,.25*n,2.79*n,snow);
   }
 }
 for(const sign of [-1,1])for(let z=-320;z<=596;z+=4){
   if(Math.abs(z)<9||(z>84&&z<368))continue;
   const at=v=>edge(v,sign)-sign*1.09,x=at(z),h=bed(z);
   if(Math.abs(at(z+2)-at(z-2))>2||tracks(z).some(u=>Math.abs(u-x)<2.28))continue;
   const yaw=Math.atan2(at(z+2)-at(z-2),4),seed=Math.sin(z*1.89+sign);
   box(x,h+.086,z,.42,.245,3.96/Math.cos(yaw),0x737776,yaw);
   if(seed>-.69)orb(x,h+.19,z,.29,.114+seed*.066,2.18,snow,yaw);
   if((z+(sign>0?28:0))%84||Math.abs(((z-21+18+3700)%37)-18)<5)continue;
   box(x,h+.82,z,.648,1.3,1.83,0x929a95);
   box(x,h+1.516,z,.717,.129,1.91,snow);
   for(let j=0;j<5;j++)box(x-sign*.325,h+.588+.069*j,z,.021,.024,1.633,dark);
   beam([x,h,z-1.8],[x,h+3.91,z-1.8],.046,steel);
   box(x,h+3.914,z-1.8,.298,.164,.282,dark);
   lamps.push([x-sign*.12,h+3.812,z-1.8,9,0,.55]);
 }
}
