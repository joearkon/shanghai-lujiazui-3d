import * as T from 'three';
import {assembly} from './otaru_lifts.js?v=20';

const V=T.Vector3, up=new V(0,1,0), D=new V(.34784,0,-.93756), across=new V(.93756,0,.34784);
const smooth=T.MathUtils.smoothstep, count=8, start=56, span=500, duration=64;
const ink=0x192234,white=0xecf6ff,steel=0x8299ac,amber=0xffaf37;
const coats=[0xd92728,0xf3aa1b,0x198190,0x1e3562,0xde3a42,0xe85018,0x1363b4,0xc72a46];

export function course(id,s){
  const center=-31*smooth(s,35,140)*(1-smooth(s,485,615));
  const a=s*(.087+.006*(id%4))+id*1.96+.73*Math.sin(.037*s+id);
  const lane=(id%3-1)*4.7;
  return center+lane+(4.1+id%3)*Math.sin(a)+1.44*Math.sin(.032*s+id*3);
}
// The exact rendered terrain triangle (not a bilinear fit) under each boot.
export function patchSampler(geometry){
  const P=geometry.getAttribute('position'),step=P.getX(1)-P.getX(0);
  let width=1;while(P.getZ(width)===P.getZ(0))width++;
  return (x,z)=>{
    const a=(x-P.getX(0))/step,b=(z-P.getZ(0))/step;
    const i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,k=i+j*width;
    const l=P.getY(k+1),r=P.getY(k+width);
    return u+v<=1?P.getY(k)*(1-u-v)+u*l+v*r:P.getY(k+width+1)*(u+v-1)+l*(1-v)+r*(1-u);
  };
}

export function makeSkiers(scene){
  const root=new T.Group();root.name='Downhill skiers';scene.add(root);
  const height=patchSampler(scene.getObjectByName('Tengu powder').geometry);
  const cloth=new T.MeshStandardMaterial({vertexColors:true,roughness:.71});
  const skiGeometry=assembly((box,beam,ball)=>{
    box(0,.016,0,.093,.028,1.65,ink);box(0,.034,.50,.09,.014,.61,amber);
    beam([0,.021,.79],[0,.094,.94],.036,amber);
    box(0,.074,0,.108,.055,.39,steel);
    ball(0,.136,.009,.076,.064,.155,ink);box(0,.21,-.032,.129,.15,.134,ink);
    for(const y of [.179,.233])box(0,y,.04,.125,.019,.025,amber);
  });
  const armGeometry=assembly((box,beam,ball)=>{
    // Pole in the outside hand trails the ski tips, with a distinct basket.
    beam([0,0,0],[0,-.22,.028],.068,ink);
    beam([0,-.22,.028],[0,-.30,.257],.065,ink);
    ball(0,-.30,.258,.072,.075,.073,0x3b3941);
    beam([0,-.235,.305],[0,-.352,.203],.02,ink);
    beam([0,-.316,.255],[0,-.887,-.652],.012,steel);
    ball(0,-.848,-.586,.047,.032,.022,ink);
  });
  const pant=new T.CapsuleGeometry(.092,.26,3,8),pants=new T.MeshStandardMaterial({color:ink});
  const rider=(i)=>{
    const pivot=new T.Group();root.add(pivot);
    const mat=cloth.clone(),trouser=pants.clone();
    function part(g,parent=pivot,m=mat){
      const mesh=new T.Mesh(g,m);mesh.castShadow=true;parent.add(mesh);return mesh;
    }
    const upper=part(assembly((box,beam,ball)=>{
      const jacket=coats[i],helmet=[white,ink,amber][i%3];
      ball(0,.18,.045,.213,.313,.16,jacket);
      ball(0,.325,.105,.242,.182,.173,jacket);
      beam([0,.028,.211],[0,.39,.268],.012,white);
      ball(0,.402,.129,.165,.071,.153,ink);
      ball(0,.544,.174,.121,.133,.12,0xe8a67a);
      ball(0,.604,.166,.143,.127,.144,helmet);
      ball(0,.576,.171,.149,.031,.152,ink);
      ball(0,.565,.282,.13,.053,.054,0x362c3c);
      ball(0,.57,.31,.114,.044,.037,i%3?0x45c2d8:0xf79d2b);
      ball(-.042,.586,.34,.052,.009,.006,white);
      for(const side of [-1,1]){
        beam([.167*side,.349,.096],[.31*side,.246,.136],.097,jacket);
        beam([.264*side,.254,.126],[.31*side,.246,.135],.086,white);
        ball(.126*side,.535,.177,.028,.073,.053,ink);
      }
    }));
    const legs=[-1,1].map(side=>({side,board:part(skiGeometry),thigh:part(pant,pivot,trouser),
      shin:part(pant,pivot,trouser),arm:part(armGeometry,upper)}));
    return {pivot,upper,legs,mat,trouser};
  };
  const riders=Array.from({length:count},(_,i)=>rider(i));
  // Thin, paired tracks follow the very same turn function. Fade at both ends.
  const rows=29,vertices=count*2*rows*2;
  const trails=new T.BufferGeometry(),pos=new T.Float32BufferAttribute(new Float32Array(vertices*3),3);
  const rgba=new T.Float32BufferAttribute(new Float32Array(vertices*4),4),ix=[];
  for(let j=0;j<vertices;j+=2)if(j%(rows*2))ix.push(j,j-2,j-1,j,j-1,j+1);
  trails.setAttribute('position',pos);trails.setAttribute('color',rgba);trails.setIndex(ix);
  const mesh=new T.Mesh(trails,new T.MeshBasicMaterial({vertexColors:true,transparent:true,side:T.DoubleSide,depthWrite:false}));
  mesh.frustumCulled=false;root.add(mesh);
  const pose=[new V(),new V(),27],basis=new T.Matrix4(),q=new V();
  function world(id,s,v){
    v.set(-2401.559,0,2832.72).addScaledVector(D,s).addScaledVector(across,course(id,s));
    v.y=height(v.x,v.z);return v;
  }
  function link(obj,a,b){
    const axis=b.clone().sub(a);
    obj.position.copy(a).lerp(b,.5);obj.scale.y=(axis.length()+.077)/.444;
    obj.quaternion.setFromUnitVectors(up,axis.normalize());
  }
  const powder=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),new T.MeshStandardMaterial({color:white,transparent:true,opacity:.56,depthWrite:false}),count*26);
  root.add(powder);powder.frustumCulled=false;
  const plume=new T.Object3D();
  let previous=-1;
  function update(seconds,visible){
    root.visible=visible;if(!visible||previous===seconds)return;
    previous=seconds;
    let k=0;
    for(const [i,r] of riders.entries()){
      const s=start+span*((seconds/duration+i/count)%1),p=world(i,s,r.pivot.position);
      const slope=course(i,s+1)-course(i,s-1);
      const curvature=(course(i,s+1)+course(i,s-1)-2*course(i,s))/(1+(slope*.5)**2);
      const turn=Math.atan(-6.24*curvature),a=Math.abs(turn);
      const f=world(i,s+.72,new V()).sub(world(i,s-.72,new V())).normalize(),x=up.clone().cross(f).normalize();
      x.y=(height(p.x+x.x*.4,p.z+x.z*.4)-height(p.x-x.x*.4,p.z-x.z*.4))/.8;
      const n=f.clone().cross(x).normalize();x.crossVectors(n,f).normalize();
      basis.makeBasis(x,n,f);r.pivot.quaternion.setFromRotationMatrix(basis);
      const fade=smooth(s,start,start+6)*(1-smooth(s,start+span-7,start+span));
      for(const m of [r.mat,r.trouser]){m.alphaHash=true;m.opacity=fade;}
      r.upper.position.set(turn*.56,.836-a*.22,-.12);
      r.upper.rotation.set(.045,Math.atan(slope*.19),-turn*.36,'YXZ');
      r.s=s;r.lean=turn;
      for(const {side,arm,board,thigh,shin} of r.legs){
        const stagger=turn*side;
        board.position.set(side*.153,.011+Math.abs(stagger)*.041,stagger*.15);
        board.rotation.z=-turn*.75;
        const foot=board.position.clone().add(new V(turn*.14,.203,-.013));
        const hip=r.upper.position.clone().add(new V(side*.115,.018,0));
        const knee=foot.clone().lerp(hip,.5);
        knee.x+=turn*.073;knee.z+=Math.sqrt(Math.max(.01,.36**2-foot.distanceToSquared(hip)/4));
        link(thigh,knee,hip);link(shin,foot,knee);
        arm.position.set(.308*side,.257,.135);
        arm.rotation.z=side*.255+turn*.32;
        arm.rotation.x=side*slope*.072;
        for(let j=0;j<rows;j++){
          const ss=s-.64-j*.495;
          world(i,ss,q);
          const tangent=course(i,ss+.5)-course(i,ss-.5);
          // Cross-track direction on the horizontal plane.
          const dx=-across.x+D.x*tangent,dz=-across.z+D.z*tangent;
          for(const edge of [-1,1]){
            const offset=(side*.153+edge*.074)/Math.hypot(dx,dz),xx=q.x+offset*dx,zz=q.z+offset*dz;
            pos.setXYZ(k,xx,height(xx,zz)+.025,zz);
            const intensity=fade*(1-j/(rows-1))*.46;
            rgba.setXYZW(k++,edge>0?.10:.4,edge>0?.26:.58,edge>0?.46:.83,intensity);
          }
        }
      }
      for(let j=0;j<26;j++){
        const age=(seconds*2.2+j*.618)%1;
        world(i,s-.39-age*3.25,plume.position);
        plume.position.addScaledVector(x,-Math.sign(turn)*(.18+age*a*(1.1+.62*Math.sin(j*14.1))));
        plume.position.y+=.07+age*(1-age)*a*(1.7+.78*Math.cos(j*3.6));
        plume.scale.setScalar(.052*fade*(1-age)*Math.min(1,a*4));plume.updateMatrix();powder.setMatrixAt(26*i+j,plume.matrix);
      }
    }
    pos.needsUpdate=rgba.needsUpdate=powder.instanceMatrix.needsUpdate=true;
    // Follow for five gaps, then cut on the same framing to the next
    // descent. Keep the subject in shot and skip both loop fades.
    const gap=duration/count,shot=Math.floor((seconds-4*gap)/(5*gap));
    const lead=T.MathUtils.euclideanModulo(5-5*shot,count);
    const point=riders[lead].pivot.position;
    pose[0].copy(point).addScaledVector(D,4.9).addScaledVector(across,9.3);
    pose[0].y+=2.63;pose[1].copy(point).y+=.78;
  }
  return {pose,update,riders,height,course,world};
}
