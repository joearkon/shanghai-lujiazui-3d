# 🏙️ Shanghai Lujiazui 1:1 3D & 546M Observation Deck

> **把整座上海陆家嘴搬进浏览器** —— 基于 **Three.js (WebGL) + Blender 5.3 + Cloudflare Workers Durable Objects** 打造的 1:1 实景上海陆家嘴与 546 米 118F 云端观光厅多人联机体验。

- 🌐 **在线体验（Draco 极速版，核心城市模型仅 2.67 MB）**：https://shanghai.kunkun1023.xyz/fast
- 🌐 **在线体验（标准版）**：https://shanghai.kunkun1023.xyz
- 📜 **素材来源与技术致谢**：https://shanghai.kunkun1023.xyz/credits.html

---

## ✨ 核心特性

- **1:1 WGS-84 真实上海陆家嘴城市群**
  - 7,300+ 栋基于 OpenStreetMap 真实地理坐标的陆家嘴与黄浦江两岸建筑群；
  - 精模还原 **上海中心大厦（632m）**、**上海环球金融中心（492m）**、**金茂大厦（420.5m）**、东方明珠与黄浦江游船、真实路网动态车流。
- **5 套三件套实时动态灯光秀 + 真实午夜熄灯机制**
  - 访客可自由切换 `💎冰蓝 / ✨大秀 / 🔥点亮 / 🌈炫彩 / 👑鎏金` 五套灯光秀，以及 `建筑名称`、`分层云海`、`动态灯光`（个人偏好本地持久化，互不干扰）；
  - 默认同步**真实北京时间**与 **Open-Meteo 上海实时天气**（晴、阴、雨、雷暴、雪），并在 **北京时间 00:00～05:30 自动午夜熄灯**，仅保留约 7% 星星点点的加班/酒店窗灯与稀疏夜间车流。
- **546M 118F 云端观光厅（第一/第三人称漫游 + 多人实时联机）**
  - 可自由漫步（`WASD` / 双击 `W` 或 `R` 奔跑 / `V` 切换视角），内置 19 位亚洲游客 NPC、云端咖啡吧（点单、坐吧台、端咖啡漫步）、许愿树、云端邮局、高倍光学望远镜；
  - 基于 **Cloudflare Workers + Durable Objects** 实现 15Hz 跨端实时多人同屏走动、动作同步、头顶气泡与世界聊天。
- **极致性能压缩（Draco 14-bit + 按需懒加载）**
  - 陆家嘴核心 3D 模型经 Blender 5.3 Draco 14-bit 无损级压缩，体积从 **`24.57 MB` → `2.67 MB`**（直降 89.1%）；
  - 118F 人物模型按需懒加载，首屏流量从 `91.52 MB` 降至 `26.96 MB`。
- **私密导演总控台（`/console`）**
  - 服务端口令鉴权（通过 Cloudflare Worker Secret 加密校验），支持全服实时同步控制天气、24H 时间轴、三档午夜熄灯开关、云层浓度与全服广播。

---

## 🗺️ 下一步打算 / Roadmap

本项目将持续以 **「1:1 云端魔都 · 上海全景漫游」** 为主线，按片区模块化扩充整座上海：

- [ ] **外滩万国建筑群 + 外白渡桥 + 黄浦江夜游船**
  - 精模补齐和平饭店、海关大楼（含整点钟声）、汇丰银行穹顶与外白渡桥；
  - 新增 **外滩滨江第一人称观景步道**（隔江正望三件套）与 **可登船黄浦江夜游甲板**。
- [ ] **豫园 & 城隍庙（九曲桥古今同框） + 北外滩滨江**
  - 采用分片 Draco GLB 懒加载，保证扩充地图不拖慢首屏速度。
- [ ] **上海中心高速电梯面板**
  - 打通 `1F 陆家嘴地面连廊` ↔ `118F 546M 观光厅` ↔ `126F 阻尼器艺术空间` 一键升降。
- [ ] **📸 一键明信片拍照模式**
  - 隐藏 UI + 快门闪光 + 自动生成带「SHANGHAI · 546M」排版水印的打卡图一键保存分享。
- [ ] **🎙️ AI 上海话/普通话路人环境语音 + 云端许愿树持久化留言墙**
  - 接入 Cloudflare KV/D1，让所有访客挂在许愿树上的愿望永久留存，提升冷启动人气与温度。
- [ ] **📱 手机端 8MB 极速分级资源**
  - 移动端自动降级为 1K WebP 贴图与延迟音频加载，确保微信/抖音内置浏览器秒开。

---

## 🛠️ 技术栈与项目结构

```text
├── web_viewer/              # 前端静态站点（部署于 Cloudflare Pages）
│   ├── index.html           # 标准版主入口
│   ├── fast.html            # Draco 极速版（2.67MB 核心模型 + 118F 懒加载）
│   ├── console.html         # 导演私密总控台（需服务端口令校验）
│   ├── credits.html         # 素材来源与技术致谢
│   ├── lujiazui_1to1_draco.glb  # Draco 14-bit 压缩陆家嘴 1:1 模型
│   ├── road_paths.json      # 真实 WGS-84 OSM 路网轨迹
│   ├── avatars/             # 118F 玩家与 NPC 骨骼模型
│   ├── tex/                 # 建筑立面与 118F 室内 PBR 贴图
│   └── audio/               # 环境音效与上海氛围配乐
├── cf_worker/               # Cloudflare Worker + Durable Object 联机服务端
│   ├── src/index.js
│   └── wrangler.toml
├── server.js                # 本地开发预览 + WebSocket 联机服务
└── *.py                     # Blender 5.3 程序化建模、OSM 抓取与 Draco 导出脚本
```

### 本地运行

```bash
# 设置本地总控台测试口令（可选）
set DIRECTOR_KEY=your-secret-key
node server.js
# 访问 http://localhost:8765/fast
```

### 部署到 Cloudflare

```bash
# 1. 部署联机 Worker 并设置加密总控密钥
cd cf_worker
npx wrangler secret put DIRECTOR_KEY
npx wrangler deploy

# 2. 部署前端 Pages
cd ..
npx wrangler pages deploy web_viewer --project-name=shanghai-lujiazui-3d --branch=main
```

---

## 📄 致谢与许可

详细素材来源（OpenStreetMap、Microsoft Rocketbox、Open-Meteo、Three.js 等）请参阅 [`web_viewer/credits.html`](./web_viewer/credits.html)。
