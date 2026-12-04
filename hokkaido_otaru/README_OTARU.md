# 小樽 · 冬日胶片（本地）

预览：`http://localhost:8765/otaru`。从项目根目录运行 `node server.js`。

本次只做本地制作与验收，没有发布、提交或推送。

## 地图与地形

- 坐标原点严格沿用蓝图：43.1977°N, 141.0018°E。Blender +X 向东、+Y 向北、+Z 向上；glTF/Three.js 自动转换为 X/高度/负北向。
- 以日本国土地理院 DEM10B 真实高程生成约 12×12km 连续地形；海港、坡道、天狗山位于同一张地图。高程没有夸张拉伸。地形基础采样间隔 60m，运河区域细分至 10m；细分不等于新增测量精度。
- OSM 缓存包含 23,941 栋建筑，主场景按近密远疏选取 5,596 栋真实轮廓、3,194 条地表道路；16 座运河重点仓库按蓝图另行细化。
- 使用真实 OSM 海岸与运河轮廓，避免把 DEM 像素边缘直接当港口岸线。道路沿高程逐段落位，车站月台按工程平台局部校平。
- 小樽站、船见坂与天狗山缆车端点均从实际 OSM 数据定位。针叶林散布和未标注的建筑高度属于程序化估计；不将其宣称为逐栋实测。JR 站牌、出租车、缆车等按蓝图参考风格重建。
- Overpass 节点不可用时，`fetch_osm_api.py` 从 OpenStreetMap 官方 map API 获取原始要素，保留真实要素 ID；没有生成虚构 OSM 数据。

## 天狗山第二轮

[运营方索道资料](https://tenguyama.ckk.chuo-bus.co.jp/ropeway/)列出全长 735 m、高差 271 m、定员 30 人、单程约 5 分钟、三线交走式。由此推算行程均速 8.82 km/h。模型采用繁忙期 6 分钟发车间隔，移动 300 秒、停站 60 秒，模拟 16 秒加减速。显示的是模拟车速，10× 只改变播放速度。拖动距离条可跳到沿线任意位置，选站或跟拍只切换机位，保持当前时刻、暂停状态和倍速。再次点站名可看入口。月台按钮跳到停站时刻，游客往返按钮打开或继续剪辑，两者都保留暂停状态和倍速。运行 `python hokkaido_otaru/check_view_switch.py` 验证切换期间的播放。

两站区位采用 OSM 轴线。为同时满足长度与高差，山麓终点沿轴向外移约 6 m，站台标高假定为 481 和 210 m，索形用带局部托索抬升的曲线拟合。站前平台按设计校平。车厢、站房及场地根据照片和[官方冬季示意图](https://tenguyama.ckk.chuo-bus.co.jp/winter/)进行视觉重建，尺寸、坡面修整和林带宽度未经现场测量。红白 OTARU 和蓝白 TENGU 共用局部坐标车体，轮组单独随切线旋转。独立模型见 tengu_master.blend 和 otaru_tengu.glb。网页端生成反色字标、玻璃反射与材质细纹。

坡面缓存含 6 段 OSM 下坡雪道和 2 条吊椅线。区内道路绘制在地形表面，排除 tunnel 和负 layer，道路 658987670 与 658987672 是 E5A 天狗山隧道。新增 4,265 栋按 OSM 轮廓拟合的旋转矩形房屋。冬林和停车位为程序化布景。页面优先使用本机安装的 Noto 字体，缺失时加载 fonts.loli.net。

## 天狗山第三轮

- 天狗山机位增加远眺、雪坡、双人吊椅、山麓街区、月台上下客。预览参数分别为 scene=vista、slope、lift、village、boarding，搭配 preset=otaru_ropeway。
- [运营方冬季说明](https://tenguyama.ckk.chuo-bus.co.jp/winter/)区分双人滑雪吊椅和观光缆车，并注明山顶家庭吊椅本雪季停运。全景线按 OSM 279654415 的线位循环，家庭线按 967692895 静置。吊椅数量、载客分布和 1.75 m/s 动画速度为布景设定。
- [国土地理院正射影像](https://maps.gsi.go.jp/#18/43.174/140.973/&base=seamlessphoto&ls=seamlessphoto&disp=1)用于对照林带和雪场。主索道的一座中间桁架塔按照片与地形估位，设在距上站水平约 250 m 处。塔高由索形决定。车厢吊架向外侧偏置，避开托索轮组。
- 单车展示四位乘客。每程 300 秒，随后停站 60 秒。车厢靠月台一侧的滑门及站房双扇门同步开启，乘客依次下车，下一批上车后关门。人数、步态、门机构和时间安排是动画设定。点击月台上下客可重播附近一端，配合山顶站或山麓站指定起点。
- 山内 960 × 1,200 m 地块以 2.5 m 网格插值，站台保持原标高。雪脊、雪包和滑行痕迹是程序化细节，不代表测绘精度。局部道路按 0.5 m 像素贴地。主模型移除本区多余的带状路面，地形材质加载完成才显示。
- 两种 Blender 落叶树含三维分叉和枝上覆雪，远处采用同源透明树冠贴图。按距离替换近树，最多同时显示 136 株实体树。450 m 内的 264 栋增补房屋使用立体窗框、窗台雪、檐边、门廊与墙根雪堆。山腰 OSM 636165513 保留狭长轮廓，屋面顺地势处理，建筑用途未知。

## 冬日布景与摄影

九个机位：红白缆车、长焦雪街、JR 月台、浅草桥、煤气灯步道、浮球烛光、冰柱暖窗、小樽港航拍、地形顶视。

四档光线：晴雪、粉霞、蓝调、雪夜。五档 CSS 胶片：原色、情书蓝、暖灯胶片、粉雪柔焦、极夜冷调。胶片颗粒与暗角单独调节；不使用会破坏色调映射的后置裸 ShaderPass。

雪景采用可导出 PBR 粉雪法线/粗糙度、石墙纹理、有体积的弧形厚雪屋顶与冰柱；天空分离地平线、天顶和薄云。近景雪松使用独立 alpha 卡片 GLB 和球形外向法线，远景森林使用 Blender 实际渲染的树木图集。

63 盏煤气灯、180 盏浮球烛光、3 艘游船、2,200 片飘雪。倒影以真实煤气灯位置驱动轻量水面着色。摄影参考中的雪街、缆车和月台是布景与构图目标，当前资产仍可继续做材质、建筑细节和镜头打磨。

## 可复现构建

在项目根目录依次执行：

```powershell
python hokkaido_otaru/fetch_otaru.py
# 若 Overpass 不可用，再运行 python hokkaido_otaru/fetch_osm_api.py
python hokkaido_otaru/prepare_map.py
python hokkaido_otaru/tengu_land.py
python hokkaido_otaru/winter_ground.py
python hokkaido_otaru/winter_trees.py
& 'D:/Program Files/blender/blender.exe' -b --factory-startup --python-exit-code 1 --python hokkaido_otaru/winter_trees.py
& 'D:/Program Files/blender/blender.exe' -b --factory-startup --python-exit-code 1 --python hokkaido_otaru/build_tengu.py
python hokkaido_otaru/assets.py
python hokkaido_otaru/snow_materials.py
& 'D:\Program Files\blender\blender.exe' --background --factory-startup --python-exit-code 1 --python hokkaido_otaru/build_otaru.py
& 'D:\Program Files\blender\blender.exe' --background --factory-startup --python-exit-code 1 --python hokkaido_otaru/build_snow_pine.py
& 'D:\Program Files\blender\blender.exe' --background --factory-startup --python-exit-code 1 --python hokkaido_otaru/render_pine_lod.py
```

Blender 源场景为 `otaru_master.blend`、`snow_pine_master.blend`。`render_winter.py` 生成带实际雪材质、天空与实用灯的 `otaru_winter_lookdev.blend`，并输出 `renders/otaru_winter_day.png`、`renders/otaru_winter_blue.png`。

## 验收与已接受的网格警告

```powershell
python .agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug otaru --port 8765 --out ./qa_otaru
python -X utf8 hokkaido_otaru/check_tengu.py
python -X utf8 hokkaido_otaru/check_boarding.py
python -X utf8 hokkaido_otaru/compare_winter.py after
cd hokkaido_otaru
python -m unittest test_geography test_viewer test_camera_collision test_flights -v
```

正式截图与九个机位样张保存在 `qa_otaru/`。主模型与树木数值报告分别为 `asset_qa.json`、`asset_qa_pine.json`。

有意保留平铺 UV、针叶图集的重叠 UV，以及分批合并时各独立建筑/部件的重复顶点；静态平面 n-gon 在导出时三角化。运河床位于 -3m，城市不以 Z=0 为整体最低点。大型城市批次的全局自相交/悬空穷举未运行（报告明确标为 skipped），另以截图、轮廓避碰和局部资产检查验收；不能把数值检查通过理解为所有几何关系均已自动证明。

## 天狗山雪林、滑雪与月台

天狗山的白天机位单独使用蓝色大气和海湾反光。近林以蓝紫色挂雪为主，背光枝杈微褐，远林逐渐转蓝。缆车远眺的取景保持原角度。

- `scene=vista` 远眺，`scene=ski` 滑雪跟拍，`scene=boarding` 山麓月台。搭配 `preset=otaru_ropeway&tod=day&from=shanghai` 直达场景。H 键隐藏界面。
- 8 位滑雪者沿雪道绕弯。水平纵向每 500 米循环一次，每圈 64 秒，跟拍每 40 秒切换人物。位置和坡向根据实际渲染的雪面三角形采样。身体倾斜、双板轨迹与扬雪随转弯变化，暂停和快进与缆车同步。人物、路线和节奏属于场景设计。
- 山麓与山顶月台保留乘降高度，增加石质外挑台沿、梁肋、防滑铺面、黄色警示带、站门和覆雪扶手。装饰和结构细节为参考照片后的视觉重建。
- 本地服务启动后，运行 `python hokkaido_otaru/check_skiing.py` 检查转弯、跟拍与暂停，并输出同机位截图。运行 `python hokkaido_otaru/check_boarding.py` 检查上下客。

## 最上街区与山麓站

运行 `python hokkaido_otaru/mogami.py` 从现有 OSM 原始数据、道路和补充建筑表生成 `otaru_mogami.json`。重新生成 `otaru_slopes.json` 后需重跑本步骤，两个文件按数组序号对应。山麓站周围 450 米内的 264 栋补充建筑按 OSM 方位建模，凹口与侧翼用至多两个矩形近似，玻璃工坊单独按多边形建模。站前 340 米范围按道路边界生成雪堆，预留路口及出入间隙。路边积雪取样于渲染用雪坡。城市主模型内原有建筑不重复添加。

屋顶形式、雪厚、未标注的层高、窗框、门廊、车辆和电线杆参考照片设计。航片用于辨认平面和屋边配色，未作为纹理分发。树林颜色保持原样。
- [小樽最上 OSM](https://www.openstreetmap.org/#map=18/43.1779/140.9751) 和 [国土地理院航片](https://maps.gsi.go.jp/#18/43.1779/140.9751/&base=seamlessphoto&ls=seamlessphoto&disp=1)。
- [玻璃工坊官方外观](https://www.glassstudio-otaru.com/about.html)、[小樽冬季街道照片](https://livedoor.blogimg.jp/end115/imgs/8/7/87102387.JPG) 与 [雪坡民居照片](https://note.com/ojirowashi_381/n/n094a90e6c424)。
- `scene=arrival&still=1` 在距山麓站 20 米处暂停，`scene=vista&still=1` 在山顶出发 96 米处暂停。两者都可播放。运行 `python hokkaido_otaru/check_approach.py` 检查进站播放和相机边界并输出照片。

## 山麓站停车场与进出站游客

`scene=arrival` 保持原进站角度，`scene=yard` 看停车场，`scene=gate` 看站门。加 `preset=otaru_ropeway&tod=day&from=shanghai&motion=1&clean=1` 自动开始播放。6 位游客沿同一循环错开行走，在车旁和前厅转身，144 秒一圈，与缆车同步暂停和快进。与乘车人员分开模拟。

车辙、旧脚印以车位、行走路线和雪面材质生成。每人最近八步的鞋印在停车场逐步淡出。入口按门槛距离开关，双脚分别取雪面和楼梯高度。游客、行走路线、自动门、压雪痕迹为艺术设计。[停车区冬季实拍](https://kitamaru32wa.hatenablog.com/entry/2026/02/21/200807)、[山麓站入口实拍](https://note.com/tec_note1133/n/n9f1fb7b24cca)。

运行 `python hokkaido_otaru/check_yard.py` 验证两向过门次数、人车间距和门开度。可选 `--movie` 用 FFmpeg 从本地 WebGL 帧生成 40 秒的七机位演示，输出至 qa_otaru/yard。

## 山顶出站和中央巴士

`scene=summit&motion=1&clean=1` 在山顶停靠阶段打开出站近景。再次点击山顶或山麓机位按钮也可播放该站入口动画。四位滑雪游客按 120 秒周期分两条路线往返于休息区、雪道口与站门。观景栏杆旁另有两个位置，供从山麓乘缆车到访的游客拍照。门边导览牌、灯具、望远镜和居民院内的小物件为近景布景。
站房新增两处相连侧翼，依据 [OSM 260292980](https://www.openstreetmap.org/way/260292980)、国土地理院航片和[运营方冬季设施图](https://tenguyama.ckk.chuo-bus.co.jp/wp-content/uploads/2026/03/map_winter.webp)确定方向。窗列、层高、覆盖范围按场景近似。台阶前保留开阔雪场，未模拟站后独立的神社或站房内部展厅。

用 `scene=tour` 查看 129 秒的校服游客往返剪辑。滑块可逐段查看她们在山麓拍照、进站、乘红色 OTARU 上山、乘蓝色 TENGU 下山回到前庭的过程。山顶合影镜头切到红帽和冰蓝冬装组。山麓合影位专属校服组，可用 `scene=foot` 直达。两组各有 2880 秒的出游周期，间隔 1440 秒出发。冬装组先下山再上山，校服组先上山再下山，在对站候车时不进入对方的室外拍照位。车厢和室外角色由同一个模拟时钟驱动，室内走廊通过前厅遮挡省略。行程为模拟，剪辑仅跳过等待与中段路程。普通机位仍按原始缆车时钟播放。`scene=lookout` 直接看冬装游客在栏杆边拍照。`scene=village` 展示居民街角和巴士候车区，`scene=studio` 展示玻璃工坊入口。

`scene=bus&motion=1&clean=1` 展示中央巴士 9 路以 144 秒为周期进站、前门下客、中门上客、关门、掉头及发车。两位背板游客会走到山麓站自动门，站前三辆车维持原位。依据[中央巴士路线](https://www.chuo-bus.co.jp/city_route/course/otaru/)、[站点图](https://transfer.navitime.biz/chuo-bus/pc/diagram/BusAboardMap?stCode=00300239)、[站牌实拍](https://sitakke.jp/post/8273/)、[车辆实拍](https://motoyawata.sakura.ne.jp/Picture/H-Chuo/2504/1626.JPG)、[OSM](https://www.openstreetmap.org/way/636165498)和国土地理院航片确定站点场地。未获得司机轨迹。转弯方向、具体路线、车门时序、车型及人物行为作了近似编排。模型由 `tengu_vehicles.py` 和 `build_tengu.py` 导出。玻璃工坊按官方外观照片增加拱窗、金属窗框、入口栏杆、外墙分缝、立式招牌与屋顶检修梯，积雪与台阶按当地地形近似。

运行 `python hokkaido_otaru/check_bus.py --movie` 检查上下客、行人间距、角色身份、静止开门和近景镜头，并导出两段 Chrome 实录至 `qa_otaru/bus`。片段有剪辑、加速。另运行 `check_boarding.py` 和 `check_yard.py` 检查两车门、前庭自动门与 2880 秒内进出站人数。

## 数据来源

- © OpenStreetMap contributors，ODbL：https://www.openstreetmap.org/copyright
- 国土地理院 DEM 与地理院タイル：https://maps.gsi.go.jp/development/ichiran.html
- GSI 高程编码规格：https://maps.gsi.go.jp/development/demtile.html
- Three.js r169，MIT，固定本地版本，保留许可证。
- CATHY 播放器沿用全站共享实现和原有版权说明。

## 船见坂冬日街区

本地 /otaru 使用 preset=funami_sign、funami_harbor、funami_rail、funami_shops 或 telephoto_taxi_street。与 from=shanghai、motion=1、clean=1 和 tod=day 组合可直接进入动态摄影机位。H 切换控件。动画时间在机位间共享。

- [小樽市的船见坂介绍](https://www.city.otaru.lg.jp/docs/2020102600791/) 记载了 15% 路牌和跨函馆本线的船见桥。道路、桥梁、铁路和建筑来自 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，保留 way ID。信号灯点位 1229236697、462749602，周期 96 秒为演示设计。
- 在项目根目录运行 python hokkaido_otaru/funami.py 从缓存生成街区数据。坡面按 [国土地理院 DEM5B](https://maps.gsi.go.jp/development/ichiran.html) 取样，桥面连接两侧高程，向海港延伸部分作平滑估计。道路保持米制，为人行道调整了临街轮廓。主体 GLB 未改，细节在船见坂和 JR 小樽站的机位显示。
- funami_roofs.json 根据国土地理院全国最新写真（seamlessphoto，z18）与 OSM 轮廓内缩 1 米后的 RGB 中位数，估计 231 栋的屋面色系。航拍年代、阴影及配准偏差都会影响判别。坡顶外墙按参考照片配色。原先 301 个 OSM 轮廓未提供层数或屋顶形状，窗型、坡屋顶、门牌、商店陈列和庭院植物均为近似布景。JR 小樽寮和便利店名称取自 OSM，坡脚多数店招为通用业态。
- python hokkaido_otaru/check_funami.py 检查路树与外墙的净距、车辆停行与间距，输出日景、蓝调、中英通用机位与竖屏截图到 qa_otaru/funami。街区外仍使用全城简化模型。

### 地区导航与站场

主菜单只选天狗山、船见坂、小樽站、运河和全景。机位按钮在地区内切换，原有 preset 链接仍有效。新增 funami_ridge、funami_baywide、funami_taxi、jr_yard、jr_depot、jr_train。参考 [北海道观光公式网站的船见坂照片](https://www.visit-hokkaido.jp/spot/detail_10193.html) 调整了电线、店招和积雪。未使用照片纹理。

共享米制场景沿铁路线扩展到局部横轴 -355 至 +615 米，含 1201 个街区轮廓、24 段 OSM 铁路以及 117 段侧街。站台轮廓取自 OSM 719955615 至 719955618，道床高程、雨棚、站房细节、静态列车及信号设施为简化布景。较远地区补回主场景抽稀时省略的 4244 个 OSM 建筑轮廓。坡面树群为推定植被，已对建筑墙体和路轨按树冠半径留出间距。共享挂雪树枝贴图，线性插值高度沿用 Blender 的地形三角形。主车道的两种出租车、轻型车、旅行车与摩托车按照模拟周期通行，另有静态停放车辆。机位切换不重置交通时钟。

生成街区数据需要 map_compiled.json、osm_otaru.json、funami_roofs.json、terrain_grid.json 和 Shapely 2。验收脚本 check_funami.py 会输出机位、中英文界面和极端缩放截图，并检查地区按钮和旧机位链接。无硬件 WebGL 加速时降低渲染与阴影贴图分辨率，界面保持原生分辨率。

船见坂坡上岔路的精细范围延伸至局部 X = -155 米。住宅出入口、小型储藏间与车辆等依空地推定。小樽站前庭车道、雨篷、钟面、立柱与窗格参考实景照片，站钟采用设备时间换算 JST。双节 H100 沿 OSM 线路进站和折返，142 秒为演示周期。港口灯位、沿街灯光及水面倒影是估算的夜景效果。直链可选 jr_facade、jr_arrive、funami_ridge、funami_backstreet、harbor_lights 等机位。主菜单保留五个地区。

参考 [北海道观光机构](https://www.visit-hokkaido.jp/spot/detail_10193.html)、[JR 北海道 H100](https://www.jrhokkaido.co.jp/CM/Info/press/pdf/20190911_KO_DECMO.pdf)、[小樽市防波堤资料](https://www.city.otaru.lg.jp/docs/2026011900021/) 和 [OSM 站内线路](https://www.openstreetmap.org/way/640426766)。

### 摄影镜头与站前延伸

右侧光影面板的摄影镜头按全画幅对角线换算 24 到 200 mm 的等效焦距。机位按钮恢复原始视角。近焦和远焦使用机位到环绕中心的距离推算，点选对焦持续读取所选屏幕位置的场景深度。景深是可调的屏幕空间近似，透明物体与倒影无法单独对焦。渲染顺序依次为场景、可选景深、Bloom 和 OutputPass。默认近焦、50% 虚化，全清跳过景深，首次启用景深时才创建 DepthTexture。直链可带 mm、focus（all/near/far/pick）以及 lens=1。check_optics.py 和 check_orbit.py 可在本地端口 8765 验收。

站前国道依据相连的 OSM way 260689571、1126694116、1126694113、151608385、257877183 连续绘制。精细街区延至局部 X=556 米，北端路口扩展至 -422 米。外围道路使用分级宽度的低分辨率遮罩。精选机位 jr_blocks 查看站前，与主菜单分开。车灯采用随车运动的近光照明近似，白色冷凝尾气为局部粒子效果。

[国土地理院航空影像](https://maps.gsi.go.jp/development/ichiran.html) 使用 seamlessphoto 的 z18 瓦片与 [OSM](https://www.openstreetmap.org/copyright) 建筑轮廓。需要重新取样时从根目录依次运行 hokkaido_otaru/funami.py、hokkaido_otaru/survey_roofs.py 和 hokkaido_otaru/sample_roofs.py。影像缓存只留在本地 QA 目录。1166 个屋顶在内缩 1.1 米的轮廓内取中位色，降为五组屋面与檐边颜色。长崎屋小樽店（224360398）按航空影像布局中心长条、四条屋脊和设备区。设备种类、内凹结构材质、檐高、游客和商户装饰均为推定。

### 运河沿岸

运河地区有六个固定镜头。浅草桥、中央桥、游船码头、灯下步道、雪灯之路、石造仓库。桥位取 [OSM 浅草桥](https://www.openstreetmap.org/way/38939135) 与 [中央桥](https://www.openstreetmap.org/way/640179884) 附近的中心线投影。在原始运河路径上，两桥里程约为 70 和 350 米。局部细化沿线约 658 米，离开本地区后回到原城市远景。中央桥两侧分别拍摄南面石仓与北面游船。

依据 [运河实拍](https://otaru.gr.jp/shop/otarucanal)、[蓝灯实拍](https://otaru.gr.jp/tourist/aonoungaraitoaputilyuu11-19)、[游船乘船点](https://otaru.cc/access/) 与 [冬季船篷说明](https://otaru.cc/timetable/)。仓库立面、桥栏、船体、冬树和灯距皆为实拍基础上的推定。蓝灯与雪灯之路分别可关，默认叠加展示，未模拟节庆日期。倒影采用低频平面反射与实时水纹。积雪滑杆影响步道露出石板的比例，屋檐雪层和岸边堆雪为固定几何。

从项目根目录运行 hokkaido_otaru/check_canal.py、check_streets.py 和 check_orbit.py 检查本地 8765 端口，截图写入 qa_otaru/funami。

### 冬季游船与周边街景

从 canal_follow 或 canal_bow 进入即在航程中跟船。沿中央桥至浅草桥附近往返，船体在两端减速回转，256 秒演示周期。进度条可拖至 0 从北侧码头出发，可暂停或改为 2×、4×。两种镜头共用进度。离开跟拍后恢复码头停船构图。此段基于现有运河中心线，未复现商业航线的港湾段。篷顶净空、船体和两岸景观为近似建模。
色内两店据 [OSM 出抜小路](https://www.openstreetmap.org/node/5668665422)、[うろこ番屋](https://www.openstreetmap.org/node/2331690228) 定位。堺町店址据 [茶和々](https://map.yahoo.co.jp/v3/place/tagFSqq1BWM)、[Snoopy Village](https://map.yahoo.co.jp/v3/place/cfzP7aIxSYw)、[こんにち和牛](https://map.yahoo.co.jp/v3/place/nMKykshOagM)，参考 OSM 街道和建筑轮廓。国土地理院地址检索仅能定位街区。门面、邻店、地面与拍摄角度为目测拟合。招牌及菜单为本地绘制。酒店参考 [Hotel Nord Otaru 外观](https://www.atpress.ne.jp/news/149362) 和 OSM 526423205。周边街景使用局部切换，未连续重建整条堺町通。运行 hokkaido_otaru/check_voyage.py 验证。
