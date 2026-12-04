import * as T from 'three';

const snow=0xe4effa,steel=0x455260,dark=0x242d38;
const colors=[0xc2b39f,0x459396,0x913535,0x72858a,0x434c59];
export function blocks(data,B,root,ground,g,blockers,text){
  const {box,beam,face}=B;
  const path=(pts,w,c)=>{
    g.beginPath();pts.forEach(p=>g.lineTo(...p));g.lineWidth=w;g.strokeStyle=c;g.stroke();
  };
  g.lineJoin=g.lineCap='round';
  for(const q of data.paths){
    path(q,1.52,'#e0e7f1');path(q,1.12,'#acbdd0');
    g.setLineDash([.19,.35]);path(q,.176,'#8294ab');g.setLineDash([]);
  }
  for(const [,w,line] of data.lanes)path(line,w,w>9?'#485868':'#8496aa');
  for(const [id,w,line] of data.lanes){
    const tracks=w>10?[-5.14,-1.63,1.63,5.14]:w<4?[0]:[-1.14,1.14];
    const q=(n,d)=>{
      const [u,v]=line[Math.max(0,n-1)],[x,z]=line[Math.min(line.length-1,n+1)],l=Math.hypot(x-u,z-v)||1;
      return [line[n][0]+(v-z)*d/l,line[n][1]+(x-u)*d/l];
    };
    for(const t of tracks)for(const d of [-.691,.691]){
      const pts=line.map((_,i)=>q(i,d+t+.09*Math.sin(i+id)));
      path(pts,.45,w>9?'#354759':'#73869d');
      path(pts,.23,w>9?'#31414e':'#586a80');
    }
    if(w>10){
      path(line,.152,'#e8cd80');g.setLineDash([3.4,5]);
      for(const d of [-3.47,3.47])path(line.map((_,i)=>q(i,d)),.143,'#e8edf2');g.setLineDash([]);
    }
  }
  // Zebra markings on the cross street.
  for(const side of [-1,1])for(let j=-8;j<=8;j++)
    path([[356.9-.75*side+.73*j,8.42*side],[356.9-.88*side+.73*j,11.35*side]],.41,'#dae4e9');
  let i=0;
  for(const [type,x,z,a] of data.lots){
    const c=Math.cos(a),s=Math.sin(a);
    const p=(u,y,v)=>[x+u*c-v*s,ground(x+u*c-v*s,z+u*s+v*c)+y,z+u*s+v*c];
    const level=ground(x,z);
    const put=(u,y,v,w,h,d,k)=>box(x+u*c-v*s,level+y,z+u*s+v*c,w,h,d,k,-a);
    const tone=colors[i++%colors.length];
    // The convenience-store forecourt has its own parked vehicles. Keep access open.
    if(z< -19&&z> -88&&x>=337&&x<355&&(type==='car'||type==='bin'))continue;
    // Props in the bridge approaches are placed with the rail-side planting.
    if(z<82&&z> -55&&Math.abs(x-(z<0?225.8-.044*z:z<35.54?229.63-.199*z:233.96-.321*z))<5.7)continue;
    const shadows=type==='car'?2:type==='store'?1.36:type==='fence'?1.84:.687;
    path([[x-c*shadows,z-s*shadows],[x+c*shadows,z+s*shadows]],type==='car'||type==='store'?1.75:.87,'#97a8bb');
    if(type==='car'){
      const L=[2.12,1.662,2.02,1.83][i%4],h=L<1.7?1.63:i%3?1.43:1.73;
      const k=[0xdfe1df,0x303747,0x949eab,0x8c3036,0xe8e3ce,0x536578,0x444747][i%7];
      const band=(l,r,y,w)=>[[l+.12,w],[r-.16,w],[r,w-.148],[r,-w+.148],[r-.16,-w],[l+.12,-w],[l,-w+.148],[l,w-.148]].map(([x,z])=>p(x,y,z));
      let q=band(-L,L,.238,.716);
      for(const [l,r,y,w,col] of [[-L,L,.759,.804,k],[-L+.09,L-.122,.86,.782,k],[-L+.131,1.092,.932,.736,k],[-L+.45,.57,h-.095,.637,0x26384c],[-L+.465,.526,h,.625,k]]){
        const b=band(l,r,y,w);
        q.forEach((m,j)=>face([m,q[(j+1)%8],b[(j+1)%8],b[j]],col,[.75,.75,1,1]));q=b;
      }
      face(q,i%3?snow:k);
      for(const d of [-1,1]){
        for(const u of [-L*.65,L*.64]){
          beam(p(u,.296,d*.7),p(u,.296,d*.827),.287,dark);beam(p(u,.296,d*.825),p(u,.296,d*.834),.193,0xabb4bf);
        }
        beam(p(-.34,.92,d*.732),p(-.396,h-.07,d*.645),.037,k);
        for(const dir of [-1,1])beam(p(dir*L,.672,d*.365),p(dir*L,.672,d*.632),.063,dir>0?0xe5d9b6:0xc52d27);
      }
    } else if(type==='store'){
      put(0,.74,0,2.36,2.42,1.47,i%2?tone:0xa3a9a7);
      put(0,1.948,0,2.5,.14,1.632,steel);put(0,2.076,0,2.501,.165,1.626,snow);
      for(let k=0;k<3;k++)put(k*.69-.69,.978,.743,.652,1.69,.063,i%2?0xc3c4b8:0x887973);
      put(-.227,.935,.785,.024,.245,.04,dark);
    } else if(type==='tank'){
      for(const u of [-.438,.438])for(const v of [-.26,.26])put(u,.379,v,.065,1.347,.065,steel);
      put(0,1.223,0,1.215,.797,.498,i%3?0xc6b899:0xa39591);
      put(0,1.651,0,1.264,.118,.546,snow);put(.27,1.748,0,.122,.155,.122,dark);
      beam(p(-.54,.86,0),p(-.54,.085,0),.033,steel);
    } else if(type==='fence'){
      for(const u of [-1.84,0,1.84])beam(p(u,-.26,0),p(u,1.051,0),.067,steel);
      for(const y of [.24,.54,.88,.967])beam(p(-1.88,y,0),p(1.88,y,0),.053,y>.9?snow:steel);
    } else if(i%3){
      for(const u of [-.288,.29]){
        put(u,.284,0,.543,.968,.594,i%2?0x377c71:0x377694);
        put(u,.799,0,.557,.121,.636,steel);put(u,.871,-.07,.55,.105,.514,snow);
      }
    }else{
      beam(p(0,-.34,0),p(0,6.75,0),.067,steel);
      beam(p(0,6.68,0),p(0,6.95,1.12),.041,steel);
      put(0,6.954,1.12,.315,.105,.674,snow);put(0,6.88,1.12,.309,.08,.63,0xede7bc);
    }
    // Snow cleared to the back of parking lots and fence lines.
    if(type==='car'||type==='fence'){
      const v=type==='car'?-.998:-.065;
      let old;
      for(let j=0;j<=15;j++){
        const t=j/15,u=(2*t-1)*shadows,H=(.224+.08*Math.sin(j*1.317+i))*Math.sin(Math.PI*t);
        const r=[p(u,-.1,v-.142),p(u,H*.85,v-.09),p(u,H,v),p(u,H*.71,v+.104),p(u,-.08,v+.128)];
        if(old)for(let j=0;j<4;j++)face([r[j],old[j],old[j+1],r[j+1]],snow);
        old=r;
      }
    }
  }
}

export function port(data,root,B,batch,lights){
  const {box,beam,face}=B;
  for(const [id,base,H,outline] of data.towers){
    const red=id===224350281,y=base+H;
    const ring=outline.slice();
    if(!T.ShapeUtils.isClockWise(ring.map(p=>new T.Vector2(...p))))ring.reverse();
    ring.forEach(([u,v],i)=>{
      const [a,b]=ring[(i+1)%ring.length],L=Math.hypot(a-u,b-v);
      if(!L)return;
      const x=(a-u)/L,z=(b-v)/L;
      const bay=(t,h,d,w,l,k,c)=>box(u+x*t-z*d,h,v+z*t+x*d,w,l,k,c,-Math.atan2(z,x));
      bay(L*.5,base+H*.5,.273,L+.22,H+1,.658,red?0x995744:0xb3a997);
      bay(L*.5,y+.676,.57,L+.576,.416,.835,snow);
      if(L<3.9)return;
      const n=Math.floor(L/(red?3.48:2.73));
      for(let h=y-2.11;h>base+1;h-=3.10){
        const balcony=z>.62||x>0.65;
        bay(L*.5,h-.976,.91,L+.01,.24,balcony?1.195:.56,red?0xaf7665:0x85898a);
        for(let j=0;j<n;j++){
          const t=(j+.5)*L/n;
          bay(t,h,.661,(L/n)*.765,1.938,.12,steel);
          bay(t,h,.728,(L/n)*.695,1.713,.055,((j+Math.round(h))%6)?0x3e5665:0xcbb790);
          bay(t,h,.755,.062,1.756,.043,0xb5b7ae);
          if(Math.sin(i*3.18+j*73+h*23.7)>.19){
            const w=L/n*.335,p=(s,y)=>[u+x*(t+s)-z*.765,h+y,v+z*(t+s)+x*.765];
            lights.push([p(-w,-.824),p(w,-.824),p(w,.817),p(-w,.817)]);
          }
          if(balcony){
            bay(t,h-.472,1.447,.927*L/n,.816,.119,red?0x81473a:0xb0aca0);
            bay((j+.953)*L/n,h+.367,1.001,.147,2.99,.988,red?0xba8371:0xd7cfbe);
          }
        }
      }
    });
    const [u,v]=red?[830,48]:[827,-77];
    box(u,y+1.845,v,7.29,3.73,6.1,red?0xa97263:0xb9b4a9);
    box(u,y+3.734,v,7.55,.31,6.39,snow);
    beam([u,y+3.1,v],[u,y+10.75,v],.092,steel);
    for(let j=0;j<4;j++)beam([u,y+7.42+j*.53,v-1.5],[u,y+7.42+j*.53,v+1.5],.053,steel);
  }
  for(let j=0;j<210;j++){
    const t=(j+.5)/210,x=2317+318*t,z=-523+1238*t;
    box(x-1,1.018,z,2.465,3.246,5.82,j%6?0x655e58:0x7f705e,.25);
    box(x-.91,2.822,z,2.38,.303,5.86,snow,.25);
  }
  for(const [x,z] of [[2639,707],[1514,-28]]){
    const h=x>2000?11:5;
    beam([x,1,z],[x,h,z],.84,snow);beam([x,h,z],[x,h+1.62,z],1,0xb03e33);
  }
  for(const v of [-33,72]){
    for(let x=1369;x<1518;x+=11){
      beam([x,.07,v],[x,2.35,v],.27,steel);
      box(x,1.58,v,2.81,.26,.31,0x99713e);
    }
  }
  // Moored harbor craft and the outside freighter use a keel, deck and tapered bow.
  function vessel(x,z,length,angle,cargo){
    const group=new T.Group();root.add(group);group.position.set(x,-.65,z);
    group.rotation.y=angle;group.scale.setScalar(length/118);
    const V=batch(group),{box,beam,face}=V;
    const plan=[[-7,-58],[-10,-48],[-10,31],[-8,46],[0,60],[8,46],[10,31],[10,-48],[7,-58]];
    let last;
    for(const [y,s,c] of [[-2,.87,steel],[1.73,.94,0x85241e],[7.05,1,cargo?0xb53f33:0x193653],[7.411,1,0xe8cfad]]){
      const row=plan.map(([w,d])=>[s*w,y+(d>36?1.33:0),s*d]);
      if(last)for(let j=0;j<row.length;j++){
        const n=(j+1)%row.length;face([row[j],row[n],last[n],last[j]],c);
      }
      last=row;
    }
    face(last,0x7b6453);
    box(0,12,-39,15.7,9.5,16,0xe1ddc9);box(0,18.44,-35.65,18,4,11.39,snow);
    box(0,19,-34.9,18.14,1.36,10.23,0x23384d);
    box(0,19,-45.8,6.23,6.38,6.82,0x15536a);box(0,22.1,-45.8,6.26,1.96,6.85,steel);
    beam([0,17,-36],[0,30,-36],.417,steel);box(0,28,-36,5.12,.58,.55,snow);
    for(const d of [-22,2,26]){
      box(0,8.195,d+10,14,2.216,16.49,0x933d32);
      beam([0,6,d],[0,19,d],.842,0xd7ac60);
      beam([0,11,d],[0,13,d+18],.646,0xdcb161);
      beam([0,19,d],[0,13,d+18],.137,steel);
    }
    beam([0,7.34,51],[0,16,51],.321,ivoryColor);
    V.finish();
    group.traverse(m=>{
      if(!m.material)return;m.castShadow=false;
      m.material.onBeforeCompile=s=>{
        s.fragmentShader=s.fragmentShader.replace('#include <fog_fragment>',T.ShaderChunk.fog_fragment.replace('fogFactor );','fogFactor * 0.49 );'));
      };
    });
    return group;
  }
  const ivoryColor=0xc4b696;
  const ship=vessel(2770,-81,133,.042,true);
  vessel(1442,-41,39,1.58,false);vessel(1501,82,42,1.6,false);
  for(const k of [-1,1]){
    const plume=new T.BufferGeometry();
    plume.setAttribute('position',new T.Float32BufferAttribute([k*8,.113,-47,k*22,.113,-179,k*12,.113,-69],3));
    ship.add(new T.Mesh(plume,new T.MeshBasicMaterial({color:0xb7daec,side:T.DoubleSide,transparent:true,opacity:.38,depthWrite:false})));
  }
  return t=>{ship.position.z=-91+1.4*t%1720;if(ship.position.z>814)ship.position.z-=1720;};
}
