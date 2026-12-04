import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=71';
import {route} from './otaru_walk.js?v=58';
// OSM ways 38939655 and 657008018 between the forecourt and the first side street.
const lane=(x,s)=>s<0?153.16-.03464*Math.max(x-377.25,0):
  164.89+.0812*Math.max(377.41-x,0)-.0162*Math.max(x-377.41,0);
export function avenue(root,B,ground,lamps,trees,parked,panel){
 const {box,beam,orb}=B,steel=0x425359,snow=0xe3ebf6;
 for(const s of [-1,1]){
   for(const x of [367,381,396,408]){
     const z=lane(x,s)+s*5.47;
     trees.push([x,z,5.32+.63*Math.cos(x+s)]);
     const h=ground(x,z);
     for(const k of [-1,1]){
       box(x,h+.015,z+k*.68,2.4,.228,.112,0x7c7872);
       box(x+k*1.16,h+.015,z,.091,.228,1.29,0x7c7872);
     }
     for(let j=-3;j<=3;j++)orb(x+j*.298,h+.078,z,.43,.141+.03*Math.sin(x+j),.662,snow);
   }
   for(const x of [373,401]){
     const z=lane(x,s)+s*4.22,h=ground(x,z),tip=z-.75*s;
     beam([x,h-.2,z],[x,h+6.3,z],.079,steel);
     beam([x,h,z],[x,h+.8,z],.12,steel);
     beam([x,h+6.29,z],[x,h+6.41,tip],.053,steel);
     orb(x,h+6.386,tip,.17,.103,.355,steel);
     orb(x,h+6.46,tip,.18,.079,.342,snow);
     lamps.push([x,h+6.264,tip,16,s===1&&x===401,.93]);
     beam([x,h+4.9,z],[x,h+4.9,z+s*.75],.026,steel);
     panel(root,x,h+4.225,z+s*.394,.579,1.31,(c,w,H)=>{
       c.fillStyle=s>0?'#254f68':'#852f3a';c.fillRect(0,0,w,H);
       c.textAlign='center';c.fillStyle='#f9e6b4';c.font='bold '+.52*w+'px serif';
       ['❄','小','樽'].forEach((a,j)=>c.fillText(a,w*.5,H*(.23+.24*j)));
       c.font='bold '+.154*w+'px sans-serif';c.fillText('OTARU',w*.5,H*.88);
     },Math.PI/2).name='Shop sign';
   }
   for(let x=363;x<410;x+=1.34){
     const z=lane(x,s)+3.48*s,h=ground(x,z);
     box(x,h-.01,z,1.35,.236,.174,0x928e85,Math.atan(lane(x,s)-lane(x+1,s)));
     if(Math.sin(x*.19+s)>.03)orb(x,h+.065,z,.91,.188+.09*Math.cos(x+z),.303,snow);
   }
 }
 // Low planted islands leave the clock sightline open.
 for(const x of [372,391,405]){
   const z=(lane(x,1)+lane(x,-1))*.5;
   for(let j=-3;j<=3;j++){
     const X=x+j*1.04,Z=z-j*.028,h=ground(X,Z);
     box(X,h+.02,Z,1.033,.284,1.36,0x848079,.027);
     orb(X,h+.147,Z,.77,.152,.703,snow);
     for(const k of [-1,1]){
       const b=X+k*.22,t=.173+.109*Math.sin(X*3);
       orb(b,h+.22+t,Z,.398,t+.09,.465,0x34473d);
       orb(b,h+.294+t*1.68,Z,.379,.108,.451,snow);
     }
   }
 }
 for(const [x,s,k,body] of [[373,1,0xbdbbae,'van'],[403,1,0x314457,'estate'],[384,-1,0x973f39,'kei'],[368,-1,0xdcdcd6,'saloon']])
   parked.push([x,lane(x,s)+s*2.17,k,body,s>0?Math.PI+.023:.026]);
 const people=pedestrians(root),matrix=new T.Matrix4();
 const paths=[[0,1,7.22,1],[1,1,7.97,1],[2,1,9.1,18],[7,-1,7.3,11],[5,-1,8.42,39],[4,-1,9.21,39]].map(([id,s,d,phase])=>{
   const k=(t,x,a)=>[t,x,lane(x,s)+s*d,Math.PI*a+.031];
   return {id,phase,keys:[k(0,368,.5),k(32,405,.5),k(35,405,-.5),k(67,368,-.5),k(70,368,.5)]};
 });
 return t=>{
   people.begin();
   for(const {id,phase,keys} of paths){
     const p=route(keys,(t+phase)%70),v=new T.Vector3(p.x,ground(p.x,p.z)+.03,p.z);
     people.draw(id,v,p.heading,p.walk,p.dist,{period:74,level:ground,matrix,suit:id===2?1:0});
   }
   people.end();
 };
}
export const avenueWalk=`
 if(streetP.x>359.&&streetP.x<416.&&streetP.z>138.&&streetP.z<179.){
    vec2 p=streetP.xz;
    float a=153.16-.03464*max(p.x-377.25,0.);
    float b=164.89+.0812*max(377.41-p.x,0.)-.0162*max(p.x-377.41,0.);
    float w=min(abs(p.y-a),abs(p.y-b));
    float verge=max(a-p.y,p.y-b);
    float patchiness=.51*flakes(p*vec2(.65,4.2))+.29*flakes(p*6.)+.20*flakes(p*29.);
    float ends=smoothstep(359.,362.,p.x)*(1.-smoothstep(410.,416.,p.x));
    float road=ends*(1.-smoothstep(3.,3.42,w+.13*patchiness));
    float ice=smoothstep(.37,.78,patchiness+.037*w-.124*exp(-5.*abs(w-.86)));
    float paint=1.-smoothstep(.042,.078,abs(w-2.9));
    vec3 wet=mix(vec3(.103,.121,.14),vec3(.63,.65,.69),ice*.46+.43*paint);
    diffuseColor.rgb=mix(diffuseColor.rgb,wet,road);
    roughnessFactor=mix(roughnessFactor,.32+.41*ice,road);
    float walk=ends*(1.-smoothstep(1.,2.77,abs(verge-8.12)+patchiness-.5));
    vec2 grid=p*vec2(1.35,2.43);grid.x+=.5*mod(floor(grid.y),2.);
    float grout=smoothstep(.46,.5,max(abs(fract(grid.x)-.5),abs(fract(grid.y)-.5)));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.23,.206,.18)*(.9+.29*patchiness-.31*grout),walk*.68);
 }
`;
