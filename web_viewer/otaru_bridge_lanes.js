import * as T from 'three';

// The west abutment separates two offset lanes. Work in the local slope frame.
export function bridgeLanes({wires,data,root,B,panel,ground,edge,distance,lamps}){
 const {box,beam,orb,clod}=B,S=T.MathUtils.smoothstep,steel=0x51676a,snow=0xe7eff7;
 const north=data.lanes.find(a=>a[0]===565041429),south=data.lanes.find(a=>a[0]===151608236);
 const points=[...north[2].slice(0,2),...south[2]];
 const half=[north[1]/2,south[1]/2];
 function lane(v){
   const i=v<0?0:v<points[3][1]?2:3;
   const [a,b]=points[i],[c,d]=points[i+1];
   return a+(v-b)*(c-a)/(d-b);
 }
 const at=(u,v,y=0)=>[u,ground(u,v)+y,v];
 let seed=351;
 const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
 const parked=[-44,-34,39].map((v,i)=>[lane(v)+half[+(v>0)]+1.68,v,
   [0xa3c0d2,0x883635,0xe1daca][i],['estate','kei','van'][i],v<0?1.614:1.88]);
 const vertices=[],colors=[],indices=[],col=new T.Color(),dirt=new T.Color(0x908b83);
 for(const side of [-1,1]){
   const w=half[+(side>0)],end=side<0?55:82;
   // Cut the bank away at doors, parked cars and the return to the main road.
   for(const bank of [-1,1])for(let i=0;i<=4*(end-5);i++){
     const d=5+i*.25,v=d*side,u=lane(v)+bank*(w+.42);
     const cuts=bank>0?(side<0?[33,44]:[39]):(side<0?[11,24,37,48]:[9,18,29,51,67]);
     const gap=Math.min(...cuts.map(t=>Math.abs(d-t)));
     const scale=S(d,5,8)*S(end-d,0,3)*S(gap,bank>0?3.8:.69,bank>0?5.75:1.83)*S(distance(u,v),.17,1.36);
     const height=(.46+.15*Math.sin(v*.36)+.079*Math.cos(v*1.211)+rand()*.063)*scale;
     const span=.46+.086*Math.cos(v*.72)+rand()*.035;
     for(let j=0;j<=8;j++){
       const t=j*.25-1,x=u+bank*(t*span+.043*Math.sin(v*1.49));
       const n=vertices.length/3;
       vertices.push(...at(x,v,Math.pow(1-t*t,1.42)*height-.09+.028*rand()));
       col.setHex(snow).lerp(dirt,.43*S(-t,.55,1));colors.push(col.r,col.g,col.b);
       if(i&&j)indices.push(n-10,n-9,n-1,n-9,n,n-1);
     }
     if(scale>.7&&rand()<.23)clod(...at(u-bank*span,v),.133,.088,.178,0xcdd0cf,rand()*6);
   }
   // Rail-side maintenance fence; leave the bridge and the tracks clear.
   let prev;
   for(let d=8;d<end;d+=2.55){
     const v=d*side,u=edge(v,-1)-2.07;
     const P=h=>at(u,v,h);
     beam(P(-.22),P(1.29),.046,steel);orb(...P(1.31),.058,.045,.059,snow);
     if(prev){
       for(const h of [.23,.69,1.23])beam(prev(h),P(h),h>1?.027:.013,steel);
       beam(prev(1.25),P(1.25),.021,snow);
       if(d<11||d>end-2.8)beam(prev(.16),P(1.2),.021,steel);
     }
     prev=P;
   }
   // Utility line on the public side of the belt of trees.
   prev=null;
   for(const d of side<0?[14,30,51]:[11,31,59,78]){
     const v=side*d,u=lane(v)+w+.95,y=ground(u,v);
     beam([u,y-.53,v],[u,y+6.16,v],.084,0x6c706e);
     for(const h of [4.37,4.91,5.83])beam([u,y+h,v],[u,y+h+.065,v],.096,steel);
     box(u,y+5.92,v,.88,.079,.081,steel);
     const tip=[u,y+6.03,v];
     for(const off of [-.362,.362]){
       beam([u+off,y+5.94,v],[u+off,y+6.05,v],.05,snow);
       if(!prev)continue;
       wires.span([prev[0]+off,prev[1],prev[2]],[tip[0]+off,tip[1],tip[2]],.435,.012);
     }
     prev=tip;
     beam([u,y+4.79,v],[u-.68,y+5.04,v],.038,steel);
     box(u-.81,y+5.04,v,.51,.094,.215,steel);
     orb(u-.81,y+5.106,v,.287,.077,.134,snow);
     box(u-.84,y+4.982,v,.407,.042,.176,0xf4eed2);
     lamps.push([u-.84,y+4.948,v,14,d===14||d===59||d===51]);
   }
   for(const d of [6.9,22,48,64]){
     if(d>=end)continue;
     const v=d*side,x=lane(v)+w+.14;
     for(let j=0;j<7;j++)beam(at(x,v,j*.284-.15),at(x,v,(j+1)*.284-.15),.029,j%2?snow:0xcf4739);
   }
 }
 // Bare crowns and low thickets on the vegetated bank visible in GSI imagery.
 const patches=[];
 function tree(x,v,H){
   const bark=rand()<.35?0x786962:0x533d3a;
   const grow=(a,angle,len,spread,r,n)=>{
     const b=[a[0]+Math.cos(angle)*spread,a[1]+len,a[2]+Math.sin(angle)*spread];
     if(b[0]>edge(b[2],-1)-1.2||b[0]<lane(b[2])+half[+(b[2]>0)]+1.57||distance(b[0],b[2])<1.42)return;
     beam(a,b,r,n?bark:0x614246);
     if(n>0&&spread>len*.42&&rand()>.24)
       beam([a[0],a[1]+r*.93,a[2]],[b[0],b[1]+r,b[2]],r*.69,snow);
     if(!n){
       for(const k of [-1,1]){
         const start=b.map((x,i)=>x+(a[i]-x)*(k<0?.31:0));
         const t=angle+.68*k,end=[start[0]+.33*Math.cos(t),start[1]+.18+.23*rand(),start[2]+.33*Math.sin(t)];
         if(end[0]<edge(end[2],-1)-1.17)beam(start,end,r*.44,0x73504b);
       }
       return;
     }
     const stem=n===4;
     for(let j=0;j<(stem?6:n===3?3:2);j++){
       const t=j===0?1:.46+.53*rand();
       const axis=angle+(stem?j*2.40:(j%2?1:-1)*(.33+rand()*.74));
       const next=len*(.48+.44*rand());
       grow(a.map((q,i)=>q+t*(b[i]-q)),axis,next,next*(.35+rand()*1.02),r*(stem?.49:.66),n-1);
     }
   };
   grow(at(x,v,-.15),rand()*6.28,H*.42,H*.029,H*.019,4);
   patches.push([x,v,H*.44]);
 }
 for(const side of [-1,1])for(let d=10;d<84;d+=2+rand()*3.7){
   const v=d*side,w=half[+(side>0)];
   const a=lane(v)+w+3.36,b=edge(v,-1)-2.8;
   if(a>b)continue;
   const x=a+(b-a)*rand();
   tree(x,v,3.65+4.1*rand());
   if(b-a>3.7&&rand()<.62)tree(x>=(a+b)/2?a:b,v+.8,3.6+2.3*rand());
   for(let j=0;j<4;j++){
     const u=a+(b-a)*rand(),z=v+rand()*2.1;
     patches.push([u,z,1.14]);
     // Low irregular drifts feather into the grade beneath stems.
     const H=.24+.37*rand(),R=Math.min(.91+rand()*.84,u-lane(z)-w-2.52),D=.96+.86*rand();
     for(let i=-5;i<=5;i++)for(let j=-4;j<=4;j++){
       const a=i/5,b=j/4,r=Math.max(0,1-a*a-b*b);
       const n=vertices.length/3;
       vertices.push(...at(u+R*a,z+D*b+.16*Math.cos(a*4+u),H*r*r*(.91+.14*rand())-.076));
       col.setHex(snow).multiplyScalar(.84+.16*r);colors.push(col.r,col.g,col.b);
       if(i> -5&&j> -4)indices.push(n-10,n-1,n-9,n-9,n-1,n);
     }
     for(let k=0;k<8;k++){
       const t=rand()*6.28,dx=Math.cos(t),dz=Math.sin(t),h=.38+rand()*.66;
       const tip=at(u+.57*dx,z+.58*dz,h);
       beam(at(u+.11*dx,z+.11*dz),tip,.015,0x76524b);
       beam(tip,[tip[0]+.14*dz,tip[1]+.17,tip[2]-.18*dx],.011,0x674439);
     }
   }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(indices);g.computeVertexNormals();
 const drifts=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide}));
 drifts.name='Snow verge';drifts.castShadow=drifts.receiveShadow=true;root.add(drifts);

 const x=edge(-9.2,-1)-2.15;
 panel(root,x,ground(x,-9.2)+.85,-9.2,1.06,.458,(c,W,H)=>{
   c.fillStyle='#eae4cf';c.fillRect(0,0,W,H);c.textAlign='center';c.fillStyle='#a52f22';
   c.font='bold '+H*.48+'px sans-serif';c.fillText('立入禁止',W*.5,H*.54);
   c.fillStyle='#3d4948';c.font='bold '+H*.23+'px sans-serif';c.fillText('線路内に入らないで',W*.5,H*.875);
 },-1.72);
 function walkers(t,visitors,matrix){
   for(const side of [-1,1]){
     const Tm=(t+(side>0?12:29))%68;
     const r=S(Tm,1,29)-S(Tm,35,63),v=side*(7.9+r*22.5),u=lane(v)+ (side>0?1.91:-1.18);
     const turn=Math.PI*((side<0?1:0)+S(Tm,31,33)+S(Tm,65,67));
     const walk=Math.min(1,Math.min(r,1-r)*17);
     visitors.draw(side<0?2:6,new T.Vector3(...at(u,v,.026)),Math.atan((lane(v+.1)-lane(v))/.1)+turn,walk,r*22.5,{matrix,level:ground,period:45});
   }
 }
 return {parked,patches,walkers,points:{value:points.map(p=>new T.Vector2(...p))},half:{value:new T.Vector2(...half)}};
}

// The lane, curb opening and main street are separate meshes. Sharing the same
// metre-space coordinates across all three avoids an abrupt UV seam.
export function laneSurface(shader,site,onBuildings){
 shader.uniforms.bridgeLine=site.points;shader.uniforms.bridgeWidth=site.half;
 shader.fragmentShader='uniform vec2 bridgeLine[5],bridgeWidth;\n'+
 shader.fragmentShader.replace('#include <metalnessmap_fragment>',`
   if(streetP.x>201. && streetP.x<236. && streetP.z> -57. && streetP.z<89. ${onBuildings?'&&abs(streetP.z)<5.63':''}){
     float v=streetP.z,d=abs(v);
     int k=v<0.?0:v<bridgeLine[3].y?2:3;
     vec2 a=bridgeLine[k],dir=bridgeLine[k+1]-a;
     float x=streetP.x-a.x-(v-a.y)*dir.x/dir.y;
     float w=v<0.?bridgeWidth.x:bridgeWidth.y;
     float flare=1.-smoothstep(2.6,7.3,d);
     float bend=flare*flare*(v<0.?1.87:-1.44);
     float offset=x-bend+.091*sin(.34*v)+.048*sin(1.47*v);
     float rut=1.-smoothstep(.057,.39,abs(abs(offset)-.703));
     float secondary=1.-smoothstep(.066,.32,abs(abs(offset+.37)-.716));
     float sand=flakes(vec2(x*5.,v*.62))*.45+flakes(streetP.xz*4.2)*.33+.22*flakes(streetP.xz*33.);
     float gravel=flakes(streetP.xz*79.);
     float streak=flakes(vec2(offset*58.,v*1.3));
     float wet=clamp(.42+1.16*(sand-.48)+rut*(.245+streak*.23)+.204*secondary,0.,1.);
     float rim=abs(x)+(sand-.5)*.65-w-1.68*flare;
     vec3 salted=mix(vec3(.71,.754,.795),vec3(.256,.25,.232),smoothstep(.22,.79,wet));
     salted=mix(salted,vec3(.092,.111,.138),smoothstep(.7,1.,wet))*(.874+.252*gravel);
     salted=mix(salted,vec3(.81,.86,.91)*(.9+.21*sand),smoothstep(-.75,.28,rim));
     // Paired slightly meandering footprints along the residential shoulder.
     float stepN=floor(d/.61),bootX=x-(v>0.?1.91:-1.18)+.11*sin(stepN*3.14159+1.57)+.073*sin(.34*d);
     vec2 boot=vec2(bootX,mod(d,.61)-.31)/vec2(.067,.146);
     float printMask=(1.-smoothstep(.65,1.06,length(boot)))*(1.-smoothstep(.05,.18,length(fwidth(streetP.xz))));
     salted*=1.-printMask*.34*smoothstep(4.,8.,d);
     // Partially thawed utility cover, with a radial collar and raised ribs.
     vec2 cap=vec2(x+.27,d-(v<0.?9.39:14.75));float r=length(cap);
     float lid=1.-smoothstep(.329,.345+fwidth(r),r);
     float grid=cos(cap.x*127.)*cos(cap.y*127.)*(1.-smoothstep(.01,.05,fwidth(r)));
     salted=mix(salted,vec3(.095,.117,.129)*(.81+.16*grid+.51*step(.29,r)),lid*.86);
     float alpha=(1.-smoothstep(.04,.49,rim))*smoothstep(1.07,3.43,d)*(1.-smoothstep(v<0.?50.:79.,v<0.?57.:89.,d));
     diffuseColor.rgb=mix(diffuseColor.rgb,salted,alpha);
     roughnessFactor=mix(roughnessFactor,.88-.55*wet,alpha);
   }
   #include <metalnessmap_fragment>`);
}
