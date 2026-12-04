import * as T from 'three';
import {route} from './otaru_walk.js?v=58';

// OSM way 597595670. x runs along the long storefront, z out onto Route 5.
export function convenience({root,ring,B,batch,panel,lamps,blockers,ground}){
 const [a,b,,o]=ring,V=T.Vector3,S=T.MathUtils.smoothstep;
 const L=Math.hypot(a[0]-o[0],a[1]-o[1]),D=Math.hypot(a[0]-b[0],a[1]-b[1]);
 const A=Math.atan2(o[1]-a[1],a[0]-o[0]),c=Math.cos(A),s=Math.sin(A);
 const y=ground(...o)+.19,steel=0x49423a,stone=0xb78662,snow=0xe3edf7;
 const p=(x,h,z)=>[o[0]+c*x+s*z,y+h,o[1]-s*x+c*z];
 const wrap=mesh=>(x,h,z,w,H,d,k)=>mesh.box(...p(x,h,z),w,H,d,k,A),box=wrap(B);
 blockers.push({ring,top:y+5.6});
 const inside=new T.Group();root.add(inside);
 const stock=batch(inside),lit=wrap(stock);
 const daylight=new T.MeshBasicMaterial();
 box(L/2,-.47,-D/2+.54,L+.18,.94,D+1.08,0x8e8b82);
 box(L/2,1.81,-D+.12,L,3.62,.24,stone);
 box(L-.12,1.81,-D/2,.24,3.62,D,stone);
 box(.13,1.75,-(D+4.36)/2,.26,3.5,D-4.36,stone);
 for(let i=0;i<29;i++)box(-.005,.115*i,-(D+4.36)/2,.021,.012,D-4.36,0x816850);
 box(L/2,3.52,-D/2+.52,L+1.06,1.15,D+1.38,0xbeb29c);
 box(L/2,4.15,-D/2+.54,L+1.18,.13,D+1.48,0x596678);
 box(L/2,4.32,-D/2+.54,L+1.25,.23,D+1.55,snow);
 for(let i=0;i<46;i++)B.orb(...p(i*L/45,4.34,1.24),.71,.11+.038*Math.sin(i*4.35),.154,snow,A);
 for(const x of [6,8.8,17]){
   box(x,4.91,-D+2,1.55,.96,1.05,steel);
   box(x,5.43,-D+2,1.67,.18,1.16,snow);
   for(let j=0;j<7;j++)box(x,4.55+.107*j,-D+2.54,1.39,.046,.043,0x414e5e);
 }
 const art=(x,h,z,w,H,draw,side=false)=>{
   const m=panel(root,...p(x,h,z),w,H,draw,side?A-Math.PI/2:A);
   m.name='Shop sign';return m;
 };
 const stripes=[0xef7621,0x00845d,0xc91f33];
 for(const [j,k] of [0xeee9db,...stripes].entries()){
   const h=j?4.015-j*.257:3.52,H=j?.186:.964;
   lit(L/2,h,1.235+j*.009,L+1.12,H,.062,k);
   lit(-.547-j*.009,h,-(D-1.25)/2,.063,H,D+1.27,k);
 }
 for(const x of [4.92])art(x,3.53,1.32,1.14,1.06,logo);
 art(-.61,3.53,-3.51,1.14,1.06,logo,true);
 // Soft light on the stock is baked into per-instance colours. Glass remains separate.
 lit(L/2,.01,-D/2,L-.4,.015,D-.25,0xcbbba2);
 lit(L/2,1.45,-D+.27,L-.43,2.9,.04,0xdfcdae);
 lit(L/2,2.92,-D/2,L-.4,.025,D-.32,0xefe8cf);
 for(let x=1;x<L;x+=2.2)lit(x,2.879,-3.45,.163,.048,5.6,0xffffff);
 const palette=[0xba482c,0xcaa25e,0xe9d9ac,0x467361,0xffe9b7,0x425977,0xe09850];
 for(const z of [-1.45,-4.74,-8.82])for(let x=1.25;x<L-1;x+=2.36){
   if(x>2.5&&x<7&&z> -8)continue;
   const n=z===-1.45?3:z===-4.74?5:7;
   lit(x,.15*n+.13,z,2.25,.3*n+.22,.38,0x71604e);
   for(let j=0;j<n;j++){
     lit(x,.24+j*.303,z+.26,2.26,.044,.42,0xf2dab1);
     for(let k=0;k<14;k++){
       const id=Math.abs(Math.floor(x*3+j*29+k*.41+z)),h=.154+.029*(id%4);
       const tint=new T.Color(palette[id%7]).multiplyScalar((z< -6?.42:z< -3?.64:.94)*(.75+.053*j));
       lit(x-1.03+k*.156,.26+h/2+j*.303,z+.3,.129,h,.135,tint.getHex());
       if(z> -6)lit(x-1.03+k*.156,.26+.5*h+j*.303,z+.372,.083,.029,.016,0xf7f0da);
       if(k%3===0)lit(x-1.03+k*.156,.24+j*.303,z+.48,.114,.042,.014,0xffefac);
     }
   }
 }
 const glass=new T.MeshStandardMaterial({color:0x374e5a,metalness:.91,roughness:.095,transparent:true,opacity:.67,depthWrite:false,side:T.DoubleSide});
 function pane(parent,x,h,z,w,H,side=false){
   const m=new T.Mesh(new T.PlaneGeometry(w,H),glass);m.rotation.y=side?A-Math.PI/2:A;
   m.position.set(...p(x,h,z));m.name="Seven glazing";parent.add(m);
 }
 // Ochre running-bond tiles, with recessed joints at piers and sill.
 function bricks(l,r,h){
   box((l+r)*.5,h/2,.086,r-l,h,.235,0x765441);
   for(let row=0;row<Math.round(h/.093);row++)for(let x=l-.146*(row%2);x<r;x+=.292){
     const a=Math.max(l,x),b=Math.min(r,x+.292);if(b-a<.012)continue;
     box((a+b)*.5,(row+.5)*.093,.208,b-a-.007,.087,.024,[0xd3a274,0xc9996c,0xddaf83,0xd6a579][(row+Math.abs(Math.round(x*77)))%4]);
   }
 }
 for(const [l,r] of [[0,.48],[1.34,1.73],[10.48,10.94],[16.63,17.04],[L-.58,L]])bricks(l,r,2.915);
 bricks(.48,1.33,.373);bricks(1.74,2.97,.373);bricks(6.89,10.47,.373);bricks(10.95,16.62,.373);bricks(17.05,L-.59,.373);
 for(let i=1.4;i<L;i+=1.82)if(Math.abs(i-4.9)>.68)box(i,3.54,1.30,.018,.962,.032,0xa9aca4);
 const door=4.92,left=door-.94,right=door+.94;
 box(L*.5,2.74,0,L,.44,.16,0x8c7a67);
 for(const [u,v] of [[.13,left],[right,L-.25]]){
   const n=Math.ceil((v-u)/1.71);
   box((u+v)/2,.13,0,v-u,.26,.172,steel);
   pane(root,(u+v)/2,1.39,0,v-u,2.28);
   for(let i=0;i<=n;i++)box(u+(v-u)*i/n,1.41,0,.065,2.32,.117,steel);
   for(let j=0;j<3;j++)lit((u+v)/2,1.06-j*.036,.012,v-u,.023,.012,stripes[j]);
 }
 box(.09,1.48,0,.26,2.96,.25,stone);
 box(.08,.2,-2.18,.22,.4,4.36,stone);
 box(.08,2.77,-2.18,.22,.4,4.36,stone);
 pane(root,.04,1.48,-2.18,4.36,2.2,true);
 for(let j=1;j<4;j++)box(.045,1.47,-j*1.09,.113,2.2,.054,steel);
 function label(title,bg){return (g,W,H)=>{
   g.fillStyle=bg;g.fillRect(0,0,W,H);g.fillStyle='white';g.font='bold '+H*.58+'px sans-serif';g.textAlign='center';g.fillText(title,W*.5,H*.72,W*.93);
 };}
 art(-.035,2.31,-6.88,3.15,.32,label('小樽船見坂下店','#785d46'),true);
 art(door,2.746,.392,5.65,.381,(g,W,H)=>{
   g.fillStyle='#392922';g.fillRect(0,0,W,H);g.fillStyle='#e7b553';g.fillRect(.62*W,0,.38*W,H);
   g.fillStyle='#ffe8b2';g.font='bold '+.56*H+'px Georgia';g.fillText('THE SEVEN SWEETS',.032*W,.704*H,.422*W);
   for(const z of [.521,.579]){
     g.beginPath();g.ellipse(z*W,H*.51,W*.038,H*.40,0,0,7);g.fillStyle='#d69848';g.fill();
     g.beginPath();g.ellipse(z*W,H*.57,W*.032,H*.26,0,0,7);g.fillStyle='#ffebbb';g.fill();
   }
   g.fillStyle='#523727';g.font='bold '+.48*H+'px sans-serif';g.fillText('スイーツで、しあわせ。',W*.64,H*.68,W*.338);
 });
 for(const x of [2.48,7.39])art(x,1.38,.084,.714,.247,label('たばこ　酒','#8b4030'));
 for(const x of [2.32,2.72,7.21,7.62])art(x,.715,.092,.345,.484,poster(x>7?1:2));
 art(-.025,1.79,-6.9,2.83,.54,label('ATM　酒　たばこ','#007650'),true);
 for(const [x,kind] of [[2.3,0],[8.32,1],[13.18,2],[19.59,1]])art(x,1.925,.079,.491,.654,poster(kind));
 art(.00,1.6,-1.66,.71,.98,poster(2),true);
 art(-.029,1.31,-4.67,.42,.24,label('20−12','#193e66'),true);
 // Narrow fabric banners sit under the eaves, clear of the sliding leaves and ramp.
 for(const [x,coffee] of [[1.08,false],[8.39,true]]){
   const z=.77;
   box(x,.112,z,.39,.224,.39,0xd7bc87);
   B.beam(p(x,0,z),p(x,2.39,z),.019,steel);
   B.beam(p(x-.035,2.28,z),p(x+.53,2.28,z),.014,steel);
   const flag=art(x+.263,1.48,z,.476,1.58,(g,W,H)=>{
     g.fillStyle=coffee?'#563026':'#a9272e';g.fillRect(0,0,W,H);
     g.strokeStyle='#f1c571';g.lineWidth=W*.02;g.strokeRect(.05*W,.02*H,.90*W,.96*H);
     g.textAlign='center';g.fillStyle='#ffdb90';g.font='bold '+.205*W+'px sans-serif';
     g.fillText(coffee?'挽きたて':'冬の味',W*.5,H*.14,W*.78);
     const letters=[...(coffee?'珈琲':'おでん')];
     g.font='bold '+.71*W+'px serif';g.fillStyle='#fff8df';
     letters.forEach((l,i)=>g.fillText(l,W*.5,H*(.385+.222*i)));
     if(coffee){g.font='bold '+.23*W+'px Georgia';g.fillText('CAFÉ',W*.5,H*.815);}
   });
   flag.geometry.dispose();flag.geometry=new T.PlaneGeometry(.476,1.58,10,16);
   const v=flag.geometry.attributes.position;
   for(let j=0;j<v.count;j++)v.setZ(j,.058*Math.sin(17*v.getX(j)+5*v.getY(j))*(.24+v.getX(j))*(.8-v.getY(j)));
   flag.geometry.computeVertexNormals();
 }
 // Sliding leaves retract in front of fixed glass.
 const leaves=[-1,1].map(side=>{
   const leaf=new T.Group(),x=door+side*.47,m=batch(leaf),bar=wrap(m);
   leaf.name="Seven sliding door";root.add(leaf);pane(leaf,x,1.25,.143,.904,2.47);
   for(const d of [-.449,.449])bar(x+d,1.25,.14,.043,2.5,.062,steel);
   for(const h of [.062,2.46])bar(x,h,.14,.94,.082,.058,steel);
   bar(x,1.02,.14,.94,.07,.058,0xf1f0e9);m.finish();
   leaf.add(art(x,1.53,.19,.345,.342,logo));
   leaf.add(art(x,.653,.193,.39,.509,poster(side<0?2:0)));
   leaf.add(art(x,1.02,.192,.62,.065,label(side<0?'◀　自動ドア':'自動ドア　▶','#15654a')));
   return leaf;
 });
 box(door,2.53,.142,4.05,.12,.225,steel);
 box(door,2.528,.267,.269,.078,.076,0x202634);
 box(door,.023,.59,2.39,.031,.85,0x394749);
 // Shallow ramp to the cleared approach.
 const surface=(x,z)=>{const [u,,v]=p(x,0,z);return ground(u,v)-y;};
 B.face([p(left-.31,0,1.06),p(right+.31,0,1.06),p(right+.31,surface(right+.31,3.1)+.03,3.1),p(left-.31,surface(left-.31,3.1)+.03,3.1)],0xa3a6a5);
 for(const [a,b] of [[.63,3.29],[6.53,8.69],[11.33,13.41],[15.1,17.27],[19.13,21.5]]){
   const z=1.04,k=0x9bacae;
   for(const [x,sign] of [[a,1],[b,-1]]){
     const arc=t=>p(x+sign*.172*(1-Math.cos(t)),.593+.172*Math.sin(t),z);
     B.beam(p(x,-.26,z),arc(0),.047,k);
     for(let i=0;i<8;i++)B.beam(arc(i*Math.PI/16),arc((i+1)*Math.PI/16),.047,k);
   }
   B.beam(p(a+.17,.765,z),p(b-.17,.765,z),.047,k);
 }
 for(let x=1.7;x<L;x+=4){
   lit(x,2.928,.67,1.22,.027,.115,0xfff4d9);
   lamps.push([...p(x,2.89,.69),6,1]);
 }
 stock.finish();inside.traverse(m=>{if(m.isMesh){m.castShadow=false;m.material=daylight;}});
 const half=Math.PI/2;
 const commute=[
   [[0,-1,3.62,half],[5,door,3.62,half],[6,door,3.62,Math.PI],
    [12,door,-3.26,Math.PI],[22,door,-3.26,Math.PI],[24,door,-3.26,0],
    [30,door,3.62,0],[31,door,3.62,-half],[37,-1,3.62,-half],[40,-1,3.62,half]],
   [[0,2.85,1.98,Math.PI],[11,2.85,1.98,Math.PI],[12,2.85,1.98,-half],
    [17,-.88,1.98,-half],[18,-.88,1.98,half],[28,-.88,1.98,half],
    [33,2.85,1.98,half],[34,2.85,1.98,Math.PI],[40,2.85,1.98,Math.PI]],
   [[0,12.33,2.06,-half],[6,6.68,2.06,-half],[7,6.68,2.06,Math.PI],
    [24,6.68,2.06,Math.PI],[25,6.68,2.06,half],[31,12.33,2.06,half],
    [33,12.33,2.06,-half],[40,12.33,2.06,-half]]
 ];
 function standing(u,v){
   const z=(u-o[0])*s+(v-o[1])*c,x=(u-o[0])*c-(v-o[1])*s;
   if(z<=1.07)return y+.038;
   if(z<3.1&&Math.abs(x-door)<1.25)return y+.031+surface(x,3.1)*(z-1.07)/2.03;
   return ground(u,v)+.027;
 }
 return (t,night,visitors,matrix)=>{
   glass.opacity=.87-.48*night;
   daylight.color.setRGB(.88-.08*night,.87-.091*night,.84-.103*night);
   const v=t%40;
   const visitor=commute.map(k=>route(k,v));
   for(const [j,{x,z,heading,dist,walk}] of visitor.entries()){
     const pos=new V(...p(x,0,z));pos.y=standing(pos.x,pos.z);
     visitors.draw([0,2,5][j],pos,A+heading,walk,dist,{period:18,matrix,level:standing,suit:1+j});
   }
   const open=.92*(1-S(Math.abs(visitor[0].z-.14),.97,2.04));
   leaves.forEach((m,j)=>m.position.set(c,0,-s).multiplyScalar((j?1:-1)*open));
 };
}

export function logo(g,W,H){
 g.save();g.scale(W,H);g.fillStyle='#fffdf3';g.fillRect(0,0,1,1);
 g.fillStyle='#ff741a';g.fillRect(.18,.083,.56,.172);
 g.fillStyle='#d5272e';g.beginPath();g.moveTo(.823,.066);g.bezierCurveTo(.452,.21,.395,.47,.391,.925);
 g.lineTo(.577,.925);g.bezierCurveTo(.565,.553,.608,.353,.823,.271);g.fill();
 g.fillStyle='#fffdf3';g.fillRect(.088,.5,.825,.219);g.fillStyle='#006851';
 g.textAlign='center';g.font='900 .226px Arial';g.fillText('ELEVEn',.5,.684,.77);g.restore();
}
function poster(i){return (g,W,H)=>{
 g.scale(W/128,H/180);const bg=['#9c391f','#214f45','#364553'][i];
 g.fillStyle='#f9efd1';g.fillRect(0,0,128,180);g.fillStyle=bg;g.fillRect(4,4,120,140);
 g.textAlign='center';g.font='bold 20px sans-serif';g.fillStyle='#fff3d0';g.fillText(['中華まん','おにぎり','HOT'][i],64,37,116);
 g.fillStyle='#fff3d5';
 if(i===1){
   g.beginPath();g.moveTo(64,53);g.lineTo(107,119);g.lineTo(21,119);g.fill();g.fillStyle='#253637';g.fillRect(48,95,32,24);
 }else if(i===2){
   g.fillRect(39,70,50,51);g.beginPath();g.ellipse(64,69,26,8,0,0,7);g.fill();g.fillStyle='#784326';g.beginPath();g.ellipse(64,69,22,6,0,0,7);g.fill();
 }else{g.beginPath();g.ellipse(64,93,42,31,0,0,7);g.fill();}
 g.fillStyle=bg;g.font='bold 15px sans-serif';g.fillText(['あつあつ','北海道産米','SEVEN CAFÉ'][i],64,167,115);
};}
