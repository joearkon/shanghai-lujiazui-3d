import * as T from 'three';

const {lerp,smoothstep:ss,clamp}=T.MathUtils;
const snow=0xe0ecf7,steel=0x455161,ivory=0xe2dfcc;
// All positions are expressed in the local metric frame of Funamizaka.
export function railwayBench(data){
  const z0=data.bench[0][0];
  const edge=(z,side)=>{
    const q=clamp((z-z0)/5,0,data.bench.length-1.001);
    const i=Math.floor(q),k=side<0?1:2;
    const u=lerp(data.bench[i][k],data.bench[i+1][k],q-i);
    // Clear the bridge abutments, and the outer station platforms.
    if(z>85&&z<360&&side>0)return Math.max(269,u);
    return lerp(side>0?263:239.1,u,ss(Math.abs(z),4,30));
  };
  const bed=z=>z<0?23.86+6.87*ss(-z,10,356):
    23.86+1.64*ss(z,0,91)+3.15*ss(z,376,482)-2.01*ss(z,550,616);
  return {edge,bed};
}
export function winterWoods(root,data,ground,terrain,world){
  const types=[[],[],[]],mask=document.createElement('canvas');
  mask.width=2048;mask.height=3072;
  const ctx=mask.getContext('2d');ctx.fillStyle='black';ctx.fillRect(0,0,2048,3072);
  ctx.scale(2048/2900,3072/4300);ctx.translate(2020,2880);
  ctx.fillStyle='rgba(255,0,0,.48)';
  for(const [u,z,h] of data.wood){
    const k=Math.floor(Math.abs(u*29+z))%19;
    types[k<2?2:k%2].push([u,z,h]);
    ctx.beginPath();ctx.ellipse(u,z,h*.89,h*1.07,0,0,Math.PI*2);ctx.fill();
  }
  ctx.strokeStyle='#00ee00';ctx.lineWidth=5.5;ctx.lineJoin=ctx.lineCap='round';
  for(const [i,road] of data.traces.entries()){
    const width=data.traceWidths[i];
    ctx.lineWidth=width;ctx.strokeStyle=width>8?'#00ff00':'#00b900';
    ctx.beginPath();for(const [x,z] of road)ctx.lineTo(x,z);ctx.stroke();
  }
  ctx.fillStyle='blue';ctx.shadowBlur=2;ctx.shadowColor='#0000a6';
  for(const [,ring] of data.distant){
    ctx.beginPath();for(const [x,z] of ring)ctx.lineTo(x+1.5,z+1.8);ctx.fill();
  }
  const forestMask=new T.CanvasTexture(mask);forestMask.flipY=false;
  const cell=new T.Object3D(),color=new T.Color();
  // Two crossed sprays, with normals biased upwards to retain snow on backlit hills.
  const verts=[],nor=[],uv=[],faces=[];
  for(const [a,b] of [[.5,0],[0,.5]]){
    const n=verts.length/3;
    for(const [x,y] of [[-1,0],[1,0],[1,1],[-1,1]]){
      verts.push(x*a,y,x*b);nor.push(x*a,.9,x*b);uv.push((x+1)/2,y);
    }
    faces.push(n,n+1,n+2,n,n+2,n+3);
  }
  const g=new T.BufferGeometry();
  for(const [a,b,n] of [['position',verts,3],['normal',nor,3],['uv',uv,2]])g.setAttribute(a,new T.Float32BufferAttribute(b,n));
  g.setIndex(faces);
  types.forEach((pts,j)=>{
    const map=new T.TextureLoader().load('./tex/'+['tengu_twigs_31','tengu_twigs_87','snow_pine_lod'][j]+'.png');
    map.colorSpace=T.SRGBColorSpace;
    const m=new T.MeshLambertMaterial({map,side:T.DoubleSide,alphaTest:.21});
    m.onBeforeCompile=s=>{
      s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal*=faceDirection;');
    };
    const trees=new T.InstancedMesh(g,m,pts.length);
    pts.forEach(([x,z,h],i)=>{
      const w=world(x,0,z);
      const onBench=x>=-155&&x<77&&Math.abs(z)<178||x>=77&&x<=556&&z>=(x>=300?-422:-355)&&z<=615;
      const y=onBench?ground(x,z):terrain(w.x,w.z);
      cell.position.set(x,y-(onBench?.26:.84),z);cell.rotation.y=x*3.17+z;
      const r=(j===2?.57:.87)*h;cell.scale.set(r,h,r);cell.updateMatrix();
      trees.setMatrixAt(i,cell.matrix);
      const t=ss(y,47,163);
      color.setHex(j===2?0x9baec3:0xc0b4b5).lerp(new T.Color(0x8193ad),t*.62).multiplyScalar(.84+.21*Math.sin(i*.79));
      trees.setColorAt(i,color);
    });
    trees.name='Upland winter copse';root.add(trees);
  });
  return forestMask;
}

import {gantry,trackside} from './otaru_trackside.js?v=67';
import {commuter} from './otaru_commuter.js?v=61';
export function station(data,B,root,bed,edge,panel,text,blockers,lamps,batch,night){
  const {box,beam,face}=B,level=bed(203);
  const polyAt=(ring,z)=>{
    const hits=[];
    for(let j=1;j<ring.length;j++){
      const [x,a]=ring[j-1],[u,b]=ring[j];
      if((z>=a)!==(z>=b))hits.push(x+(z-a)*(u-x)/(b-a));
    }
    return hits;
  };
  const span=(z,k)=>{
    const a=polyAt(data.platforms[k],z).concat(polyAt(data.platforms[k+1],z));
    // Reconcile the independently digitised platform and rail at the doors.
    const dock=250.08+(z-169.89)*1.95/63.11-1.50;
    const w=k===1?ss(z,176,189)*(1-ss(z,233,248)):0;
    return [Math.min(...a),lerp(Math.max(...a),dock,w)];
  };
  for(const k of [1,4]){
    const lo=k===1?92:105,hi=k===1?326:360;
    for(let z=lo;z<hi;z+=2){
      const [a,b]=span(z,k),x=(a+b)*.5,w=b-a;
      const bay=k===1?154:155;
      const strips=Math.abs(z-bay)<3?[[a,x-.908],[x+.908,b]]:[[a,b]];
      for(const [l,r] of strips){
        box((l+r)/2,level+.65,z,r-l,1.28,2.08,0x777774,.026);
        box((l+r)/2,level+1.335,z,r-l,.1,2.07,0xd0d3cf,.026);
      }
      if(z===bay){
        // The upper flight is visible. The enclosed lower passage is
        // below the terrain and represented by its shaded landing.
        const u=d=>x+.026*d;
        box(x,level+.135,z,1.88,.084,6.1,0x202832,.026);
        for(let j=0;j<8;j++){
          const d=-2.88+.285*j;
          box(u(d),level+1.25-j*.142,z+d,1.806,.148,.291,0x827976,.026);
          box(u(d),level+1.326-j*.142,z+d+.122,1.78,.007,.032,0xdbc078,.026);
        }
        for(const s of [-1,1]){
          box(x+.904*s,level+1.245,z,.089,2.31,6.11,0x898580,.026);
          beam([u(-3)+s*.91,level+2.431,z-3],[u(3)+s*.91,level+2.431,z+3],.048,steel);
          beam([u(-3)+s*.8,level+2.228,z-3],[x+s*.8,level+.878,z],.025,steel);
          box(u(-2.72)+s*.906,level+2.67,z-2.72,.074,2.55,.084,steel);
        }
        box(u(3),level+1.92,z+3,1.88,1.08,.12,steel);
        box(u(1.5),level+2.47,z+1.49,1.954,.14,3.21,steel,.026);
        box(u(1.5),level+2.58,z+1.49,1.954,.103,3.2,snow,.026);
        box(u(-2.72),level+3.744,z-2.72,2.01,.439,.139,steel);
        const guide=panel(root,u(-2.72),level+3.744,z-2.799,1.974,.391,(c,W,H)=>{
          c.fillStyle='#ffd459';c.fillRect(0,0,W,H);c.fillStyle='#28282d';
          c.textAlign='center';c.font='bold '+H*.59+'px sans-serif';c.fillText('↓ 改札・出口   Exit',W*.5,H*.71,W*.92);
        },Math.PI);guide.name='Shop sign';
        lamps.push([u(-2.72),level+3.493,z-2.71,4.8,0,.76]);
      }
      for(const u of [a+.29,b-.29])box(u,level+1.386,z,.175,.016,2.053,0xeabb36,.026);
      for(const [s,u] of [[1,a],[-1,b]]){
        box(u+s*.092,level+1.388,z,.148,.009,1.94,0xb3b6b3,.026);
        if(z>=185&&z<=235&&k===1&&s===-1)for(let j=-6;j<=6;j++)
          box(u-.29+j*.004,level+1.399,z+j*.15,.168,.01,.023,0xdbb659,.026);
      }
      if(z<163||z>305)continue;
      box(x,level+5.17,z,w+.3,.28,2.06,steel,.026);
      box(x,level+5.432,z,w+.34,.26,2.06,snow,.026);
      for(const t of [-.37,-.21,0,.21,.37])box(x+t*w,level+5.003,z,.063,.084,2.06,0x64625b,.026);
      if((z-lo)%10===0){
        for(const s of [-1,1])box(x+s*.076,level+3.26,z,.035,3.75,.223,0x485553);
        box(x,level+1.52,z,.36,.25,.37,steel);
        const az=z-.43,bronze=0x735637;
        beam([x,level+4.23,z],[x,level+4.23,az],.03,bronze);
        beam([x,level+4.23,az],[x,level+4.07,az],.018,bronze);
        for(const [dy,r] of [[4.035,.21],[3.65,.138],[3.59,.104]])
          beam([x,level+dy,az],[x,level+dy+.045,az],r,bronze);
        B.orb(x,level+3.86,az,.123,.205,.123,0xffdf9e);
        for(const q of [-1,1])beam([x+q*.12,level+3.66,az],[x+q*.16,level+4.04,az],.011,bronze);
        lamps.push([x,level+3.86,az-.114,6,0]);
        const bulb=new T.Mesh(new T.SphereGeometry(.124,12,10),new T.MeshBasicMaterial({color:0xffe6af}));
        bulb.position.set(x,level+3.86,az);bulb.scale.y=1.66;root.add(bulb);
        if(k===4&&[175,195,225,255].includes(z)){
          box(x,level+2.74,z-.148,.333,1.54,.081,0x142e59);
          panel(root,x,level+2.74,z-.19,.326,1.52,(c,W,H)=>{
            c.scale(W/100,H/460);c.fillStyle='#16325d';c.fillRect(0,0,100,460);
            c.strokeStyle='#e8d19f';c.lineWidth=2;c.strokeRect(4,4,92,452);
            c.fillStyle='#fff5da';c.textAlign='center';c.font='bold 56px "Yu Mincho",serif';
            [...'裕次郎ホ丨ム'].forEach((s,i)=>c.fillText(s,50,59+i*61));
            for(const a of [[[24,421],[48,382],[48,421]],[[52,417],[52,393],[78,417]],[[17,426],[82,426],[67,437],[30,437]]]){
              c.beginPath();for(const p of a)c.lineTo(...p);c.fill();}
          },Math.PI).name='Shop sign';
        }
        box(x,level+3.2,z,.154,3.8,.164,steel);
        box(x,level+4.98,z,w,.17,.132,steel);
        for(const d of [-1,1])beam([x,level+4.25,z],[x+d*w*.32,level+5.08,z],.06,steel);
        box(x,level+2.38,z,.161,.43,.17,0x2f714c);
      }
    }
    const mid=z=>span(z,k).reduce((a,b)=>a+b)*.5;
    const x=k===4?mid(140)-.45:mid(140),y=level+3.12;
    for(const s of [-1,1])box(x,level+2.41,140+s*1.47,.115,2.2,.118,steel);
    box(x,y,140,.182,1.53,3.61,steel);box(x,y+.774,140,.25,.035,3.706,steel);
    for(let j=0;j<=40;j++)B.orb(x,y+.82,138.24+j*.088,.153,.096+.025*Math.sin(.23*j),.176,snow);
    function signAt(cx,cy,cz,w,h,t){
      for(const sign of [-1,1]){
        const p=panel(root,cx+sign*t,cy,cz,w,h,(c,W,H)=>{
          c.scale(W/800,H/400);
          c.fillStyle='#f8f6e9';c.fillRect(0,0,800,400);
          const label=(a,size,x,y,weight='bold')=>{c.font=weight+' '+size+'px sans-serif';c.fillText(a,x,y)};
          c.fillStyle='#162332';c.textAlign='center';label('お た る',94,400,108);label('小　樽',54,400,187);
          c.lineWidth=7;c.strokeStyle='#ac4026';c.beginPath();c.arc(696,149,53,0,2*Math.PI);c.stroke();
          label('S',42,696,145);label('15',46,696,185);
          c.beginPath();for(const v of [[12,247],[58,216],[742,216],[788,247],[742,277],[58,277]])c.lineTo(...v);
          c.fillStyle='#198757';c.fill();c.fillStyle='white';
          label('Otaru',51,400,265,'500');
          for(const i of [-1,1]){
            c.fillStyle='white';c.beginPath();c.arc(400+i*298,247,23,0,2*Math.PI);c.fill();
            c.fillStyle='#192637';c.textAlign=i<0?'left':'right';
            label(i===sign?'しおや':'みなみおたる',43,400+i*352,340);
            label(i===sign?'Shioya':'Minami-Otaru',30,400+i*352,377,'500');
          }
        },sign*Math.PI/2);p.name='Shop sign';
      }
    }
    signAt(x,y,140,3.52,1.44,.098);
    if(k===1){
      const u=247.72,v=187.24;
      for(const t of [-.9,.9])beam([u,level+4.53,v+t],[u,level+5.03,v+t],.026,steel);
      box(u,level+4.012,v,.178,1.16,2.296,0x627077);
      signAt(u,level+4.012,v,2.215,1.075,.096);
    }
    for(const z of [179,251,284]){
      box(mid(z),level+4.36,z,1.69,.49,.11,steel);
      text(root,mid(z),level+4.36,z-.06,1.65,.44,(k===1?'2     小樽     1':z>224?'5     小樽     4':'4   のりば'),'#233a42','white',Math.PI);
    }
  }
  // Catenary portals span the full turnout fan and stay outside the loading gauge.

  const railsAt=z=>data.rail.flatMap(([,r])=>polyAt(r,z)).sort((a,b)=>a-b);
  trackside(B,edge,bed,railsAt,lamps);
  for(let z=21;z<604;z+=37){
    const h=bed(z),lo=edge(z,-1)+1.28,hi=z>103&&z<209?260.61+(z-103.7)*.034:edge(z,1)-1.19;
    gantry(B,lo,hi,h,z,lamps);
    for(const u of [lo,hi])beam([u,h-.43,z],[u,h+7.77,z],.135,steel);
    for(const y of [6.91,7.62])beam([lo,h+y,z],[hi,h+y,z],.071,steel);
    for(let u=lo;u<hi-1;u+=2){
      beam([u,h+6.91,z],[u+1,h+7.62,z],.039,steel);
      beam([u+1,h+7.62,z],[Math.min(hi,u+2),h+6.91,z],.039,steel);
    }
    const tracks=railsAt(z);
    if(hi-lo>46){
      const slot=tracks.slice(1).map((x,j)=>(x-tracks[j]>4.64?(x+tracks[j])*.5:null))
        .filter(x=>x>lo+10&&x<239).sort((a,b)=>Math.abs(a-(lo+hi)/2)-Math.abs(b-(lo+hi)/2))[0];
      if(slot){
        beam([slot,h,z],[slot,h+7.68,z],.134,0x86827b);
        box(slot,h+.28,z,.538,.76,.545,0x776d63);
        for(const s of [-1,1])beam([slot,h+5.76,z],[slot+s*1.39,h+6.94,z],.046,steel);
        if(z%2===0){
          box(slot,h+5.18,z-.266,.39,.34,.45,steel);
          lamps.push([slot,h+4.995,z-.334,15,1,.69]);
        }
      }
    }
    for(const [i,x] of tracks.entries()){
      if(i&&tracks[i]-tracks[i-1]<1.35)continue;
      beam([x,h+6.18,z],[x,h+6.91,z],.034,steel);
      const s=i%2?-1:1;
      beam([x,h+6.27,z],[x+s*.91,h+5.691,z],.027,steel);
      beam([x+s*.91,h+5.691,z],[x,h+5.48,z],.022,steel);
      for(let j=0;j<4;j++)beam([x,h+6.36+j*.075,z],[x,h+6.4+j*.075,z],.088,ivory);
    }
  }
  // Relays, switch mechanisms, mast markings and compact trackside signals.
  for(const z of [-240,-122,-75,52,86,152,278,350,404,445,483]){
    const h=bed(z),a=edge(z,-1)+1.73;
    box(a,h+.66,z,.73,1.28,.448,0x899399);
    box(a,h+1.35,z,.77,.153,.568,snow);
    box(a+.404,h+.73,z,.054,.73,.339,0xa5a997);
    beam([a,h,z-1.5],[a,h+3.95,z-1.5],.061,steel);
    box(a,h+3.55,z-1.5,.421,1.09,.371,0x26303a);
    for(let j=0;j<3;j++)for(const d of [-1,1]){
      box(a,h+3.373+j*.32,z-1.5+.25*d,.337,.042,.238,0x33333b);
      if(j===0){
        const lens=new T.Mesh(new T.SphereGeometry(.096,10,6),new T.MeshBasicMaterial());
        lens.material.color.setRGB(2.72,.034,.009);lens.scale.z=.25;
        lens.position.set(a,h+3.236,z-1.5+.249*d);root.add(lens);
      }
      B.orb(a,h+3.236+j*.32,z-1.5+.189*d,.128,.128,.062,j===0?0xef3822:0x21333a);
    }
  }
  for(const z of [122,160,213,298,314]){
    const [a,b]=span(z,1),x=(a+b)*.5;
    for(const t of [-.716,.716])box(x,level+1.623,z+t,.418,.48,.066,steel);
    for(const s of [-1,0,1])box(x+s*.156,level+1.86,z,.149,.07,2.199,0x8b5b37);
    box(x-.24,level+2.056,z,.044,.293,2.21,0x82593b);
  }
  const service=commuter(root,level,blockers,batch,panel,night,data.rail,bed);
  const [a,b]=span(154,1);
  service.stairs={x:(a+b)*.5,y:level,z:154};
  return service;
}

// The city mesh samples distant blocks sparsely. Restore missing mapped
// footprints as a single roof/solid mesh, with filtered window bands.
export function uplandHomes(data,root,world,terrainAt,batch,night){
  const B=batch(root);
  const colors=[0x826860,0xa78d76,0xbeb1a1,0x887870,0x556374,0x748388,0x9e8e72,0x964b42];
  for(const [id,r] of data.distant){
    const y=r.map(([x,z])=>{const w=world(x,0,z);return terrainAt(w.x,w.z);});
    const top=Math.max(...y)+5.04+id%5*.41;
    const pts=r.map(([x,z])=>[x,top,z]);
    const tint=colors[id%colors.length];
    for(let i=0;i<r.length;i++){
      const j=(i+1)%r.length,base=Math.min(y[i],y[j])-3.7;
      B.face([pts[i],[r[i][0],base,r[i][1]],[r[j][0],base,r[j][1]],pts[j]],tint,[.93,.46,.46,.93]);
    }
    if(r.length===4&&id%3!==0){
      const ridge=(i,j)=>[(r[i][0]+r[j][0])*.5,top+2.06,(r[i][1]+r[j][1])*.5];
      const a=ridge(0,1),b=ridge(2,3);
      B.face([pts[0],pts[1],a],tint);B.face([pts[2],pts[3],b],tint);
      B.face([pts[0],a,b,pts[3]],snow);
      B.face([a,pts[1],pts[2],b],id%5===0?0x465668:snow);
    }else{
      for(const tri of T.ShapeUtils.triangulateShape(r.map(p=>new T.Vector2(...p)),[]))
        B.face(tri.map(i=>pts[i]),snow);
    }
  }
  const mesh=B.finish();mesh.castShadow=false;mesh.name='Hillside homes';
  mesh.material.onBeforeCompile=s=>{
    s.uniforms.twilight=night;
    s.vertexShader='varying vec3 lot;varying vec3 axis;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlot=position;axis=normal;');
    s.fragmentShader='varying vec3 lot;varying vec3 axis;uniform float twilight;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      if(abs(axis.y)<.08){
        vec2 g=vec2(dot(lot.xz,vec2(axis.z,-axis.x))/3.6,lot.y/3.1);
        vec2 a=abs(fract(g)-.5)-vec2(.262,.19);
        float filt=length(fwidth(g))+.01;
        float win=mix(1.-smoothstep(-filt,filt,max(a.x,a.y)),.21,smoothstep(.3,.75,filt));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.06,.097,.17),win*.79);
        float lit=step(.7,fract(sin(dot(floor(g),vec2(1.79,8.13)))*431.57));
        totalEmissiveRadiance+=vec3(.84,.461,.183)*twilight*win*lit*(.22+.68*fract(sin(dot(floor(g),vec2(.73,7.139)))*172.917));
      }`);
  };
}
