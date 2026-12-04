import * as T from 'three';

// Coordinates in the plaza's metre grid. All six trees share one draw call.
const V=T.Vector3, PI=Math.PI;
const sites=[[291.7,142],[289.43,179],[298.6,177],[303.7,140.5],[338.1,159.21],[327,160]];
function meshWriter(pos,col,ind){
 const ink=new T.Color(),up=new V(0,1,0);
 function vertex(p,k,g=1){
   pos.push(p.x,p.y,p.z);ink.setHex(k); col.push(ink.r*g,ink.g*g,ink.b*g);
 }
 function band(i,n){
   for(let j=0;j<n;j++){
     const a=i+j,b=i+(j+1)%n;
     ind.push(a,b,b+n,a,b+n,a+n);
   }
 }
 return {vertex,band,up,pos,ind};
}
function grow({vertex,band,up,pos,ind},base,id,rand,orb,street=false){
 const snow=0xe3ecf7;
   const point=(p,angle,r,y)=>p.clone().add(new V(r*Math.cos(angle),y,r*Math.sin(angle)));
   // Parallel transport avoids twisting a nearly vertical twig at a fork.
   function wood(points,radii,k,n=7,icy=false){
     const start=pos.length/3;
     let axis;
     const tone=Array.from({length:n},()=>icy?1:.74+rand()*.44);
     points.forEach((p,i)=>{
       const dir=new V().subVectors(points[Math.min(points.length-1,i+1)],points[Math.max(0,i-1)]).normalize();
       if(!axis)axis=Math.abs(dir.y)>.86?new V(1,0,0):up.clone();
       axis.addScaledVector(dir,-dir.dot(axis)).normalize();
       const b=new V().crossVectors(dir,axis);
       for(let j=0;j<n;j++){
         const a=j*2*PI/n,r=radii[i];
         vertex(p.clone().addScaledVector(axis,r*Math.cos(a)).addScaledVector(b,r*Math.sin(a)),k,tone[j]*(.94+rand()*.12));
       }
       if(i)band(start+(i-1)*n,n);
     });
     const end=pos.length/3-n;
     for(let j=1;j<n-1;j++)ind.push(end,end+j,end+j+1);
   }
   const bark=street?[0x80634e,0x998778,0x665344,0xb6a792][id%4]:[0x685144,0x756155,0x584944][id%3];
   const trunk=[point(base,0,0,.5)];
   const lean=rand()*6.28;
   for(let i=1;i<8;i++)trunk.push(point(trunk.at(-1),lean+1.7*Math.cos(i+id),.022+.072*rand(),.31+.101*rand()));
   if(street)trunk[0].y=-.27;
   wood(trunk,[.106,.076,.072,.064,.058,.044,.032,.025],bark,11);
   // A few silver lenticels, following the trunk taper.
   for(let i=0;i<(street?0:32);i++){
     const j=1+Math.floor(rand()*3),s=rand(),a=rand()*2*PI;
     const p=trunk[j].clone().lerp(trunk[j+1],s),r=.084-.0065*(j+s);
     orb(...point(p,a,r-.004,0).toArray(),.004,.0025,.008+rand()*.015,0x9a8170,-a);
   }
   function limb(p,a,spread,rise,r,depth){
     const q=[p],sway=(rand()-.5)*.86;
     for(let j=0;j<4;j++){
       const bearing=a+sway*j*.38+(rand()-.5)*(street?.96:.63);
       q.push(point(q[j],bearing,spread*(.33-.05*j)*(.81+rand()*.37),rise*((street&&depth===2&&id%3===1)?.055+.126*j:.19+.04*j)*(.82+.36*rand())));
     }
     const widths=[1,.84,.66,.48,depth?.29:.057].map((f,j)=>
       Math.max(r*f,depth===0?[.0054,.0049,.0041,.0036,.0008][j]:.0054));
     wood(q,widths,depth?bark:0x664135,depth===2?8:5);
     // Snow catches on shallow upper surfaces. Feather the ends into the bark.
     if(depth&&rise<(street?2.35:1.85)*spread&&rand()<.7){
       const j=rand()>.6?1:0,w=q.slice(j,j+4).map((v,m)=>v.clone().addScaledVector(up,widths[m+j]*(m===0||m===3?.57:1.14)));
       wood(w,[r*.14,r*.9,r*.68,r*.05],snow,6,true);
     }
     if(depth){
       for(const j of [1,2,3,4]){
         const d=j===4?.4:.68;
         limb(q[j],a+sway*j*.25+(j===4?.16:(j%2?1:-1)*(.57+rand()*.9)),
           (.37+.25*rand())*d*(depth===2?1.43:.85),
           (.49+.44*rand())*d*(depth===2?1.51:.87),
           widths[j]*(j===4?1:.58),depth-1);
       }
     }else{
       // Sparse clusters of winter berries, joined by thin drooping stems.
       if(id%3===0&&rand()<(street?.07:.095)){
         const t=point(q[3],a,.049,-.043);
         wood([q[3],t],[.0039,.0033],0x6c4736,4);
         for(let j=0;j<7;j++){
           const b=point(t,j*2.4,.026*Math.sqrt(j/6),-.025-rand()*.021);
           wood([t,b],[.0016,.0011],bark,3);
           orb(...b.toArray(),.011,.013,.011,j%2?0xb63328:0xe65832);
         }
       }
     }
   }
   for(let i=0;i<9;i++){
     const j=(street&&i<4?4:3+Math.floor(i/2)),end=i===8;
     const p=end?trunk[7]:trunk[j].clone().lerp(trunk[j+1],.48*(i%2)+.27*rand());
     limb(p,i*2.398+lean+.51*rand(),end?.29:((street?.69:.77)+(street?.68:.33)*rand())*(1-i*.033),
          .57+.49*rand()+.12*(i%3),end?.026:.042-i*.0027,2);
   }


}
export function stationGrove(root,B,ground,lamps,night){
 const {box,orb,beam}=B,pos=[],col=[],ind=[],snow=0xe3ecf7,steel=0x39464a;
 const writer=meshWriter(pos,col,ind),{vertex,band}=writer;
 for(const [id,[x,z]] of sites.entries()){
   let seed=13091+91*id;
   const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
   const h=ground(x,z),base=new V(x,h,z);
   grow(writer,base,id,rand,orb);
   // Recessed larch slats between a granite foot and a projecting coping.
   box(x,h+.16,z,1.34,.59,1.34,0x474944);
   box(x,h+.015,z,1.397,.208,1.397,0x726e68);
   box(x,h+.45,z,1.425,.085,1.425,0x807b73);
   for(const side of [-1,1])for(let k=-7;k<=7;k++){
     const tone=[0x9c7050,0x8e6144,0x81583f,0xa47855][Math.floor(4*rand())];
     box(x+side*.676,h+.263,z+k*.088,.024,.282,.079,tone);
     box(x+k*.088,h+.263,z+side*.676,.079,.282,.024,tone);
   }
   // Rounded-square wind drift and a ragged skirt meeting the sloping paving.
   function blanket(rings,skirt){
     const n=40,start=pos.length/3;
     rings.forEach(([size,y,mul],i)=>{
       for(let j=0;j<n;j++){
         const a=2*PI*j/n,u=Math.cos(a),v=Math.sin(a);
         const flow=.042*Math.sin(3*a+id)+.011*Math.sin(7*a)+.017*Math.cos(a-id);
         const radius=size/Math.pow(u**12+v**12,1/12);
         const r=radius*(1+(skirt?flow*1.28:flow*.27));
         const X=x+r*u,Z=z+r*v;
         const Y=(skirt?ground(X,Z):h)+y+flow*size+.011*rand();
         vertex(new V(X,Y,Z),snow,mul*(.96+rand()*.07));
       }
       if(i)band(start+n*(i-1),n);
     });
   }
   blanket([[.016,.542,.49],[.124,.566,.75],[.35,.656,1],[.659,.579,1],[.729,.537,.97],[.703,.466,.81]],false);
   blanket([[.61,.087,.59],[.72,.072,.83],[.811,.049,1],[.922,-.056,.91]],true);
   // A shielded marker light fixed to the east edge of the two photo-spot tubs.
   if(id===0||id===3){
     box(x+.708,h+.271,z,.062,.188,.353,steel);
     box(x+.743,h+.269,z,.012,.131,.313,0xffdb92);
     for(const t of [-1,0,1])box(x+.755,h+.266+t*.058,z,.022,.012,.32,steel);
     lamps.push([x+.774,h+.30,z,3,0,.46]);
   }
   const seatY=ground(x,z+1.856);
   {
     const v=z+1.856;
     for(const s of [-1,1]){
       const c=v+s*.68;
       beam([x-.177,seatY+.15,c],[x-.307,seatY+.986,c],.025,steel);
       beam([x-.248,seatY+.623,c],[x+.175,seatY+.623,c],.023,steel);
       beam([x+.152,seatY+.438,c],[x+.152,seatY+.623,c],.022,steel);
     }
     for(let j=0;j<3;j++){
       const a=x-.213-j*.021,h=seatY+.644+.137*j;
       box(a,h,v,.063,.116,1.743,j%2?0x87573d:0x996041);
       for(const s of [-1,1])orb(a+.032,h,v+.683*s,.011,.012,.012,0xc0a278);
     }
     for(let j=0;j<6;j++)orb(x-.265,seatY+.982,v-.713+j*.267,.046,.022,.194,snow);
   }
   for(const s of [-1,1])box(x,seatY+.12,z+1.856+s*.605,.434,.56,.063,steel);
   for(let j=-2;j<=2;j++)box(x+.094*j,seatY+.429,z+1.856,.084,.068,1.75,j%2?0xa36a44:0x895634);
 }

 // A bronze walk light flanks the bench, clear of the through path.
 const lx=303.2,lz=146.03,y=ground(lx,lz);
 const rod=(a,b,r,k)=>beam([lx,y+a,lz],[lx,y+b,lz],r,k);
 const bronze=0x42443c,gold=0xa6885b;
 box(lx,y+.097,lz,.41,.31,.41,0x858078);
 rod(.24,.32,.16,bronze);rod(.32,.67,.093,bronze);rod(.62,2.95,.052,bronze);
 for(const h of [.38,.67,2.79,2.9])rod(h,h+.031,h<1?.102:.076,gold);
 box(lx,y+2.945,lz,.34,.096,.34,bronze);
 const matGlass=new T.MeshStandardMaterial({color:0xffecc5,emissive:0xffce82});
 const frosted=new T.Mesh(new T.BoxGeometry(.298,.457,.298),matGlass);
 root.add(frosted);frosted.position.set(lx,y+3.19,lz);
 frosted.onBeforeRender=()=>{matGlass.emissiveIntensity=2.3*night.value;};
 for(const a of [-1,1])for(const b of [-1,1])
   box(lx+a*.15,y+3.19,lz+b*.15,.024,.46,.024,bronze);
 box(lx,y+3.332,lz,.31,.018,.31,bronze);
 box(lx,y+3.434,lz,.417,.064,.417,bronze);
 orb(lx,y+3.474,lz,.254,.091,.256,snow);
 orb(lx,y+3.569,lz,.037,.061,.037,bronze);
 lamps.push([lx+.158,y+3.182,lz,10.6,0,.83]);
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 geo.setAttribute('color',new T.Float32BufferAttribute(col,3));
 geo.setIndex(ind);geo.computeVertexNormals();
 const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.87,side:T.DoubleSide});
 mat.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 groveP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ngroveP=position;');
   s.fragmentShader='varying vec3 groveP;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
     vec3 g=groveP-vec3(290.,24.,140.);
     float nearTree=1.-smoothstep(.005,.035,length(fwidth(g)));
     float fleck=fract(4141.*sin(dot(floor(g*186.),vec3(7.,31.,6.7))))-.5;
     float bark=1.-smoothstep(.17,.61,diffuseColor.b);
     float vein=sin(208.*(g.x-.731*g.z)+2.*sin(g.y*14.3));
     diffuseColor.rgb*=1.+nearTree*(.11*fleck+bark*(.33*fleck-.24*smoothstep(.66,.98,vein)));
   `);
 };
 const mesh=new T.Mesh(geo,mat);
 mesh.name='Winter plaza trees';mesh.castShadow=mesh.receiveShadow=true;root.add(mesh);
}

// Only the station's pedestrian apron. The texture follows the existing terrain.
export const groveWalk=`
 if(streetP.x>288.&&streetP.x<307.&&streetP.z>130.&&streetP.z<151.8){
   vec2 p=streetP.xz;
   float area=smoothstep(130.,134.,p.y)*(1.-smoothstep(150.,151.8,p.y));
   float churn=.54*flakes(p*2.7)+.31*flakes(p*12.)+.15*flakes(p*39.);
   float d=min(abs(p.x-290.55),abs(p.x-295.25)*.67);
   d=min(d,abs(p.y-145.75+.13*(p.x-295.))*.83+smoothstep(303.,307.,p.x)*2.);
   float bare=area*(1.-smoothstep(.19,1.13,d+(churn-.48)*1.27));
   vec2 grid=p/vec2(.426,.73);grid.y+=.5*mod(floor(grid.x),2.);
   vec2 gap=min(fract(grid),1.-fract(grid))*vec2(.426,.73);
   float aa=max(.0007,length(fwidth(p))*.68);
   float seam=(1.-smoothstep(.005-aa,.005+aa,min(gap.x,gap.y)))*min(1.,.012/aa);
   float slab=fract(3391.*sin(dot(floor(grid),vec2(7.31,81.))));
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.205,.197,.187)*(.85+.22*slab+.19*churn-.47*seam),
     bare*(.46+.39*smoothstep(.28,.63,churn)));
   roughnessFactor=mix(roughnessFactor,.43,bare);
   // Slightly irregular pairs of heel and toe prints beside the cleared path.
   float stepZ=(p.y-135.)/.55,j=floor(stepZ);
   vec2 boot=vec2(p.x-294.01-.113*(mod(j,2.)*2.-1.)-.14*cos(.3*j),.55*(fract(stepZ)-.5));
   boot.x+=.11*boot.y*sin(j*2.7);
   float r=min(length((boot-vec2(0.,.044))/vec2(.051,.084)),length((boot+vec2(0.,.075))/vec2(.042,.049)));
   diffuseColor.rgb*=1.-area*(.12+.13*churn)*(1.-smoothstep(.68,1.12,r));
   vec2 q=abs(p-(p.x<298.?vec2(291.7,143.856):vec2(303.7,142.356)));
   diffuseColor.rgb*=1.-.39*(1.-smoothstep(.04,.6,length(max(q-vec2(.09,.67),0.))));
 }
 if(streetP.x>337.&&streetP.x<349.&&streetP.z>22.&&streetP.z<51.){
   vec2 p=streetP.xz;
   float area=smoothstep(22.,25.,p.y)*(1.-smoothstep(48.4,51.,p.y))*smoothstep(337.,338.4,p.x)*(1.-smoothstep(347.7,349.,p.x));
   float churn=.54*flakes(p*2.7)+.31*flakes(p*12.)+.15*flakes(p*39.);
   float d=min(abs(p.x-339.79),abs(p.x-345.05)*.73);
   d=min(d,min(abs(p.y-40.1+.11*(p.x-345.)),abs(p.y-31.8-.28*(p.x-340.))));
   float bare=area*(1.-smoothstep(.19,1.13,d+(churn-.48)*1.27));
   vec2 grid=p/vec2(.426,.73);grid.y+=.5*mod(floor(grid.x),2.);
   vec2 gap=min(fract(grid),1.-fract(grid))*vec2(.426,.73);
   float aa=max(.0007,length(fwidth(p))*.68);
   float seam=(1.-smoothstep(.005-aa,.005+aa,min(gap.x,gap.y)))*min(1.,.012/aa);
   float slab=fract(3391.*sin(dot(floor(grid),vec2(7.31,81.))));
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.205,.197,.187)*(.85+.22*slab+.19*churn-.47*seam),
     bare*(.46+.39*smoothstep(.28,.63,churn)));
   roughnessFactor=mix(roughnessFactor,.43,bare);
   // Slightly irregular pairs of heel and toe prints beside the cleared path.
   float stepZ=(p.y-25.)/.55,j=floor(stepZ);
   vec2 boot=vec2(p.x-344.08-.113*(mod(j,2.)*2.-1.)-.14*cos(.3*j),.55*(fract(stepZ)-.5));
   boot.x+=.11*boot.y*sin(j*2.7);
   float r=min(length((boot-vec2(0.,.044))/vec2(.051,.084)),length((boot+vec2(0.,.075))/vec2(.042,.049)));
   diffuseColor.rgb*=1.-area*(.12+.13*churn)*(1.-smoothstep(.68,1.12,r));
   vec2 q=abs(p-(p.y<40.?vec2(342.47,36.6):vec2(342.27,44.3)));
   diffuseColor.rgb*=1.-.39*(1.-smoothstep(.04,.6,length(max(q-vec2(.87,1.25),0.))));
 }
`;


// Reuse tapered branches for the entire street district. The crowns' radial
// bounds, including snow, are fitted against the finalized building outlines.
export function streetGrove(root,sites,ground,distance,B,lamps,night){
 const groups=Array.from({length:8},()=>[]);
 const cell=new T.Object3D(),res={trees:0,gap:Infinity,skipped:0};
 const berry=new T.OctahedronGeometry(1).attributes.position;
 const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.84,side:T.DoubleSide});
 mat.onBeforeCompile=s=>{
   s.uniforms.treeNight=night;
   s.vertexShader='varying vec3 treeP;varying float market;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    treeP=position;
    market=1.-smoothstep(4.4,5.,distance(instanceMatrix[3].xz,vec2(342.1,40.4)));`);
   s.fragmentShader='varying vec3 treeP; varying float market; uniform float treeNight;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
     float closeBark=1.-smoothstep(.005,.066,length(fwidth(treeP)));
     vec3 p=treeP;
     float fleck=fract(241.*sin(dot(floor(p*110.),vec3(7.,31.,6.7))))-.5;
     float ridge=sin(154.*(p.x-.63*p.z)+sin(p.y*12.)+.29*sin(21.*p.x));
     float peel=smoothstep(.22,.52,sin(p.y*15.+sin(p.z*33.))+cos(p.x*43.+p.y*3.)-.7);
     diffuseColor.rgb*=1.+closeBark*(.28*fleck+(.25*peel-.21*smoothstep(.73,.96,ridge))*(1.-smoothstep(.24,.71,diffuseColor.b)));
     totalEmissiveRadiance+=diffuseColor.rgb*treeNight*
       (vec3(.061,.075,.098)+market*vec3(.45,.237,.07)*(1.-smoothstep(.5,6.,p.y)));
   `);
 };
 sites.forEach(([x,z,h],i)=>{
   const gap=distance(x,z),show=x>341&&x<343&&z>36&&z<45;
   if(gap<1.17){res.skipped++;return;}
   const k=show?(z<40?3:1):i%8;
   groups[k].push({x,z,gap,show,h:show?(z<40?5.02:5.74):h*(1+.17*Math.cos(i*4.37))});
 });
 groups.forEach((points,id)=>{
   if(!points.length)return;
   let seed=9921+711*id;
   const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
   const pos=[],col=[],ix=[],w=meshWriter(pos,col,ix);
   const orb=(x,y,z,a,b,c,k)=>{
     for(let i=0;i<berry.count;i++){
       ix.push(pos.length/3);
       w.vertex(new V(x+a*berry.getX(i),y+b*berry.getY(i),z+c*berry.getZ(i)),k);
     }
   };
   grow(w,new V(),id,rand,orb,true);
   let radius=0,height=0;
   for(let i=0;i<pos.length;i+=3){
     radius=Math.max(radius,Math.hypot(pos[i],pos[i+2]));
     height=Math.max(height,pos[i+1]);
   }
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('color',new T.Float32BufferAttribute(col,3));
   g.setIndex(ix);g.computeVertexNormals();
   const mesh=new T.InstancedMesh(g,mat,points.length);
   mesh.castShadow=mesh.receiveShadow=true;mesh.name='Street canopy '+id;root.add(mesh);
   points.forEach(({x,z,h,gap,show},i)=>{
     const y=ground(x,z),r=Math.min(gap-.88,h*(show?.434:.295+.16*rand()));
     cell.position.set(x,y,z);cell.rotation.y=2*PI*rand();
     cell.scale.set(r/radius,h/height,r/radius*(.82+.18*rand()));
     cell.updateMatrix();mesh.setMatrixAt(i,cell.matrix);
     res.trees++;res.gap=Math.min(res.gap,gap-r);
     if(show)marketBed(B,ground,lamps,x,z,rand);
     else{
       const R=Math.min(.78,.137*h,gap*.5);
       for(let j=0;j<4;j++){
         const a=x+R*.52*Math.sin(j*1.7),b=z+R*.5*Math.cos(j*1.7);
         B.orb(a,ground(a,b)-.036,b,R*.65,.13+rand()*.153,R*.77,0xdbe6ef);
       }
     }
   });
 });
 return res;
}
function marketBed(B,ground,lamps,x,z,rand){
 const {box,orb,beam}=B,metal=0x384446,snow=0xe3edf5,h=ground(x,z);
 // Low stone edging with a seat on the plaza side. Leave the through path open.
 for(const s of [-1,1]){
   for(let j=-2;j<=2;j++){
     box(x+.695*s,h+.016,z+j*.541,.135,.457,.534,j%2?0x88847d:0x96918c);
   }
   box(x,h+.02,z+1.29*s,1.292,.45,.125,0x87817a);
 }
 box(x,h+.114,z,1.31,.253,2.48,snow);
 for(let j=0;j<26;j++){
   const a=rand()-.5,b=2.27*(rand()-.5);
   orb(x+a,h+.221,z+b,.282,.071+rand()*.164,.289,snow);
 }
 for(const side of [-1,1])for(let j=0;j<10;j++){
   const a=x+.67*(rand()-.57),v=z+side*(.49+rand()*.53),r=.144+rand()*.08;
   orb(a,h+.34,v,r,.176,r*.99,j%2?0x354c42:0x445649);
   if(j%3)orb(a+.01,h+.48,v,r*.87,.057,r*.94,snow);
 }
 // Low frosted path light between the trunk and the kerb.
 const a=x+.453,b=z+.15;
 box(a,h+.454,b,.131,.48,.131,metal);
 box(a,h+.732,b,.144,.15,.144,0xffe6ae);
 box(a,h+.83,b,.194,.054,.194,metal);orb(a,h+.857,b,.111,.037,.116,snow);
 lamps.push([a+.084,h+.742,b,4.8,0,.67]);
 for(const side of [-1,1]){
   const c=z+.79*side;
   box(x+1.017,h+.135,c,.37,.513,.055,metal);
   beam([x+.85,h+.367,c],[x+.812,h+.762,c],.021,metal);
   beam([x+1.174,h+.407,c],[x+1.174,h+.6,c],.022,metal);
   beam([x+.83,h+.6,c],[x+1.173,h+.6,c],.024,metal);
 }
 for(let j=0;j<5;j++)box(x+.854+j*.082,h+.42,z,.074,.06,1.84,j%2?0xa3774f:0x926745);
 for(let j=0;j<2;j++)box(x+.814-j*.014,h+.618+j*.107,z,.047,.091,1.84,0x996544);
 for(let j=0;j<5;j++)orb(x+.798,h+.773,z-.73+j*.33,.035,.021,.248,snow);
}
