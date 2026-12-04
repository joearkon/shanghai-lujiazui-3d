import * as T from 'three';

// Knit layers share one vertex-coloured mesh per visitor. Y is relative to
// the walking hip joint, +Z is the face. The hems flare over moving knees.
export function winterCoat(parent,blue,school){
  const vs=[],cs=[],indices=[],col=new T.Color();
  const milk=0xffeddc,ice=0x98cee5,wine=0xaa1930,ink=0x342e41;
  function knit(rows,colour,pleats=false){
    const first=vs.length/3,N=48;
    rows.forEach(([y,x,z],r)=>{
      for(let i=0;i<N;i++){
        const a=2*Math.PI*i/N,u=r*N+i+first,v=r*N+(i+1)%N+first;
        const fold=pleats&&i%3===2?.948:1;vs.push(fold*x*Math.sin(a),y,fold*z*Math.cos(a));
        col.setHex(typeof colour==='function'?colour(i,r):colour);
        cs.push(col.r,col.g,col.b);
        if(r)indices.push(u-N,v-N,u,v-N,v,u);
      }
    });
  }
  if(school){
    const dye=blue?0x504453:0x293448;
    knit([[-.241,.263,.226],[-.228,.264,.23],[-.214,.263,.23],[-.205,.26,.219],[.047,.188,.146]],(i,r)=>r===2?0x777580:i%3===2?0x1a2236:0x384059,true);
    knit([[-.023,.21,.163],[-.007,.217,.168],[.148,.172,.128],[.3,.19,.141],[.41,.202,.13],[.478,.114,.109]],dye);
    knit([[.437,.144,.145],[.542,.133,.132]],blue?0x82a4bf:milk);
  }else{
  const coat=blue?ice:milk;
  knit([[-.178,.228,.184],[-.14,.239,.19],[.04,.207,.145],[.149,.161,.125],[.29,.19,.14],[.407,.20,.129],[.474,.128,.105],[.485,.063,.066]],coat);
  if(blue){
    for(const [y,x,z] of [[-.159,.233,.195],[-.044,.228,.171]]){
      knit([[y-.028,x-.003,z],[y,x+.012,z+.009],[y+.028,x,z]],0xfff6eb);
    }
    knit([[.289,.238,.152],[.34,.235,.146],[.43,.22,.14],[.51,.117,.119]],0xbde0ef);
    knit([[.274,.231,.148],[.29,.249,.161],[.312,.237,.152]],milk);
  }else{
    for(const y of [-.143,-.102])knit([[y,.241,.194],[y+.017,.24,.193]],wine);
    knit([[.334,.196,.14],[.368,.199,.136],[.395,.201,.131]],(i,r)=>i%4===r?ink:milk);
    // Woven checks continue onto the separate scarf ends.
    knit(Array.from({length:8},(_,i)=>[.444+i*.016,.143,.142]),(i,r)=>((i>>1)+r)%2?ink:0xd9bfb5);
  }
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(vs,3));
  g.setAttribute('color',new T.Float32BufferAttribute(cs,3));g.setIndex(indices);g.computeVertexNormals();
  const coatMesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.97}));
  coatMesh.castShadow=true;coatMesh.matrixAutoUpdate=false;parent.add(coatMesh);return coatMesh;
}

export function winterHead(part,H,blue,school,bone){
  const ivory=0xfff4db,hair=blue?0x513129:0x33212b,skin=0xf4ba9e,red=school?(blue?0x624259:0x263966):0xb21730;
  part(0,H+.494,0,.058,.092,.052,skin);
  part(0,H+.638,.019,.106,.125,.099,skin);
  part(0,H+.55,-.068,.119,.185,.072,hair);
  part(0,H+.382,-.111,.126,.189,.049,hair);
  part(0,H+.596,.112,.012,.013,.011,skin);
  part(0,H+.576,.104,.021,.004,.006,0xb44645);
  part(0,H+.722,0,.116,.057,.124,hair);
  if(blue&&!school){
    part(0,H+.51,0,.145,.063,.139,ivory);
    part(0,H+.737,0,.146,.089,.146,ivory);
    part(0,H+.82,-.018,.062,.064,.059,0xd9eefa);
    for(let i=0;i<4;i++)part(.004,H+.265-i*.064,.144,.012,.012,.01,ivory);
  }else{
    part(-.018,H+.746,0,.15,.084,.142,red);
    part(-.024,H+.822,0,.013,.021,.012,red);
    part(0,H+.702,0,.13,.028,.132,school?red:0x961528);
  }
  if(school){
    const strap=0x735744,bag=blue?0x764735:0x312a33;
    part(-.218,H+.012,-.07,.064,.115,.144,bag);
    part(-.266,H+.034,-.066,.033,.079,.136,bag);
    part(-.295,H+.018,-.061,.006,.019,.026,0xf5c373);
    const knots=[[.152,.441,.086],[.073,.347,.132],[-.06,.205,.126],[-.162,.102,.096],[-.219,.09,.053]];
    for(let j=1;j<knots.length;j++){
      const v=([x,y,z])=>new T.Vector3(x,H+y,z);bone(v(knots[j-1]),v(knots[j]),.014,strap);
    }
    part(-.152,H+.73,.033,.015,.018,.015,0xf5c373);
    for(let j=0;j<3;j++)part(0,H+.23-j*.081,.133,.013,.012,.013,0xd8ba81);
  }
  for(const s of [-1,1]){
    part(s*.043,H+.631,.109,.012,.014,.007,0x37232a);
    part(s*.042,H+.637,.114,.0038,.004,.003,ivory);
    part(s*.063,H+.607,.096,.016,.007,.004,0xe29183);
    part(s*.087,H+.603,.034,.031,.095,.046,hair);
    if(!school)part(s*.129,H+.625,0,.043,.059,.053,ivory);
    part(s*.095,H+.427,.096,.033,.152,.038,hair);
    if(school){
      const dye=blue?0x92b3ce:ivory,len=s>0?.38:.30;
      part(s*.056,H+.465-len/2,.152,.048,len*.58,.023,dye);
      for(let j=-2;j<=2;j++)part(s*.056+j*.012,H+.463-len,.153,.006,.039,.007,dye);
      if(blue)for(let j=0;j<5;j++)part(s*.056,H+.418-j*.047,.171,.039,.006,.004,ivory);
    }else if(blue){
      part(s*.137,H+.498,-.041,.037,.182,.04,ivory);
      part(s*.138,H+.344,-.049,.048,.049,.048,ivory);
      part(s*.046,H+.368,.146,.018,.097,.022,ivory);
      part(s*.046,H+.29,.155,.033,.031,.035,ivory);
    }else{
      for(let i=0;i<(s>0?7:11);i++)for(let j=0;j<3;j++)
        part(s*.049+(j-1)*.021,H+.468-i*.026,.14,.018,.026,.012,(i+j)%2?0x352e3c:0xe8d5bb);
    }
  }
}
