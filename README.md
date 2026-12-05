# 漫游计划 · Wander Plan

**简体中文** · [English](README.en.md) ｜ [在线漫游](https://shanghai.kunkun1023.xyz/)

[![漫游计划 · 自转的地球与环绕的金色星光](docs/media/wander_globe.gif)](https://shanghai.kunkun1023.xyz/)

在浏览器里，登上上海中心 118 层，穿过东京增上寺的樱花，或坐船看小樽运河的雪夜。选一座城市、调好光线和焦距，保存自己的明信片。

## 初衷与愿景

很多想去的风景，常常被时间、距离、季节或现实所阻隔——四月满开樱花下的东京塔、北海道《情书》般的雪夜坡道、午夜 546 米高空的浦江灯火，甚至那些只存在于**动漫、电影与小说**里的名场面。

因为有了 AI 的加持，许多过去一个人几乎不可能完成的事情，如今都变得触手可及。**「漫游计划 · Wander Plan」** 正是诞生于这样一个很单纯的想法：**希望每个人足不出户，打开浏览器就能随时出发，亲自走进这些地方打卡。**

- **不止是看模型，而是“身临其境地打卡”**：每座城市都围绕真实摄影机位、四季天光、胶片色彩与氛围配乐打造，功能因城市而异。在上海，你可以漫步观光厅、调节天气。在小樽，你可以乘缆车或游船、调节焦距，再把心仪的瞬间存成明信片。
- **从现实地标，走向动漫与小说世界**：项目以 Three.js、WebGL 与 Blender 5.3 按 WGS-84 坐标构建地形与街区，目标比例为 1:1（部分建筑细节、人物与班次经过艺术化处理）；未来除了更多真实城市，也希望把大家心里的**动漫圣地巡礼**与**小说幻想场景**一站站搬进浏览器。

虽然不一定有很多人会用到它，但我会尽力持续更新这个计划——**现阶段会优先围绕上海与更多日本城市持续打磨和扩充**，再一步步走向世界其他角落与动漫、小说里的想象场景。希望偶然点进来的你会喜欢；**如果你恰好也曾去过那里，希望某个街角、一盏路灯或一阵风雪，能让你会心一笑。**

<p align="center">
  <img src="./docs/media/wander_plan_intro.gif" alt="漫游计划 · 开场悬停三城实时预览动图" width="100%" />
</p>

## 📸 实景画廊 / Visual Showcase

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/shanghai_skyline.jpg" alt="上海 · 陆家嘴 三件套天际线" width="100%" /><br />
      <sub><b>🏙️ 上海 · 陆家嘴</b> — 三件套天际线 × 546m 118F 多人联机观光厅</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/tokyo_sakura_tower.jpg" alt="东京 · 东京塔 332.9M 晚霞黄昏" width="100%" /><br />
      <sub><b>🗼 东京 · 东京塔港区</b> — 332.9m 东京塔 × 增上寺 × 落日与四月樱花季</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_snow_canal.jpg" alt="北海道 · 小樽蓝调雪灯运河" width="100%" /><br />
      <sub><b>🕯️ 北海道 · 小樽雪灯运河</b> — 浅草桥蓝调雪夜 × 石造仓库 × 北海道冰蓝控制台</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_ropeway.jpg" alt="北海道 · 天狗山 OTARU 红白缆车" width="100%" /><br />
      <sub><b>🚠 北海道 · 天狗山红白缆车</b> — 晴雪俯瞰小樽湾与白桦雪林 × 实景乘车视角</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/otaru_funamizaka.jpg" alt="北海道 · 船见坂长焦雪街望港" width="100%" /><br />
      <sub><b>🚕 北海道 · 船见坂长焦雪街</b> — 85–109mm 长焦压缩坡道望港 × 《情书》胶片色调</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/earth_flight.jpg" alt="漫游计划 · 3D 地球大圆航线跨城飞行模拟" width="100%" /><br />
      <sub><b>✈️ 3D 地球大圆航线飞行</b> — 实时球面航迹 × 跨海巡航遥测 × 昼夜氛围自动同步</sub>
    </td>
  </tr>
</table>

## 在线体验

| 城市 | 推荐机位 |
| --- | --- |
| [上海](https://shanghai.kunkun1023.xyz/) | 陆家嘴三件套、546 米多人观光厅 |
| [东京](https://shanghai.kunkun1023.xyz/tokyo) | 东京塔、增上寺、四月樱花、远眺富士山 |
| [北海道小樽](https://shanghai.kunkun1023.xyz/otaru) | 浅草桥、船见坂、天狗山缆车、JR 小樽站 |

## 漫游与拍摄

### 手机取景

点击左上角城市换城，右上角切换地标和语言。竖屏点底部工具栏，横屏点右侧工具栏。点同一按钮或滑动面板标题即可收起。小樽的 **镜头** 面板始终从底部展开，支持调焦距、虚化和点选对焦。点 **保存** 导出明信片。时段、滤镜和运河灯饰在 **光影** 里。

### 选城、飞行和音乐

- 将鼠标移到开场页的城市卡片上，可全屏预览实景和当地时间。按国家或地区筛选，点击卡片出发。顶部登机牌也能直达热门机位。选项由 `CITIES` 注册表生成。
- 换城时，飞机沿夜景地球上的大圆航线飞行。途中显示航程、高度、坐标和时区，抵达后保留时段和语言。可随时切换中文或英文。
- 网站默认顺序播放 Jellyrose 与 Ethereasonic 的《CATHY》和小比類巻かほる的《City Hunter 〜愛よ消えないで〜》。点击 **切歌** 可来回切换。**顺序** 播完两首即停，也可选择列表循环、单曲循环或单次播放。在 **© 版权** 中可以用本机歌曲替换第二首，并选择是否保存在浏览器中。`web_viewer/audio/city_hunter.mp3` 单独部署，不随源码分发。

### 北海道小樽

- 从浅草桥看石造仓库和煤气灯倒影，沿步道走到中央桥，或切换跟船与乘船视角。雪灯之路和蓝灯饰可分别开关。色内与堺町有出拔小路等街景。
- 默认机位是船见坂「坡顶望港」。可用长焦望港，乘天狗山红白缆车俯瞰雪道，或在 JR 月台看列车开门和旅客上下车。
- 晴雪、粉霞、蓝调、雪夜四个时段，可搭配原色、情书蓝、暖灯、粉雪、极夜五种胶片色彩。可调焦距、对焦、虚化、风雪、积雪、颗粒、灯温、水面倒影、寒雾、Bloom 和 ISO。

### 东京港区

- 约 14,500 栋建筑和 5,700 条 OSM 街道围绕 332.9 米高的东京塔。可远眺麻布台之丘、六本木之丘、虎之门之丘、彩虹大桥及富士山。
- 增上寺保留三解脱门、大殿、瓦顶、斗拱、风铎和石板参道。开启四月樱花季可看到飘落的染井吉野樱花瓣与樱粉塔灯。
- 提供五种时段、五种滤镜和三套塔灯，可调阳光、泛光、绕塔云层及富士山云雾。

### 上海陆家嘴

- 约 7,300 栋建筑，包括上海中心、环球金融中心、金茂大厦和东方明珠。外滩沿线有动态车流和黄浦江游船。
- 五套灯光秀，支持真实北京时间、Open-Meteo 天气和分层云海。默认在午夜至清晨 5 点半调暗灯光。
- 118 层观光厅有 19 位游客、咖啡吧、许愿树、邮局和望远镜，也可切换直升机视角。用 `WASD` 移动、`R` 奔跑、`V` 切换第一或第三人称。Cloudflare Workers 与 Durable Objects 每秒同步 15 次，支持聊天。
- 口令保护的 `/console` 可同步天气、时间、云量、午夜灯光和广播。

## 后续计划

> 现阶段将优先持续更新 **上海** 与 **日本各地城市**，再逐步拓展至全球其他地区与动漫/小说场景。

- [ ] **日本 · 函馆**：函馆山百万美元夜景、八幡坂与金森红砖仓库（蓝图已内置）
- [ ] **上海与日本更多街区 / 季节更新**：持续细化地标细节、机位与四季光影
- [ ] 香港维多利亚港和太平山顶
- [ ] 纽约曼哈顿与哈德逊河
- [ ] 更多动漫圣地巡礼与小说想象场景
- [ ] 移动端按需加载模型和低分辨率贴图

## 用内置 AI Skill 共建下一站

为了让任何一座真实城市、动漫圣地或小说场景都能以统一品质快速加入「漫游计划」，仓库内已沉淀了一套完整的 **Agent Skill**：[`.agents/skills/skyline-city-builder/`](.agents/skills/skyline-city-builder/SKILL.md)。

| 模块 | 文件路径 | 说明 |
| --- | --- | --- |
| 核心工作流 | [SKILL.md](.agents/skills/skyline-city-builder/SKILL.md) | 从立项、建模、渲染到门户接入与验收的端到端标准流程 |
| 建模与压缩 | [blender_and_draco.md](.agents/skills/skyline-city-builder/references/blender_and_draco.md) | OSM/DEM 实测数据抓取、Blender 5.3 建模与 14-bit Draco 轻量化导出 |
| 渲染与避坑 | [threejs_and_pitfalls.md](.agents/skills/skyline-city-builder/references/threejs_and_pitfalls.md) | Three.js 光影、滤镜、水面倒影、相机防穿帮边界与性能优化 |
| UI 与门户契约 | [ui_design_system.md](.agents/skills/skyline-city-builder/references/ui_design_system.md) · [portal_i18n_contract.md](.agents/skills/skyline-city-builder/references/portal_i18n_contract.md) | 磨砂玻璃 UI 视觉体系、`CITIES` 注册表、3D 地球跨城飞行与中英双语规范 |
| 场景蓝图与验收 | [`blueprints/`](.agents/skills/skyline-city-builder/blueprints/) · [`scripts/`](.agents/skills/skyline-city-builder/scripts/) | 内置小樽/函馆机位蓝图与参考图、无头 Chrome 自动验收及部署脚本 |

> 北海道小樽场景正是基于该 Skill 蓝图构建完成。你也可以直接让支持 Agent Skill 的编码助手读取本仓库，指定一个你想打卡的城市、动漫地标或小说场景，一起扩建漫游计划的下一站。

## 本地预览

```bash
git clone https://github.com/joearkon/wander-plan.git
cd wander-plan
node server.js
```

用支持 WebGL 2 的浏览器打开 [Shanghai](http://localhost:8765/) · [Tokyo](http://localhost:8765/tokyo) · [Otaru](http://localhost:8765/otaru)

服务端只用 Node.js 内置模块。共享本地服务前请设置环境变量 `DIRECTOR_KEY`。上海观光厅的部分角色 GLB 单独存放在 `web_viewer/avatars/`，未随 Git 仓库分发。

## 项目结构

```text
├── docs/brand/                     # Remotion 地球动画
├── web_viewer/                     # 前端静态站点（部署于 Cloudflare Pages）
│   ├── index.html                  # 上海陆家嘴主入口（2.67MB Draco + 118F 联机）
│   ├── fast.html                   # 上海 Draco 兼容别名入口
│   ├── tokyo.html                  # 东京塔港区直出入口（/tokyo）
│   ├── tokyotower.html             # 东京塔港区备用入口（/tokyotower）
│   ├── otaru.html                  # 北海道小樽雪国直出入口（/otaru）
│   ├── otaru.css / otaru*.js       # 小樽北海道雪夜控制台样式与 3D 场景模块
│   ├── skyline_portal.js           # 漫游计划共享引擎 · 选城坞 + 3D地球飞行 + 顶部多城切换 + 双语 + 音乐播放器
│   ├── _redirects                  # Cloudflare Pages 路由规则
│   ├── console.html                # 上海导演私密总控台
│   ├── credits.html                # 素材来源与技术致谢
│   ├── lujiazui_1to1_draco.glb     # 陆家嘴 1:1 Draco 14-bit 主模型（2.67 MB）
│   ├── tokyotower_1to1_draco.glb   # 东京塔港区 1:1 Draco 主模型（1.84 MB）
│   ├── otaru_1to1_draco.glb        # 北海道小樽 1:1 Draco 主模型
│   ├── sakura_tree_hero.glb        # 写实染井吉野樱（35 KB）
│   ├── green_tree_hero.glb         # 写实常绿阔叶树（35 KB）
│   ├── snow_pine_hero.glb          # 北海道覆雪针叶松模型
│   ├── tex/                        # 三城建筑 PBR 贴图、16:9 选城实景预览图（preview_*.jpg）
│   └── audio/                      # 萨克斯配乐（bgm_cathy_sax.mp3）与环境音效
├── tokyo_tower/                    # 东京塔与写实樱花树 Blender 5.3 构建脚本
├── hokkaido_otaru/                 # 北海道小樽 DEM/OSM 抓取与 Blender 5.3 构建脚本
├── .agents/skills/skyline-city-builder/ # 漫游计划新城市标准化构建 Agent Skill 与蓝图库
├── cf_worker/                      # Cloudflare Worker + Durable Object 联机服务端
├── server.js                       # 本地三城开发服务器（/、/tokyo、/otaru）+ WebSocket 联机
└── *.py                            # 上海 Blender 5.3 程序化建模、OSM 抓取与 Draco 导出脚本
```

## 生成地球动画

安装宋体或 Noto Serif CJK SC，在项目根目录运行以下命令。GIF 输出到 `docs/brand/wander_globe.gif`。

```bash
cd docs/brand
npm ci
npm run render
```

## Cloudflare

从项目根目录部署。Pages 项目仍使用原名称。请先准备角色模型，移除发布目录中超过 25 MiB 的未压缩原模和私人文件。仅在多人服务变化时更新 Worker。

```bash
npx wrangler pages deploy web_viewer --project-name=shanghai-lujiazui-3d --branch=main

cd cf_worker
npx wrangler secret put DIRECTOR_KEY
npx wrangler deploy
```

## 来源与许可

- **开源代码许可**：本仓库中的原创代码、建模脚本、Agent Skill 与文档采用 [MIT License](LICENSE) 开源。
- **第三方数据与素材**：地图、地形与第三方模型各自遵循其原始许可（如 OpenStreetMap ODbL 1.0、日本国土地理院 GSI、Microsoft Rocketbox 等），详细清单见 [素材与技术致谢](web_viewer/credits.html)。地球动画海岸线来自 [Natural Earth](https://www.naturalearthdata.com/) 的 [World Atlas](https://github.com/topojson/world-atlas) 数据。
- **配乐与致敬场景说明**：以下背景音乐**不适用 MIT 开源许可**，不得二次提取、分发或用于商业用途；后续如包含动漫、影视或小说致敬场景，均为非官方、非商业性质的爱好者作品，相关作品版权归原作者及版权方所有。

**CATHY · City Hunter 〜愛よ消えないで〜**

本曲目由站长个人正版购买，仅作为漫游计划的场景配乐。音乐完整著作权归原作者及版权方所有。如版权方有任何异议，请通过 [GitHub](https://github.com/joearkon/wander-plan/issues) 联系立即下架处理。
