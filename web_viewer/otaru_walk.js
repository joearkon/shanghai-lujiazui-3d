// Keyframes [second, lateral, outward, facing]. Turn in place between
// straight walks. The integral of the speed supplies a forward gait phase
// on both legs, including the journey back.
export function route(keys,t){
 let travelled=0;
 for(let j=1;j<keys.length;j++){
   const [start,x,z,h]=keys[j-1],[end,u,v,k]=keys[j],dx=u-x,dz=v-z,L=Math.hypot(dx,dz);
   if(t>end){travelled+=L;continue}
   const q=Math.max(0,(t-start)/(end-start)),e=.14;
   const r=(q<e?q*q/(2*e):q>1-e?1-e-(1-q)**2/(2*e):q-e/2)/(1-e);
   const heading=h+Math.atan2(Math.sin(k-h),Math.cos(k-h))*q*q*(3-2*q);
   return {x:x+r*dx,z:z+r*dz,heading,walk:L?Math.min(1,q/e,(1-q)/e):0,dist:travelled+L*r};
 }
}
