import * as T from 'three';

// Station wing, in metres. +X faces the square, -Z reads left to right.
// Local geometry is batched with the station. Labels, reflections and
// depth-separated printed packs use one atlas, independent of the camera.
const brass=0xc99b56,wood=0x54332c,trim=0x31343a,snow=0xe2eaf3;
function prints(root,night){
 const cv=document.createElement('canvas');cv.width=2048;cv.height=2048;
 const c=cv.getContext('2d'),pos=[],uv=[],idx=[],gain=[];
 let tx=4,ty=4,row=0;
 function tile(w,h,paint){
   if(tx+w>2044){tx=4;ty+=row+8;row=0}
   if(ty+h>2044)throw Error('Station print atlas overflow');
   c.save();c.translate(tx,ty);c.beginPath();c.rect(0,0,w,h);c.clip();
   c.textAlign='center';c.textBaseline='middle';
   const rect=(x,y,l,b,k)=>{c.fillStyle=k;c.fillRect(x,y,l,b)};
   const text=(x,y,t,size,k='#fff3d1',style='bold ',font='"Yu Gothic", sans-serif',width=w)=>{
     c.fillStyle=k;c.font=style+size+'px '+font;c.fillText(t,x,y,width);
   };
   paint(c,rect,text);c.restore();
   const a=(tx+.5)/2048,b=(tx+w-.5)/2048,t=1-(ty+.5)/2048,d=1-(ty+h-.5)/2048;
   row=Math.max(row,h);tx+=w+8;
   return (x,y,z,W,H,e=.62)=>{
      const i=pos.length/3;
      pos.push(x,y-H/2,z+W/2,x,y-H/2,z-W/2,x,y+H/2,z-W/2,x,y+H/2,z+W/2);
      uv.push(a,d,b,d,b,t,a,t);idx.push(i,i+1,i+2,i,i+2,i+3);gain.push(e,e,e,e);
   };
 }
 function finish(){
   const g=new T.BufferGeometry();
   g.setIndex(idx);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
   g.setAttribute('power',new T.Float32BufferAttribute(gain,1));g.computeVertexNormals();
   const tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
   const m=new T.MeshStandardMaterial({map:tex,roughness:.56,alphaTest:.22});
   m.onBeforeCompile=s=>{
     s.uniforms.shopNight=night;
     s.vertexShader='attribute float power; varying float watts;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nwatts=power;');
     s.fragmentShader='uniform float shopNight; varying float watts;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*watts*(.16+.96*shopNight);');
   };
   const group=new T.Group(),mesh=new T.Mesh(g,m);group.add(mesh);root.add(group);
 }
 return {tile,finish};
}
function ramp(c,x,y,tones){
 const g=c.createLinearGradient(0,0,x,y);tones.forEach((t,i)=>g.addColorStop(i/(tones.length-1),t));return g;
}
// A little blue-hour canal illustration for the biscuit tins and poster.
function canal(c,x,y,w,h){
 c.save();c.translate(x,y);c.scale(w/240,h/160);
 c.fillStyle=ramp(c,0,160,['#203862','#739abd','#eeae8a','#47658b','#273f65']);c.fillRect(0,0,240,160);
 for(let i=0;i<6;i++){
   let u=i*41,b=85+Math.sin(i*8)*12;
   c.fillStyle=i%2?'#503a41':'#63474a';c.fillRect(u,b,41,111-b);
   c.fillStyle='#f0ebd4';c.fillRect(u,b,41,4);
   for(let j=0;j<4;j++){c.fillStyle='#ffb354';c.fillRect(u+j*10+4,97,5,8);}
 }
 for(const u of [18,102,202]){
   c.fillStyle='#191e37';c.fillRect(u,65,3,53);c.fillRect(u-4,54,11,14);
   c.fillStyle='#fff0a2';c.fillRect(u-2,56,7,10);
   for(let i=1;i<=12;i++){c.fillStyle='#fbb37e92';c.fillRect(u-3+3*Math.cos(i),114+3.65*i,7+i*.4,2)}
 }
 c.fillStyle='#fff';for(let i=0;i<90;i++)c.fillRect((43*i*i)%240,(13*i)%112,1.4,1.4);
 c.restore();
}
const mincho='"Yu Mincho","SimSun",serif';
export function stationGifts(root,B,ground,lamps,blockers,night){
 const {box,beam,orb}=B,{tile,finish}=prints(root,night),z0=146.8,h=ground(288.7,z0);
 const b=(x,y,z,...r)=>box(x,h+y,z,...r);
 const glint=tile(16,16,(c,r)=>r(0,0,16,16,'#ffdc8c'));
 // Remove the old solid frontage. The shop windows now have a 52 cm
 // reveal, deep walnut shelves, a warm back panel and separate glazing.
 b(287.943,1.58,z0,.204,3.93,7.57,0x76533c);
 b(288.397,.054,z0,.91,.429,7.51,0x666366);
 b(288.448,2.9,z0,.947,.757,7.52,wood);
 b(288.776,3.319,z0,1.658,.154,7.7,trim);
 b(288.777,3.451,z0,1.712,.127,7.76,snow);
 for(let j=0;j<26;j++)orb(289.55,h+3.466,143.096+j*.294,.147,.071+.024*Math.sin(j*2.1),.261,snow);
 const title=tile(1800,166,(c,r,t)=>{
   r(0,0,1800,166,ramp(c,0,166,['#491e20','#803235','#63262c']));
   for(let i of [8,157])r(10,i,1780,2,'#e5b476');
   t(439,82,'小 樽 み や げ',91,'#fff0cc','bold ',mincho);
   t(1371,82,'北 海 道 銘 菓',91,'#fff0cc','bold ',mincho);
   c.strokeStyle='#efc788';c.lineWidth=2;
   c.beginPath();c.arc(900,83,58,0,Math.PI*2);c.stroke();
   t(900,84,'雪',61,'#efd7a5','bold ',mincho);
   for(const u of [112,770,1030,1692])t(u,82,'✦',27,'#ecbc83');
 });
 title(288.93,h+2.942,z0,7.35,.65,.77);
 for(let y of [2.587,3.28])b(288.928,y,z0,.043,.03,7.52,brass);
 for(let j=0;j<37;j++)b(288.88,3.232,143.162+j*.201,1.372,.027,.037,wood);
 for(let z of [143.43,145.55,147.95,150.17]){
    beam([289.419,h+3.196,z],[289.419,h+3.251,z],.073,trim);
    lamps.push([289.419,h+3.175,z,4.3,0,.39]);
 }
 // Glazed brown tiles, laid in offset courses with visible grout.
 for(const [z,w] of [[143.183,.26],[144.826,1.385],[147.625,.281],[150.411,.276]]){
   b(288.429,1.298,z,.841,2.599,w,0xa58772);
   for(let j=0;j<26;j++)for(let u=-w/2-.123*(j%2);u<w/2;u+=.246){
      const a=Math.max(-w/2,u),d=Math.min(w/2,u+.246);if(d-a<.011)continue;
      b(288.853,.05+j*.098,z+(a+d)/2,.038,.092,d-a-.006,[0xa36641,0xb57953,0xb87751,0x895239][(j+Math.round((u+2)*120))%4]);
   }
 }
 const glow=tile(160,296,(c,r,t)=>{
    r(0,0,160,296,ramp(c,0,296,['#ffdea0','#aa633b','#624134','#302427']));
    for(let j=0;j<16;j++)r(j*11,0,2,296,'#fff3bb1c');
    r(0,26,160,1,'#eec181');t(80,15,'OTARU  •  HOKKAIDO',9);
 });
 const names=['雪あかり','北のミルク','運河の月','余市りんご','小樽バター','生ショコラ'];
 const colors=['#284575','#ffeed7','#1a5457','#9c3834','#e8b04e','#49303e'];
 const packs=names.map((name,j)=>tile(134,106,(c,r,t)=>{
    const type=j===1||j===4?'#603c2a':'#fff5d5';r(0,0,134,106,colors[j]);
    if(j===0||j===2)canal(c,2,56,130,48);
    else {t(67,78,['','MILK  COOKIE','','APPLE  PIE','BISCUIT','CACAO  72%'][j],9,type);r(20,64,94,2,type)}
    t(67,18,'北  海  道',11,type);t(67,42,name,20,type,'bold ',mincho,118);
    c.strokeStyle=type;c.strokeRect(4,4,126,98);
 }));
 const price=tile(112,45,(c,r,t)=>{r(0,0,112,45,'#fff5d8');r(0,0,8,45,'#bc3728');t(59,24,'¥ 1,080',24,'#37262a')});
 const glass=new T.MeshStandardMaterial({color:0x758799,opacity:.135,transparent:true,depthWrite:false,roughness:.16});
 function pane(x,y,z,w,H){
   const m=new T.Mesh(new T.PlaneGeometry(w,H),glass);m.rotation.y=Math.PI/2;m.position.set(x,h+y,z);root.add(m);
 }
 for(const [z,w] of [[149.011,2.473],[143.732,.77]]){
   glow(288.064,h+1.386,z,w,2.252,.86);
   b(288.447,.393,z,.711,.374,w,wood);
   for(let j=0;j<Math.floor(w/.09);j++)b(288.805,.401,z-w*.5+.06+.09*j,.024,.306,.021,0x946a42);
   for(let j=0;j<3;j++){
     const y=.634+j*.478,n=w>1?[7,8,6][j]:2;
     b(288.423,y,z,.552,.071,w,wood);
     glint(288.707,h+y-.014,z,w*.967,.013,1.79);
     for(let l=0;l<n;l++){
       const W=w/n*.845,P=z+(l-(n-1)*.5)*w/n,kind=(j*2+Math.floor(l/2))%names.length;
       const H=.194+.05*Math.cos(kind*3.11+l);
       const stacked=kind%3===0&&l%2;
       if(stacked)for(let k=0;k<2;k++)b(288.449,y+.066+k*.063,P,.274,.058,W+.008,colors[kind]);
       const center=y+.038+H*.5+(stacked?.126:0),X=288.511+.035*Math.cos(l);
       b(X,center,P,.189,H,W,colors[kind]);packs[kind](X+.097,h+center,P,W,H,.79);
       if(!(l%2))price(288.711,h+y+.045,P,.115,.047,.73);
     }
   }
   for(const s of [-1,1])b(288.773,1.419,z+s*w*.5,.093,2.274,.043,trim);
   b(288.78,2.449,z,.085,.057,w,brass);
   glint(288.572,h+2.346,z,w*.889,.023,2.14);
   pane(288.794,1.52,z,w,1.83);
 }
 const doorZ=146.505;
 // Through the door, a second plane of souvenir shelves beyond the lobby.
 const lobby=tile(366,420,(c,r,t)=>{
    r(0,0,366,420,ramp(c,0,420,['#ffd897','#976345','#584440','#2b2a30']));
    for(let i=0;i<5;i++)r(16+i*79,0,6,318,'#79513a');
    for(let j=0;j<4;j++)for(let i=0;i<15;i++){
     let x=7+i*24,y=117+j*47;
     r(x,y,20,31,colors[(j*j+Math.floor(i/3))%6]);r(x+5,y+5,10,18,'#eed4a3');
     r(x,y+31,25,4,'#c69560');
    }
    r(76,21,214,46,'#704635');t(183,44,'北海道の お菓子',21);
    r(0,314,366,106,ramp(c,0,420,['#b38d59','#513a32']));
 });
 lobby(288.053,h+1.282,doorZ,1.97,2.43,.56);
 for(const s of [-1,1]){
   let z=doorZ+s*.489;
   b(288.736,.385,z,.076,.351,.93,wood);
   for(const u of [-1,1]){
     b(288.738,1.316,z+u*.457,.069,2.306,.061,wood);
     b(288.782,1.32,z+u*.422,.014,2.301,.009,brass);
   }
   for(const y of [.543,2.155,2.481])b(288.751,y,z,.071,.071,.952,wood);
   pane(288.75,1.508,z,.838,1.903);
   const u=z-s*.367;
   for(let y of [.928,1.406])beam([288.755,h+y,u],[288.846,h+y,u],.018,brass);
   beam([288.846,h+.889,u],[288.846,h+1.444,u],.019,brass);
   b(288.791,2.303,z,.02,.241,.021,brass);
 }
 const opening=tile(240,124,(c,r,t)=>{
    r(0,0,240,124,'#20534d');t(120,44,'営 業 中',46);t(120,91,'O P E N',20);
    c.strokeStyle='#f3daa4';c.strokeRect(6,6,228,112);
 });
 opening(288.787,h+1.532,145.989,.408,.211,.77);
 for(const d of [-.156,.156])beam([288.785,h+1.635,145.989+d],[288.785,h+1.772,145.989],.004,brass);
 const poster=tile(252,358,(c,r,t)=>{
    r(0,0,252,358,'#ffe9bd');canal(c,5,5,242,269);
    t(126,51,'冬 の 小 樽',38,'#fff','bold ',mincho);t(126,84,'O T A R U',16);
    t(126,303,'雪あかりの路',28,'#443044','bold ',mincho);t(126,337,'H O K K A I D O',13,'#624753');
 });
 poster(288.783,h+1.513,147.076,.492,.7,.87);
 b(288.656,.185,doorZ,.51,.198,1.972,0x666568);
 const matY=ground(289.215,doorZ);
 box(289.215,matY+.025,doorZ,.617,.061,1.622,0x493c34);
 for(let j=0;j<14;j++)box(288.94+j*.042,matY+.057,doorZ,.013,.007,1.52,0x866347);
 // Pine sprigs and warm pin-lights across the shop entrance.
 for(let i=0;i<34;i++){
   const z=145.562+i*.058,y=h+2.502-.121*Math.sin(Math.PI*i/33);
   orb(288.887,y,z,.044,.057,.077,i%2?0x254638:0x365b42);
   if(i%3===0)glint(288.938,y-.012,z,.019,.021,4.5);
   if(i%7===1)orb(288.926,y-.041,z,.026,.027,.026,0xbd3e32);
 }
  // Freestanding menu and evergreen on the window side of the door.
 const menu=tile(259,346,(c,r,t)=>{
   r(0,0,259,346,'#183d36');c.strokeStyle='#dbca96';c.lineWidth=1.9;
   c.strokeRect(9,8,241,330);t(130,39,'冬 季 限 定',25,'#ffe29a');
   t(129,81,'バターサンド',29,'#fff8de','bold ',mincho);
   t(129,112,'Butter  Sandwich',19,'#f2cf86','italic ','Georgia');
   c.save();c.translate(128,199);c.rotate(-.19);
   for(const [y,k] of [[35,'#b46b39'],[29,'#e6b265'],[18,'#f4dfa3'],[8,'#fff3ce'],[-5,'#bc7137'],[-13,'#e9ac57']]){
      c.fillStyle=k;c.beginPath();c.ellipse(0,y,68,31,0,0,Math.PI*2);c.fill();
   }
   t(0,-12,'小 樽',20,'#965426','bold ',mincho);
   for(const x of [-32,0,42])t(x,42,'●',13,'#622d32');
   c.restore();t(34,165,'✦',21);t(209,218,'✦',18);
   t(130,295,'北海道産バター使用',21);
 });
 const mx=289.461,mz=148.49,g=ground(mx,mz);
 box(mx,g+.608,mz,.054,.758,.587,0x966041);
 menu(mx+.029,g+.601,mz,.518,.692,.37);
 for(const s of [-1,1]){
   const z=mz+s*.277;
   beam([mx,ground(mx,z),z],[mx,g+.999,z],.022,wood);
   beam([mx-.326,ground(mx-.326,z),z],[mx,g+.936,z],.019,wood);
   beam([mx-.236,g+.275,z],[mx,g+.275,z],.004,brass);
 }
 const x=289.32,z=149.335,y=ground(x,z);
 beam([x,y-.05,z],[x,y+.37,z],.237,0x685144);
 for(const a of [.044,.316])beam([x,y+a,z],[x,y+a+.044,z],.247,trim);
 orb(x,y+.377,z,.232,.063,.234,snow);
 beam([x,y+.38,z],[x,y+1.253,z],.036,wood);
 for(let j=0;j<42;j++){
   const a=j*2.399,h=.452+j*.02,r=.285-j*.0055,k=Math.cos(a),l=Math.sin(a);
   beam([x,y+h+.132,z],[x+r*k,y+h,z+r*l],.012,wood);
   for(const t of [.43,.72,1])orb(x+t*r*k,y+h+.103*(1-t),z+t*r*l,.081,.059,.094,j%2?0x315941:0x20503c,a);
   if(j%4===1)orb(x+.79*r*k,y+h+.088,z+.79*r*l,.084,.033,.085,snow);
   if(j%5===3)orb(x+r*k,y+h-.056,z+r*l,.028,.034,.028,j%2?brass:0xc55331);
 }
 blockers.push({ring:[[288.94,148.177],[289.736,148.177],[289.736,149.754],[288.94,149.754]],top:y+1.51});

 const vx=289.34,vz=144.85,H=ground(vx,vz),red=0xb93127,cream=0xf6ead4;
 const item=(x,y,u,...r)=>box(vx+x,H+y,vz-u,...r);
 const dot=(x,y,u,...r)=>orb(vx+x,H+y,vz-u,...r);
 const label=(decal,x,y,u,w,d,g)=>decal(vx+x,H+y,vz-u,w,d,g);
 // A recessed sample window, three selection rails, IC, coins, bills,
 // return lever and a lower product flap. The plinth follows the snow.
 for(const u of [-.445,.445])item(0,.04,u,.687,.162,.117,trim);
 item(-.09,1.018,0,.572,1.849,1.194,red);
 item(.274,.492,0,.203,.793,1.185,red);
 item(.279,1.887,0,.218,.126,1.185,red);
 for(const s of [-1,1])item(.279,1.367,.57*s,.209,1.019,.048,red);
 const field=tile(128,156,(c,r)=>r(0,0,128,156,ramp(c,0,156,['#c2dabf','#fffff4','#88afbe'])));
 label(field,.201,1.355,0,1.10,.961,.78);
 const drinks=[['天然水','#bcdeee','#1955a0',1],['緑茶','#84aa49','#164213',1],['レモン','#f6ca45','#78460d',1],['Cola','#a6262a','#fff4df',0],
    ['ミルク','#ffeedb','#2167af',0],['珈琲','#513628','#ffe29d',0],['紅茶','#db7135','#fff',1],['BLACK','#192532','#fbefdc',0],['桃','#ec96ad','#98262e',1],['ココア','#8d4827','#ffe9c4',0]];
 const decals=drinks.map(([name,k,f])=>tile(68,91,(c,r,t)=>{
    r(0,0,68,91,k);r(0,60,68,2,f);
    t(34,18,'✦',19,f);t(34,43,name,21,f,'bold ',mincho,63);t(34,75,'北海道',12,f);
    r(0,0,68,91,ramp(c,68,0,['#10192c48','#ffffff40','#ffffff00','#0c142846']));
 }));
 const rails=['つめた〜い','あったか〜い'].map((t,i)=>tile(180,50,(c,r,tx)=>{
    r(0,0,180,50,i?'#d13b23':'#1261b5');tx(66,25,t,18);tx(146,25,i?'140':'150',22);
 }));
 const rows=[[4,5,5,7,7,6,6,9,9,1],[0,8,8,2,3,3,4,4,7,7],[0,0,1,1,6,6,2,2,8,3]];
 rows.forEach((row,r)=>{
   const y=.953+r*.31;
   item(.284,y-.034,0,.199,.075,1.091,0xedeadf);
   row.forEach((id,j)=>{
     const u=(j-4.5)*.1062,drink=drinks[id],k=drink[1],a=drink[3]?.16:.143;
     const tin=(y1,y2,r,k)=>beam([vx+.289,H+y+y1,vz-u],[vx+.289,H+y+y2,vz-u],r,k);
     tin(.008,a,.036,k);
     if(drink[3]){dot(.289,y+a,u,.036,.032,.036,k);tin(a+.021,a+.047,.02,cream)}
     else tin(a,a+.008,.036,0xbbc1bb);
     label(decals[id],.326,y+.078,u,.059,.11,.9);
     label(rails[+!r],.387,y-.014,u,.106,.028,1.21);
     dot(.397,y-.052,u,.017,.016,.037,trim);
     dot(.409,y-.053,u,.009,.009,.027,r?0x6bc9ee:0xeb6333);
   });
 });
 pane(vx+.357,H-h+1.352,vz,1.091,.959);
 const header=tile(562,54,(c,r,t)=>{r(0,0,562,54,'#a91e21');t(281,27,'✦   H O K K A I D O    D R I N K S   ✦',22)});
 label(header,.393,1.89,0,1.149,.11,.74);
 const ad=tile(310,176,(c,r,t)=>{
    r(0,0,310,176,'#b42122');t(137,52,'北のミルク',46,'#fff8e3','bold ',mincho);
    t(128,101,'HOKKAIDO   MILK',19);c.fillStyle='#fff1d8';c.beginPath();c.moveTo(0,153);
    c.bezierCurveTo(132,186,227,115,310,94);c.lineTo(310,176);c.lineTo(0,176);c.fill();
 });
 label(ad,.379,.657,-.234,.625,.35,.39);
 item(.386,.679,.32,.046,.377,.371,trim);
 const pay=tile(196,186,(c,r,t)=>{
    r(0,0,196,186,'#384049');r(12,10,166,36,'#191b21');t(95,31,'販売中　 0 円',24,'#c8f595');
    r(11,62,77,88,'#466779');t(47,109,'IC',34,'#9ce6f3');
    t(139,162,'1000 円',12);
 });
 label(pay,.412,.68,.326,.355,.337,1.18);
 item(.427,.60,.40,.032,.026,.154,0x151c25);
 dot(.426,.724,.409,.017,.039,.039,0xc7b492);
 item(.444,.724,.409,.008,.005,.053,trim);
 dot(.419,.473,.419,.019,.032,.031,brass);
 item(.441,.471,.438,.019,.012,.064,trim);
 item(.389,.319,-.098,.047,.194,.81,trim);
 item(.417,.35,-.098,.017,.094,.738,0x586263);
 item(.424,.235,-.098,.038,.022,.803,0xb3bab6);
 item(.394,.325,.426,.046,.123,.135,trim);
 for(let j=0;j<8;j++)item(.379,.152,.08*j-.29,.012,.024,.056,trim);
 // Sheltered machine: a light drift on the exposed top lip, never on controls.
 for(let i=0;i<9;i++)dot(.31,1.95,i*.12-.475,.091,.027+.013*Math.sin(i*5.3),.132,snow);
 lamps.push([vx+.27,H+1.798,vz,3.22,1,.4]);
 blockers.push({ring:[[288.94,144.24],[289.79,144.24],[289.79,145.46],[288.94,145.46]],top:H+2});
 finish();
}
