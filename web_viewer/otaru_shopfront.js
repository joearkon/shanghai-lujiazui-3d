import * as T from 'three';
import {pedestrians} from './otaru_boarding.js?v=58';
import {route} from './otaru_walk.js?v=58';

// A projecting snow vestibule on the existing Inaho plot. The original
// exterior wall forms the back wall so no visitor walks through the building.
export function fishShop({B,root,ground,lamps,panel,batch}){
 const X=336.25,Z=29.8,A=1.12,c=Math.cos(A),s=Math.sin(A),Y=ground(X+s,Z+c)+.21;
 const p=(x,h,z)=>[X+c*x+s*z,Y+h,Z-s*x+c*z];
 const wood=0x513129,bronze=0x987156,trim=0x392826,snow=0xe8edf7;
 const put=(x,y,z,w,h,d,k)=>B.box(...p(x,y,z),w,h,d,k,A);
 const draw=(x,y,z,w,h,fn,parent=root,lit=true)=>{
   const tile=panel(parent,...p(x,y,z),w,h,(g,W,H)=>{
     const fill=(x,y,w,h,k)=>{g.fillStyle=k;g.fillRect(W*x,H*y,W*w,H*h)};
     const txt=(str,x,y,size,col='#fee4b4',font='Yu Mincho,serif')=>{
       g.textAlign='center';g.textBaseline='middle';g.fillStyle=col;g.font='bold '+Math.round(size*H)+'px '+font;g.fillText(str,x*W,y*H,W*.97)};
     fn(fill,txt,g,W,H);
   },A);
   if(lit)tile.name='Shop sign';return tile;
 };
 put(0,-.68,1.02,8.55,1.36,1.97,0x574e4b);
 for(let i=0;i<24;i++)put((i-11.5)*.355,-.04,1.936,.35,.088,.163,i%2?0x827e71:0x938a7b);
 put(0,.009,1.42,2.13,.017,1.12,0x633335);
 const foot=(x,d)=>{const [a,,b]=p(x,0,d);return [a,ground(a,b)+.022,b]};
 B.face([p(-1.13,0,1.991),p(1.13,0,1.991),foot(1.13,2.59),foot(-1.13,2.59)],0x8b8277);
 put(0,1.18,.34,8.55,2.38,.13,wood);
 put(0,2.47,1.14,8.95,.21,2.49,wood);
 put(0,2.628,1.17,8.98,.142,2.51,snow);
 put(0,2.473,2.396,8.93,.032,.034,bronze);
 for(let i=0;i<61;i++)B.orb(...p(-4.35+i*.145,2.631,2.376),.205,.071+.018*Math.sin(i*1.78),.079,snow,A);
 put(0,3.112,1.31,8.52,.91,.17,wood);
 for(const y of [2.7,3.526])put(0,y,1.418,8.49,.02,.021,bronze);
 put(0,3.59,1.31,8.59,.078,.24,snow);
 draw(0,3.116,1.405,8.41,.798,(r,f,g,W,H)=>{
   r(0,0,1,1,'#422722');
   for(let i=0;i<H;i++)r(0,i/H,1,1/H,'rgba(203,139,84,'+(.046+.046*Math.sin(i*.72))+')');
   f('北 海 の 干 物',.51,.38,.59);f('昆 布　・　鮭 と ば　・　珍 味',.51,.812,.164);
   r(.178,.198,.055,.595,'#a83f33');f('樽',.205,.492,.49);
   f('小 樽',.814,.41,.29);f('O T A R U',.814,.7,.154);
 });
 // Shadowed shop depth and sliding front leaves. Vertical slats continue
 // around the corners, with brass kick plates and a low frosted gradient.
 const leaves=[];
 for(const j of [-1,1]){
   for(const x of [1.165,4.235])put(j*x,1.14,1.092,.105,2.39,1.44,trim);
   for(let k=0;k<15;k++)put(j*4.298,1.14,.43+k*.094,.042,2.27,.049,bronze);
   const x=2.68*j;
   put(x,.296,1.695,2.96,.595,.174,wood);
   for(let k=0;k<28;k++)put(x-1.42+k*.105,.29,1.79,.06,.54,.05,k%3?0x77493a:wood);
   for(const h of [.59,2.26])put(x,h,1.76,2.96,.089,.157,bronze);
   for(const d of [-.5,.5])put(x+d,1.433,1.77,.038,1.59,.072,trim);
   for(let row=0;row<3;row++){
     const h=.64+row*.404;
     put(x,h,1.28,2.95,.045,.76,bronze);
     for(let i=0;i<14;i++){
       const a=x+(i-6.5)*.199,H=.19+.058*Math.sin(i*.69+row)+.047*row;
       put(a,h+.02+H/2,1.37,.17,H,.174,[0x953d2b,0xdcb878,0x504831,0xa36e37,0x283d40][(row+Math.floor(i/3))%5]);
       put(a,h+H*.53,1.46,.056,H*.74,.018,0xecd7ac);
       put(a,h+H*.43,1.474,.028,.026,.008,0x9c3428);
       if(i%3===1)put(a,h+.031,1.653,.119,.082,.018,0xf7eacb);
     }
   }
   const gl=draw(x,1.42,1.748,2.92,1.57,(r,f,g,W,H)=>{
     const grad=g.createLinearGradient(0,0,W,H);
     for(const [i,k]of [[0,'#7a9daf'],[.18,'#ddedf2'],[.22,'#637886'],[.72,'#abc0ce'],[1,'#dce5d9']])grad.addColorStop(i,k);
     g.fillStyle=grad;g.fillRect(0,0,W,H);
   },root,false);
   gl.material.transparent=true;gl.material.opacity=.19;gl.material.alphaTest=0;gl.material.depthWrite=false;
   for(let k=0;k<3;k++){
     const str=(j<0?['利尻昆布','紅鮭','帆立']:['開きほっけ','干し鱈','鮭とば'])[k];
     draw(x+j*(.56+k*.277),1.787,1.78,.227,.791,(r,f)=>{
       r(0,0,1,1,'#f5deb2');[...str].forEach((v,i)=>f(v,.5,.13+.157*i,.159,k===1?'#8d3121':'#40322a'));r(.4,.895,.2,.058,'#a83f33')});
   }
   const group=new T.Group();root.add(group);leaves.push(group);
   const m=batch(group),u=j*.563,door=(x,y,d,w,h,t,k)=>m.box(...p(x,y,d),w,h,t,k,A);
   door(u,1.16,1.879,1.122,2.315,.078,wood);
   for(let i=-5;i<6;i++)door(u+i*.088,.28,1.922,.051,.489,.016,bronze);
   door(j*.107,1.118,1.953,.026,.48,.059,0xceac75);m.finish();
   const glass=draw(u,1.387,1.923,.942,1.662,(r,f,g,W,H)=>{
     const grad=g.createLinearGradient(0,0,0,H);
     ['#897051','#403c37','#406173','#273741'].forEach((k,i)=>grad.addColorStop(i/3,k));g.fillStyle=grad;g.fillRect(0,0,W,H);
     r(.01,.59,.98,.052,'#b39367');f(j<0?'営業中':'自動扉',.5,.616,.037,'#251f19');
     f('◯',.5,.414,.252);f('樽',.5,.414,.139);
   },group);
   glass.material.emissiveMap=glass.material.map;glass.material.emissive.setHex(0x938479);
   put(x,2.29,1.19,2.6,.062,.115,0xffdfa0);
   lamps.push([...p(x,2.23,1.26),6,false,.92]);
   B.beam(p(3.982*j,1.99,1.74),p(3.982*j,2.364,2.32),.024,bronze);
 }
 draw(0,1.235,.423,2.16,2.24,(r,f)=>{
   r(0,0,1,1,'#775535');for(let j=0;j<28;j++)r(j/28,0,.011,1,'#462c21');
   r(.1,.1,.8,.19,'#183942');f('海 の 幸',.5,.193,.106);
   r(.07,.73,.86,.25,'#472821');
 });
 put(0,2.325,1.91,4.48,.094,.174,bronze);
 for(let j=-2;j<3;j++){
   draw(j*.43,2.138,2.083,.42,.382,(r,f)=>{
     r(0,0,1,1,'#86252a');for(let i=0;i<18;i++)r(i/18,0,1/18,1,'rgba(35,10,8,'+(.085+.077*Math.sin(i*.63))+')');
     f('北海の干物'[j+2],.5,.52,.53);r(0,.905,1,.016,'#cdab83');
   });
 }
 lamps.push([...p(0,2.288,2.22),6.4,false,.77]);
 put(0,2.358,2.2,1.82,.034,.114,0xf4d3a0);
 for(let i=0;i<3;i++)for(let j=0;j<=i;j++){
   const u=-3.91+i*.61,h=foot(u,2.28)[1]-Y+j*.251;
   put(u,h+.123,2.25,.581,.234,.4,i?0xdfcfb3:0x1c6c81);
   put(u,h+.244,2.25,.59,.023,.413,snow);
   for(const q of [-.21,.21])put(u+q,h+.115,2.457,.024,.215,.012,0xb79972);
   if(j===i)draw(u,h+.126,2.468,.331,.114,(r,f)=>{r(0,0,1,1,'#f5e9ce');f('小樽 鮮魚',.5,.52,.57,'#a1372e')});
 }
 // Spill from ploughing settles below the sill but leaves the ramp clear.
 for(let i=0;i<25;i++){
   const x=1.57+i*.116,d=2.05+.029*Math.sin(i),v=foot(x,d);
   B.orb(...v,.29,.084+.108*Math.sin(i*.241)**2,.151+.037*Math.sin(i),snow,A);
 }
 for(const [x,k] of [[-1.13,-1],[1.13,1]]){
   const r=foot(x,2.59),e=foot(x,1.991);
   B.face([p(x,0,1.991),r,[e[0],e[1]-.08,e[2]]],0x615a53);
 }
 for(let j=0;j<6;j++){
   const t=.08+j*.148;
   const ends=[-.98,.98].map(h=>{
     const q=p(h,0,1.991+.598*t);
     q[1]+=(foot(h,2.59)[1]-Y)*t+.008;return q;
   });
   B.beam(...ends,.009,0x524e47);
 }
 // Damp boot imprints around the doorway, offset for the two approach paths.
 for(const [x,z,d] of [[-.65,4.47,-1],[1.04,3.78,1],[-2,5.12,-.31]]){
   for(let j=0;j<6;j++){
     const q=foot(x-(j%2?.116:-.105)+j*.09*d,z-j*.269);
     if(z-j*.269>2.65)B.orb(...q,.056,.007,.119,0x9da7b1,A-d*.31);
   }
 }
 // A ribbed paper lantern above the boxes, clear of both sliding leaves.
 for(const i of [-3.78,3.78]){
   B.beam(p(i,2.38,2.07),p(i,2.08,2.07),.014,trim);
   B.orb(...p(i,1.91,2.07),.14,.24,.14,0xf29852);
   for(let j=-6;j<=6;j++){
     const y=1.91+j*.034;
     B.beam(p(i,y,2.07),p(i,y+.009,2.07),.148*Math.sqrt(1-(j/7)**2),j%6?0x9d4b28:wood);
   }
   lamps.push([...p(i,1.9,2.215),3.8,false,.42]);
 }

 // Front picture pose is the loop seam. Return from within the vestibule;
 // both actors remain in geometry as the opaque leaves conceal them.
 const keys=[[1.05,2.64],[-.66,4.55]].map(([x,z],i)=>{
   const px=i?-.42:.42,face=Math.atan2(-1.71,1.91)+i*Math.PI;
   const into=Math.atan2(px-x,1.07-z),out=into+Math.PI;
   const a=i?13:11,b=i?17.9:14.2,r=i?26:24.8,e=i?30.8:27.5;
   return [[0,x,z,face],[a-1,x,z,face],[a,x,z,into],[b,px,1.07,into],
     [20,px,1.07,into],[23,px,1.07,out],[r,px,1.07,out],[e,x,z,out],
     [e+1,x,z,face],[33,x,z,face]];
 });
 const smooth=T.MathUtils.smoothstep;
 function level(u,v){
   const d=(u-X)*s+(v-Z)*c;
   return T.MathUtils.lerp(Y+.023,ground(u,v)+.026,smooth(d,1.97,2.58));
 }
 const firstMesh=root.children.length,people=pedestrians(root);
 function pose(sec){
   const t=T.MathUtils.euclideanModulo(sec,33);
   const first=smooth(t,0,1.14)-smooth(t,3.85,4.75),second=smooth(t,5.17,6.14)-smooth(t,9.03,10.03);
   const open=smooth(t,10.26,11.28)-smooth(t,17.98,19.14)+smooth(t,23.16,24.49)-smooth(t,29.1,30.25);
   return {t,open,first,second,actors:keys.map(k=>route(k,t))};
 }
 function update(sec){
   const {open,first,second,actors}=pose(sec);
   leaves.forEach((leaf,i)=>leaf.position.set(c,0,-s).multiplyScalar((i?1:-1)*1.13*open));
   people.begin();
   actors.forEach(({x,z,heading,walk,dist},i)=>{
     const pos=new T.Vector3(...p(x,0,z));pos.y=level(pos.x,pos.z);
     people.draw(8+i,pos,A+heading,walk,dist,{period:18,level,photo:first+second,shooter:first>0?i===1:i===0});
   });
   people.end();
 }
 update(2);
 for(const o of root.children.slice(firstMesh))if(!o.matrixAutoUpdate)o.name='Market attire';
 return {pose,update};
}
