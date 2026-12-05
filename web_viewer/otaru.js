import {createOtaruLoading} from './otaru_loading.js?v=2';
import {shotDissolve} from './otaru_dissolve.js?v=84';
import {actorFade,fadeTrip} from './otaru_actor_fade.js?v=51';
import {weather} from './otaru_weather.js?v=61';
import {optics} from './otaru_optics.js?v=86';
import {drifts} from './otaru_winter.js?v=20';
import {makeTengu} from './tengu.js?v=79';
import {mountainLight,coolRoad,vergeDistrict} from './tengu_light.js?v=54';
import {makeFunami,streetShot} from './otaru_funami.js?v=87';
import {makeCanal} from './otaru_canal.js?v=84';
let waterfront;
let ride,prevPose,funami,streetEpoch;
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {DRACOLoader} from 'three/addons/loaders/DRACOLoader.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const $=s=>document.querySelector(s),qa=new URLSearchParams(location.search);
const fill={value:0},alpine={value:0};
function slopeFill(on){
 fill.value=Number(on);$('#slope-fill').setAttribute('aria-pressed',String(on));
}
slopeFill(qa.get('piste')==='1');
$('#slope-fill').onclick=()=>slopeFill(!fill.value);
const weatherLevels={light:100,heavy:148,storm:200};
const DEFAULT_SHOT='funami_harbor';
const state={wind:qa.get('wind')!=='0',preset:DEFAULT_SHOT,tod:'blue',filter:'love_letter',lang:window.SkylinePortal.getStoredLang(),festival:true,blue:true,labels:true,snow:weatherLevels.heavy,cover:90,grain:75,glow:100,reflect:100,mist:100,bloom:30,exposure:112};
const renderer=new THREE.WebGLRenderer({antialias:true,logarithmicDepthBuffer:true,powerPreference:'high-performance',preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
$('#canvas-wrap').appendChild(renderer.domElement);
const scene=new THREE.Scene();scene.fog=new THREE.FogExp2(0x8fa7c1,.00025);
const camera=new THREE.PerspectiveCamera(42,innerWidth/innerHeight,.3,18000);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.dampingFactor=.07;controls.minDistance=22;controls.maxDistance=680;controls.maxPolarAngle=Math.PI*.54;
const ctx=renderer.getContext(),ext=ctx.getExtension("WEBGL_debug_renderer_info");
const software=ext&&/swiftshader|llvmpipe/i.test(ctx.getParameter(ext.UNMASKED_RENDERER_WEBGL));
// Keep the controls at native resolution on GPU-less clients.
if(software)renderer.setPixelRatio(Math.min(.69,devicePixelRatio));
const composer=new EffectComposer(renderer);composer.renderTarget1.samples=composer.renderTarget2.samples=!software&&innerWidth>760?4:0;composer.addPass(new RenderPass(scene,camera));
const bloom=new UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight),.30,.45,.84);composer.addPass(bloom);composer.addPass(new OutputPass());
const hemi=new THREE.HemisphereLight(0xa8ccf0,0x6f8eb5,1.5);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xffe6ce,1.8);sun.position.set(-700,1000,450);scene.add(sun);
sun.castShadow=true;sun.shadow.mapSize.setScalar(software?1024:2048);sun.shadow.camera.left=-160;sun.shadow.camera.right=160;sun.shadow.camera.top=160;sun.shadow.camera.bottom=-160;sun.shadow.camera.near=1;sun.shadow.camera.far=2500;sun.shadow.normalBias=.08;sun.shadow.bias=-.0002;scene.add(sun.target);
let elevation,geo,city,canalCurve,waterMaterial,blueMaterial,candleMaterial,glowMaterial,windowMaterial,pines=[],moving=[],transition=null,ready=false;
const collisionGrid=new Map();
function registerColliders(list){for(const c of list){const xs=c.p.map(p=>p[0]),ys=c.p.map(p=>p[1]);for(let i=Math.floor(Math.min(...xs)/80);i<=Math.floor(Math.max(...xs)/80);i++)for(let j=Math.floor(Math.min(...ys)/80);j<=Math.floor(Math.max(...ys)/80);j++){const key=i+','+j;if(!collisionGrid.has(key))collisionGrid.set(key,[]);collisionGrid.get(key).push(c);}}}
function safeFloor(x,z){
 if(waterfront?.active){const y=waterfront.floor(x,z);if(y!==null)return y}
 if(funami?.root.visible){const y=funami.floor(x,z,state.preset);if(y!==null)return y;}
 let floor=terrainAt(x,z)+2.5;const list=collisionGrid.get(Math.floor(x/80)+','+Math.floor(-z/80))||[];for(const c of list){let inside=false;const y=-z;for(let i=0,j=c.p.length-1;i<c.p.length;j=i++){const a=c.p[i],b=c.p[j];if(((a[1]>y)!==(b[1]>y))&&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]))inside=!inside;}if(inside)floor=Math.max(floor,c.top+2.5);}return floor;}
const uniforms={time:{value:0},snowFog:{value:0},snowCover:{value:.9},night:{value:.65}};
function terrainAt(x,z){
  if(geo&&x>-740&&x<-690&&z>-90&&z<90)return geo.station[2];
  if(!elevation)return 0;let u=THREE.MathUtils.clamp((x-elevation.x0)/elevation.step,0,elevation.values[0].length-1),v=THREE.MathUtils.clamp((-z-elevation.y0)/elevation.step,0,elevation.values.length-1),i=Math.min(Math.floor(u),elevation.values[0].length-2),j=Math.min(Math.floor(v),elevation.values.length-2),a=u-i,b=v-j,h=elevation.values;
  let height=(1-b)*((1-a)*h[j][i]+a*h[j][i+1])+b*((1-a)*h[j+1][i]+a*h[j+1][i+1]);
  if(x<-2040&&x>-2520&&z>2080&&z<2950){
    const base=z<2500,dx=x+(base?2164.351:2401.559),dy=(base?2193.369:2832.720)-z;
    const along=(dx*.34784+dy*.93756)*(base?-1:1),side=dx*.93756-dy*.34784;
    const t=Math.min(1,Math.max(0,Math.abs(along+11)-16,Math.abs(side)-21)/35);
    const bench=(base?202:471)-.82-Math.min(Math.max(side-14,0)*.18,1.8)-(base?0:Math.max(along,0)*.57);
    height+=(1-t*t*(3-2*t))*(bench-height);
    if(!base){
      // Level the compacted lookout and grade back to the piste outside its rail.
      const fade=THREE.MathUtils.smoothstep;
      const lookout=(1-fade(Math.abs(along+.6),5.5,9.5))*(1-fade(Math.abs(side-28),6,10));
      height+=(468.42-height)*lookout;
    }
    // The snow-packed apron meets the concrete bench at a low curb and
    // rolls out to the loop road. Keep the stairs and the west lot intact.
    if(base&&side>20&&side<42){
      const ease=THREE.MathUtils.smoothstep;
      const apron=ease(side,20,25)*(1-ease(side,30,42))*(1-ease(Math.abs(along+13),16,23));
      height+=apron*(200.22-height);
    }
  }
  // Grade the bus pull-in and turning pad; blend into the survey outside the lot.
  if(x>-2240&&x<-2150&&z>2068&&z<2152){
    const u=x+2164,v=z-2193;
    const q=Math.max(Math.abs(u+31)-20,Math.abs(v+79)-15);
    const w=1-THREE.MathUtils.smoothstep(q,0,15);
    height+=(196.34-height)*w;
  }
  return height+drifts(x,z);
}
const presets={
 asakusa_classic:{zh:'浅草桥 · 运河雪夜',en:'Asakusa Bridge · Canal night',p:[143,12,54],t:[5,3,-210],fov:42,note:['沿着石造仓库与灯影，看运河转弯。','Follow the curve of the warehouses and their reflections.']},
 otaru_ropeway:{zh:'天狗山 · 空中缆车',en:'Mt. Tengu · Ropeway',p:[-2391,443,2745],t:[-2319,411,2611],fov:42,note:['山坡上的红白缆车，背后是小樽与石狩湾。','A red-and-white cabin above snowy slopes, Otaru and the bay.']},
 funami_harbor:{zh:'船见坂 · 坡顶望港',en:'Funamizaka · Harbor view',p:[-880,51,-97],t:[-784,39,-127],fov:14,note:['越过船见桥，望向小樽港。','Across Funami Bridge to Otaru Port.']},
 funami_ridge:{zh:'船见坂 · 回望雪岭',en:'Funamizaka · Snow ridge',note:['从坂下回望冬林与坡上民居。','Winter woods rise behind the hillside homes.']},
 funami_taxi:{zh:'稻穗 · 雪街车流',en:'Inaho · Street traffic',note:['从路边看出租车停靠、行人过街。','Taxis and the pedestrian crossing from the curb.']},
 funami_baywide:{zh:'船见坂 · 港湾屋脊',en:'Funamizaka · Rooftops & bay',note:['雪屋顶、码头和远海。','Snowy rooftops, the pier and the open sea.']},
 jr_board:{zh:'小樽站 · 月台上下客',en:'Otaru · Boarding',note:['在月台边看游客先下后上。','Travellers alight before boarding.']},
 jr_cab:{zh:'小樽站 · 山线车头',en:'Otaru · H100 cab',note:['从列车前侧拍雪铲、方向幕和车灯。','The destination display, headlamps and plough.']},
 jr_buses:{zh:'小樽站 · 巴士候车棚',en:'Otaru · Bus stop',note:['1号站棚与开往手稻站南口的巴士。','Snowy bus shelters beside the forecourt.']},
 jr_visitors:{zh:'小樽站 · 站前旅人',en:'Otaru · Winter visitors',note:['站前店铺旁，三位旅人在长椅边小聚。','Three friends meet by the shops outside the station.']},
 jr_name:{zh:'小樽站 · 月台吊牌',en:'Otaru · Platform sign',note:['仰看小樽 S15 站名标与雨棚梁架。','The Otaru S15 sign beneath the canopy.']},
 jr_retro:{zh:'小樽站 · 裕次郎月台',en:'Otaru · Yūjirō platform',note:['4 号月台的玻璃灯与蓝色纪念牌。','Glass lamps and the blue commemorative sign at platform 4.']},
 jr_yard:{zh:'小樽站 · 铁路站场',en:'Otaru · Railway yard',note:['两座月台经地下通道连接，黄色「改札・出口」牌指向楼梯。','Yellow exit signs mark the stairs to the passage beneath the tracks.']},
 funami_lane:{zh:'船见桥 · 铁路横巷',en:'Funami Bridge · Railside lanes',note:['俯看桥西的两条雪巷与铁路边坡。','The two side streets and railway embankment west of Funami Bridge.']},
 funami_seven:{zh:'船见坂下 · 7-Eleven',en:'Funamizakashita · 7-Eleven',note:['稻穗三丁目，隔街看便利店和停车场。','Across the street from the store and car park in Inaho 3-chome.']},
 funami_backstreet:{zh:'稻穗 · 雪后横街',en:'Inaho · Cross street',note:['从路口看横街与住宅庭院。','The crossing and the neighboring residential lanes.']},
 jr_blocks:{zh:'小樽站 · 站前街区',en:'Otaru · Station district',note:['从站前路口斜望中央通的店面、行道树和车流。','Across the intersection toward the shops on Chuo-dori.']},
 jr_facade:{zh:'小樽站 · 站前时钟',en:'Otaru · Station clock',note:['砖墙、钟面和候客的白色出租车。','The station clock above a waiting taxi.']},
 jr_arrive:{zh:'JR 小樽 · 山线进站',en:'JR Otaru · Arrivals',note:['H100 列车驶过船见桥，进站后折返。','A local train arrives via Funami Bridge and reverses.']},
 jr_train:{zh:'JR 小樽 · 雪国列车',en:'JR Otaru · Winter train',note:['绿带列车停靠后驶向南小樽。点「重看发车」可回到离站前。','A local departs towards Minami-Otaru. Replay to return to the platform.']},
 jr_depot:{zh:'小樽站 · 沿轨望山',en:'Otaru · Tracks & hills',note:['越过月台雨棚回望船见桥。','Station canopies and Funami Bridge beyond.']},
 funami_rail:{zh:'船见桥 · 函馆本线',en:'Funami Bridge · Railway',note:['沿铁路切口望向积雪的船见桥。','Snowy Funami Bridge above the Hakodate Main Line.']},
 funami_shops:{zh:'稻穗 · 坂下商街',en:'Inaho · Shopfronts',note:['两位游客在干货店门前互拍，再依次进店。','Two friends take photos before entering the seafood shop.']},
 funami_marketwide:{zh:'稻穗 · 商街俯瞰',en:'Inaho · Market overview',note:['俯看国道与市场前的雪街。','An elevated view of the highway and market frontage.']},
 funami_sign:{zh:'船见坂 · 15% 坡道牌',en:'Funamizaka · 15% grade',p:[-883,52,-97],t:[-786,41,-123],fov:21,note:['从坡道牌旁看雪街与海湾。','The winter slope and bay beyond the grade marker.']},
 telephoto_taxi_street:{zh:'船见坂 · 长焦雪街',en:'Funamizaka · Telephoto snow street',p:[-628,23,-182.5],t:[-719,32,-150.7],fov:24,note:['用长焦压缩雪坡，留下电线与出租车的日常。','A compressed winter street of utility wires and vintage taxis.']},
 jr_snow_station:{zh:'JR 小樽 · 雪国月台',en:'JR Otaru · Snow platform',p:[-711,30.2,78],t:[-716,29.8,37],fov:40,note:['积雪站牌、绿色横线和蓝色雪影。','A snow-capped sign, a green stripe and blue winter shadows.']},
 place_denuki:{zh:'出抜小路',en:'Denuki',note:['望楼下的灯笼与人力车。','Paper lanterns and a rickshaw beneath the watchtower.']},
 place_uroko:{zh:'鱗番屋',en:'Uroko',note:['色内街角的木墙与海鲜招牌。','A timber corner shop in Ironai.']},
 place_matcha:{zh:'茶和々',en:'Matcha',note:['堺町通的抹茶店和海鲜食堂。','Matcha and seafood shops on Sakaimachi.']},
 place_snoopy:{zh:'史努比村',en:'Snoopy',note:['红砖转角，SNOOPY Village 小樽。','A red brick corner at Snoopy Village Otaru.']},
 place_wagyu:{zh:'和牛小铺',en:'Wagyu',note:['沿街小窗口，北海道热食。','Hot food from a street counter.']},
 canal_follow:{zh:'运河巡游 · 跟船',en:'Canal cruise · Follow',fov:42,note:['拖动环绕游船，滑动进度回到码头。','Orbit the boat or scrub back to the landing.']},
 place_walk:{zh:'堺町通 · 雪街漫步',en:'Sakaimachi · Street walk',fov:49,note:['滑动进度沿堺町通散步，可暂停取景。','Scrub along Sakaimachi. Pause to frame a photo.']},
 canal_deck:{zh:'船上 · 水面穿桥',en:'On deck · Under the bridge',fov:55,note:['站在前甲板看两岸，拖动可转头。','Ride the foredeck. Drag to look around.']},
 canal_bow:{zh:'运河巡游 · 船首',en:'Canal cruise · Bow',fov:47,note:['沿船首看两岸，过桥时镜头升起。','Watch both banks from the bow. The camera rises over the bridge.']},
 canal_cruise:{zh:'中央桥 · 运河游船',en:'Chuo Bridge · Winter cruise',p:[-19,5,-257],t:[-36,1,-281],fov:37,note:['从桥北看冬季带篷游船与乘船栈桥。','Look north toward the winter boat and landing.']},
 canal_chuo:{zh:'中央桥 · 回望浅草桥',en:'Chuo Bridge · Looking south',p:[-19,5,-257],t:[30,3,-181],fov:38,note:['从中央桥回望浅草桥，石仓在左，灯影在右。','Look south from Chuo Bridge, with warehouses to the left.']},
 promenade_walk:{zh:'煤气灯 · 石板步道',en:'Gas lamps · Snow promenade',p:[-75,6,-334],t:[-125,5,-555],fov:46,note:['靠近煤气灯，慢慢沿着运河走。','Walk slowly beside the canal under warm gas lamps.']},
 snow_light_path:{zh:'雪灯之路 · 浮球烛光',en:'Snow Light Path · Floating candles',p:[13,4,-188],t:[-28,.3,-322],fov:42,note:['玻璃浮球随水起伏，烛光留在水面。','Glass buoys drift gently above amber candle reflections.']},
 warehouse_icicles:{zh:'石造仓库 · 冰柱暖窗',en:'Stone warehouses · Icicles and windows',p:[-14,8,-190],t:[33,7,-240],fov:38,note:['厚雪屋檐下面，石墙、冰柱与一扇暖窗。','Stone, crystal icicles and a warm window beneath deep snow.']},
 harbor_aerial:{zh:'山海全貌 · 小樽港航拍',en:'Mountain to sea · Otaru aerial',p:[-900,500,800],t:[-150,20,-90],fov:48,note:['从山地、坡道与铁路，读懂这座港城的地势。','Read the terrain from its ridges, slopes, railway and waterfront.'],wide:true},
 harbor_lights:{zh:'港湾远眺',en:'Harbour vista',p:[-1510,470,1920],t:[-924,280,904],fov:16,wide:true,note:['雪城、沿街灯火与小樽港。','The snowy city, street lights and Otaru Port.']},
 topdown:{zh:'真实地形 · 地图顶视',en:'Real terrain · Map view',p:[-600,1350,600],t:[-600,0,599],fov:48,note:['真实高程 × OSM 建筑与道路，垂直比例 1:1。','Real GSI elevation × OSM roads and buildings. Vertical scale 1:1.'],wide:true}
};
const tods={day:{zh:'❄ 晴雪',en:'❄ Day',zen:0x6a9fda,hor:0xa4c5e5,fog:0xadc6dd,density:.00024,hemi:1.1,sun:1.9,color:0xfff0dd,night:.06},sunset:{zh:'🌅 粉霞',en:'🌅 Dusk',zen:0x687f9f,hor:0xd9b3be,fog:0x8999af,density:.00019,hemi:.70,sun:.85,color:0xffba8e,night:.4},blue:{zh:'🌌 蓝调',en:'🌌 Blue',zen:0x152d50,hor:0x607e9d,fog:0x465f7e,density:.00027,hemi:.42,sun:.22,color:0xb6cef5,night:.8},night:{zh:'🌃 雪夜',en:'🌃 Night',zen:0x071529,hor:0x263c55,fog:0x263e58,density:.00026,hemi:.20,sun:.10,color:0x99bcea,night:1}};
const filters={none:{zh:'原色',en:'Natural',css:'none',tint:'none'},love_letter:{zh:'情书蓝',en:'Love Letter',css:'brightness(1.06) contrast(1.04) saturate(1.12) hue-rotate(6deg)',tint:'linear-gradient(180deg,rgba(165,215,255,.16),rgba(245,248,255,.10))'},amber_film:{zh:'暖灯胶片',en:'Amber Film',css:'brightness(1.04) contrast(1.12) saturate(1.18) sepia(.10) hue-rotate(-4deg)',tint:'radial-gradient(ellipse,rgba(255,216,150,.14),transparent)'},powder_soft:{zh:'粉雪柔焦',en:'Powder Soft',css:'brightness(1.10) contrast(.98) saturate(1.04)',tint:'linear-gradient(rgba(230,244,255,.16),rgba(230,244,255,.16))'},arctic_blue:{zh:'极夜冷调',en:'Arctic Blue',css:'brightness(1.02) contrast(1.14) saturate(1.18) hue-rotate(12deg)',tint:'linear-gradient(rgba(80,150,255,.18),transparent)'}};
const mountDay={value:0};
const skyUniform={uZen:{value:new THREE.Color()},uHor:{value:new THREE.Color()},uCloud:{value:new THREE.Color(0xc2c7d6)},uTime:uniforms.time};
const sky=new THREE.Mesh(new THREE.SphereGeometry(12500,40,20),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:skyUniform,vertexShader:'varying vec3 vD; void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 vD;uniform vec3 uZen,uHor,uCloud;uniform float uTime;float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}void main(){vec3 d=normalize(vD);float h=max(0.,d.y);vec3 c=mix(uHor,uZen,pow(h,.55));vec2 p=d.xz/(h+.28)*3.+vec2(uTime*.001,0);float n=noise(p*2.)*.55+noise(p*5.)*.25+noise(p*13.)*.12+noise(p*32.)*.055+noise(p*69.)*.025;float cl=smoothstep(.30,.65,n)*smoothstep(.005,.074,h)*(1.-smoothstep(.5,.9,h));c=mix(c,uCloud*(.46+.81*smoothstep(.38,.79,n)),cl*.85);gl_FragColor=vec4(c,1.);}`}));scene.add(sky);
function snowSurface(mat){
 if(mat.userData.snowApplied)return;mat.userData.snowApplied=true;
 const old=mat.onBeforeCompile;
 mat.onBeforeCompile=s=>{if(old)old(s);s.uniforms.uSnowCover=uniforms.snowCover;
  s.vertexShader='varying vec3 vSnowWorld;varying vec3 vSnowNormal;\n'+s.vertexShader;
  s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSnowWorld=(modelMatrix*vec4(position,1.)).xyz;vSnowNormal=normalize(mat3(modelMatrix)*normal);');
  s.fragmentShader='uniform float uSnowCover;varying vec3 vSnowWorld;varying vec3 vSnowNormal;\n'+s.fragmentShader;
  s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat snowNoise=sin(vSnowWorld.x*7.1+sin(vSnowWorld.z*9.2))*sin(vSnowWorld.z*8.7);float snowMask=smoothstep(.48,.83,vSnowNormal.y)*uSnowCover;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.88,.96)*(1.+snowNoise*.025),snowMask);');
 };mat.customProgramCacheKey=()=>`snow-${mat.name}`;mat.needsUpdate=true;
}
function townWindows(mat){
 if(mat.userData.townApplied)return;mat.userData.townApplied=true;
 mat.onBeforeCompile=s=>{s.uniforms.uNight=uniforms.night;s.vertexShader='varying vec3 vTownPos;varying vec3 vTownNormal;\n'+s.vertexShader;s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvTownPos=(modelMatrix*vec4(position,1.)).xyz;vTownNormal=normalize(mat3(modelMatrix)*normal);');
 s.fragmentShader='uniform float uNight;varying vec3 vTownPos;varying vec3 vTownNormal;\n'+s.fragmentShader;s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 vec2 hn=normalize(vTownNormal.xz+vec2(.00001,0.));float u=dot(vTownPos.xz,vec2(-hn.y,hn.x));vec2 g=fract(vec2(u/3.4,vTownPos.y/3.05));float win=step(.28,g.x)*step(g.x,.72)*step(.28,g.y)*step(g.y,.72)*(1.-step(.3,abs(vTownNormal.y)));float seed=fract(sin(dot(floor(vec2(u/3.4,vTownPos.y/3.05)),vec2(17.12,81.1)))*43578.7);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.086,.12,.16)*(.6+g.y),win*.71);totalEmissiveRadiance+=vec3(1.,.56,.20)*win*step(.48,seed)*uNight*(.18+.73*fract(seed*35.))*(.57+.55*g.y)*mix(vec3(1.),vec3(.58,1.14,3.85),step(.891,seed));`);
 };mat.customProgramCacheKey=()=>`town-${mat.name}`;mat.needsUpdate=true;
}
const waterVertex=`varying vec3 vW;#include <common>
#include <logdepthbuf_pars_vertex>
void main(){vec4 wp=modelMatrix*vec4(position,1.);vW=wp.xyz;gl_Position=projectionMatrix*viewMatrix*wp;
#include <logdepthbuf_vertex>
}`.replace('vW;#','vW;\n#');
// Shared harbour lantern positions, used for both point highlights and ripples.
const berthLamps=[[1512,-29],[1511,70],[1478,71],[1401,72],[2640,707]]
 .map(([x,z])=>new THREE.Vector2(-970+.94415*(x+.349*z),-63+.94415*(z-.349*x)))
 .concat([[459,-586],[628,-1403],[503,-1605],[632,-1567],[950,-2530]].map(p=>new THREE.Vector2(...p)));
function winterLights(data){
 const temp=[],pos=[],tone=[],add=(x,y,z,k,c)=>{pos.push(x,y,z);tone.push(k,k*c,k*c*c*.54);temp.push(coolRoad(x,z)?1:0);};
 for(const [x,y,z,m] of data.lamps){
   if(vergeDistrict(x,z))continue;
   const flicker=(.51+.49*Math.sin(x+z*31))*(.76+.24*Math.sin((x+z)*.031));
   add(x,y,z,(m?6.32:1.05)*flicker,m?.32:.62);
 }
 berthLamps.forEach((p,i)=>add(p.x,i===4?12.64:8,p.y,10,.52));
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));geo.setAttribute('color',new THREE.Float32BufferAttribute(tone,3));
 geo.setAttribute('whiteStreet',new THREE.Float32BufferAttribute(temp,1));
 const mat=new THREE.PointsMaterial({vertexColors:true,size:10,sizeAttenuation:false,transparent:true,depthWrite:false,fog:false,blending:THREE.AdditiveBlending});
 mat.onBeforeCompile=s=>{
   s.uniforms.uNight=uniforms.night;
   s.uniforms.alpine=alpine;s.uniforms.uSnowFog=uniforms.snowFog;
   s.vertexShader='uniform float uNight,alpine,uSnowFog;attribute float whiteStreet; varying float halo;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
     if(alpine>.5){
       float b=(.18+.63*color.r)*(1.-.58*smoothstep(1750.,4200.,-mvPosition.z));
       vColor.rgb=b*mix(vec3(1.,.435,.111),vec3(.96,.88,.74),whiteStreet);
     }
     halo=exp(-.8*uSnowFog*length(mvPosition.xyz))*smoothstep(135.,380.,-mvPosition.z)*smoothstep(.22,.94,uNight)*(1.-smoothstep(4800.,7300.,-mvPosition.z));`);
   s.fragmentShader='varying float halo;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 q=gl_PointCoord-.5;float r=dot(q,q);
     diffuseColor.a*=halo*(exp(-r*112.)+.14*exp(-r*16.));
     #include <opaque_fragment>`);
 };
 scene.add(new THREE.Points(geo,mat));
}
function makeWater(geometry,lamps,isCanal){
 const lampVec=lamps.map(p=>new THREE.Vector2(p[0],p[2])),windows=[];
 for(let i=0;i<16;i++){const u=Math.min(.99,(45+i*64)/geo.canal_length_m),p=canalCurve.getPointAt(u),t=canalCurve.getTangentAt(u);windows.push(new THREE.Vector2(p.x-t.z*26.5,p.z+t.x*26.5));}
 const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{uTime:uniforms.time,uNight:uniforms.night,uReflect:{value:1},uGasGlow:{value:1},uBlue:{value:1},uSnowFog:uniforms.snowFog,uHaze:{value:scene.fog.color},uMountDay:mountDay,uSky:skyUniform.uHor,berth:{value:berthLamps},uLamps:{value:lampVec},uWindows:{value:windows},uCanal:{value:isCanal?1:0}},vertexShader:waterVertex,fragmentShader:`
 varying vec3 vW;uniform float uTime,uNight,uReflect,uGasGlow,uBlue,uCanal,uMountDay,uSnowFog;uniform vec3 uSky,uHaze;uniform vec2 berth[10],uLamps[63],uWindows[16];
 #include <common>
 #include <logdepthbuf_pars_fragment>
 void main(){
 #include <logdepthbuf_fragment>
 vec3 V=normalize(cameraPosition-vW);float ripple=sin(vW.x*2.4+vW.z*1.8+uTime*.55)*.018+sin(vW.z*4.7-uTime*.7)*.012;
 vec3 N=normalize(vec3(cos(vW.x*2.4+vW.z*1.8+uTime*.55)*.025,1.,cos(vW.z*4.7-uTime*.7)*.02));float fres=pow(1.-max(.0,dot(V,N)),3.);vec3 c=mix(vec3(.008,.022,.036),uSky*.19,fres);
 if(uCanal>.5){float warmReflection=0.,blueReflection=0.,windowReflection=0.;for(int i=0;i<63;i++){vec2 p=uLamps[i];vec2 dir=normalize(cameraPosition.xz-p);vec2 q=vW.xz-p;float longitudinal=dot(q,dir);float across=abs(q.x*dir.y-q.y*dir.x+ripple*4.);float streak=exp(-across*across/1.1)*exp(-max(0.,longitudinal)*.075)*step(-2.,longitudinal);float shimmer=.72+.28*sin(vW.z*1.4+vW.x*.4+uTime*.55);warmReflection=max(warmReflection,streak*shimmer);float blue=exp(-across*across/3.)*exp(-max(0.,longitudinal)*.11)*step(0.,longitudinal);blueReflection=max(blueReflection,blue*uBlue);}
 for(int i=0;i<16;i++){vec2 q=vW.xz-uWindows[i];vec2 dir=normalize(cameraPosition.xz-uWindows[i]);float a=abs(q.x*dir.y-q.y*dir.x+ripple*6.);float l=dot(q,dir);float w=exp(-a*a/4.)*exp(-max(0.,l)*.055)*step(0.,l);windowReflection=max(windowReflection,w);}
 c+=vec3(1.,.43,.1)*(warmReflection*(.15+uNight)*.8*uGasGlow+windowReflection*uNight*.45)*uReflect;c+=vec3(.08,.30,1.)*blueReflection*uNight*uReflect*.4;}
 c+=vec3(.07,.10,.12)*ripple;if(uCanal<.5)c=mix(c,uSky,smoothstep(1200.,6600.,distance(cameraPosition,vW)));if(uCanal<.5&&uMountDay>.5){
   float range=distance(cameraPosition,vW);
   // Cold water behind the port. Broader horizontal glints survive minification.
   float glint=sin(.038*vW.z+.002*vW.x+sin(.009*vW.x))*.008;
   vec3 bay=mix(vec3(.022,.129,.244),vec3(.061,.284,.437),smoothstep(3550.,8100.,range));
   if(length(cameraPosition.xz)<1250.){
     float chop=sin(.24*vW.x+sin(.06*vW.z+uTime*.5))*sin(vW.z*.181);
     bay=mix(vec3(.052,.138,.212),vec3(.176,.286,.408),smoothstep(1790.,6800.,range));
     glint=glint*.46+.018*chop;
   }
   c=mix(bay+glint,uSky,smoothstep(7300.,13500.,range));
  }
  if(uCanal<.5&&uNight>.35){
   float dusk=smoothstep(.35,1.,uNight),gold=0.;
   c=mix(c,vec3(.004,.011,.029)+.026*ripple,dusk*(1.-smoothstep(4300.,10000.,distance(cameraPosition,vW))));
   for(int i=0;i<10;i++){
     vec2 dir=normalize(cameraPosition.xz-berth[i]),d=vW.xz-berth[i];
     float l=dot(dir,d),r=d.x*dir.y-d.y*dir.x+48.*ripple;
     gold+=step(0.,l)*exp(-r*r/19.-max(l,0.)*.011);
   }
   c+=vec3(2.11,1.03,.28)*dusk*gold*(.56+.37*sin(dot(vW.xz,vec2(.41,.17))+uTime*.89));
  }
  float depth=uSnowFog*distance(cameraPosition,vW);
  gl_FragColor=vec4(mix(uHaze,c,exp(-depth*depth)),1.);
 }`});
 const ob=new THREE.Mesh(geometry,m);scene.add(ob);return m;
}
function film(k){state.filter=k;$('#canvas-wrap').style.filter=filters[k].css;$('#film-tint').style.background=filters[k].tint;$('#film-tint').style.opacity=k==='none'?0:1;document.querySelectorAll('[data-filter]').forEach(b=>b.classList.toggle('active',b.dataset.filter===k));}
function mood(k){
 if(!tods[k])k=k==='summer'?'day':'blue';state.tod=k;const clear=(state.preset==='otaru_ropeway'||streetShot(state.preset))&&k==='day';
 mountDay.value=Number(clear);
 alpine.value=Number(state.preset==='otaru_ropeway');
 const moon=alpine.value&&(k==='night'||k==='blue');
 bloom.radius=moon?.24:.45;bloom.threshold=moon?.94:.84;
 $('#slope-fill').hidden=!alpine.value||k==='day';
 const m=clear&&streetShot(state.preset)?{...tods.day,hor:0xabc3d7,fog:0x7995b6,density:.000384,hemi:1.49,sun:2.28,color:0xffe6bf}:clear?{...tods.day,zen:0x3775be,hor:0x73b6df,fog:0x3876a6,density:.000122,hemi:1.02,sun:2.04,color:0xffeedb}:tods[k];
 skyUniform.uZen.value.setHex(m.zen);skyUniform.uHor.value.setHex(m.hor);skyUniform.uCloud.value.setHex(k==='sunset'?0xe2b8c0:k==='day'?0xe4edf4:0x7e96b2);scene.fog.color.setHex(m.fog);hemi.intensity=m.hemi*(moon?.71:1);sun.intensity=m.sun*(moon?1.48:1);sun.color.setHex(m.color);uniforms.night.value=m.night;
 if(waterfront?.active&&k==='night'){
   skyUniform.uCloud.value.setHex(0x283050);
   skyUniform.uHor.value.setHex(0x172347);
   skyUniform.uZen.value.setHex(0x090e29);
 }
 if(windowMaterial)windowMaterial.emissiveIntensity=.25+m.night*1.6;if(glowMaterial)glowMaterial.emissiveIntensity=(.8+m.night*2)*state.glow/100;
 if(waterMaterial)waterMaterial.uniforms.uSky.value.setHex(m.hor);document.querySelectorAll('[data-tod]').forEach(b=>b.classList.toggle('active',b.dataset.tod===k));const storm=Math.max(0,state.snow/100-1);
 // Clouds diffuse sunlight, and distant port water and lights recede with the town.
 const overcast=storm*storm;
 uniforms.snowFog.value=.0035*overcast*state.mist/100;
 scene.fog.density=m.density*state.mist/100+uniforms.snowFog.value;
 scene.fog.color.lerp(skyUniform.uHor.value,.52*overcast);
 skyUniform.uHor.value.lerp(scene.fog.color,overcast);
 skyUniform.uCloud.value.lerp(scene.fog.color,.82*overcast);
 skyUniform.uZen.value.lerp(scene.fog.color,.78*overcast);
 sun.intensity*=1-.66*overcast;
 hemi.intensity*=1+.16*overcast;
}
const sheltered=k=>['jr_board','jr_cab','jr_retro','jr_name'].includes(k);
function setPreset(k,instant=false){
 if(k==='jr_busdoor')k='jr_buses'; // Old bookmarked views
 // Cut across the canopy. A straight fly-through would intersect the roof.
 if(sheltered(k)||sheltered(state.preset)||k.startsWith('place_')||state.preset.startsWith('place_'))instant=true;
 if(!Object.hasOwn(presets,k))k=DEFAULT_SHOT;waterfront?.enable(districtOf(k)==='asakusa_classic',k);state.preset=k;funami?.enable(streetShot(k)||k==='harbor_lights');mood(state.tod);const s=presets[k];showRegion(k);controls.minDistance=22;controls.maxDistance=s.wide||k==='otaru_ropeway'?1450:680;controls.maxPolarAngle=k==='topdown'?Math.PI*.499:Math.PI*.54;
 const end=new THREE.Vector3(...s.p),target=new THREE.Vector3(...s.t);
 if(waterfront?.active){controls.minDistance=7;controls.maxDistance=k.startsWith('place_')?27:waterfront.trip.following(k)?32:130;}
 if(streetShot(k)){
   const span=end.distanceTo(target);
   controls.minDistance=Math.max(k.startsWith('jr_')&&span<22?Math.min(6,span*.62):k==='funami_shops'&&span<22?7:22,span*.38);
   controls.maxDistance=Math.min(440,span*1.76+19);
 }
 document.body.classList.toggle('mountain',k==='otaru_ropeway');
 if(k==='otaru_ropeway'&&ride){prevPose=ride.pose();cut=ride.cut;end.copy(prevPose[0]);target.copy(prevPose[1]);s.fov=prevPose[2];controls.minDistance=ride.view==='ski'?4.5:ride.view==='ride'?9.5:10;controls.maxDistance=290;ride.status();}
 end.y=Math.max(end.y,safeFloor(end.x,end.z));
 if(instant){camera.position.copy(end);controls.target.copy(target);camera.fov=s.fov;camera.updateProjectionMatrix();transition=null;}
 else transition={start:performance.now(),p0:camera.position.clone(),t0:controls.target.clone(),f0:camera.fov,p1:end,t1:target,f1:s.fov};
 updateCaptions();document.querySelectorAll('[data-shot]').forEach(b=>b.classList.toggle('active',b.dataset.shot===districtOf(k)));
}
function cameraSafe(){
 const anchor=state.preset==='otaru_ropeway'?new THREE.Vector2(-2350,2700):new THREE.Vector2(0,0);const radius=presets[state.preset].wide?2600:950;
 return camera.position.y>=Math.max(2.5,safeFloor(camera.position.x,camera.position.z)-.01)&&new THREE.Vector2(camera.position.x,camera.position.z).distanceTo(anchor)<=radius+.1;
}
function clampCamera(){
 const rope=state.preset==='otaru_ropeway',wide=presets[state.preset].wide;
 const anchor=new THREE.Vector2(rope?-2350:0,rope?2700:0),radius=wide?2600:950;
 if(waterfront?.active||streetShot(state.preset)){
   const home=new THREE.Vector3(...presets[state.preset].t);
   const pan=controls.target.clone().sub(home),limit=Math.min(130,controls.maxDistance*.29);
   if(pan.lengthSq()>limit*limit){
     const trim=pan.clone().setLength(limit).sub(pan);
     camera.position.add(trim);controls.target.add(trim);
   }
 }
 const targetRadius=wide?1800:rope?(['studio','village','bus'].includes(ride?.view)?780:600):880;let t=new THREE.Vector2(controls.target.x,controls.target.z).sub(anchor);if(t.length()>targetRadius){t.setLength(targetRadius);controls.target.x=anchor.x+t.x;controls.target.z=anchor.y+t.y;}
 const r=new THREE.Vector2(camera.position.x,camera.position.z).sub(anchor);if(r.length()>radius){r.setLength(radius);camera.position.x=anchor.x+r.x;camera.position.z=anchor.y+r.y;}
 if(funami?.root.visible){
   const {p,t}=presets[state.preset];
   const base=Math.hypot(p[0]-t[0],p[2]-t[2]);
   const zoomOut=Math.hypot(camera.position.x-controls.target.x,camera.position.z-controls.target.z)-base;
   if(zoomOut>1)camera.position.y=Math.max(camera.position.y,p[1]+zoomOut*.27);
 }
 if(sheltered(state.preset)){
   const [u,v]=funami.uv(camera.position.x,camera.position.z);
   const range={jr_name:[243.12,246.45,185.38,189.64],jr_board:[243.31,248.98,193.2,200.87],jr_cab:[247.52,249.89,232.2,250.8],jr_retro:[260.11,262.8,166.6,173.9]}[state.preset];
   const c=THREE.MathUtils.clamp;
   camera.position.copy(funami.world(c(u,range[0],range[1]),c(camera.position.y,27.87,29.37),c(v,range[2],range[3])));
 }
 if(rope){
   const dist=camera.position.distanceTo(controls.target),rise=THREE.MathUtils.smoothstep(dist,60,160);
   camera.position.y=Math.max(camera.position.y,terrainAt(camera.position.x,camera.position.z)+2.5+rise*52);
 }
 camera.position.y=THREE.MathUtils.clamp(camera.position.y,Math.max(2.5,safeFloor(camera.position.x,camera.position.z)),state.preset==='topdown'?3200:520);
 controls.target.y=Math.max(-.2,Math.min(controls.target.y,rope?550:420));
}
const sliderDefs=[['snow','❄ 飘雪强度','Snowfall',0,200,weatherLevels.heavy],['cover','☃ 积雪厚度','Snow cover',40,100,90],['grain','🎞 35mm 胶片颗粒','35mm film grain',0,150,75],['glow','🏮 煤气灯暖度','Gas lamp glow',0,200,100],['reflect','🌊 运河倒影','Canal reflections',0,200,100],['mist','🌫 寒雾浓度','Winter mist',0,200,100],['bloom','💫 Bloom 泛光','Bloom',0,80,30],['exposure','📷 相机 ISO','Exposure',60,180,112]];
function updateControls(){
 document.querySelectorAll('[data-weather]').forEach(b=>b.setAttribute('aria-pressed',String(weatherLevels[b.dataset.weather]===state.snow)));
 $('#snow-wind').setAttribute('aria-pressed',String(state.wind));
 uniforms.snowCover.value=state.cover/100;$('#film-grain-layer').style.opacity=state.grain/100*.08;$('#vignette').style.opacity=state.grain/100*.8;renderer.toneMappingExposure=state.exposure/100;bloom.strength=state.bloom/100;
 if(waterMaterial){waterMaterial.uniforms.uReflect.value=state.reflect/100;waterMaterial.uniforms.uGasGlow.value=state.glow/100;waterMaterial.uniforms.uBlue.value=state.blue?1:0;}
 if(blueMaterial)blueMaterial.visible=state.blue;if(candleMaterial)candleMaterial.visible=state.festival;
 mood(state.tod);updateCaptions();
}
function updateCaptions(){const en=state.lang==='en',s=presets[state.preset];$('#shot-note').textContent=s.note[en?1:0];$('#scene-title').textContent=s[en?'en':'zh'];$('#scene-subtitle').textContent=en?'Otaru, Hokkaido · Winter on film':'北海道，小樽 · 冬日胶片';$('#btn-festival').textContent=(en?'🕯 Snow Light Path':'🕯 雪灯之路')+'　'+(en?(state.festival?'On':'Off'):(state.festival?'开启':'关闭'));$('#btn-blue').textContent=(en?'💙 Blue garlands':'💙 蓝灯饰')+'　'+(en?(state.blue?'On':'Off'):(state.blue?'开启':'关闭'));$('#btn-festival').classList.toggle('active',state.festival);$('#btn-blue').classList.toggle('active',state.blue);}
function applyOtaruLang(lang){document.documentElement.lang=lang==='en'?'en':'zh-CN';state.lang=lang;const en=lang==='en';document.title=en?'Wander Plan | Otaru · Winter on film':'漫游计划 | 小樽 · 冬日胶片';document.querySelectorAll('[data-zh]').forEach(el=>el.textContent=el.dataset[en?'en':'zh'].replaceAll('\\n','\n'));showRegion(state.preset);for(const [k,s]of Object.entries(tods)){let b=$(`[data-tod="${k}"]`);if(b)b.textContent=s[en?'en':'zh'].split(' ').at(-1);}for(const [k,s]of Object.entries(filters)){let b=$(`[data-filter="${k}"]`);if(b){b.title=s[en?'en':'zh'];b.textContent=({none:['原色','True'],love_letter:['情书蓝','Love'],amber_film:['暖灯','Warm'],powder_soft:['粉雪','Soft'],arctic_blue:['极夜','Polar']})[k][en?1:0];}}for(const [key,zh,eng]of sliderDefs){const label=$(`[data-slider-label="${key}"]`);if(label)label.textContent=en?eng:zh;}updateCaptions();}
const regions={
 otaru_ropeway:['天狗山','Mt. Tengu',{}],
 funami_harbor:['船见坂','Funamizaka',{
   funami_harbor:['坡顶望港','Harbor'],funami_sign:['坡道牌','15% sign'],funami_baywide:['港湾屋脊','Rooftops'],
   telephoto_taxi_street:['长焦雪街','Uphill'],funami_ridge:['回望雪岭','Ridge'],funami_rail:['船见桥','Bridge'],
   funami_shops:['坂下商街','Shops'],funami_taxi:['雪街车流','Traffic'],funami_backstreet:['雪后横街','Side road'],funami_seven:['7-Eleven · 坂下店','7-Eleven · Inaho'],funami_lane:['铁路横巷','Rail lane'],funami_marketwide:['商街俯瞰','Overview']}],
 jr_snow_station:['JR 小樽站','JR Otaru',{
   jr_board:['月台上下客','Boarding'],jr_cab:['山线车头','H100 cab'],jr_retro:['裕次郎月台','Yūjirō'],jr_snow_station:['雪国月台','Platform'],jr_train:['雪国列车','Train'],jr_yard:['铁路站场','Yard'],jr_depot:['沿轨望山','Hills'],jr_arrive:['山线进站','Arrival'],jr_facade:['站前时钟','Clock'],jr_blocks:['站前街区','Forecourt'],jr_visitors:['站前旅人','Visitors'],jr_name:['月台吊牌','Station sign'],jr_buses:['巴士站棚','Bus stop']}],
 asakusa_classic:['小樽运河','Otaru Canal',{
   asakusa_classic:['浅草桥','Asakusa'],canal_chuo:['中央桥','Chuo'],canal_cruise:['游船码头','Landing'],promenade_walk:['灯下步道','Promenade'],snow_light_path:['雪灯之路','Candles'],warehouse_icicles:['石造仓库','Warehouses'],canal_follow:['跟船巡游','Follow'],canal_bow:['船首视角','Bow'],canal_deck:['船上穿桥','On deck'],place_denuki:['出抜小路','Denuki'],place_uroko:['鱗番屋','Uroko'],place_matcha:['茶和々','Matcha'],place_snoopy:['史努比村','Snoopy'],place_wagyu:['和牛小铺','Wagyu'],place_walk:['堺町漫步','Street walk']}],
 harbor_aerial:['山海全景','Otaru panorama',{harbor_aerial:['港口航拍','Harbor'],harbor_lights:['港湾远眺','Vista'],topdown:['地图顶视','Map']}]
};
function districtOf(k){
 if(k.startsWith('jr_'))return 'jr_snow_station';
 return Object.keys(regions).find(id=>k===id||k in regions[id][2])||'asakusa_classic';
}
function showRegion(k){
 const canalShot = Object.hasOwn(regions.asakusa_classic[2], k) && !k.startsWith('place_');
 $('.festival').hidden = !canalShot;
 const select=$('#camera-select'),area=districtOf(k),lng=Number(state.lang==='en');
 for(const opt of select.options)opt.textContent=regions[opt.value][lng];
 $('#jr-controls').hidden=area!=='jr_snow_station';
 const bus=k.startsWith('jr_bus'),electric=['jr_train','jr_yard'].includes(k);
 $('#jr-line').textContent=bus?'手65':electric?'721':'H100';
 $('#jr-seek').textContent=bus?(lng?'Replay doors':'重看上下客'):electric?(lng?'Replay departure':'重看发车'):(lng?'Replay stop':'重看停靠');
 $('#jr-seek').onclick=()=>bus?funami?.plaza.terminalBus.seek(0):electric?funami?.electric.seek(30):funami?.local.seek(k==='jr_arrive'?34:51.5);
 select.value=area;select.setAttribute('aria-label',lng?'District':'地区');
 const choices=Object.entries(regions[area][2]),group=$('#local-shots');
 group.setAttribute('aria-label',lng?'Viewpoints':'地区机位');
 if(group.dataset.area!==area){
   group.replaceChildren();group.dataset.area=area;
   group.style.gridTemplateColumns='repeat('+(choices.length>=5||choices.length===3?3:2)+',minmax(0,1fr))';
   for(const [id] of choices){
     if(id==='place_denuki'){const h=document.createElement('span');h.className='sub';group.append(h)}
     const btn=document.createElement('button');btn.dataset.local=id;
     btn.onclick=()=>changeView(id);group.append(btn);
   }
 }
 for(const b of group.children){
   if(b.className==='sub'){b.textContent=lng?'Nearby · Ironai & Sakaimachi':'周边街景 · 色内与堺町';continue}
   const id=b.dataset.local;b.textContent=regions[area][2][id][lng];b.title=presets[id][lng?'en':'zh'];
   b.classList.toggle('active',k===id);b.setAttribute('aria-pressed',k===id);
 }
}
// District shortcuts have a stable opening shot. Local shots and deep links remain explicit.
const dissolve=shotDissolve(renderer);
// Compile the canal materials for the composer's color space without blocking
// the first draw on each shader. On other drivers keep the regular render path.
let canalPrepared=false, canalBusy=false;
function prepareCanal(){
 if(!waterfront.active||canalPrepared||!ctx.getExtension('KHR_parallel_shader_compile'))return;
 canalPrepared=true;
 const target=renderer.getRenderTarget();
 try{
   renderer.setRenderTarget(composer.readBuffer);
   const shaders=renderer.compileAsync(waterfront.root,camera,scene);
   canalBusy=true;
   const timer=setTimeout(()=>{canalBusy=false},2500);
   shaders.catch(e=>console.warn('Canal warm-up',e)).finally(()=>{clearTimeout(timer);canalBusy=false});
 } finally {renderer.setRenderTarget(target)}
}
function changeView(key, prepare){
 if(!ready)return;
 const en=state.lang==='en';
 const region=regions[districtOf(key)];
 const title=region[2][key]?.[+en]||region[+en];
 dissolve.go(key, (en?'Loading · ':'前往 · ')+title, ()=>{
   const damping=controls.enableDamping;
   controls.enableDamping=false;
   controls.update();
   controls.enableDamping=damping;
   prepare?.();
   setPreset(key,true);
   prepareCanal();
 });
}
function openDistrict(area){
 changeView(area==='jr_snow_station'?'jr_cab':area,()=>{
   if(area==='otaru_ropeway')ride?.opening();
   if(area==='jr_snow_station')funami?.local.seek(51.5);
 });
}
function setupUI(){
 const order=Object.keys(regions);
 for(const k of order)$('#camera-select').add(new Option(regions[k][0],k));
 showRegion(state.preset);
 for(const [k,v]of Object.entries(tods)){const b=document.createElement('button');b.dataset.tod=k;b.textContent=v.zh;b.onclick=()=>mood(k);$('#tod-buttons').append(b);}
 for(const [k,v]of Object.entries(filters)){const b=document.createElement('button');b.dataset.filter=k;b.textContent=v.zh;b.onclick=()=>film(k);$('#filter-buttons').append(b);}
 for(const [key,zh,en,min,max,val]of sliderDefs){const d=document.createElement('div');d.className='slider';d.innerHTML=`<label for="ctrl-${key}"><span data-slider-label="${key}">${zh}</span><output>${val}%</output></label><input id="ctrl-${key}" type="range" min="${min}" max="${max}" value="${val}">`;d.querySelector('input').oninput=e=>{state[key]=+e.target.value;d.querySelector('output').textContent=e.target.value+'%';updateControls();};$('#sliders').append(d);}
 const rain=$('#ctrl-snow'),box=$('#weather-levels');rain.parentElement.after(box);
 box.querySelectorAll('[data-weather]').forEach(b=>b.onclick=()=>{
   rain.value=weatherLevels[b.dataset.weather];rain.dispatchEvent(new Event('input'));
 });
 $('#snow-wind').onclick=()=>{state.wind=!state.wind;updateControls();};
 if(Object.hasOwn(weatherLevels,qa.get('weather'))){
   state.snow=weatherLevels[qa.get('weather')];rain.value=state.snow;
   rain.previousElementSibling.querySelector('output').textContent=state.snow+'%';
 }
 for(const step of [-1,1])$(step<0?'#prev-shot':'#next-shot').onclick=()=>openDistrict(order[(order.indexOf(districtOf(dissolve.key||state.preset))+step+order.length)%order.length]);
 $('#btn-restore-ui').onclick=()=>document.body.classList.remove('clean-ui');
 $('#camera-select').onchange=e=>openDistrict(e.target.value);document.querySelectorAll('[data-shot]').forEach(b=>b.onclick=()=>openDistrict(b.dataset.shot));$('#btn-map').onclick=()=>changeView('harbor_aerial',()=>mood('day'));$('#btn-console').onclick=()=>$('#light-console').classList.toggle('hidden');$('#close-console').onclick=()=>$('#light-console').classList.add('hidden');$('#btn-hide').onclick=()=>document.body.classList.toggle('clean-ui');$('#btn-labels').onclick=()=>{state.labels=!state.labels;$('#landmark-layer').classList.toggle('hidden',!state.labels);};$('#btn-festival').onclick=()=>{state.festival=!state.festival;updateControls();};$('#btn-blue').onclick=()=>{state.blue=!state.blue;updateControls();};$('#btn-reset').onclick=()=>{lens.reset();state.wind=true;slopeFill(false);for(const [key,,, , ,val]of sliderDefs){state[key]=val;$(`#ctrl-${key}`).value=val;$(`#ctrl-${key}`).previousElementSibling.querySelector('output').textContent=val+'%';}state.blue=state.festival=true;film('love_letter');mood('blue');updateControls();};
 $('#btn-start').onclick=()=>{$('#intro').classList.add('hidden');portal.music.play(true);};$('#btn-screenshot').onclick=()=>{composer.render();const a=document.createElement('a');a.download=`Otaru-${state.preset}.png`;a.href=renderer.domElement.toDataURL('image/png');a.click();};
 const noise=document.createElement('canvas');noise.width=noise.height=128;const ctx=noise.getContext('2d'),id=ctx.createImageData(128,128);for(let i=0;i<id.data.length;i+=4){const v=Math.random()*255;id.data.set([v,v,v,255],i);}ctx.putImageData(id,0,0);$('#film-grain-layer').style.backgroundImage=`url(${noise.toDataURL()})`;
 document.addEventListener('keydown',e=>{if(e.repeat||!$('#intro').classList.contains('hidden'))return;if(e.code==='KeyH')document.body.classList.toggle('clean-ui');if(e.code==='KeyM')portal.music.toggle();});controls.addEventListener('start',()=>transition=null);
}
const lens=optics(composer,camera,controls,renderer);let nativeZoom=1;
setupUI();if(matchMedia('(max-width:760px)').matches)$('#light-console').classList.add('hidden');
const portal=window.SkylinePortal.init({city:'otaru',mount:'.hud-top',insertBefore:'.top-actions',introMount:'#intro',musicPos:'bottom-left',getCurrentTod:()=>state.tod,onLangChange:applyOtaruLang});
if(portal.arrivalParams)$('#intro').classList.add('hidden');
const draco=new DRACOLoader();draco.setDecoderPath('./vendor/three/examples/jsm/libs/draco/gltf/');const loader=new GLTFLoader();loader.setDRACOLoader(draco);
const fetchJSON=async name=>{const r=await fetch('./'+name+(name.includes('?')?'':'?v=3'));if(!r.ok)throw Error(`${name}: ${r.status}`);return r.json();};
const labels=[];
function label(pos,zh,en,shot){const el=document.createElement('div');el.className='landmark lbl-tag '+(shot==='warehouse_icicles'?'historic':shot.includes('aerial')?'bay':shot.includes('ropeway')?'hero':'water');$('#landmark-layer').append(el);el.onclick=()=>changeView(shot);labels.push({p:new THREE.Vector3(...pos),zh,en,el});}
function addPines(tree,placements){
 const near=[],far=[];for(const p of placements){const [x,,z]=p;if(Math.hypot(x+2350,z-2660)<62||Math.hypot(x+710,z-14)<130||(x>-250&&x<220&&z<40&&z>-1100))near.push(p);else far.push(p);}
 const dummy=new THREE.Object3D();tree.scene.updateMatrixWorld(true);tree.scene.traverse(o=>{if(!o.isMesh)return;const g=o.geometry.clone();g.applyMatrix4(o.matrixWorld);const m=o.material.clone();m.alphaTest=.48;m.transparent=false;m.side=THREE.DoubleSide;const inst=new THREE.InstancedMesh(g,m,near.length);inst.castShadow=true;inst.receiveShadow=true;for(let i=0;i<near.length;i++){const [x,y,z,s,a]=near[i];dummy.position.set(x,y,z);dummy.scale.setScalar(s);dummy.rotation.set(0,a,0);dummy.updateMatrix();inst.setMatrixAt(i,dummy.matrix);}inst.instanceMatrix.needsUpdate=true;scene.add(inst);pines.push(inst);});
 const texture=new THREE.TextureLoader().load('./tex/snow_pine_lod.png');texture.colorSpace=THREE.SRGBColorSpace;const pg=new THREE.PlaneGeometry(6.8,10);pg.translate(0,5,0);const pg2=pg.clone();pg2.rotateY(Math.PI/2);const fg=mergeGeometries([pg,pg2]);const fm=new THREE.MeshStandardMaterial({map:texture,alphaTest:.45,side:THREE.DoubleSide,roughness:1});const distant=[],local=[];
 for(const p of far){const [u,v]=funami.uv(p[0],p[2]);(u<782&&u>-2000&&v>-2840&&v<1370?local:distant).push(p);}
 for(const far of [distant,local]){const forest=new THREE.InstancedMesh(fg,fm,far.length);if(far===local)forest.name='LegacyHillPines';for(let i=0;i<far.length;i++){const[x,y,z,s,a]=far[i];dummy.position.set(x,y,z);dummy.scale.setScalar(s);dummy.rotation.set(0,a,0);dummy.updateMatrix();forest.setMatrixAt(i,dummy.matrix);}scene.add(forest);}
}
function coloredParts(parts){
 const gs=[];for(const {g,p=[0,0,0],s=[1,1,1],r=[0,0,0],c=0xffffff}of parts){g.scale(...s);g.rotateX(r[0]);g.rotateY(r[1]);g.rotateZ(r[2]);g.translate(...p);const count=g.attributes.position.count,col=new THREE.Color(c),a=new Float32Array(count*3);for(let i=0;i<count;i++)a.set([col.r,col.g,col.b],i*3);g.setAttribute('color',new THREE.BufferAttribute(a,3));gs.push(g.index?g.toNonIndexed():g);}
 const mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.65});mat.onBeforeCompile=s=>{s.uniforms.uNight=uniforms.night;s.fragmentShader='uniform float uNight;\n'+s.fragmentShader;s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\nfloat warm=step(.85,vColor.r)*step(.25,vColor.g)*(1.-step(.65,vColor.b));float red=step(.85,vColor.r)*(1.-step(.08,vColor.g));totalEmissiveRadiance+=vColor.rgb*(warm*(.6+uNight*1.8)+red*1.7);');};const mesh=new THREE.Mesh(mergeGeometries(gs),mat);mesh.castShadow=true;mesh.receiveShadow=true;return mesh;
}
const cube=()=>new RoundedBoxGeometry(1,1,1,1,.035);
function makeStationSign(){
 const backdrop=new THREE.Group();backdrop.name='StationScenery';scene.add(backdrop);
 const pines=scene.children.filter(o=>o.name==='LegacyHillPines');
 pines.forEach(o=>backdrop.add(o));
 const canvas=document.createElement('canvas');canvas.width=1024;canvas.height=512;const c=canvas.getContext('2d');c.fillStyle='#e4eceb';c.fillRect(0,0,1024,512);c.fillStyle='#183342';c.textAlign='center';c.font='bold 118px "Microsoft YaHei",sans-serif';c.fillText('お た る',512,150);c.font='55px "Microsoft YaHei",sans-serif';c.fillText('小 樽',512,228);c.fillStyle='#43824c';c.fillRect(0,275,1024,90);c.fillStyle='#f5faf4';c.font='bold 55px Arial';c.fillText('←   Otaru   →',512,338);c.fillStyle='#233c46';c.font='31px Arial';c.fillText('Shioya                         Minami-Otaru',512,437);const tx=new THREE.CanvasTexture(canvas);tx.colorSpace=THREE.SRGBColorSpace;
 const sign=new THREE.Mesh(new THREE.PlaneGeometry(6,3),new THREE.MeshStandardMaterial({map:tx,roughness:.85}));const sz=geo.station[2];sign.position.set(-716,sz+3.3,40);backdrop.add(sign);
 const snow=new THREE.Mesh(new THREE.CapsuleGeometry(.18,6,3,8),new THREE.MeshStandardMaterial({color:0xe6f0fa,roughness:.95}));snow.rotation.z=Math.PI/2;snow.position.set(-716,sz+4.94,40);backdrop.add(snow);
 for(const x of [-718.5,-713.5]){const pole=new THREE.Mesh(new THREE.CylinderGeometry(.08,.08,3,6),new THREE.MeshStandardMaterial({color:0x4e616b,roughness:.85}));pole.position.set(x,sz+1.6,39.92);backdrop.add(pole);}
}
function makeShopSigns(){
 for(const [i,word]of ['金子商店','珈琲','小樽食堂'].entries()){
  const canvas=document.createElement('canvas');canvas.width=128;canvas.height=512;const c=canvas.getContext('2d');c.fillStyle=i===1?'#243d42':'#e4e3d7';c.fillRect(0,0,128,512);c.fillStyle=i===1?'#d7e4e5':'#21323b';c.textAlign='center';c.font='bold 72px "Microsoft YaHei",sans-serif';[...word].forEach((w,j)=>c.fillText(w,64,85+j*103));const tx=new THREE.CanvasTexture(canvas);tx.colorSpace=THREE.SRGBColorSpace;const x=-720+i*62,y=155+i*22;const ob=new THREE.Mesh(new THREE.PlaneGeometry(1.1,4.4),new THREE.MeshStandardMaterial({map:tx,side:THREE.DoubleSide,roughness:.9}));ob.position.set(x,terrainAt(x,-y)+5,-y-9);ob.rotation.y=-1.23;scene.add(ob);
 }
}
function makeBoats(){
 for(let i=0;i<3;i++){const p=[{g:cube(),p:[0,.2,0],s:[2.8,.75,8],c:0x412d22},{g:cube(),p:[0,.7,0],s:[2.9,.18,7.7],c:0xb88c62},{g:cube(),p:[0,1.5,0],s:[2.5,1.5,5.7],c:0x263a44},{g:cube(),p:[0,2.3,0],s:[2.8,.3,6.1],c:0xd8e2e8}];for(let side of [-1,1])for(let j=-2;j<=2;j++)p.push({g:cube(),p:[side*1.27,1.55,j*1.05],s:[.045,.95,.85],c:0xfcc284});const ob=coloredParts(p);scene.add(ob);moving.push({kind:'boat',ob,phase:i/3});
 const wake=new THREE.Mesh(new THREE.PlaneGeometry(2.8,11),new THREE.MeshBasicMaterial({color:0xb8d9e7,transparent:true,opacity:.12,depthWrite:false}));wake.rotation.x=-Math.PI/2;scene.add(wake);moving.push({kind:'wake',ob:wake,phase:i/3});}
}
function makeTaxis(){
 for(let i=0;i<3;i++){const p=[{g:cube(),p:[0,.6,0],s:[1.72,.65,4.5],c:0xe0e5e2},{g:cube(),p:[0,1.1,-.3],s:[1.5,.7,2.5],c:0x354f5c},{g:cube(),p:[0,1.51,-.3],s:[1.58,.16,2.55],c:0xedf3f6},{g:cube(),p:[0,1.77,-.3],s:[.5,.24,.25],c:0xc6df9a},{g:cube(),p:[-.5,1.1,1],s:[.35,.18,.03],c:0xff2820}];for(let side of [-1,1]){p.push({g:cube(),p:[side*.63,.65,2.27],s:[.4,.25,.06],c:0xffdc9d});for(let z of [-1.4,1.4])p.push({g:new THREE.CylinderGeometry(.32,.32,.2,10),p:[side*.86,.35,z],r:[0,0,Math.PI/2],c:0x182026});}const ob=coloredParts(p);scene.add(ob);actorFade(ob);moving.push({kind:'taxi',ob,phase:i/3});}
}
let snowMesh,candles,flames;
function makeCandles(){
 const glass=new THREE.MeshPhysicalMaterial({color:0xc2d7e0,roughness:.16,transparent:true,opacity:.45,depthWrite:false,emissive:0xad591a,emissiveIntensity:.12});const flame=new THREE.MeshBasicMaterial({color:new THREE.Color(2.4,1.2,.35)});candles=new THREE.InstancedMesh(new THREE.SphereGeometry(.30,8,6),glass,180);flames=new THREE.InstancedMesh(new THREE.SphereGeometry(.09,5,3),flame,180);candles.frustumCulled=flames.frustumCulled=false;scene.add(candles,flames);
}
const loading=createOtaruLoading(()=>state.lang);
renderer.domElement.addEventListener('webglcontextlost',()=>{if(!ready){const error=new Error('WebGL context lost during startup');error.name='WebGLContextLostError';loading.fail(error)}});
async function load(){
 try{
  const setLoadPct=p=>loading.progress(p);
  await loading.step(8,'地形与街道数据','Terrain and street data',async()=>{
  [elevation,geo]=await Promise.all([fetchJSON('otaru_elevation.json'),fetchJSON('otaru_geography.json')]);registerColliders(await fetchJSON('otaru_colliders.json'));
  });
  setLoadPct(18);
  // Correct camera heights from the source DEM instead of hard-coded flat ground.
  for(const k of ['telephoto_taxi_street','jr_snow_station']){const s=presets[k];s.p[1]=terrainAt(s.p[0],s.p[2])+3.2;s.t[1]=terrainAt(s.t[0],s.t[2])+3;}
  const [gltf,pine,path,lamps,trees]=await loading.step(18,'城市模型与运河资源','City models and canal assets',()=>Promise.all([loader.loadAsync('./otaru_1to1_draco.glb?v=19',e=>{if(e.total)setLoadPct(18+Math.min(1,e.loaded/e.total)*70);}),loader.loadAsync('./snow_pine_hero.glb'),fetchJSON('otaru_canal_path.json'),fetchJSON('otaru_lamps.json'),fetchJSON('otaru_trees.json')]));
  await loading.step(89,'运河与水面','Canal and water',()=>{
  city=gltf.scene;city.traverse(o=>{if(!o.isMesh)return;o.receiveShadow=true;o.castShadow=!o.name.includes('Terrain');const m=o.material;m.roughness=Math.max(.45,m.roughness);if(m.name.includes('WinterBlueLED'))blueMaterial=m;if(m.name.includes('CandleGlow'))candleMaterial=m;if(m.name.includes('GasLampGlow'))glowMaterial=m;if(m.name.includes('WarmWin'))windowMaterial=m;if(/TownStone|TownPlaster|TownTimber/.test(m.name))townWindows(m);else if(!/Glow|Win|LED|Rail|Bed/.test(m.name))snowSurface(m);});
  canalCurve=new THREE.CatmullRomCurve3(path.map(p=>new THREE.Vector3(...p)),false,'centripetal');
  const points=canalCurve.getPoints(220);const verts=[],idx=[];for(let i=0;i<points.length;i++){const p=points[i],t=canalCurve.getTangent(i/(points.length-1)),n=new THREE.Vector3(-t.z,0,t.x);for(let side of [-1,1])verts.push(p.x+n.x*13*side,-.68,p.z+n.z*13*side);if(i<points.length-1){const j=i*2;idx.push(j,j+2,j+1,j+1,j+2,j+3);}}
  const wg=new THREE.BufferGeometry();wg.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));wg.setIndex(idx);wg.computeVertexNormals();waterMaterial=makeWater(wg,lamps,true);
  const sea=new THREE.PlaneGeometry(30000,30000);sea.rotateX(-Math.PI/2);sea.translate(0,-.75,0);makeWater(sea,lamps,false);
  });
  ride=await loading.step(92,'天狗山缆车与山林','Tengu cable cars and forest',()=>makeTengu({scene,geo,loader,terrainAt,registerColliders,state,city,trees,night:uniforms.night,mountDay,renderer,fill}));
  scene.add(city);window.otaruViewer.ride=ride;
  const districtHeight=(x,z)=>{
    const {step,x0,y0,values}=elevation;
    const u=(x-x0)/step,v=(-z-y0)/step,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j;
    if((x>-750&&x<-680&&Math.abs(z)<103)||x>-260&&z<=120)return terrainAt(x,z);
    if(!values[j]||!values[j+1]||i<0||i+1>=values[j].length)return terrainAt(x,z);
    return (1-Math.max(a,b))*values[j][i]+Math.min(a,b)*values[j+1][i+1]
      +(a>b?(a-b)*values[j][i+1]:(b-a)*values[j+1][i]);
  };
  const [district,banks]=await loading.step(94,'街区与运河数据','Street and canal details',()=>Promise.all([fetchJSON('otaru_funami.json?v=50'),fetchJSON('otaru_banks.json?v=81')]));winterLights(district);
  mountainLight(scene,ride,terrainAt,uniforms.night,fill);
  funami=await loading.step(95,'街道与小樽站','Streets and Otaru Station',()=>makeFunami({renderer,scene,city,terrainAt:districtHeight,night:uniforms.night,presets,data:district}));
  window.otaruViewer.funami=funami;
  window.otaruViewer.waterfront=waterfront=await loading.step(97,'运河街区','Canal district',()=>makeCanal(scene,city,canalCurve,presets,state,uniforms,terrainAt,banks));
  ride.bind(instant=>setPreset('otaru_ropeway',instant));
  await loading.step(98,'树木、灯光与飘雪','Trees, lights and snowfall',()=>{addPines(pine,trees.filter(funami.keepPine));makeBoats();makeTaxis();snowMesh=weather(scene,uniforms.night);makeCandles();makeStationSign();});
  await loading.stage(99,'机位与冬日光影','Camera and winter light');
  label([120,10,-15],'🌉 浅草桥','🌉 Asakusa Bridge','asakusa_classic');label([10,14,-320],'🏮 运河石造仓库','🏮 Historic warehouses','warehouse_icicles');label([30,6,-153],'🕯 雪灯之路','🕯 Snow Light Path','snow_light_path');label([-714,37,14],'🚉 JR 小樽站','🚉 JR Otaru Station','jr_snow_station');label([-740,55,-145],'🚕 船见坂','🚕 Funamizaka','funami_harbor');label([-2400,500,2832],'🚠 天狗山缆车','🚠 Mt. Tengu Ropeway','otaru_ropeway');label([-2596,548,3238],'🏔 天狗山 532m','🏔 Mt. Tengu 532m','otaru_ropeway');label([600,15,-800],'⚓ 小樽港 · 石狩湾','⚓ Otaru Port · Ishikari Bay','harbor_aerial');
  film(filters[qa.get('filter')]?qa.get('filter'):'love_letter');mood(qa.get('tod')||'blue');setPreset(qa.get('preset')||DEFAULT_SHOT,true);updateControls();applyOtaruLang(state.lang);
  if(portal.arrivalParams&&!matchMedia('(prefers-reduced-motion:reduce)').matches){const end=camera.position.clone(),target=controls.target.clone(),f=camera.fov;transition={start:performance.now(),p0:end.clone().add(new THREE.Vector3(0,35,0)),t0:target.clone().add(new THREE.Vector3(0,6,0)),f0:f+4,p1:end,t1:target,f1:f};camera.position.copy(transition.p0);controls.target.copy(transition.t0);camera.fov=f+4;camera.updateProjectionMatrix();}
  if(renderer.getContext().isContextLost()){const e=new Error('WebGL context lost');e.name='WebGLContextLostError';throw e}
  loading.complete();
  ready=true;$('#loader').classList.add('hidden');window.otaruViewer.ready=true;
 }catch(e){console.error(e);loading.fail(e);}
}
window.otaruViewer={ready:false,state,camera,controls,scene,setPreset,mood,film,cameraSafe,terrainAt,renderer,isTransitioning:()=>Boolean(transition||dissolve.key),getStats:()=>({snow:snowMesh?.count,boats:moving.filter(m=>m.kind==='boat').length,candles:candles?.count,buildings:geo?.buildings+(ride?.extraBuildings||0),roads:geo?.roads})};
const photoLink=['still','motion'].some(k=>new URLSearchParams(location.search).get(k)==='1');
if(photoLink&&new URLSearchParams(location.search).get('clean')==='1')document.body.classList.add('clean-ui');
let cut,last=0,framingKey='';const dummy=new THREE.Object3D(),vec=new THREE.Vector3();
function animate(now){requestAnimationFrame(animate);const t=now*.001;uniforms.time.value=t;
 if(ready){
   if(waterfront?.active){
      waterfront.trip.tick(now,camera,controls,transition);
      waterfront.town.tick(now,camera,controls,transition);
   }
   ride.tick(now);
   if(state.preset==='otaru_ropeway'){
     const pose=ride.pose();
     if(transition){transition.p1.copy(pose[0]);transition.t1.copy(pose[1]);}
     else if(ride.cut&&ride.cut!==cut){
       camera.position.copy(pose[0]);controls.target.copy(pose[1]);
     }
     else {camera.position.add(pose[0].clone().sub(prevPose[0]));controls.target.add(pose[1].clone().sub(prevPose[1]));}
     if(ride.view==='tour'&&pose[2]!==prevPose[2]){camera.fov=pose[2];camera.updateProjectionMatrix();}
     cut=ride.cut;prevPose=pose;if(now-last>90)ride.status();
   }
 }
 if(transition){const u=Math.min(1,(now-transition.start)/1400),s=u*u*(3-2*u);camera.position.lerpVectors(transition.p0,transition.p1,s);controls.target.lerpVectors(transition.t0,transition.t1,s);camera.fov=THREE.MathUtils.lerp(transition.f0,transition.f1,s);camera.updateProjectionMatrix();if(u===1)transition=null;}
 controls.update();if(ready){if(!transition){const trip=waterfront?.trip.following(state.preset)?waterfront.trip:null;trip?.beforeClamp(camera.position,controls.target);clampCamera();trip?.afterClamp(camera.position,controls.target);}else camera.position.y=Math.max(camera.position.y,safeFloor(camera.position.x,camera.position.z));}camera.lookAt(controls.target);sky.position.copy(camera.position);
 if(ready){
  if(snowMesh)snowMesh.userData.advance(t,state,renderer.domElement.height);
  if(funami.root.visible){
    streetEpoch??=t;
    funami.update(t-streetEpoch,camera);
    if(state.preset.startsWith('jr_')){
      const u=funami.local.time,j=[56,58,64,72.5,76,132].filter(x=>u>=x).length;
      const b=funami.plaza.terminalBus.time,e=funami.electric.time,zh=state.lang==='zh';
      const phase=state.preset.startsWith('jr_bus')?(zh?['停靠','开门','下车','上车','关门','停靠']:['Stopped','Opening','Alighting','Boarding','Closing','Stopped'])[[.6,2.5,7,12,13.7].filter(x=>b>=x).length]
        :['jr_train','jr_yard'].includes(state.preset)?(zh?['停靠','发车','站外','进站','停靠']:['Stopped','Departing','Away','Arriving','Stopped'])[[36,84,91,139].filter(x=>e>=x).length]
        :(state.lang==='zh'?['进站','开门','下车','上车','关门','发车','折返']:['Arriving','Opening','Alighting','Boarding','Closing','Departing','Return'])[j];
      if($('#jr-state').textContent!==phase)$('#jr-state').textContent=phase;
    }
  }
  for(const m of moving){if(m.kind==='taxi'){m.ob.visible=!funami.root.visible;const u=(m.phase+t*.008)%1,x=-713+u*74,y=153+u*25.8;m.ob.position.set(x,terrainAt(x,-y)+.15,-y);m.ob.rotation.y=1.906;fadeTrip(m.ob,u,1,.053,camera);}
   else{m.ob.visible=!waterfront?.active;const u=(m.phase+t*.0026)%1,p=canalCurve.getPoint(u),tangent=canalCurve.getTangent(u);m.ob.position.copy(p);m.ob.position.y=m.kind==='wake'?-.64:-.2;m.ob.rotation.y=Math.atan2(tangent.x,tangent.z);if(m.kind==='wake'){m.ob.rotation.x=-Math.PI/2;m.ob.position.addScaledVector(tangent,-8);}}
  }
  if(waterfront?.active)waterfront.update(t);
  if(candles){candles.visible=flames.visible=state.festival;for(let i=0;i<180;i++){const u=(i+.5)/180,p=canalCurve.getPoint(u),n=canalCurve.getTangent(u);dummy.position.set(p.x-n.z*Math.sin(i*16.4)*8,-.42+Math.sin(t*.7+i)*.08,p.z+n.x*Math.sin(i*16.4)*8);if(waterfront?.active){const [x,,z]=waterfront.floats[i];dummy.position.set(x,-.573+.027*Math.sin(i+t*.8),z)}dummy.rotation.set(0,0,0);dummy.scale.setScalar(waterfront?.active?.55:1);dummy.updateMatrix();candles.setMatrixAt(i,dummy.matrix);dummy.position.y+=waterfront?.active?.077:.2;dummy.updateMatrix();flames.setMatrixAt(i,dummy.matrix);}candles.instanceMatrix.needsUpdate=true;flames.instanceMatrix.needsUpdate=true;}
  if(now-last>120){
    last=now;
    const occupied=Array.from(document.querySelectorAll('.panel,.brand-card,.top-actions,.sp-dock,#sp-music-player,#bottom-hint')).filter(e=>e.offsetWidth&&getComputedStyle(e).visibility==='visible').map(e=>e.getBoundingClientRect());
    camera.updateMatrixWorld();
    for(const l of labels.slice().sort((a,b)=>camera.position.distanceToSquared(a.p)-camera.position.distanceToSquared(b.p))){
      vec.copy(l.p).project(camera);
      const dist=camera.position.distanceTo(l.p),x=(vec.x*.5+.5)*innerWidth,y=(-vec.y*.5+.5)*innerHeight;
      const text=state.lang==='en'?l.en:l.zh,half=text.length*(state.lang==='en'?3.5:6)+17;
      const box={left:x-half,right:x+half,top:y-30,bottom:y+5};
      const blocked=occupied.some(o=>box.left<o.right&&box.right>o.left&&box.top<o.bottom&&box.bottom>o.top);
      const visible=state.labels&&!state.preset.startsWith('place_')&&!waterfront?.trip.following(state.preset)&&vec.z<1&&vec.z>-1&&box.left>0&&box.right<innerWidth&&y>44&&y<innerHeight-40&&dist<2000&&state.preset!=='otaru_ropeway'&&!streetShot(state.preset)&&!blocked;
      l.el.style.display=visible?'block':'none';
      if(visible){occupied.push(box);l.el.style.left=x+'px';l.el.style.top=y+'px';l.el.textContent=text;}
    }
  }
  const ct=controls.target;sun.target.position.copy(ct);sun.position.set(ct.x+(['jr_facade','jr_blocks','jr_buses','jr_visitors'].includes(state.preset)?840:-700),ct.y+(funami.root.visible?690:1000),ct.z+(funami.root.visible?-520:450));sun.target.updateMatrixWorld();
 }
 // Reserve the lower part of portrait screens for touch controls.
 const portrait=state.preset==='otaru_ropeway'&&innerWidth<=760&&innerHeight>innerWidth;
 const showUI=!document.body.matches('.clean-ui,.ui-hidden,.travel-mobile');
 const framing=[state.preset,portrait,innerWidth,innerHeight,showUI,ride?.view].join();
 if(framing!==framingKey){
   framingKey=framing;
   camera.zoom=portrait?Math.min(showUI?.61:1,camera.aspect*(['vista','ride','ski'].includes(ride?.view)?1.6:.84)):1;
   // Keep the house and platform on either side of the cabin in narrower preview panes.
   if(photoLink&&state.preset==='otaru_ropeway'&&['ride','vista','yard','base','bus','top','tour','foot','lookout','studio','village'].includes(ride?.view))
     camera.zoom=Math.min(camera.zoom,Math.max(.45,camera.aspect/1.52));
   const streetAspect=state.preset==='jr_visitors'?1.51:1.18;
   if(streetShot(state.preset)&&camera.aspect<streetAspect)
     camera.zoom=Math.max(streetAspect>1.18?.36:.48,camera.aspect/streetAspect);
   if(portrait&&showUI)camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*.21,innerWidth,innerHeight);
   else camera.clearViewOffset();
   nativeZoom=camera.zoom;
   camera.updateProjectionMatrix();
 }
 if(ride)ride.updateForest(camera);
 // Preserve the exterior orbit for constrained navigation, including when leaving the deck.
 if(waterfront?.active){
   if(canalBusy)return;
   canalPrepared=true;
 }
 const deck=state.preset==='canal_deck'&&waterfront&&!transition;
 const orbitEye=deck?camera.position.clone():null;
 if(deck){camera.position.copy(waterfront.trip.deckEye());camera.updateMatrixWorld();}
 lens.frame(nativeZoom);composer.render();dissolve.rendered(now);
 if(deck){camera.position.copy(orbitEye);camera.updateMatrixWorld();}
}
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);composer.setSize(innerWidth,innerHeight);});
load();requestAnimationFrame(animate);
