// Inaho road frontage. Plot 561925532 runs obliquely to Route 5;
// the path at v=65.7 leads off the pavement. Shop fittings are interpretive.
export function frontage({B,root,panel,ground,g,lamps}){
 const {box,beam}=B,snow=0xe2eaf3,ink=0x354047;
 const path=(q,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();for(const p of q)g.lineTo(...p);g.stroke()};
 g.save();g.lineJoin=g.lineCap='round';
 const route=[[340,65.8],[344.45,62],[344.85,46],[344.8,27],[341,23]];
 for(const line of [route,[[337.5,30],[341,32],[346.4,32]],[[330,46],[337,47],[347,47]]]){
   path(line,'#9bafbf99',2.45);path(line,'#b7c7d6',1.95);
   g.setLineDash([.26,.36]);path(line,'#8295a4',.24);g.setLineDash([]);
 }
 for(const z of [27.79,33.8,57.79]){
   for(const u of [-.69,.69])path([[347.2+u,z+1.9],[347.28+u,z-1.9],[347.74+u,z-3.3],[349.64+u,z-5.9]],'#889daf',.35);
   path([[347.92,z+2.49],[346.11,z+2.49],[346.11,z-.68]],'#f2eee1',.13);
 }
 g.restore();
 function plaque(p,w,h,txt,bg,ang,sub=''){
   panel(root,...p,w,h,(c,W,H)=>{
     c.fillStyle=bg;c.fillRect(0,0,W,H);c.fillStyle='#ffe9c2';
     c.textAlign='center';c.textBaseline='middle';
     if(w<h){c.font='bold '+W*.75+'px serif';[...txt].forEach((v,i)=>c.fillText(v,W/2,(i+1)*H/(txt.length+1)));return}
     c.font='bold '+H*(sub?.49:.68)+'px serif';c.fillText(txt,W*.5,H*(sub?.365:.5),W*.89);
     if(sub){c.font='bold '+H*.146+'px sans-serif';c.fillText(sub,W*.5,H*.775,W*.82)}
   },ang).name='Shop sign';
 }
 for(const [x,z,a,w,label,sub,cloth] of [
   [328,47.41,1.125,6.3,'海 鮮 食 堂','小 樽　 O T A R U','#224356'],
   [339.37,65.69,1.535,3.85,'小樽三角市場','SANKAKU MARKET','#902e23']]){
   const s=Math.sin(a),c=Math.cos(a),y=ground(x+s,z+c);
   const p=(i,h,d)=>[x+c*i+s*d,y+h,z-s*i+c*d];
   const put=(i,h,d,W,H,D,k)=>box(...p(i,h,d),W,H,D,k,a);
   put(0,.62,.13,w,3.9,.74,0x4c392f);
   put(0,1.27,.515,w-.41,2.12,.1,0x324450);
   // Back-lit displays behind the physical sash bars. Keep the central doors dark.
   panel(root,...p(0,1.28,.575),w-.48,2,(c,W,H)=>{
     const shade=c.createLinearGradient(0,0,0,H);
     for(const [t,col] of [[0,'#4b514e'],[.24,'#958668'],[.54,'#5e5444'],[1,'#292f32']])shade.addColorStop(t,col);
     c.fillStyle=shade;c.fillRect(0,0,W,H);c.scale(W/w,H/2);
     const rect=(x,y,a,b,k)=>{c.fillStyle=k;c.fillRect(x,y,a,b)};
     rect(.05,.2,w-.1,.035,'#ead9a7');
     for(let m=0;m<2;m++){
       const y=1.03+.41*m;
       rect(.05,y,w-.1,.073,'#45352e');
       for(let j=1;j<w/.184;j++){
         const h=.1+.16*Math.sin(j*4.3+m)**2,x=j*.184;
         rect(x,y-h,.158,h,['#ce7655','#cca968','#53615b','#776958','#bfaf94'][j%5]);
         rect(x+.025,y-h+.044,.099,h*.3,'#eedcb8');
       }
     }
     rect(w*.5-.82,0,1.64,2,'#2b363c');
     for(const side of [-1,1])rect(w*.5+side*.12,.86,.027,.41,'#d7c6a0');
     const strips=w>8?['利尻昆布','紅鮭','かずのこ','帆立']:['海鮮丼','お刺身','焼魚'];
     if(w>5)strips.forEach((letters,j)=>{
       const x=.32+j*.28;
       rect(x,.3,.236,.77,'#f3e2bd');
       c.fillStyle=j===0?'#902f27':'#403132';c.font='bold .145px serif';c.textAlign='center';
       [...letters].forEach((s,i)=>c.fillText(s,x+.117,.456+i*.164));
     });
     rect(0,1.67,w,.33,'#413e39');
   },a).name='Shop sign';
   for(let i=-w*.45;i<w*.46;i+=.88)put(i,1.22,.585,.057,2.2,.064,0xa79982);
   put(0,.06,.84,w+.11,.28,.69,0x797673);
   put(0,2.94,.295,w+.11,.91,.51,ink);
   plaque(p(0,2.99,.563),w,.81,label,cloth,a,sub);
   put(0,2.418,.84,w+.28,.16,1.35,0x493c36);
   put(0,2.541,.87,w+.32,.114,1.37,snow);
   for(let j=-2;j<=2;j++)put(.35*j,2.033,1.207,.337,.57,.032,w>8?0x87302c:0x244968);
   for(const t of [-1,1]){
     beam(p(t*w*.415,1.84,.55),p(t*w*.415,2.36,1.48),.031,ink);
     put(t*w*.31,2.31,1.19,.49,.076,.13,0xffd690);
     lamps.push([...p(t*w*.31,2.24,1.22),5.15,false,.47]);
   }
   if(w<5)continue;
   for(let j=0;j<3;j++)for(let k=0;k<=j;k++){
     const i=-w*.43+j*.59,[u,,v]=p(i,0,1.58),h=ground(u,v)-y+k*.27;
     put(i,h+.124,1.58,.56,.25,.38,j===0?0x26718a:0xd7d5ba);
     put(i,h+.256,1.58,.578,.027,.398,0xeee6d5);
     put(i,h+.146,1.773,.19,.061,.011,0x9d3031);
   }
   put(w*.31,1.1,.597,.83,1.15,.049,0x712722);
   plaque(p(w*.31,1.1,.63),.77,1.09,w>8?'昆布':'定食',cloth,a);
 }
 for(const [x,z,label,col] of [[341.1,26,'干物','#97332b'],[335,44,'海鮮丼','#163a61'],[341.6,61,'三角市場','#a32d23']]){
   const y=ground(x,z);box(x,y+.09,z,.46,.23,.45,ink);
   beam([x,y,z],[x,y+2.51,z],.025,ink);beam([x,y+2.47,z],[x+.67,y+2.47,z],.016,ink);
   plaque([x+.328,y+1.49,z],.6,1.94,label,col,Math.PI);
 }
 // Vending pair by the kerbside approach; independently lit display windows.
 for(let j=0;j<2;j++){
   const x=339.65,z=56.15+j*1.19,y=ground(x,z);
   box(x,y+.87,z,.75,1.96,1.09,j?0xd8d9cf:0xbc3026);
   box(x,y+1.889,z,.77,.094,1.11,snow);
   box(x+.38,y+.43,z,.065,.2,.81,ink);
   box(x+.39,y+.76,z-.32,.051,.26,.18,0x515565);
   panel(root,x+.39,y+1.34,z,.96,.85,(c,W,H)=>{
     c.scale(W,H);c.fillStyle='#ebf6ff';c.fillRect(0,0,1,1);
     for(let r=0;r<3;r++){
       for(let k=0;k<9;k++){
         const a=k*.105+.046,b=r*.32+.067;
         c.fillStyle=['#ce3121','#f0c35a','#367cc4','#80a451','#745546'][(r*7+k*3+j)%5];
         c.fillRect(a,b,.07,.184);c.fillRect(a+.014,b-.031,.042,.033);
         c.fillStyle='#fffdf0';c.fillRect(a+.008,b+.074,.05,.028);
         c.fillStyle='#515662';c.fillRect(a+.01,b+.233,.053,.015);
       }
       c.fillStyle=r===2?'#d43b24':'#19559d';c.fillRect(.02,.264+r*.32,.96,.023);
     }
   },Math.PI/2).name='Shop sign';
   lamps.push([x+.41,y+1.72,z,3.68,true,.39]);
 }
 // A covered market waiting bench in the sheltered side yard.
 const x=335.7,z=38.62,y=ground(x,z);
 for(const d of [-1,1]){
   box(x-.35,y+1.06,z+d*1.42,.078,2.42,.078,ink);
   box(x,y+.14,z+d*.94,.38,.63,.094,ink);
   beam([x-.35,y+1.78,z+d*1.42],[x+.57,y+2.18,z+d*1.42],.029,ink);
 }
 for(let j=0;j<4;j++)box(x+j*.116-.163,y+.426,z,.103,.06,2.48,0x925e3e);
 for(let j=0;j<3;j++)box(x-.262,y+.65+j*.117,z,.052,.097,2.46,0x926142);
 box(x,y+2.22,z,1.58,.095,3.28,ink);box(x,y+2.316,z,1.59,.129,3.29,snow);
 for(const [u,v,L] of [[341.63,35,4],[342,44,5],[346.22,40,6],[346.24,51,2.94],[340,52,3]]){
   for(let i=0;i<=12;i++){
     const a=i/12,X=u+.093*Math.sin(i*.87),Z=v+(a-.5)*L;
     B.orb(X,ground(X,Z)-.06,Z,.34+.13*Math.sin(i),.18+Math.sin(a*Math.PI)*(.31+.089*Math.cos(i)),.57,snow);
   }
 }
 // Lattice windbreak and a modest warm pendant above the waiting bench.
 for(let i=0;i<30;i++)box(x-.362,y+1.18,z+(i-14.5)*.096,.076,1.94,.056,i%4?0x815840:0x684833);
 beam([x+.25,y+2.18,z],[x+.25,y+1.96,z],.021,ink);
 box(x+.25,y+1.885,z,.215,.208,.229,0xffca7e);
 for(const d of [-1,1])box(x+.25,y+1.889+.11*d,z,.235,.037,.249,ink);
 lamps.push([x+.39,y+1.86,z,5.3,false,.45]);
 plaque([x-.295,y+1.34,z],1.55,.36,'お休み処','#513429',Math.PI/2);
 // Separate the shop apron from parked vehicles with low snow-topped rails.
 for(const z of [38.6,42,51.4]){
   const u=346.23,H=ground(u,z)+.72;
   for(const d of [-1.4,1.4])beam([u,ground(u,z+d)-.13,z+d],[u,H,z+d],.048,ink);
   for(const d of [0,.34])beam([u,H-d,z-1.4],[u,H-d,z+1.4],.05,ink);
   beam([u,H+.046,z-1.43],[u,H+.046,z+1.43],.036,snow);
 }
}

export function shedTrim({B,at,id,root,panel,lamps}){
 const {box,beam}=B;
 const N=id===439098721?1:-1,F=N>0?0:1;
 const [u,,v]=at(F,0,0),[x,,z]=at(F+N,0,0);
 const yaw=Math.atan2(u-x,v-z),p=(w,h,d=0)=>at(F-N*d/150,w,h);
 const put=(w,h,d,W,H,D,k)=>box(...p(w,h,d),W,H,D,k,yaw);
 for(const k of [.311,.661]){
   for(let i=0;i<18;i++)put(k,1.4+i*.263,.135,4.26,.043,.04,0xa6a095);
   for(const m of [-1,1])put(k+.075*m,3.69,.24,.21,5.1,.44,0x536469);
   put(k,6.23,.84,6.18,.26,1.81,0x355559);
   put(k,6.43,.84,6.22,.154,1.8,0xe2eaf1);
   put(k,6.02,1.62,1.9,.1,.18,0xffde9b);
   lamps.push([...p(k,5.92,1.71),13,N<0,.81]);
 }
 panel(root,...p(.495,8.45,.066),9,1.62,(c,W,H)=>{
   c.fillStyle='#294b54';c.fillRect(0,0,W,H);c.font='bold '+H*.72+'px serif';c.textAlign='center';c.fillStyle='#ffefc6';
   c.fillText('小  樽  港',W*.5,H*.78);
 },yaw).name='Shop sign';
 for(const w of [0,1])for(let j=0;j<18;j++){
   const W=w+.003*(w?1:-1),t=(j+.5)/18;
   beam(at(j/18,W,1.27),at(j/18,W,8.34),.095,0x657475);
   box(...at(t,W,6.44),.16,1.24,5.8,0x425668,yaw);
   box(...at(t,W,5.8),.32,.096,6,0xe6eef6,yaw);
 }
}
export function quay({B,lamps}){
 const {box,beam}=B;
 for(const [u,z] of [[1356,-29],[1391,-30.8],[1434,-31],[1478,-31],[1362,31],[1397,26],[1440,21],[1491,18]]){
   const metal=0x506572;
   box(u,1.54,z,.87,.64,.87,0x9a9791);
   beam([u,1.69,z],[u,10.82,z],.096,metal);
   beam([u,10.41,z],[u,10.94,z+1.05],.058,metal);
   box(u,10.9,z+1.06,.75,.23,1.21,metal);
   box(u,11.05,z+1.06,.76,.12,1.22,0xe2ebf3);
   lamps.push([u,10.73,z+1.09,28,u===1434||u===1397,1.12]);
 }
 for(const [x,z,c] of [[1375,21,0x897053],[1382,21,0x9d4636],[1375,24,0x29596f],[1410,14,0x376879],[1467,24,0x8d4838],[1387,-22,0x8f563f]]){
   box(x,2.575,z,6.06,2.6,2.44,c);
   box(x,3.955,z,6.12,.16,2.53,0xe2eaf1);
   for(const d of [-1,1]){
     for(let i=-9;i<=9;i++)box(x+i*.305,2.6,z+d*1.229,.096,2.34,.074,c);
     beam([x-3.05,1.37,z+d*.4],[x-3.05,3.78,z+d*.4],.037,0xb0afb0);
   }
 }
 for(let u=1363;u<1513;u+=14){
   for(let j=0;j<6;j++)box(u+j*.46,1.32,-33.14,.46,.19,.39,j%2?0x27333b:0xefb146);
   box(u,0,-33.72,.86,1.97,.51,0x243038);
 }
}
