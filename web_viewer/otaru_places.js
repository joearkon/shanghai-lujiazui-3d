import * as T from 'three';
import {batch,panel} from './otaru_funami.js?v=79';
import {pedestrians} from './otaru_boarding.js?v=79';
const snow=0xe6eff3, timber=0x593f32, iron=0x253335,red=0xa32621, gold=0xc7a668;
// Storefront plane, road-facing normal, pavement height, frontage and camera in metres.
// Map pins identify the lot; facade setbacks and heights are estimated from winter photos.
export const blocks=[
 ['denuki',91,32,2.38,3.53,16,14,[-5.92,1.76,16.8],[0,5.49,-2.1],44],
 ['uroko',-101,-204,-2.70,3,19,7,[-15.8,1.94,10.4],[-3,3.25,-.7],41],
 ['matcha',375,450,1.99,7.28,8.15,7,[-6.2,1.74,12.7],[1.31,2.36,0],38],
 ['wagyu',398,517,1.904,6.81,6.65,6,[-2.26,1.6,8.6],[0,1.85,0],39],
 ['snoopy',417.2,579,1.703,5.52,19,16,[-19.93,1.82,10.03],[-6.89,4.21,-1.42],47]
];
function poster(g,w,h,kind){
 // Painted product illustrations are generated locally. No external texture requests.
 g.save();g.scale(w/360,h/208);
 const oval=(x,y,a,b,k,r=0)=>{g.fillStyle=k;g.beginPath();g.ellipse(x,y,a,b,r,0,Math.PI*2);g.fill()};
 const rand=i=>Math.abs(Math.sin(i*464.893)*4941)%1;
 if(kind==='dog'){
   for(let [x,y,a,b,r] of [[192,142,25,42,-.12],[175,77,51,51,0],[137,85,43,30,-.17],[173,184,29,10,0],[206,185,25,10,0]]){
     oval(x,y,a+3,b+3,'#342d2a',r);oval(x,y,a,b,'#fffdf5',r);
   }
   oval(214,91,13,36,'#332d2a',-.19);oval(97,80,11,8,'#312828');oval(160,68,3,5,'#362e2b');oval(188,126,20,4,'#bc3328');
 }else if(kind==='soft'){
   g.fillStyle='#d9a566';g.beginPath();g.moveTo(147,91);g.lineTo(211,91);g.lineTo(180,194);g.fill();
   for(let i=0;i<7;i++)oval(180,99-i*12,45-i*6,14,i%2?'#f8f3e0':'#dbd9c2',-.14);
 }else{
   oval(179,120,142,68,'#241c19');oval(184,112,140,67,'#717161');oval(184,105,132,61,'#302820');
   for(let j=0;j<6;j++){
     const x=108+j%3*68,y=72+Math.floor(j/3)*50;
     if(kind==='sea'){
       oval(x,y+8,35,19,'#f6ecda',-.64);oval(x,y,36,17,['#dc784b','#d34836','#e79953'][j%3],-.64);
       for(let k=-2;k<=2;k++)oval(x+k*8,y-k*6,1,12,'#fcc394',-.51);
     }else{
       const match=kind==='tea',fried=kind==='cutlet';
       oval(x,y+7,39,29,match?'#405111':'#75251c',-.24);
       oval(x,y,40,29,match?'#83992d':fried?'#b86221':'#c74337',-.24);
       for(let k=0;k<160;k++){
         const u=rand(k+j*30),a=k*8.2, l=Math.sqrt(u);
         oval(x+l*33*Math.sin(a),y+23*l*Math.cos(a),match||fried?1.8:4,match?1:.82,(match?['#b1bd48','#617326']:fried?['#ffe195','#f5a039']:['#fababb','#811c1a'])[k%2],a);
       }
     }
   }
 }
 g.restore();
}
export function otaruShops(root,ctx,pool,style,presets,U){
 const zones=[],warmSigns=[];
 for(let [id,x,z,R,h,W,D,eye,aim,fov] of blocks){
   const room=new T.Group(),B=batch(room),S=batch(room),L=batch(room);
   root.add(room);room.position.set(x,h,z);room.rotation.y=R;
   const c=Math.cos(R),s=Math.sin(R),pt=(u,y,v)=>[x+c*u+s*v,h+y,z-s*u+c*v];
   const {box:b,orb:o,beam:j,face:f}=B,E=W/2;
   Object.assign(presets['place_'+id],{p:pt(...eye),t:pt(...aim),fov});
   const back=id==='matcha'?18:D+1,range=id==='uroko'?19:24,front=id==='denuki'?22:id==='uroko'?17:2.75;
   ctx.beginPath();ctx.fillStyle='red';
   for(let [a,b] of [[-range,-back],[range,-back],[range,front],[-range,front]]){
     const [lx,,lz]=pt(a,0,b);ctx.lineTo(lx,lz);
   }
   ctx.closePath();ctx.fill();
   zones.push((X,Z)=>{
     const a=c*(X-x)-s*(Z-z),d=s*(X-x)+c*(Z-z);
     if(Math.abs(a)>range+.5||d>front+.5||d<-back-.5)return null;
     return h+(d<1.45&&(id!=='uroko'||a>-10.1)?(id==='denuki'?15:12):1.32);
   });
   b(0,-5,(front-back)/2,range*2+2,10,front+back+2,snow);
   if(front>3)b(0,.014,6.75,2*range,.028,6.76,0xcfcfd0);
   for(let a=-range;a<range;a+=.52){
     if(Math.abs(a)>4.6)o(a,-.021,3.31,1.04,.23+.13*Math.cos(a*1.62),.47,snow);
     for(let t of [0,1,2])if(Math.sin(a*11+t)>-.46)o(a+t*.143,-.004,1.42+.57*t+Math.sin(.47*a+t*9)*.31+.094*Math.cos(a*6),.124,.013,.051,0xbcc3c9);
   }
   const sign=(u,y,v,w,H,title,sub='',bg='#472f23',ink='#ffedc1',art='',angle=0)=>{
     const a=panel(room,u,y,v,w,H,(g,X,Y)=>{
       g.fillStyle=bg;g.fillRect(0,0,X,Y);
       g.strokeStyle=ink;g.globalAlpha=.66;g.lineWidth=Y*.012;g.strokeRect(.022*Y,.022*Y,X-.044*Y,Y*.956);g.globalAlpha=1;
       if(art){g.save();g.translate(0,Y*.22);poster(g,X,Y*.6,art);g.restore()}
       g.fillStyle=ink;g.textAlign='center';g.textBaseline='middle';
       g.font='bold '+Y*(art?.145:sub?.43:.63)+'px "Yu Mincho",serif';
       g.fillText(title,X*.5,Y*(art?.14:sub?.37:.52),X*.91);
       if(sub){g.font='bold '+Y*(art?.094:.161)+'px sans-serif';g.fillText(sub,X*.5,Y*(art?.887:.79),X*.85)}
     },angle);a.material.emissiveMap=a.material.map;a.material.emissive.setHex(0xffdeb7);warmSigns.push(a.material);
   };
   const eave=(u,y,v,w,d,k=iron)=>{
     b(u,y-.076,v,w,.14,d,k);b(u,y+.038,v,w+.026,.115,d+.044,snow);
     for(let j=.34;j<w;j+=.57){
       o(u-w/2+j,y+.049,v+d*.426,.556,.078+.056*(1+Math.sin(j*2.24+u)),.153,snow);
       if(y>2.35&&Math.sin(j*5.71+u)>.7)for(let k=0;k<6;k++){
         const x=u-w/2+j+k*.044,z=v+d*.5+.035;
         f([[x,y+.044,z],[x+.024,y+.044,z],[x+.01,y-.133-.135*Math.sin(4.1*k+j),z]],0xcadce2);
       }
     }
   };
   const roof=(u,y,v,w,d,H,k=timber)=>{
     for(let i of [-1,1]){
       const p=(X,q,t)=>[u+X,y+q,v+t];
       f([p(-w/2,0,i*d/2),p(w/2,0,i*d/2),p(0,H,i*d/2)],k);
       f([p(i*w/2,.08,d/2),p(i*w/2,.08,-d/2),p(0,H+.16,-d/2),p(0,H+.16,d/2)],snow);
       j(p(i*w/2,0,d/2),p(0,H,d/2),.114,iron);
       j(p(i*w/2,.134,d/2),p(0,H+.14,d/2),.105,snow);
     }
   };
   const lamp=(u,y,v)=>{
     pool(pt(u,1,v),4.1);
     j([u,y-.17,v-.65],[u,y+.13,v],.032,iron);o(u,y,v,.137,.115,.137,iron);
     L.orb(u,y-.083,v,.09,.06,.093,0xffcf80);
   };
   const panes=(u,y,v,w,H,warm=false)=>{
     b(u,y,v,w+.15,H+.16,.146,iron);
     b(u,y,v+.08,w,H,.036,warm?0xac7740:0x334357);
     for(let a of [-1,1])b(u+a*w/6,y,v+.12,.041,H,.035,iron);
     b(u,y+H*.24,v+.12,w,.049,.043,iron);eave(u,y-H/2-.13,v,w+.26,.29);
   };
   const glass=(u,v,w,door=false)=>{
     b(u,1.26,v,w,2.42,.152,iron);b(u,1.47,v+.09,w-.1,1.9,.047,door?0x263846:0x835f40);
     if(door){
       b(u,2.19,v+.136,w-.151,.265,.036,0xb88056);
       for(let t of [-1,1])b(u+t*w*.342,1.39,v+.145,w*.187,.447,.024,0xded1ae);
       b(u,1.04,v+.151,w,.072,.04,timber);
       b(u,.061,v+.376,w+.066,.088,.53,0x574847);
     }
     b(u,1.26,v+.14,.059,2.38,.088,timber);
     if(door)for(let s of [-1,1])b(u+s*.125,1.17,v+.2,.028,.49,.051,gold);
     else for(let y of [.69,1.12,1.58]){
       b(u,y-.07,v+.15,w-.15,.042,.089,timber);
       for(let a=.17;a<w-.14;a+=.273){
         b(u-w/2+a,y+.066,v+.145,.203,.227,.057,[0xc47644,0xe2c793,0x597e7c][Math.floor((a+y)*23)%3]);
         b(u-w/2+a,y+.07,v+.178,.08,.1,.017,0xffedcf);
       }
     }
     L.box(u,2.31,v+.16,w*.65,.024,.018,0xffca75);
   };
   const board=(u,v,title,art)=>{
     b(u,.693,v,.67,1.28,.093,iron);sign(u,.705,v+.055,.602,1.17,title,'小樽  OTARU','#f6deb2','#643520',art);
     for(let s of [-1,1])j([u+s*.29,0,v-.49],[u+s*.29,1.21,v],.022,timber);
   };
   // Adjacent shopfronts fill the oblique view in both directions.
   for(let dir of [-1,1]){
     if(id==='uroko'&&dir===-1)continue;
     for(let a=E+(id==='snoopy'&&dir<0?6.67:.54),i=0;a<range-2;a+=7.45,i++){
       const u=dir*(a+3.47),y=5.7+(i%2)*1.45,fish=id==='matcha'&&dir>0&&!i;
       S.box(u,y/2,-3.96,7,y,7.44,fish?0x564a40:[0x9e7c67,0x696367,0xc8af8a][(i+1+dir)%3]);
       roof(u,y,-3.9,7.39,7.86,1.64);panes(u,4.46,-.18,3.96,1.27);
       glass(u-1.37,-.13,2.69);glass(u+1.26,-.13,1.93,true);
       eave(u,2.69,.22,6.9,1.26);lamp(u,2.49,.67);
       sign(u,3.24,.014,4.92,.71,fish?'小 樽 海 鮮 食 堂':['北一茶房','北 海 道 名 菓','硝 子 工 房'][(i+1+dir)%3],'',fish?'#f9ecce':'#583d2a',fish?'#253c4c':'#fce4ae');
     }
   }
   if(id==='denuki'){
     // Open passage, timber lookout and two tiled wings.
     for(let s of [-1,1]){
       b(s*5.36,2.19,-5.1,5.22,4.38,9.6,timber);
       glass(s*5.26,-.22,3.92,true);roof(s*5.36,4.38,-5,5.9,10.4,1.37);
       eave(s*5.36,2.74,.28,5.84,1.79);
       sign(s*5.38,3.45,-.16,4.31,.83,s<0?'海鮮　澤崎水産':'天ぷら　小樽');
       board(s*4.2,1.19,s<0?'海鮮丼':'北海道牛',s<0?'sea':'meat');
       b(s*3.28,2.17,.78,.16,4.34,.16,iron);
       L.orb(s*3.28,4.44,.78,.156,.226,.156,0xffdfab);o(s*3.28,4.65,.78,.22,.104,.22,snow);
     }
     pool(pt(0,1,-4.26),4.99);
     pool(pt(1,1,.07),3.93);
     const v=-6.6;
     b(0,5.39,v,5.24,10.78,4.96,0x715244);
     for(let y=0;y<10.66;y+=.22)b(0,y,v+2.496,5.23,.027,.046,timber);
     for(let i=-4;i<=4;i++)b(i*.626,7.6,v+2.5,.07,6.3,.11,0x584239);
     glass(0,v+2.52,3.15,true);eave(0,5.91,v+2.29,6.4,1.47);
     b(0,10.62,v,6.41,.27,6.13,timber);
     for(let a of [-1,1])for(let t of [-1,1])b(a*2.61,11.72,v+t*2.5,.242,2.13,.24,timber);
     for(let i=-13;i<=13;i++){
       b(i*.227,11.22,v+2.91,.064,.96,.051,iron);
       b(i*.255,12.62,v,.11,.22,6.75,timber);
     }
     b(0,11.72,v+2.91,6.16,.09,.07,iron);
     eave(0,12.86,v,7.18,6.96);roof(0,12.88,v,7.24,6.91,1.41,iron);
     sign(0,8.32,v+2.58,4.34,.95,'路小 ◯ 抜出','','#664638','#9bceb7');

     const arc=x=>3.31+.55*(1-(x/3.28)**2);
     for(let i=0;i<40;i++){
       let x=-3.28+i*.164,u=x+.164;
       for(let h of [0,.42,1.11])j([x,arc(x)+h,.79],[u,arc(u)+h,.79],h===0?.046:.031,iron);
       f([[x,arc(x),.84],[u,arc(u),.84],[u,arc(u)+.42,.84],[x,arc(x)+.42,.84]],iron);
     }
     for(let [i,k] of [...'路小◯抜出'].entries()){
       let x=(i-2)*.91;
       const m=panel(room,x,arc(x)+.798,.848,.78,.84,(g,w,h)=>{
         g.fillStyle='#8ebdaf';g.strokeStyle='#547767';g.lineWidth=h*.03;
         g.font='900 '+h*.85+'px serif';g.textAlign='center';
         g.strokeText(k,w/2,h*.79);g.fillText(k,w/2,h*.79);
       },0);
       m.material.emissiveMap=m.material.map;m.material.emissive.setHex(0xdce2b6);
     }
     sign(0,3.996,.88,3.27,.4,'Otaru   Denuki-koji','','#1b3833','#ecdbab');
     for(let i of [-1,1]){boxSign(i)}
     function boxSign(i){sign(2.47*i,arc(2.47)+.17,.88,1.06,.31,i<0?'ようこそ':'歡迎光臨','','#1b3833','#dca643')}

     for(let [y,vv] of [[3.06,.78],[10.17,-3.62]]){
       for(let k=-3;k<=3;k++){
         j([k,y<5?arc(k):y+.28,vv],[k,y-.07,vv],.013,iron);
         L.orb(k,y-.095,vv,.151,.204,.151,0xdf3832);
         L.orb(k,y-.095,vv,.05,.205,.155,0xffdda3);
         b(k,y-.282,vv,.124,.052,.12,iron);
       }
     }
     // Rickshaw with spoked wheels, folding hood and scarlet lap blanket.
     const X=-1.86;
     for(let s of [-1,1]){
       const wheel=j=>[X+s*.67,.576+.54*Math.cos(j*Math.PI/16),.65+.54*Math.sin(j*Math.PI/16)];
       for(let i=0;i<32;i++){
         j(wheel(i),wheel(i+1),.039,iron);
         if(i%2===0)j([X+s*.67,.576,.65],wheel(i),.008,0xc3bca1);
       }
       j([X+s*.52,.51,.5],[X+s*.42,.1,2.75],.037,timber);
       j([X+s*.56,.6,.57],[X+s*.58,1.83,1.25],.025,iron);
     }
     o(X,1.76,.53,.706,.19,.86,iron);
     b(X,1.06,.08,1.13,1.08,.216,red);o(X,.85,.76,.58,.38,.62,red);
     b(X,.38,1.31,1.12,.11,.41,timber);
   }else{
     const H={snoopy:8.94,uroko:6.54,wagyu:4.65,matcha:3.96}[id];
     (id==='snoopy'?S:B).box(0,H/2,-D/2,W,H,D,{snoopy:0x995643,uroko:0x95704f,wagyu:0x994632,matcha:0x719341}[id]);
     eave(0,H,-D/2,W+.29,D+.41);eave(0,2.52,.43,W+.24,1.05);
     if(id==='matcha'||id==='uroko')for(let y=2.57;y<H;y+=.19)b(0,y,.019,W,.012,.034,id==='matcha'?0x476646:0x655144);
     if(id==='matcha'){
       glass(0,.06,1.68,true);glass(2.33,.074,2.16);
       sign(0,3.27,.11,2.39,.78,'茶 和 々','JAPANESE  MATCHA  SWEETS','#ded69c','#20362b');
       sign(-2.39,1.4,.091,1.94,1.79,'抹茶わらび餅','宇治抹茶','#40552c','#fffad9','tea');
       for(let i=-1;i<=1;i++)sign(i*.53,2.19,.35,.508,.394,'茶','','#f7f3df','#455435');
       board(-1.15,1.09,'茶和々','tea');
       for(let i=-4;i<=4;i++)o(i*3.26,0,-12,5.51,6.72+Math.sin(i)*1.34,3.95,snow);
     }
     if(id==='uroko'){
       roof(0,H,-D/2,W+.21,D+.32,1.99,0x94704b);
       for(let i=-3;i<=3;i++){
         glass(i*2.58,.08,2.45,i===0);b(i*2.58,4.7,.07,.118,3.25,.12,timber);
         if(i!==0)sign(i*2.58,1.42,.312,.929,1.31,i<0?'白い恋人':'海鮮丼','北海道','#f8e7cd','#482636',i<0?'soft':'sea');
       }
       sign(-6.2,3.15,.166,5.74,.949,'白 い 恋 人','ソフトクリーム','#175396','#fff');
       sign(.66,3.28,.16,6.97,1.06,'うろこ番屋','北海道　小樽','#ffedd7','#352b27');
       sign(.29,5.42,.16,4,2.29,'HOKKAIDO　OTARU','UROKO','#173241','#ffeca9','sea');
       sign(-E-.019,4.33,-2.87,3.36,1.87,'北海道　小樽','UROKO','#fcf1dc','#312625','sea',-Math.PI/2);
       board(1.96,1.42,'海鮮丼','sea');
     }
     if(id==='wagyu'){
       b(-1.06,1.32,.033,3.88,2.4,.11,iron);b(-1.06,.73,.51,3.91,.12,1.04,timber);
       glass(2.07,.07,1.83,true);
       sign(-1.89,3.26,.161,2.78,1.28,'HELLO WAGYU','こんにち和牛','#242021','#ffc671');
       for(let [j,art] of ['meat','cutlet','meat'].entries()){
         sign(.16+j*1.26,3.26,.165,1.25,1.28,['牛串','メンチカツ','北海道牛'][j],'HOKKAIDO','#242021','#ffe6c9',art);
         sign(-2.3+j*1.27,2.04,.341,1.245,.443,['北海道和牛','揚げたて','コロッケ'][j],'','#87302c');
         L.orb(-2.3+j*1.26,1.75,.435,.076,.089,.076,0xffc46c);
       }
       for(let u of [-2.46,.31]){
         b(u,.944,.59,.762,.283,.486,0xab7041);
         for(let i=-2;i<=2;i++)o(u+i*.135,1.11,.62,.072,.118,.108,0xe7a447);
       }
       sign(-1.1,.421,1.038,3.73,.61,'北海道和牛　　牛串　　コロッケ','','#251f20','#ffe1ae');
       board(2.8,1.45,'メンチカツ','cutlet');
       o(-.9,1.011,.258,.214,.392,.15,0x222c31);o(-.9,1.45,.266,.124,.147,.111,0xc19077);o(-.9,1.54,.28,.143,.107,.15,iron);
       b(-.9,1.414,.368,.17,.071,.011,snow);
     }
     if(id==='snoopy'){
       for(let y of [7.32,4.51])for(let v of [-2.04,-5.02,-8.02,-11.04]){
         if(y<5&&v>-3)continue;
         b(-E-.042,y,v,.09,1.8,2.36,iron);b(-E-.095,y,v,.027,1.65,2.22,0x506179);
         b(-E-.123,y,v,.029,.044,2.27,iron);
       }
       eave(-E-.51,2.44,-3.08,1.31,6.39);
       sign(-E-.031,1.28,-2.08,2.85,2.04,'SNOOPY','OTARU','#e5d7c4','#45352b','dog',-Math.PI/2);
       for(let i=-3;i<=3;i++){
         glass(i*2.59,.11,2.47,!i);
         panes(i*2.59,7.36,.1,2.12,1.64);if(Math.abs(i)>1)panes(i*2.59,4.53,.1,1.76,1.44);
       }
       for(let y=1;y<8.3;y+=.48)b(-E+.22,y,.05,.49,.178,.13,0xdfb796);
       for(let i=-6;i<=6;i++){
         const a=i*Math.PI/14;b(2.92*Math.sin(a),3.02+2.68*Math.cos(a),.105,.64,.27,.15,0xe2bb8d);
       }
       sign(0,4.22,.21,4.53,1.26,'SNOOPY Village','O T A R U','#f0dbc5','#5a2b26');
       sign(-E-.02,4.51,-2.01,2.28,2.35,'SNOOPY Village','O T A R U','#fff4e9','#3f2726','dog',-Math.PI/2);
       b(-E+.265,4.54,.61,.2,3.85,1.05,0xffedd5);
       const flag=panel(room,-E+.146,4.54,.64,.98,3.68,(g,w,h)=>{
         g.fillStyle='#fcf0d8';g.fillRect(0,0,w,h);g.translate(w*.49,h*.5);g.rotate(Math.PI/2);
         g.fillStyle='#452925';g.font='bold '+w*.32+'px serif';g.textAlign='center';g.fillText('SNOOPY Village   OTARU',0,w*.12,h*.96);
       },-Math.PI/2);
       flag.material.emissiveMap=flag.material.map;flag.material.emissive.setHex(0x928171);
       board(-2,1.54,'SNOOPY','dog');
     }
   }
   for(let a of [-.32,.32])lamp(a*W,id==='wagyu'?4.12:3.91,.67);
   for(let s of [-1,1]){
     let u=s*(E+(id==='snoopy'&&s<0?5.97:1.98)),v=3.16;
     j([u,0,v],[u,3.44,v],.065,iron);b(u,.26,v,.29,.52,.29,iron);
     L.box(u,3.56,v,.31,.41,.31,0xffdc94);eave(u,3.81,v,.48,.49);pool(pt(u,0,v),6.7);
     for(let i of [-1,1])for(let a of [-1,1])b(u+.151*i,3.54,v+.151*a,.025,.46,.025,iron);
   }
   if(['matcha','snoopy','wagyu'].includes(id)){
     for(let u of [-18,17]){
       j([u,0,2.92],[u,9.33,2.92],.119,0x686665);b(u,9,2.92,.1,.13,1.77,iron);
       j([u,7,3.31],[u,7.87,3.31],.27,0x86847e);
     }
     for(let t=0;t<6;t++){
       const line=i=>[i-18,(t<3?9.12:7.87)-.55*Math.sin(i*Math.PI/35),2.34+t*.231];
       for(let i=0;i<35;i++)j(line(i),line(i+1),.015,iron);
     }
   }
   const people=pedestrians(room);people.begin();
   for(let [i,[a,v]] of [[-E*.6,2.08],[-E*.44,2.43],[E+.72,1.84],[E+4.15,1.79],[1.54,2.79],[3.62,2.13]].entries()){
     if((id==='wagyu'||id==='matcha')&&(i===0||i===1||i===5))continue;
     people.draw((i+id.length)%8,new T.Vector3(a,.019,v),i===4?2.13:i===5?-1.13:i%2?-1.51:1.48,0,0,
       {matrix:new T.Matrix4(),level:()=>.019,period:12,child:i===1,photo:i===4&&id!=='wagyu'?1:0,shooter:true});
   }
   people.end();
   for(let [bag,k] of [[B,'front'],[S,'brick'],[L,'bulb']]){
     let i=room.children.length;bag.finish();
     for(let obj of room.children.slice(i)){
       if(k==='bulb'){
         obj.material=new T.MeshBasicMaterial({vertexColors:!obj.isInstancedMesh,side:T.DoubleSide});
         obj.material.color.setScalar(2);obj.castShadow=false;
       }else style(obj.material,k);
     }
   }
 }
 // Hotel Nord, OSM 526423205. Rounded bay on the canal-side corner.
 const nord=new T.Group();root.add(nord);nord.position.set(-47.6,2.76,-197.1);nord.rotation.y=2.011;
 const iz=nord.rotation.y,N=batch(nord),Z=batch(nord),marble=0xbfa895,copper=0x54333b;
 const world=(x,y,z)=>nord.localToWorld(new T.Vector3(x,y,z)).toArray();
 ctx.fillStyle='red';ctx.beginPath();
 for(let [x,z] of [[-24,1.4],[24,1.4],[24,-31.8],[-24,-31.8]]){let [a,,b]=world(x,0,z);ctx.lineTo(a,b)}
 ctx.closePath();ctx.fill();
 zones.push((x,z)=>{
   const q=nord.worldToLocal(new T.Vector3(x,0,z));
   return Math.abs(q.x)<24.1&&q.z>-32&&q.z<1.44?39:null;
 });
 N.box(0,-2,-15,50,4,35,snow);
 N.box(-2,11.71,-15,42,23.42,30,marble);N.box(21,11.71,-17,4,23.42,26,marble);
 const curb=[[19,0]];
 for(let i=1;i<=12;i++)curb.push([19+4*Math.sin(Math.PI*i/24),-4+4*Math.cos(Math.PI*i/24)]);
 curb.unshift([-23,0]);curb.push([23,-30],[-23,-30],[-23,0]);
 for(let i=0;i<curb.length-1;i++){
   const [x,z]=curb[i],[a,b]=curb[i+1];
   if(i&&i<=12)N.face([[x,0,z],[a,0,b],[a,23.42,b],[x,23.42,z]],marble);
   for(let [h,r,k] of [[7.51,.19,0xa78569],[20.12,.134,marble],[23.37,.23,0x896b54],[23.61,.223,snow]])
     N.beam([x,h,z],[a,h,b],r,k);
   N.face([[0,23.49,-15],[x,23.49,z],[a,23.49,b]],snow);
 }
 const bay=(x,z,r,col)=>{
   const p=(u,h,v)=>[x+u*Math.cos(r)+v*Math.sin(r),h,z-u*Math.sin(r)+v*Math.cos(r)];
   const box=(u,h,v,w,H,d,k)=>N.box(...p(u,h,v),w,H,d,k,r);
   for(let i=0;i<5;i++){
     const y=9.18+3.09*i,t=1.32+(i===4?.21:0);
     box(0,y,.04,t+.181,1.73,.18,iron);
     box(0,y-.9,.09,t+.41,.134,.328,0x997157);
     const lit=(col*7+i*11)%13<6;
     if(lit)Z.face([p(-t/2,y-.77,.14),p(t/2,y-.77,.14),p(t/2,y+.77,.14),p(-t/2,y+.77,.14)],col%2?0xeab477:0xf0db9d);
     else box(0,y,.146,t,1.54,.025,0x465564);
     box(0,y,.167,.066,1.56,.046,iron);
   }
   if(col%2)return;
   pool(world(x,2,z),7.3);
   box(0,2.46,.07,3.08,4.6,.22,iron);
   const arch=i=>p(1.55*Math.cos(i*Math.PI/18),4.73+1.55*Math.sin(i*Math.PI/18),.21);
   for(let i=0;i<18;i++){
     N.face([arch(i),arch(i+1),p(0,4.73,.21)],iron);
     N.beam(arch(i),arch(i+1),.106,0x926b53);
   }
   for(let j=-1;j<=1;j++)box(j*.94,1.58,.201,.82,2.75,.038,0xcb9866);
 };
 for(let i=0;i<12;i++)bay(-21+i*3.39,0,0,i);
 for(let i=0;i<7;i++)bay(23,-6.56-i*3.48,Math.PI/2,i);
 for(let i=0;i<8;i++)bay(-23,-2.09-i*3.69,-Math.PI/2,i);
 bay(21.84,-1.16,Math.PI/4,0);
 N.beam([18.1,23.5,-4.73],[18.1,26.09,-4.73],3.94,iron);
 const ring=i=>[18.1+4.004*Math.cos(i*Math.PI/12),-4.73+4.004*Math.sin(i*Math.PI/12)];
 for(let i=0;i<24;i++){
   const [x,z]=ring(i),[a,b]=ring(i+1);
   Z.face([[x,23.63,z],[x,25.73,z],[a,25.73,b],[a,23.63,b]],0xe8a258);
   N.beam([x,23.55,z],[x,26.15,z],.073,copper);
 }
 const dome=new T.Mesh(new T.SphereGeometry(4.22,36,19,0,Math.PI*2,0,Math.PI/2),new T.MeshStandardMaterial({color:copper,roughness:.46}));
 dome.position.set(18.1,25.88,-4.73);dome.scale.y=1.13;nord.add(dome);
 N.beam([18.1,30.35,-4.73],[18.1,33.18,-4.73],.103,copper);N.orb(18.1,32.02,-4.73,.611,.58,.611,copper);
 N.finish();for(const o of nord.children)style(o.material,'hotel');
 const windows=Z.finish();windows.material=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true});windows.castShadow=false;
 let night=-1;
 return {
   floor(x,z){for(const f of zones){const y=f(x,z);if(y!==null)return y}return null},
   update(){if(night!==U.night.value){night=U.night.value;windows.material.color.setScalar(.43+1.22*night);for(let s of warmSigns)s.emissiveIntensity=.085+.69*night}}
 };
}
