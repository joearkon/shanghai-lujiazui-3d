// Dress unoccupied space only. All distances are metres in the bridge frame.
export function courtyards({B,data,g,edge,ground,distance,mid,crossStreet,lamps,blockers}){
 const {box,beam,clod}=B,metal=0x465462,wood=0x795443,white=0xe9f0f8;
 const grid=new Map(),extra=[],key=(x,z)=>Math.floor(x/12)*1000+Math.floor(z/12);
 const mark=(x,z,r)=>{
   const i=key(x,z);if(!grid.has(i))grid.set(i,[]);grid.get(i).push([x,z,r]);
 };
 const free=(x,z,r,service=false)=>{
   if(x<75||x>336||Math.abs(z-mid(x))<5.88+r||
      x>edge(z,-1)-2-r&&x<edge(z,1)+2+r||
      !service&&z>85&&x>edge(z,1)-4|| distance(x,z,r+1)<r+.39)return false;
   const id=key(x,z);
   for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)
     for(const [a,b,d] of grid.get(id+i*1000+j)||[])
       if((a-x)**2+(b-z)**2<(r+d)**2)return false;
   return true;
 };
 for(const [type,x,z] of data.lots)mark(x,z,type==='car'?2.52:type==='fence'?2:1.55);
 for(const [x,z,r] of [...data.gardens,...crossStreet.patches])mark(x,z,Math.max(1.32,r));
 for(const [x,z] of crossStreet.parked)mark(x,z,2.6);
 const lines=[...data.lanes,...data.paths.map(q=>[0,1.44,q])];
 for(const [,w,q] of lines)for(let i=1;i<q.length;i++){
   const [x,z]=q[i-1],dx=q[i][0]-x,dz=q[i][1]-z,n=Math.ceil(Math.hypot(dx,dz));
   for(let j=0;j<=n&&n;j++)mark(x+dx*j/n,z+dz*j/n,w/2+.5);
 }
 let seed=662;
 function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
 const pt=(x,z,h=0)=>[x,ground(x,z)+h,z];
 function track(x,z,u,v,width){
   g.strokeStyle='#acbed2';g.lineWidth=width;g.beginPath();g.moveTo(x,z);g.lineTo(u,v);g.stroke();
   g.strokeStyle='#718096';g.setLineDash([.22,.36]);g.lineWidth=.16;g.stroke();g.setLineDash([]);
 }
 function lamp(x,z,h,band,r){
   beam(pt(x,z,-.35),pt(x,z,h),.055,metal);
   box(...pt(x,z,h),.41,.074,.30,metal);
   box(...pt(x,z,h+.064),.405,.064,.315,white);
   box(...pt(x,z,h-.102),.30,.13,.27,0xffe0b4);
   lamps.push([x,ground(x,z)+h-.125,z+.148,r,band,.56]);
 }
 function tree(x,z,h){
   const y=ground(x,z);
   const p=(u,t,v)=>[x+u,y+t*h,z+v];
   beam(p(0,-.09,0),p(.16,.89,0),.07,wood);
   for(let i=0;i<10;i++){
     const a=i*2.398+x,r=1.02-.051*i,t=.24+i*.054;
     const X=r*Math.cos(a),Z=r*Math.sin(a),q=p(X,t+.135,Z);
     beam(p(.16*t,t,0),q,.036,wood);
     beam(p(.16*t,t+.006,0),[q[0],q[1]+.031,q[2]],.021,white);
     for(const side of [-1,1]){
       const u=X*1.34+Z*side*.31,v=Z*1.34-X*side*.31;
       beam(q,p(u,t+.285,v),.018,wood);
       beam(p(u,t+.285,v),p(u*.74,t+.333,v*1.12),.009,wood);
     }
   }
   clod(...pt(x,z),.82,.32,.71,white,x);
   crossStreet.patches.push([x,z,2.28]);
 }
 // A service walk, snow protection fencing, relay cabinets and coppice on
 // the outside of the retaining walls. Keep the tracks and platforms open.
 for(const side of [-1,1]){
   let prev;
   for(let z=-324;z<268;z+=3){
     const x=edge(z,side)+4.45*side;
     if(!free(x,z,1.27)){prev=null;continue;}
     if(prev)track(...prev,x,z,1.42);
     prev=[x,z];mark(x,z,.82);
     const u=x+2.24*side;
     if(!free(u,z,.74))continue;
     if(z%30===0){
       lamp(u,z,4.35,z%60===0,14);mark(u,z,.88);
       box(...pt(u,z,.14),.42,.52,.42,0x8c8b89);
     }else if(z%21===0){
       box(...pt(u,z,.64),.59,1.83,.91,0x989f9e);
       box(...pt(u,z,1.61),.66,.112,.97,white);
       for(let i=0;i<5;i++)box(...pt(u-.30*side,z,.95+i*.07),.035,.023,.58,metal);
       mark(u,z,.74);crossStreet.patches.push([u,z,1.24]);
     }else if(rand()<.57&&free(u+side,z,1.55)){
       tree(u+side,z,3.4+rand()*3.2);mark(u+side,z,1.61);
     }else if(free(u+side,z,1.99)){
       extra.push(['fence',u+side,z,Math.atan2(2,edge(z+1,side)-edge(z-1,side))]);mark(u+side,z,2);
     }
   }
 }
 // Follow lot boundaries. Align outdoor stores, heating oil tanks and short
 // timber screens to the nearest wall. Leave the centre of each frontage clear.
 for(const [id,,q] of data.plots){
   const [cx,cz]=q[0];if(cx<67||cx>346||Math.abs(cz)>116&&Math.abs(cx-edge(cz,cx<240?-1:1))>50)continue;
   for(let j=0;j<q.length;j++){
     const [x,z]=q[j],[u,v]=q[(j+1)%q.length],L=Math.hypot(u-x,v-z);
     if(L<4)continue;
     const e=(u-x)/L,f=(v-z)/L,a=Math.atan2(f,e);
     for(const side of [-1,1]){
       const t=rand()<.5?.23:.77,U=x+t*(u-x),V=z+t*(v-z);
       if(distance(U-side*f*.42,V+side*e*.42,1)<.3)continue;
       for(const r of [2.42,1.59,.83]){
         const d=r+.63,X=U-d*f*side,Z=V+d*e*side;
         if(!free(X,Z,r))continue;
         mark(X,Z,r+.29);
         const roll=rand(),ang=side>0?a:a+Math.PI;
         if(r>2){
           const type=roll<.27?'car':roll<.56?'store':'fence';
           extra.push([type,X,Z,ang]);
         }else if(r>1){
           if(roll<.32)tree(X,Z,3.82+rand()*1.91);
           else extra.push([roll<.67?'store':'tank',X,Z,ang]);
         }else if(roll<.20){
           lamp(X,Z,2.52,id%3===0,6.5);
         }else if(roll<.53){
           // Stacked winter boxes with a shovel propped against one side.
           const p=(dx,h,dz)=>pt(X+dx*e-dz*f,Z+dx*f+dz*e,h);
           box(...p(0,.22,0),.93,.75,.55,id%2?0x697b7b:0x917253,-a);
           box(...p(0,.60,0),.991,.098,.594,white,-a);
           box(...p(.16,.182,.37*side),.33,.36,.075,0xbb4927,-a);
           beam(p(.16,.30,.355*side),p(.21,1.23,.253*side),.018,wood);
           beam(p(.13,1.23,.253*side),p(.29,1.23,.253*side),.022,metal);
         }else{
           for(const k of [-.37,.03,.33]){
             const h=.33+rand()*.41;
             clod(...pt(X+e*k,Z+f*k,h*.48),.38,h*.64,.33,0x395348,a+k);
             clod(...pt(X+e*k,Z+f*k,h),.34,.139,.29,white,a+k);
           }
         }
         crossStreet.patches.push([X,Z,r+.53]);
         // A worn walk, following the side wall to the front lot corner.
         if(roll<.72)track(U-f*side*.79,V+e*side*.79,(t<.5?u:x)-f*side*.79,(t<.5?v:z)+e*side*.79,.79);
         break;
       }
     }
   }
 }
 // Give the larger open parcels a use. Reserve the whole pad at once,
 // so a line of locally parked cars or a work shed shares a cleared apron.
 for(let z=-206;z<137;z+=7.7)for(let x=91;x<334;x+=6.73){
   const X=x+rand()*2,Z=z+rand()*2;
   if(Math.abs(Z)>74&&Math.min(Math.abs(X-edge(Z,1)),Math.abs(X-edge(Z,-1)))>44)continue;
   if(!free(X,Z,4.35))continue;
   mark(X,Z,4.6);
   const park=rand()<.54,y=ground(X,Z);
   if(park){
     for(const d of [-1.38,1.38]){
       if(d<0||rand()<.63)extra.push(['car',X,Z+d,rand()<.4?Math.PI:0]);
       for(const t of [-.69,.69])track(X-3.17,Z+d+t,X+2.93,Z+d+t,.30);
     }
     extra.push(['fence',X-3,Z,Math.PI*.5]);
   }else{
     // Single-bay garage. Sink the footing into the hill.
     const c=[0x597282,0x91776e,0xaba797][Math.floor(rand()*3)];
     const b=(x,h,z,w,H,d,k)=>box(X+x,y+h,Z+z,w,H,d,k);
     b(0,.75,0,4.29,3.86,5.37,c);b(0,2.72,0,4.54,.17,5.61,metal);
     b(0,2.883,0,4.57,.197,5.64,white);
     for(let j=0;j<5;j++)clod(X-1.77+rand()*3.5,y+2.939,Z+rand()*4-2,.47,.122,.77,white,j);
     const side=Math.sign(-Z);
     b(0,.88,side*2.69,3.32,2.94,.079,metal);
     b(0,.88,side*2.75,3.17,2.84,.085,0xa2a39d);
     for(let h=.05;h<2.24;h+=.152)b(0,h,side*2.802,3.15,.013,.024,0x788088);
     b(0,2.42,side*2.8,3.54,.16,.31,metal);
     b(0,2.53,side*2.8,3.51,.094,.32,white);
     blockers.push({top:y+3.09,ring:[[-2.3,-3],[2.3,-3],[2.3,3],[-2.3,3]].map(([a,b])=>[X+a,Z+b])});
     crossStreet.patches.push([X,Z,4.4]);
   }
   if(rand()<.53)lamp(X+2.83,Z-2.86,3.81,rand()>.56,10.2);
 }
 // Infrequent side-lane lights, spaced away from the brighter main road.
 const posts=lamps.map(p=>[p[0],p[2]]);
 for(const [,w,line] of data.lanes)for(let j=1;j<line.length;j++){
   const [x,z]=line[j-1],u=line[j][0]-x,v=line[j][1]-z,L=Math.hypot(u,v);
   for(let d=3;d<L;d+=7)for(const sign of [1,-1]){
     const k=sign*(w/2+1.07),X=x+(u*d+v*k)/L,Z=z+(v*d-u*k)/L;
     if(Math.abs(Z)>125||Math.abs(Z)<14||!free(X,Z,.44)||
       posts.some(([a,b])=>Math.hypot(X-a,Z-b)<17))continue;
     mark(X,Z,.61);posts.push([X,Z]);lamp(X,Z,4.71,rand()<.34,14.8);
   }
 }
 // Snow-covered garden walls and small copses in the remaining rail gaps.
 for(const side of [-1,1])for(let d=8;d<44;d+=5.31)for(let v=-193;v<115;v+=5.91){
   const z=v+rand()*4,x=edge(z,side)+side*(d+rand()*3);
   if(!free(x,z,2.12))continue;
   mark(x,z,2.24);
   if(rand()<.6)tree(x,z,4.6+rand()*4.4);
   else {
     extra.push(['fence',x,z,Math.atan2(2,edge(z+1,side)-edge(z-1,side))]);
     for(let j=-1;j<2;j++){
       clod(...pt(x+.48,z+j,.31),.45,.55,.67,0x44564b,x);
       clod(...pt(x+.48,z+j,.75),.49,.19,.68,white,x);
     }
   }
 }
 // Use remaining clear patches outside the rail reserve for materials and yards.
 for(const side of [-1,1])for(let v=-312;v<-18;v+=6.31)for(let d=10;d<55;d+=5.92){
   const z=v+rand()*2,x=edge(z,side)+side*d;
   if(!free(x,z,2.36))continue;
   mark(x,z,2.42);const k=rand();
   if(k<.23&&d<26){
     const y=ground(x,z);
     for(let j=0;j<4;j++){
       for(let h=0;h<5;h++)box(x+j*.28-.47,y+.13+h*.165,z,.244,.149,2.52,h%2?0x685345:0x514842);
       box(x+j*.28-.47,y+.905,z,.278,.09,2.6,white);
     }
     for(const q of [-.84,.84])box(x-.06,y+.956,z+q,1.12,.031,.067,metal);
     crossStreet.patches.push([x,z,2.1]);
   }else if(k<.37)extra.push(['store',x,z,Math.PI/2]);
   else if(k<.76)tree(x,z,4.17+rand()*4.4);
   else if(k<.84&&lamps.every(([a,,b])=>Math.hypot(x-a,z-b)>16))lamp(x,z,4.27,k<.8,17);
   else extra.push(['fence',x,z,Math.atan2(2,edge(z+1,side)-edge(z-1,side))]);
 }
 // Service lots visible from the end of the platforms. The same
 // occupancy grid reserves road, footpath, tree and parking clearances.
 for(const s of [-1,1])for(let v=s<0?85:227;v<562;v+=8.11)for(const d of [6.2,13.41,22.29,32.13]){
   const z=v+rand()*3,x=edge(z,s)+s*(d+rand()*1.94);
   if(!free(x,z,2.47,true)||Math.abs(ground(x,z-2)-ground(x,z+2))>.55)continue;
   mark(x,z,2.64);
   const k=rand(),y=ground(x,z),yaw=Math.atan2(2,edge(z+1,s)-edge(z-1,s));
   crossStreet.patches.push([x,z,2.23]);
   if(d<17&&k<.247){
     // Restrained clusters of stored track and stacked ties, on skids.
     for(const dz of [-1.25,1.25])box(x,y+.091,z+dz,1.73,.214,.187,wood);
     for(let j=-2;j<=2;j++)for(let h=0;h<3;h++){
       box(x+j*.259,y+.242+h*.154,z,.21,.13,3.22,h%2?0x604739:0x765647);
       if(h===2)box(x+j*.259,y+.647,z+.064,.218,.091,3.14,white);
     }
     for(const dz of [-.94,.94])box(x,y+.678,z+dz,1.29,.052,.063,metal);
   }else if(k<.313&&lamps.every(([a,,b])=>Math.hypot(x-a,z-b)>18)){
     lamp(x,z,4.35,s>0,14.9);
     box(...pt(x,z+.891,.54),.664,1.26,.446,0x74837c);
     box(...pt(x,z+.891,1.209),.711,.084,.527,white);
   }else if(k<.492&&d>9){
     extra.push(['store',x,z,Math.PI/2]);
     track(x-1.23*s,z,x-1.27*s,z+2.28,.59);
   }else if(k<.68){
     extra.push(['fence',x,z,yaw]);
     B.orb(...pt(x+s*.277,z,.027),.51,.294,1.93,white);
   }else if(k<.89)tree(x,z,3.6+2.83*rand());
   else {
     const tone=rand()>.48?0x304f69:0x7a6f5b;
     box(x,y+.525,z,1.49,1.128,2.113,tone);
     box(x,y+1.099,z,1.54,.132,2.206,white);
     for(const dz of [-.71,.71])box(x,y+.626,z+dz,1.513,1.096,.047,metal);
   }
 }
 return extra;
}
