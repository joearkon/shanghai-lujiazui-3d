import * as T from 'three';
import {route} from './otaru_walk.js?v=58';
const V=T.Vector3, pi=Math.PI, sin=Math.sin, cos=Math.cos;
const smooth=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x));
const pulse=(x,a,b)=>smooth(x-a)*smooth(b-x);
const white=0xffefe1,ink=0x30222e,gold=0xdbac63;
// All parts share one draw per visitor. Each piece is rigidly weighted,
// so the print, hair and held objects move with their respective joints.
export function visitor(id,root,material){
 const sit=id===1,muff=id===2,bread=id===3;
 const tone=[0x946644,0xf0dfcb,0x273146,0xa39fa7][id],
   scarf=[0x596043,white,0x373443,0xe2c4a6][id],
   hair=[0x241f25,0x633c35,0x583333,0x312732][id],skin=0xffc5aa;
 const P=[],N=[],C=[],I=[],J=[],W=[],bones=[];
 function bone(){const b=new T.Bone();b.idx=bones.length;if(b.idx)bones[0].add(b);bones.push(b);return b}
 const base=bone(),coat=bone(),face=bone(),eyes=bone(),arms=[],legs=[];
 const ball=new T.SphereGeometry(1,14,10),cube=new T.BoxGeometry();
 function part(b,x,y,z,w,h,d,k,rz=0,rx=0,g=ball){
   const q=new T.Quaternion().setFromEuler(new T.Euler(rx,0,rz)),
    M=new T.Matrix4().compose(new V(x,y,z),q,new V(w,h,d)),H=new T.Matrix3().getNormalMatrix(M),
    c=new T.Color(k),v=new V(),o=P.length/3;
   const {position:p,normal:n}=g.attributes;
   for(let i=0;i<p.count;i++){
     v.fromBufferAttribute(p,i).applyMatrix4(M);P.push(v.x,v.y,v.z);
     v.fromBufferAttribute(n,i).applyNormalMatrix(H);N.push(v.x,v.y,v.z);
     C.push(c.r,c.g,c.b);J.push(b.idx,0,0,0);W.push(1,0,0,0);
   }
   for(const a of g.index.array)I.push(o+a);
 }
 const box=(b,x,y,z,w,h,d,k,rz=0,rx=0)=>part(b,x,y,z,w,h,d,k,rz,rx,cube);
 function cloth(k,rings){
   const g=new T.BufferGeometry(),p=[],ix=[];
   for(const [y,w,d,z=0,fold=0] of rings)for(let j=0;j<64;j++){
     const a=j*pi/32,r=1+fold*cos(a*16),u=p.length/3;
     p.push(w*r*sin(a),y,z+d*r*cos(a));
     if(u>=64){const v=j===63?u-63:u+1;ix.push(u-64,v-64,u,v-64,v,u)}
   }
   g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();
   part(coat,0,0,0,1,1,1,k,0,0,g);
 }
 const long=id>1;
 cloth(tone,[[long?-.31:-.056,.001,.001],[long?-.3:-.05,long?.234:.20,long?.192:.16,0,long?.022:0],[.1,.199,.155],[.24,.186,.153],[.414,.217,.15],[.475,.164,.124],[.51,.071,.08]]);
 if(sit)cloth(0x303554,[[-.072,.221,.272,.112,.047],[.021,.222,.273,.104,.044],[.097,.184,.16,0,.01]]);
 for(let i=0;i<(long?5:0);i++)for(const s of [-1,1])part(coat,.058*s,.28-i*.095,.15+Math.max(0,i-2)*.012,.012,.012,.008,bread?ink:gold);
 part(coat,0,.47,0,.181,.084,.165,scarf);
 part(coat,0,.52,0,.164,.06,.153,scarf,-.13);
 part(coat,-.078,.323,.149,.053,.196,.03,scarf,-.13);
 if(bread)for(let i=0;i<22;i++)part(coat,.145*sin(i*2.4),.474+.024*cos(i*6),.139*cos(i*2.4),.055,.06,.043,scarf);
 part(face,0,0,0,.133,.15,.119,skin);
 part(face,0,.045,-.03,.144,.138,.121,hair);
 for(let s of [-1,1]){
  part(face,s*.128,-.014,0,.02,.035,.02,skin);
  part(face,s*.047,.028,.109,.028,.0045,.005,hair,-s*.09);
  part(eyes,s*.047,0,.111,.023,.015,.005,0xffead9);
  part(eyes,s*.046,.001,.116,.0135,.015,.004,ink);
  part(eyes,s*.046-.004,.006,.12,.004,.004,.002,0xffffff);
  part(eyes,s*.051,.011,.114,.024,.004,.005,hair,s*.08);
  part(face,s*.072,-.027,.098,.016,.006,.004,0xf19a92);
  part(face,s*.013,-.054,.111,.015,.0036,.003,0x903f46,s*.24);
  for(let j=0;j<4;j++){
   part(face,s*(.118-j*.011),sit?-.058:-.106,.042-j*.047,.04,sit?.139:.213,.051,hair,s*.091);
   if(!sit)part(face,s*.132,-.196,.1-j*.059,.034,.118,.039,hair,-s*.235,-.354);
  }
  if(muff)part(face,s*.151,0,0,.052,.087,.08,ink);
 }
 part(face,0,-.022,.118,.012,.013,.009,skin);
 for(let i=-4;i<=4;i++)part(face,i*.026,.095-.0019*i*i,.081-.0028*i*i,.035,.056,.032,hair,i<1?-.54:.31);
 if(sit){
  part(face,0,.102,0,.15,.051,.139,0x25294a,.07);
  part(face,-.018,.14,0,.179,.073,.157,0x38426d,.14);
  part(face,-.027,.214,0,.012,.019,.01,0x34375c);
  part(face,.118,.13,.095,.015,.015,.01,gold);
 }
 if(muff){
  for(let i=0;i<16;i++)part(face,.144*cos(i*pi/15),.174*sin(i*pi/15),0,.024,.023,.023,ink);
  for(let j=0;j<21;j++)part(face,.101*cos(j*4.23),.15+.019*sin(j),.053*sin(j*2.8),.005,.004,.005,white);
 }
 for(let s of [-1,1]){
  const a=bone(),b=bone(),hand=bone(),l=bone(),m=bone(),boot=bone();
  arms.push({a,b,hand,s});legs.push({a:l,b:m,boot,s});
  part(a,0,0,0,.086,.68,.082,tone);
  part(b,0,0,0,.069,.637,.073,tone);
  part(b,0,-.404,0,.071,.126,.076,bread?scarf:tone);
  const glove=sit?white:bread?0xc7a994:0x532f40;
  part(hand,0,0,0,.044,.061,.035,glove);
  part(hand,-s*.043,0,.015,.016,.029,.017,glove,s*.52);
  const pants=sit?0xe2bf99:ink,shoe=sit?0x5f342c:0x382d33;
  part(l,0,0,0,.074,.637,.083,pants);
  part(m,0,0,0,.058,.643,.062,pants);
  part(boot,0,.018,.042,.065,.021,.129,ink);
  part(boot,0,.062,.043,.064,.049,.127,shoe);
  part(boot,0,long?.156:.079,0,.064,long?.126:.054,.071,shoe);
  box(boot,0,.109,.065,.087,.013,.02,sit?gold:shoe);
 }
 if(sit){
   const hand=arms[1].hand;
   part(hand,-.05,.015,.016,.045,.079,.045,0xffdf9c);
   part(hand,-.05,.081,.016,.042,.016,.042,0x73a45c);
   box(hand,-.05,.134,-.003,.007,.118,.007,white,0,-.36);
 }
 if(bread){
   box(coat,-.106,.149,.218,.176,.298,.141,0xc38f55);
   box(coat,-.106,.287,.218,.187,.031,.15,0xe2ae72);
   part(coat,-.14,.349,.217,.044,.182,.044,0xcd8240,.254);
   for(let i=0;i<4;i++)part(coat,-.14-i*.01,.334+i*.039,.255,.028,.007,.007,0xffcc82,-.41);
   part(coat,.262,-.043,.028,.084,.16,.176,ink);
   for(const s of [-1,1])part(coat,.252,.133,.033+s*.087,.012,.126,.013,ink,0,-s*.39);
   box(coat,.26,.036,.193,.032,.022,.01,gold);
 }
 const g=new T.BufferGeometry();
 for(const [key,arr,size] of [['position',P,3],['normal',N,3],['color',C,3],['skinWeight',W,4]])g.setAttribute(key,new T.Float32BufferAttribute(arr,size));
 g.setAttribute('skinIndex',new T.Uint16BufferAttribute(J,4));g.setIndex(I);
 const mesh=new T.SkinnedMesh(g,material);
 mesh.add(base);mesh.bind(new T.Skeleton(bones));mesh.boundingSphere=new T.Sphere(new V(0,.83,0),1.22);
 mesh.name="Winter guest";mesh.castShadow=true;root.add(mesh);
 const shadow=new T.Mesh(ball,new T.MeshBasicMaterial({color:0x252034,transparent:true,depthWrite:false,opacity:.28}));
 shadow.name="Winter guest shadow";shadow.scale.set(.30,.008,.20);mesh.add(shadow);
 const size=[1,.948,.96,.968][id];mesh.scale.setScalar(size);
 const orient=(joint,a,b)=>{
   const dir=a.clone().sub(b);joint.position.lerpVectors(a,b,.5);
   joint.scale.y=dir.length();joint.quaternion.setFromUnitVectors(new V(0,1,0),dir.normalize());
 };
 function pose(t,walk=0,dist=0,slope=0){
  const phase=dist*7.5,hip=sit?.463/size+.076:.81-.012*walk*cos(phase*2),
    sip=pulse(t%13,2,6.55),touch=pulse(t%12,2.1,5.91);
  coat.position.y=hip;
  face.position.set(0,hip+.645,.013);face.rotation.set(sit?.09*sip:0,.12*sin(.91*t+id)*(sit?1-sip:1),.055*sin(.73*t+id));
  eyes.position.copy(face.position);eyes.quaternion.copy(face.quaternion);
  eyes.scale.y=1-.94*Math.pow(Math.max(0,cos((t+id)*1.73)),290);
  shadow.position.set(sit?.169:0,.015,sit?.29:0);shadow.rotation.x=-slope;
  for(const {a,b,boot,s} of legs){
    const d=walk*s*.205*sin(phase),lift=walk*.058*Math.max(0,s*cos(phase));
    boot.position.set(s*.085+(sit?.182:0),lift,sit?.29:d);boot.rotation.x=-slope;
    const knee=new V(s*.088+(sit?.064:0),sit?.492:.437+lift,sit?.37:.033+.47*d+lift);
    orient(a,new V(s*.094,hip,0),knee);orient(b,knee,boot.position.clone().add(new V(0,.095,0)));
  }
  for(const {a,b,hand,s} of arms){
    const sh=new V(s*.185,hip+.397,0),p=hand.position;
    p.set(s*.208,hip-.065,.081);
    if(muff&&s===-1)p.lerp(new V(-.19,hip+.628,.053),touch);
    if(sit){
      p.set(s*.102,hip+.072,.287);
      if(s>0)p.lerp(new V(.05,hip+.398,.149),sip);
    }
    if(bread)p.set(s>0?.044:-.099,hip+(s>0?.162:.019),.298);
    const axis=p.clone().sub(sh),half=axis.length()*.5;
    axis.normalize();
    const bend=new V(.57*s,-1,.11);
    bend.addScaledVector(axis,-axis.dot(bend)).normalize();
    const elbow=sh.clone().lerp(p,.5).addScaledVector(bend,Math.sqrt(Math.max(.0001,.253**2-half**2)));
    orient(a,sh,elbow);orient(b,elbow,p);
  }
 }
 return {mesh,pose};
}
export function winterGuests(root,ground,night){
 const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.78});
 mat.onBeforeCompile=s=>{
   s.uniforms.guestDusk=night;
   s.fragmentShader='uniform float guestDusk;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',
    '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.85,.75)*(.082+.52*guestDusk)*(.49+.51*max(0.,dot(normal,normalize(vec3(-.5,.68,.52)))));');
 };
 const group=new T.Group();root.add(group);
 const people=[1,2,3].map(i=>visitor(i,group,mat));
 const keys=[[0,292.2,146.4,1.96],[9,292.2,146.4,1.96],[10.3,292.2,146.4,0],[14.7,292.2,149.6,0],
 [16,292.2,149.6,-1.57],[19,292.2,149.6,-1.57],[20,292.2,149.6,-pi],[24.4,292.2,146.4,-pi],[26,292.2,146.4,1.96]];
 function update(t){
  const a=route(keys,t%26);
  function put(i,x,z,h,y=ground(x,z)){
    const {mesh,pose}=people[i-1];mesh.position.set(x,y,z);mesh.rotation.y=h;
    pose(t,i===3?a.walk:0,a.dist);
  }
  put(1,291.7,144.16,1.40,ground(291.7,143.856));
  put(2,291.87,145.34,1.63);put(3,a.x,a.z,a.heading);
 }
 update(0);
 return {people,update};
}
