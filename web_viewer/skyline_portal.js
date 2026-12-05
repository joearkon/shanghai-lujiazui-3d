/**
 * Skyline Global Destinations Portal, 3D Earth Great-Circle Flight Simulator & Bilingual (ZH/EN) Engine
 * Shared by Shanghai Lujiazui (/) and Tokyo Tower Minato (/tokyo) — Extensible to any global city!
 */
(function (global) {
  'use strict';

  const STORAGE_KEY = 'skyline_lang_v1';

  // Extensible Global Cities Registry (add any new 3D city here in 5 lines!)
  const CITIES = [
    {
      id: 'shanghai',
      country: 'CN',
      flag: '🇨🇳',
      countryZh: '中国',
      countryEn: 'China',
      iata: 'PVG',
      code: 'SHA',
      route: '/',
      lat: 31.2345,
      lon: 121.5064,
      tzOffset: 8,
      tzLabel: 'UTC+8',
      available: true,
      accent: '#f5b942',
      ctaGrad: 'linear-gradient(135deg, #d97706, #f5b942)',
      ctaText: '#0b1120',
      preview: './tex/preview_shanghai.jpg?v=2',
      eyebrow: 'S H A N G H A I  ·  L U J I A Z U I',
      zh: { name: '上海 · 陆家嘴', short: '上海', sub: '登临 546 米上海之巅 · 俯瞰黄浦江畔三件套天际线', tag: '已开放' },
      en: { name: 'Shanghai · Lujiazui', short: 'Shanghai', sub: 'Ascend 546m to the Cloud Deck · 1:1 Pudong Skyline', tag: 'LIVE' },
    },
    {
      id: 'otaru',
      country: 'JP',
      flag: '🇯🇵',
      countryZh: '日本',
      countryEn: 'Japan',
      iata: 'CTS',
      code: 'OTR',
      route: '/otaru',
      lat: 43.1977,
      lon: 141.0018,
      tzOffset: 9,
      tzLabel: 'UTC+9',
      available: true,
      accent: '#7dd3fc',
      ctaGrad: 'linear-gradient(135deg, #0284c7, #38bdf8)',
      ctaText: '#f0f9ff',
      preview: './tex/preview_otaru.jpg?v=2',
      eyebrow: 'O T A R U  ·  H O K K A I D O ,  J A P A N',
      zh: { name: '北海道 · 小樽雪国', hero: '北海道 · 小樽', short: '小樽', sub: '雪灯运河石造仓库 × 船见坂长焦雪街 × 天狗山红白缆车', tag: '已开放' },
      en: { name: 'Hokkaido · Otaru', hero: 'Hokkaido · Otaru', short: 'Otaru', sub: 'Winter Snow Canal × Funamizaka Street × Mt. Tengu Ropeway', tag: 'LIVE' },
    },
    {
      id: 'tokyo',
      country: 'JP',
      flag: '🇯🇵',
      countryZh: '日本',
      countryEn: 'Japan',
      iata: 'HND',
      code: 'TYO',
      route: '/tokyo',
      lat: 35.6586,
      lon: 139.7454,
      tzOffset: 9,
      tzLabel: 'UTC+9',
      available: true,
      accent: '#fb7185',
      ctaGrad: 'linear-gradient(135deg, #f97316, #ec4899)',
      ctaText: '#ffffff',
      preview: './tex/preview_tokyo.jpg?v=2',
      eyebrow: 'T O K Y O  ·  T O K Y O  T O W E R  3 3 3 M',
      zh: { name: '东京 · 东京塔港区', hero: '东京 · 东京塔', short: '东京', sub: '333m 红白东京塔 × 增上寺四月樱海 × 远眺富士山', tag: '已开放' },
      en: { name: 'Tokyo · Minato Tower', hero: 'Tokyo · Tower', short: 'Tokyo', sub: '333m Tokyo Tower × Zojo-ji Sakura × Mt. Fuji', tag: 'LIVE' },
    },
    {
      id: 'hongkong',
      country: 'CN',
      flag: '🇭🇰',
      countryZh: '中国',
      countryEn: 'China',
      iata: 'HKG',
      code: 'HKG',
      route: null,
      lat: 22.2855,
      lon: 114.1577,
      tzOffset: 8,
      tzLabel: 'UTC+8',
      available: false,
      accent: '#38bdf8',
      zh: { name: '香港 · 维多利亚港', short: '香港', sub: '中环天际线 × 太平山顶夜景', tag: '筹备中' },
      en: { name: 'Hong Kong · Victoria', short: 'Hong Kong', sub: 'Central Skyline × The Peak Night', tag: 'SOON' },
    },
    {
      id: 'newyork',
      country: 'US',
      flag: '🇺🇸',
      countryZh: '美国',
      countryEn: 'USA',
      iata: 'JFK',
      code: 'NYC',
      route: null,
      lat: 40.7484,
      lon: -73.9857,
      tzOffset: -5,
      tzLabel: 'UTC-5',
      available: false,
      accent: '#a78bfa',
      zh: { name: '纽约 · 曼哈顿', short: '纽约', sub: '帝国大厦 × 哈德逊河落日', tag: '筹备中' },
      en: { name: 'New York · Manhattan', short: 'New York', sub: 'Empire State × Hudson Sunset', tag: 'SOON' },
    },
  ];

  // Simplified accurate real-world landmass polygons [lon, lat] for 3D Earth Globe
  const LAND_POLYS = [
    // East & Southeast Asia mainland coast (detailed China, Korea, SE Asia, Siberia)
    [[68,55],[85,68],[115,72],[142,70],[168,66],[162,56],[142,54],[136,44],[131,42],[129,35],[126.5,35],[126,38],[124,40],[121.5,39],[120,40],[118,39],[122.5,37],[120,35.5],[121.8,31.3],[121.5,29],[119.5,25.5],[114.2,22.2],[109.5,20.5],[106.5,20.8],[109,13],[104.5,10],[101,13.5],[100,7],[103.8,1.3],[98,8],[96,17],[90,22],[82,16],[77,8],[72,21],[66,25],[58,26],[48,30],[36,36],[28,41],[40,47],[55,52],[68,55]],
    // Japan - Honshu
    [[130.9,33.9],[132.5,34.4],[135.2,34.6],[136.8,34.7],[139.0,35.1],[140.8,35.7],[141.0,38.3],[142.0,39.7],[141.4,41.3],[140.2,41.2],[139.8,39.2],[137.2,37.1],[135.2,35.7],[132.2,34.9],[130.9,33.9]],
    // Japan - Hokkaido
    [[140.0,41.6],[141.6,42.3],[143.3,42.0],[145.6,43.3],[144.3,44.2],[141.7,45.5],[141.2,43.3],[140.0,41.6]],
    // Japan - Kyushu & Shikoku
    [[129.8,32.7],[130.8,33.9],[131.8,33.2],[131.2,31.1],[130.1,31.4],[129.8,32.7]],
    [[132.2,33.3],[134.5,34.3],[134.7,33.6],[133.0,32.8],[132.2,33.3]],
    // Taiwan
    [[120.2,22.5],[121.6,25.2],[121.9,24.8],[121.1,22.1],[120.2,22.5]],
    // Hainan
    [[108.7,19.2],[110.8,20.0],[110.2,18.2],[108.7,19.2]],
    // Philippines
    [[120.0,18.4],[122.5,18.3],[124.2,13.2],[126.2,7.2],[122.0,6.8],[120.2,14.5],[120.0,18.4]],
    // Borneo & Java & Sumatra
    [[109,1],[117,6.5],[118.5,1],[115,-3.5],[110,-2.8],[109,1]],
    [[105.5,-6.2],[114.5,-8.3],[114.0,-7.0],[106.0,-5.8],[105.5,-6.2]],
    [[95.3,5.5],[104.5,-1.5],[105.5,-5.8],[102.0,-4.5],[95.3,5.5]],
    // Australia
    [[114,-22],[122,-17],[130,-12],[136,-12],[142,-11],[146,-18],[153,-26],[150,-37],[140,-38],[132,-32],[121,-34],[114,-34],[113,-26],[114,-22]],
    // Europe
    [[-9,37],[-9,43],[-2,43],[3,43],[7,44],[14,41],[18,40],[24,38],[28,41],[26,48],[20,55],[10,55],[5,52],[2,50],[-5,48],[-9,37]],
    // Scandinavia
    [[5,60],[12,66],[22,70],[30,70],[28,60],[18,59],[10,58],[5,60]],
    // UK
    [[-5,50],[1,51],[0,54],[-3,58],[-6,56],[-5,50]],
    // Africa
    [[-17,15],[-6,35],[10,37],[25,32],[33,31],[43,12],[51,12],[40,-10],[33,-26],[20,-35],[12,-18],[9,4],[-8,5],[-17,15]],
    // North America
    [[-166,65],[-140,69],[-110,68],[-80,62],[-62,52],[-66,44],[-74,40.7],[-80,25],[-83,30],[-97,26],[-96,19],[-88,16],[-105,20],[-117,32.5],[-124,41],[-125,49],[-138,59],[-152,60],[-166,65]],
    // South America
    [[-78,9],[-62,10],[-50,0],[-35,-6],[-39,-18],[-48,-26],[-58,-38],[-68,-54],[-74,-46],[-71,-18],[-81,-5],[-78,9]],
  ];

  // Glowing golden city lights on the 3D Night Earth
  const EARTH_CITY_LIGHTS = [
    [121.5, 31.2, 1.5], // Shanghai
    [139.7, 35.7, 1.5], // Tokyo
    [116.4, 39.9, 1.2], // Beijing
    [114.2, 22.3, 1.2], // Hong Kong / Shenzhen
    [113.3, 23.1, 1.0], // Guangzhou
    [121.5, 25.0, 1.0], // Taipei
    [127.0, 37.6, 1.2], // Seoul
    [135.5, 34.7, 1.1], // Osaka
    [130.4, 33.6, 0.8], // Fukuoka
    [141.3, 43.1, 0.8], // Sapporo
    [118.8, 32.1, 0.9], // Nanjing
    [120.2, 30.3, 1.0], // Hangzhou
    [114.3, 30.6, 0.9], // Wuhan
    [104.1, 30.7, 0.9], // Chengdu
    [106.5, 29.6, 0.9], // Chongqing
    [120.4, 36.1, 0.8], // Qingdao
    [121.6, 38.9, 0.8], // Dalian
    [103.8, 1.35, 1.1], // Singapore
    [100.5, 13.8, 0.9], // Bangkok
    [121.0, 14.6, 0.9], // Manila
    [151.2, -33.9, 1.0],// Sydney
    [-74.0, 40.7, 1.3], // NYC
    [-118.2, 34.1, 1.1],// LA
    [-0.1, 51.5, 1.2],  // London
    [2.35, 48.9, 1.1],  // Paris
    [55.3, 25.2, 1.0],  // Dubai
  ];

  function detectInitialLang() {
    try {
      const sp = new URLSearchParams(window.location.search);
      const q = (sp.get('lang') || '').toLowerCase();
      if (q === 'en' || q === 'zh') {
        localStorage.setItem(STORAGE_KEY, q);
        return q;
      }
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved === 'en' || saved === 'zh') return saved;
    } catch (_) {}
    return 'zh';
  }

  function formatCityClock(utcOffsetHours) {
    const now = new Date();
    const utcMs = now.getTime() + now.getTimezoneOffset() * 60000;
    const cityDate = new Date(utcMs + utcOffsetHours * 3600000);
    return `${String(cityDate.getHours()).padStart(2, '0')}:${String(cityDate.getMinutes()).padStart(2, '0')}`;
  }

  function haversineKm(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const toRad = (d) => (d * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return Math.round(2 * R * Math.asin(Math.min(1, Math.sqrt(a))));
  }

  function fmtCoord(lat, lon) {
    const ns = lat >= 0 ? 'N' : 'S';
    const ew = lon >= 0 ? 'E' : 'W';
    return `${Math.abs(lat).toFixed(2)}°${ns} · ${Math.abs(lon).toFixed(2)}°${ew}`;
  }

  const SVG_SH_ICON = `<svg class="sp-city-ico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 17h12"/><path d="M6.5 17V9.5L8 7v10"/><path d="M10 17V3.2c1.2 1.8 1.5 5 1.5 13.8"/><path d="M13.5 17V6h2.2v11"/><path d="M13.8 8.2h1.6"/></svg>`;
  const SVG_TYO_ICON = `<svg class="sp-city-ico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2.2v2.4"/><path d="M8.6 4.6h2.8"/><path d="M9.1 4.6L6.2 17"/><path d="M10.9 4.6L13.8 17"/><path d="M7.6 10.6h4.8"/><path d="M6.8 13.8h6.4"/><path d="M4.5 17h11"/></svg>`;
  const SVG_OTARU_ICON = `<svg class="sp-city-ico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"><path d="M10 2.6v14.8"/><path d="M3.6 6.3l12.8 7.4"/><path d="M16.4 6.3L3.6 13.7"/><path d="M8 4.4l2 1.6 2-1.6"/><path d="M8 15.6l2-1.6 2 1.6"/></svg>`;
  const SVG_GLOBE_ICON = `<svg class="sp-city-ico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="10" cy="10" r="7.5"/><ellipse cx="10" cy="10" rx="3.4" ry="7.5"/><path d="M2.8 10h14.4"/></svg>`;
  const SVG_PLANE = `<svg class="sp-plane-ico" viewBox="0 0 24 24" fill="currentColor"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>`;

  function cityIcon(id) {
    if (id === 'shanghai') return SVG_SH_ICON;
    if (id === 'tokyo') return SVG_TYO_ICON;
    if (id === 'otaru') return SVG_OTARU_ICON;
    return SVG_GLOBE_ICON;
  }

  function injectStyles() {
    if (document.getElementById('skyline-portal-styles')) return;
    const style = document.createElement('style');
    style.id = 'skyline-portal-styles';
    style.textContent = `
      .sp-dock {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        pointer-events: auto;
        position: relative;
        z-index: 60;
        font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", "Inter", sans-serif;
      }
      .sp-portal-wrap { position: relative; }
      .sp-portal-wrap::after {
        content: "";
        position: absolute;
        left: -12px; right: -12px; top: 100%; height: 14px;
      }
      .sp-capsule {
        position: relative;
        display: inline-flex;
        align-items: center;
        gap: 9px;
        padding: 5px 12px;
        border-radius: 999px;
        border: 1px solid rgba(255, 226, 168, 0.34);
        background: linear-gradient(135deg, rgba(10, 16, 30, 0.84), rgba(20, 26, 46, 0.78));
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        color: #f8fafc;
        cursor: pointer;
        box-shadow: 0 8px 26px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.14);
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s, box-shadow 0.22s;
        overflow: hidden;
        white-space: nowrap;
      }
      .sp-capsule::before {
        content: "";
        position: absolute;
        inset: -1px;
        background: linear-gradient(110deg, transparent 22%, rgba(255, 220, 150, 0.24) 48%, rgba(255, 168, 206, 0.24) 54%, transparent 78%);
        transform: translateX(-120%);
        transition: transform 0.75s ease;
        pointer-events: none;
      }
      .sp-capsule:hover::before { transform: translateX(120%); }
      .sp-capsule:hover {
        transform: translateY(-1px);
        border-color: rgba(253, 224, 150, 0.72);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.56), 0 0 18px rgba(245, 185, 66, 0.22);
      }
      .sp-node { display: inline-flex; align-items: center; gap: 5px; }
      .sp-node.origin { opacity: 0.78; }
      .sp-node.dest { color: #fff; }
      .sp-city-ico { width: 15px; height: 15px; flex-shrink: 0; }
      .sp-node.dest .sp-city-ico { color: #fda4af; }
      .sp-dock[data-city="tokyo"] .sp-node.dest .sp-city-ico { color: #fde68a; }
      .sp-code { font-size: 11.5px; font-weight: 800; letter-spacing: 0.08em; }
      .sp-clock { font-size: 10.5px; font-variant-numeric: tabular-nums; color: #94a3b8; font-weight: 600; }
      .sp-node.dest .sp-clock { color: #cbd5e1; }
      .sp-track { position: relative; width: 44px; height: 14px; display: inline-flex; align-items: center; justify-content: center; }
      .sp-track-line { width: 100%; height: 1.5px; background: repeating-linear-gradient(90deg, rgba(253, 224, 150, 0.55) 0 4px, transparent 4px 8px); border-radius: 2px; }
      .sp-plane-ico {
        position: absolute; width: 13px; height: 13px; color: #fde68a;
        transform: rotate(90deg) translateY(0);
        filter: drop-shadow(0 0 6px rgba(253, 224, 150, 0.7));
        transition: transform 0.36s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .sp-capsule:hover .sp-plane-ico { transform: rotate(90deg) translateY(-10px) scale(1.12); }
      .sp-pulse { width: 6px; height: 6px; border-radius: 50%; background: #fb7185; box-shadow: 0 0 8px #fb7185; animation: spPulse 2s infinite; }
      .sp-dock[data-city="tokyo"] .sp-pulse { background: #f5b942; box-shadow: 0 0 8px #f5b942; }
      @keyframes spPulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.45; transform: scale(0.75); } }

      /* Luxury Hover Boarding Pass Dropdown */
      .sp-pass {
        position: absolute; top: calc(100% + 10px); left: 50%;
        transform: translateX(-50%) translateY(-6px) scale(0.97);
        width: 322px; border-radius: 16px;
        background: linear-gradient(160deg, rgba(10, 16, 30, 0.94), rgba(18, 24, 44, 0.94));
        backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
        border: 1px solid rgba(253, 224, 150, 0.30);
        box-shadow: 0 20px 52px rgba(0, 0, 0, 0.72), 0 0 28px rgba(245, 185, 66, 0.12);
        padding: 13px 14px 12px; color: #f1f5f9;
        opacity: 0; visibility: hidden; pointer-events: none;
        transition: opacity 0.22s ease, transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), visibility 0.22s;
      }
      .sp-portal-wrap:hover .sp-pass,
      .sp-portal-wrap.open .sp-pass {
        opacity: 1; visibility: visible; pointer-events: auto;
        transform: translateX(-50%) translateY(0) scale(1);
      }
      .sp-pass-head {
        display: flex; justify-content: space-between; align-items: center; gap: 8px;
        white-space: nowrap; font-size: 9.5px; letter-spacing: 0.12em;
        color: #f4d28b; text-transform: uppercase; font-weight: 700; margin-bottom: 10px;
      }
      .sp-pass-route {
        display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 8px;
        padding: 9px 10px; border-radius: 11px;
        background: rgba(255, 255, 255, 0.045); border: 1px solid rgba(255, 255, 255, 0.08);
      }
      .sp-pass-apt { display: flex; flex-direction: column; gap: 2px; }
      .sp-pass-apt.right { text-align: right; }
      .sp-pass-iata {
        font-size: 19px; font-weight: 800; letter-spacing: 0.06em; line-height: 1.05;
        background: linear-gradient(180deg, #ffffff, #cbd5e1);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      }
      .sp-pass-apt.right .sp-pass-iata {
        background: linear-gradient(135deg, #fff1f2, #fda4af);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      }
      .sp-dock[data-city="tokyo"] .sp-pass-apt.right .sp-pass-iata {
        background: linear-gradient(135deg, #fffbeb, #fcd34d);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      }
      .sp-pass-city { font-size: 10.5px; color: #94a3b8; }
      .sp-pass-mid { display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 9.5px; color: #cbd5e1; }
      .sp-pass-arc { display: flex; align-items: center; gap: 4px; color: #fde68a; font-weight: 700; }
      .sp-pass-meta {
        display: flex; justify-content: space-between; align-items: center;
        margin: 8px 2px 10px; padding-bottom: 8px;
        border-bottom: 1px dashed rgba(255, 255, 255, 0.14);
        font-size: 10.5px; color: #94a3b8;
      }
      .sp-pass-cta {
        width: 100%; padding: 8px 12px; border-radius: 10px;
        border: 1px solid rgba(255, 224, 150, 0.52);
        background: linear-gradient(135deg, #f97316, #ec4899);
        color: #fff; font-size: 12px; font-weight: 700; cursor: pointer;
        display: flex; align-items: center; justify-content: center; gap: 6px;
        box-shadow: 0 6px 18px rgba(236, 72, 153, 0.34);
        transition: transform 0.18s, filter 0.18s;
      }
      .sp-dock[data-city="tokyo"] .sp-pass-cta {
        background: linear-gradient(135deg, #d97706, #eab308); color: #111827;
        box-shadow: 0 6px 18px rgba(245, 185, 66, 0.34);
      }
      .sp-pass-cta:hover { transform: translateY(-1px); filter: brightness(1.08); }
      .sp-pass-qlbl { font-size: 10px; color: #94a3b8; margin: 9px 0 5px; letter-spacing: 0.04em; }
      .sp-pass-quick { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; }
      .sp-qbtn {
        padding: 6px 4px; border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.12); background: rgba(255, 255, 255, 0.05);
        color: #e2e8f0; font-size: 10.5px; font-weight: 600; cursor: pointer; text-align: center;
        transition: all 0.16s; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .sp-qbtn:hover { background: rgba(253, 224, 150, 0.16); border-color: rgba(253, 224, 150, 0.55); color: #fff; transform: translateY(-1px); }

      /* Multi-City Capsule Count Badge & Segmented Pill Switcher (Replaces ugly square tabs!) */
      .sp-cap-count {
        font-size: 9.5px; font-weight: 800; letter-spacing: 0.04em;
        padding: 2px 6px; border-radius: 999px;
        background: rgba(255, 255, 255, 0.10); color: #fde68a;
        border: 1px solid rgba(253, 224, 150, 0.28);
        margin-left: 2px;
      }
      .sp-pass-dests {
        display: flex; align-items: center; gap: 4px;
        padding: 3px; margin-bottom: 10px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.055);
        border: 1px solid rgba(255, 255, 255, 0.10);
        overflow-x: auto; scrollbar-width: none;
      }
      .sp-pass-dests::-webkit-scrollbar { display: none; }
      .sp-wp-regions {
        display: inline-flex; align-items: center; gap: 4px;
        padding: 2.5px; border-radius: 999px;
        background: rgba(10, 16, 30, 0.65); backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.14);
      }
      .sp-reg-pill {
        border: none; background: transparent; color: #94a3b8;
        font-size: 10.5px; font-weight: 700; padding: 3px 9px;
        border-radius: 999px; cursor: pointer; transition: all 0.18s; white-space: nowrap;
      }
      .sp-reg-pill:hover { color: #f8fafc; }
      .sp-reg-pill.active {
        background: rgba(253, 224, 150, 0.22); color: #fde68a;
        box-shadow: inset 0 0 0 1px rgba(253, 224, 150, 0.48);
      }
      .sp-dest-pill {
        flex: 1; display: inline-flex; align-items: center; justify-content: center; gap: 5px;
        padding: 5px 8px; border-radius: 999px; border: 1px solid transparent;
        background: transparent; color: #94a3b8;
        font-size: 11px; font-weight: 700; cursor: pointer;
        transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1);
        white-space: nowrap;
      }
      .sp-dest-pill .sp-city-ico { width: 13px; height: 13px; opacity: 0.85; }
      .sp-dest-pill small { font-size: 9.5px; opacity: 0.72; font-weight: 600; letter-spacing: 0.04em; }
      .sp-dest-pill:hover { color: #f8fafc; background: rgba(255, 255, 255, 0.07); }
      .sp-dest-pill.active {
        color: #ffffff;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.16), rgba(255, 255, 255, 0.07));
        border-color: var(--dest-accent, rgba(253, 224, 150, 0.75));
        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.22);
      }
      .sp-dest-pill.active .sp-city-ico { color: var(--dest-accent, #fde68a); opacity: 1; }

      /* 16:9 Destination Visual Preview Banner inside Boarding Pass */
      .sp-pass-banner {
        position: relative; width: 100%; height: 108px; border-radius: 12px;
        overflow: hidden; margin-bottom: 9px; cursor: pointer;
        border: 1px solid rgba(255, 255, 255, 0.14);
        background: #0b1222;
      }
      .sp-pass-banner img {
        width: 100%; height: 100%; object-fit: cover; display: block;
        transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.28s ease;
      }
      .sp-pass-banner:hover img { transform: scale(1.06); }
      .sp-pass-banner-scrim {
        position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(6, 10, 20, 0.14) 0%, rgba(6, 10, 20, 0.45) 55%, rgba(6, 10, 20, 0.90) 100%);
        display: flex; flex-direction: column; justify-content: space-between;
        padding: 8px 10px;
      }

      /* Bilingual ZH / EN Segmented Pill */
      .sp-lang {
        display: inline-flex; align-items: center; padding: 3px; border-radius: 999px;
        background: rgba(10, 16, 30, 0.80); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.16); box-shadow: 0 6px 20px rgba(0, 0, 0, 0.38);
      }
      .sp-lang-btn {
        border: none; background: transparent; color: #94a3b8; font-size: 11px; font-weight: 700;
        padding: 4px 9px; border-radius: 999px; cursor: pointer; transition: all 0.18s; letter-spacing: 0.03em;
      }
      .sp-lang-btn:hover { color: #f8fafc; }
      .sp-lang-btn.active {
        background: linear-gradient(135deg, rgba(245, 185, 66, 0.92), rgba(251, 146, 60, 0.92));
        color: #0b1120; box-shadow: 0 2px 10px rgba(245, 185, 66, 0.38);
      }

      /* Intro Screen Top-Right Language Switch */
      .sp-intro-langbar {
        position: absolute; top: 20px; right: 26px; z-index: 68;
        display: flex; align-items: center; gap: 10px;
      }

      /* Fullscreen Hover-to-Preview Crossfade Backdrop inside Intro */
      .sp-intro-bg {
        position: absolute; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;
        opacity: 0; transition: opacity 0.45s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .sp-intro-bg.active { opacity: 1; }
      .sp-intro-bg-img {
        position: absolute; inset: 0; width: 100%; height: 100%;
        object-fit: cover; opacity: 0; transform: scale(1.05);
        transition: opacity 0.45s ease, transform 0.9s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .sp-intro-bg-img.show { opacity: 1; transform: scale(1.0); }
      .sp-intro-bg-vignette {
        position: absolute; inset: 0;
        background:
          radial-gradient(ellipse at 20% 55%, rgba(5, 9, 18, 0.68) 0%, rgba(5, 9, 18, 0.24) 48%, rgba(5, 9, 18, 0.32) 100%),
          linear-gradient(180deg, rgba(5, 9, 18, 0.25) 0%, rgba(5, 9, 18, 0.06) 45%, rgba(5, 9, 18, 0.86) 100%);
      }

      /* Editorial Top-Left Platform Masthead ("漫游计划 · WANDER PLAN") */
      .sp-intro-brand {
        position: absolute;
        top: clamp(22px, 3.2vh, 36px);
        left: clamp(28px, 6.2vw, 96px);
        z-index: 5;
        display: flex; flex-direction: column; align-items: flex-start; gap: 5px;
        pointer-events: none;
        user-select: none;
      }
      @media (min-width: 760px) {
        .sp-intro-brand { padding-left: clamp(62px, 5.8vw, 83px); }
        .sp-intro-brand::before {
          content: ""; position: absolute; inset: 0 auto auto 0;
          width: clamp(50px, 4.8vw, 68px); aspect-ratio: 1;
          background: url("/wander.svg") center / contain no-repeat;
        }
      }
      .sp-intro-brand-cn {
        font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", serif;
        font-size: clamp(28px, 3.0vw, 42px);
        font-weight: 700;
        line-height: 1.08;
        letter-spacing: 0.24em;
        background: linear-gradient(180deg, #ffffff 0%, #fff6df 60%, #f4d28b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 4px 18px rgba(0, 0, 0, 0.62));
      }
      .sp-intro-brand-en {
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 0.36em;
        color: rgba(244, 210, 139, 0.92);
        text-transform: uppercase;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.78);
      }
      .sp-intro-brand-line {
        width: 64px; height: 1.5px; margin-top: 3px;
        background: linear-gradient(90deg, rgba(246, 206, 108, 0.92), rgba(255, 255, 255, 0));
      }

      /* Hide redundant per-city intro CTA buttons (users click the bottom Cinema City Poster cards directly!) */
      #intro-overlay .intro-actions,
      #intro-overlay .intro-line,
      #intro .intro-btns,
      #intro #btn-start,
      #intro .intro-foot {
        display: none !important;
      }

      /* Bottom Horizontal Cinema City Preview Filmstrip Dock (Replaces old right-side box!) */
      .sp-world-panel {
        position: absolute;
        left: clamp(24px, 5.5vw, 88px);
        right: clamp(24px, 4vw, 64px);
        bottom: 42px;
        z-index: 66;
        display: flex; flex-direction: column; gap: 9px;
        pointer-events: auto;
        font-family: "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      }
      .sp-wp-head {
        display: flex; align-items: center; justify-content: space-between; gap: 12px;
      }
      .sp-wp-title {
        font-size: 11px; font-weight: 800; letter-spacing: 0.20em;
        color: #f4d28b; text-transform: uppercase;
        display: flex; align-items: center; gap: 8px;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.75);
      }
      .sp-wp-preview-pill {
        font-size: 11px; font-weight: 600; color: #e2e8f0;
        padding: 3px 11px; border-radius: 999px;
        background: rgba(10, 16, 30, 0.68); backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.16);
        transition: all 0.22s ease;
      }
      .sp-wp-preview-pill.previewing {
        color: #fff; border-color: rgba(253, 224, 150, 0.65);
        background: rgba(14, 22, 42, 0.86);
      }
      .sp-wp-list {
        display: flex; align-items: stretch; gap: 11px;
        overflow-x: auto; padding: 6px 2px 2px;
        scrollbar-width: none;
      }
      .sp-wp-list::-webkit-scrollbar { display: none; }

      /* Cinema 16:9 Live City Poster Card */
      .sp-wp-card {
        position: relative;
        flex: 0 0 218px;
        height: 98px;
        border-radius: 14px;
        border: 1.5px solid rgba(255, 255, 255, 0.18);
        background: rgba(10, 16, 30, 0.78);
        color: #f8fafc;
        text-align: left;
        overflow: hidden;
        cursor: pointer;
        padding: 0;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.50);
        transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s, box-shadow 0.26s;
      }
      .sp-wp-card.current {
        border-color: rgba(253, 224, 150, 0.78);
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55), 0 0 18px rgba(245, 185, 66, 0.24);
      }
      .sp-wp-card:hover {
        transform: translateY(-5px) scale(1.025);
        border-color: var(--card-accent, #fde68a);
        box-shadow: 0 18px 36px rgba(0, 0, 0, 0.68), 0 0 22px rgba(253, 224, 150, 0.26);
      }
      .sp-wp-thumb {
        position: absolute; inset: 0; width: 100%; height: 100%;
        object-fit: cover; transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .sp-wp-card:hover .sp-wp-thumb { transform: scale(1.08); }
      .sp-wp-scrim {
        position: relative; z-index: 1; height: 100%;
        display: flex; flex-direction: column; justify-content: space-between;
        padding: 8px 10px;
        background: linear-gradient(180deg, rgba(6, 10, 20, 0.42) 0%, rgba(6, 10, 20, 0.16) 44%, rgba(6, 10, 20, 0.88) 100%);
      }
      .sp-wp-row1 { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
      .sp-wp-pill {
        font-size: 9.5px; font-weight: 800; padding: 2px 7px; border-radius: 999px;
        letter-spacing: 0.04em; white-space: nowrap; backdrop-filter: blur(8px);
      }
      .sp-wp-pill.cur { background: rgba(245, 185, 66, 0.88); color: #0b1120; }
      .sp-wp-pill.fly { background: rgba(10, 16, 30, 0.72); color: #fff; border: 1px solid var(--card-accent, rgba(255,255,255,0.4)); }
      .sp-wp-card:hover .sp-wp-pill.fly { background: var(--card-accent, #f5b942); color: #0b1120; border-color: transparent; }
      .sp-wp-clk {
        font-size: 10px; font-weight: 700; color: rgba(241, 245, 249, 0.90);
        font-variant-numeric: tabular-nums;
        text-shadow: 0 1px 6px rgba(0, 0, 0, 0.8);
      }
      .sp-wp-name {
        display: flex; align-items: center; gap: 5px;
        font-size: 13.5px; font-weight: 700; letter-spacing: 0.03em; color: #fff;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.8);
      }
      .sp-wp-meta {
        display: flex; align-items: center; justify-content: space-between;
        font-size: 10px; color: rgba(226, 232, 240, 0.84); font-variant-numeric: tabular-nums;
        margin-top: 2px;
      }
      .sp-wp-meta b { color: var(--card-accent, #fde68a); font-weight: 700; }

      /* Compact Coming-Soon Slot */
      .sp-wp-card.locked {
        flex: 0 0 132px;
        cursor: default;
        opacity: 0.56;
        border-style: dashed;
        border-color: rgba(255, 255, 255, 0.18);
        background: rgba(10, 16, 30, 0.52);
        backdrop-filter: blur(12px);
      }
      .sp-wp-card.locked:hover { transform: none; box-shadow: 0 12px 28px rgba(0, 0, 0, 0.50); border-color: rgba(255, 255, 255, 0.24); }
      .sp-wp-pill.soon { background: rgba(148, 163, 184, 0.18); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.28); }

      /* Fullscreen 3D Earth Great-Circle Flight Simulator Overlay */
      #skyline-warp {
        position: fixed; inset: 0; z-index: 9999;
        display: flex; flex-direction: column; align-items: center; justify-content: space-between;
        padding: 26px 24px 28px;
        background: radial-gradient(ellipse at 50% 48%, #09142b 0%, #030712 72%, #01030a 100%);
        color: #f8fafc;
        opacity: 0; visibility: hidden; pointer-events: none;
        transition: opacity 0.42s ease, visibility 0.42s ease;
        font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
        overflow: hidden;
      }
      #skyline-warp.active { opacity: 1; visibility: visible; pointer-events: auto; }
      #sp-earth-canvas {
        position: absolute; inset: 0; width: 100%; height: 100%;
        pointer-events: none;
      }
      .sp-warp-top {
        position: relative; z-index: 2; text-align: center;
        display: flex; flex-direction: column; align-items: center; gap: 6px;
      }
      .sp-warp-eyebrow {
        font-size: 11px; letter-spacing: 0.32em; color: #f4d28b;
        text-transform: uppercase; font-weight: 700;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.7);
      }
      .sp-warp-route-hd {
        display: inline-flex; align-items: center; gap: 16px;
        padding: 7px 20px; border-radius: 999px;
        background: rgba(8, 14, 28, 0.68); backdrop-filter: blur(12px);
        border: 1px solid rgba(253, 224, 150, 0.28);
      }
      .sp-warp-iata { font-size: 20px; font-weight: 800; letter-spacing: 0.08em; }
      .sp-warp-city { font-size: 12px; color: #cbd5e1; margin-left: 4px; font-weight: 500; }
      .sp-warp-arrow { color: #fde68a; font-size: 15px; }

      .sp-warp-bottom {
        position: relative; z-index: 2;
        display: flex; flex-direction: column; align-items: center; gap: 10px;
      }
      .sp-warp-phase {
        font-size: 12px; letter-spacing: 0.16em; color: #bae6fd; font-weight: 600;
        text-transform: uppercase; text-shadow: 0 2px 10px rgba(0, 0, 0, 0.8);
      }
      .sp-warp-stats {
        display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 16px;
        font-size: 12.5px; color: #cbd5e1; font-variant-numeric: tabular-nums;
        padding: 9px 20px; border-radius: 999px;
        background: rgba(8, 14, 28, 0.76); backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.16);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.55);
      }
      .sp-warp-stats b { color: #fde68a; font-weight: 700; }
      .sp-warp-skip {
        position: absolute; top: 22px; right: 24px; z-index: 3;
        padding: 6px 14px; border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.22);
        background: rgba(10, 16, 30, 0.65); color: #cbd5e1;
        font-size: 11.5px; font-weight: 600; cursor: pointer; transition: all 0.18s;
      }
      .sp-warp-skip:hover { border-color: #fde68a; color: #fff; background: rgba(245, 185, 66, 0.2); }

      /* Cloud-Break Arrival Veil */
      #skyline-arrive {
        position: fixed; inset: 0; z-index: 9998;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        background: radial-gradient(ellipse at 50% 45%, rgba(16, 26, 52, 0.86), rgba(4, 7, 16, 0.96));
        color: #fff; opacity: 1; pointer-events: none;
        transition: opacity 0.65s ease;
        font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      }
      #skyline-arrive.gone { opacity: 0; }
      .sp-arrive-tag { font-size: 11px; letter-spacing: 0.32em; color: #f4d28b; margin-bottom: 8px; }
      .sp-arrive-title { font-size: clamp(24px, 3.8vw, 40px); font-weight: 800; letter-spacing: 0.10em; }

      @media (max-width: 1024px) {
        .sp-wp-card { flex: 0 0 188px; height: 88px; }
      }
      @media (max-width: 960px) {
        .sp-clock { display: none; }
        .sp-track { width: 28px; }
        .sp-capsule { padding: 5px 9px; gap: 6px; }
        .sp-pass { width: 296px; left: auto; right: 0; transform: translateY(-6px) scale(0.97); }
        .sp-portal-wrap:hover .sp-pass,
        .sp-portal-wrap.open .sp-pass { transform: translateY(0) scale(1); }
      }
      @media (max-width: 820px) {
        .sp-world-panel { left: 14px; right: 14px; bottom: 26px; }
        .sp-wp-card { flex: 0 0 166px; height: 82px; }
        .sp-wp-card.locked { display: none; }
        .sp-intro-langbar { top: 10px; right: 12px; }
      }

      /* Luxury Floating Single-Track Saxophone Music Player & Copyright Popover */
      .sp-music {
        position: fixed;
        bottom: 16px;
        z-index: 42;
        width: 298px;
        border-radius: 16px;
        background: linear-gradient(155deg, rgba(12, 18, 34, 0.86), rgba(18, 24, 44, 0.88));
        backdrop-filter: blur(20px) saturate(145%);
        -webkit-backdrop-filter: blur(20px) saturate(145%);
        border: 1px solid rgba(246, 206, 108, 0.28);
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.56), inset 0 1px 0 rgba(255, 255, 255, 0.14);
        padding: 10px 12px 10px;
        color: #f8fafc;
        font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
        transition: width 0.22s ease, opacity 0.35s ease, transform 0.22s ease;
        pointer-events: auto;
      }
      .sp-music.pos-right { right: 16px; }
      .sp-music.pos-left  { left: 16px; }
      body.clean-ui .sp-music,
      body.intro-mode .sp-music { opacity: 0 !important; pointer-events: none !important; }
      .sp-music.collapsed {
        width: auto;
        padding: 6px 12px;
        border-radius: 999px;
      }
      .sp-music.collapsed .sp-m-body { display: none; }
      .sp-music.collapsed .sp-m-head { margin-bottom: 0; }
      .sp-m-head {
        display: flex; align-items: center; justify-content: space-between; gap: 8px;
        margin-bottom: 8px;
      }
      .sp-m-info {
        display: flex; align-items: center; gap: 8px; min-width: 0; flex: 1;
        cursor: pointer;
      }
      .sp-m-eq {
        width: 26px; height: 26px; border-radius: 50%; flex-shrink: 0;
        background: linear-gradient(135deg, rgba(245, 185, 66, 0.22), rgba(251, 146, 60, 0.18));
        border: 1px solid rgba(246, 206, 108, 0.48);
        display: flex; align-items: center; justify-content: center; gap: 2px;
      }
      .sp-m-bar {
        width: 2.5px; height: 6px; border-radius: 2px; background: #fde68a;
        transition: height 0.2s;
      }
      .sp-music.playing .sp-m-bar:nth-child(1) { animation: spEq 0.72s ease-in-out infinite alternate; }
      .sp-music.playing .sp-m-bar:nth-child(2) { animation: spEq 0.56s ease-in-out 0.15s infinite alternate; }
      .sp-music.playing .sp-m-bar:nth-child(3) { animation: spEq 0.84s ease-in-out 0.30s infinite alternate; }
      @keyframes spEq { 0% { height: 4px; } 100% { height: 14px; } }
      .sp-m-txt { min-width: 0; flex: 1; }
      .sp-m-title {
        font-size: 12px; font-weight: 700; color: #fff7e6;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .sp-m-info:hover .sp-m-title { color: #fde68a; }
      .sp-m-artist {
        font-size: 10px; color: #94a3b8;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .sp-m-head-btns { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }
      .sp-m-mini {
        border: 1px solid rgba(255, 255, 255, 0.15);
        background: rgba(255, 255, 255, 0.06);
        color: #cbd5e1; border-radius: 999px;
        font-size: 10px; font-weight: 600; padding: 3px 7px;
        cursor: pointer; transition: all 0.16s;
      }
      .sp-m-mini:hover, .sp-m-mini.active {
        border-color: rgba(253, 224, 150, 0.65);
        background: rgba(245, 185, 66, 0.18);
        color: #fde68a;
      }
      .sp-m-prog-row {
        display: flex; align-items: center; gap: 7px; margin-bottom: 8px;
      }
      .sp-m-time {
        font-size: 10px; color: #94a3b8; font-variant-numeric: tabular-nums;
        min-width: 31px;
      }
      .sp-m-bar-wrap {
        flex: 1; height: 14px; display: flex; align-items: center; cursor: pointer;
      }
      .sp-m-track {
        width: 100%; height: 4px; border-radius: 999px;
        background: rgba(255, 255, 255, 0.14); overflow: hidden; position: relative;
      }
      .sp-m-fill {
        width: 0%; height: 100%; border-radius: 999px;
        background: linear-gradient(90deg, #f5b942, #fb923c, #fda4af);
      }
      .sp-m-ctrls {
        display: flex; align-items: center; justify-content: space-between; gap: 6px;
      }
      .sp-m-btns { display: flex; align-items: center; gap: 5px; }
      .sp-m-btn {
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: rgba(255, 255, 255, 0.06);
        color: #e2e8f0; border-radius: 9px;
        padding: 5px 9px; font-size: 11px; font-weight: 600;
        cursor: pointer; transition: all 0.16s;
        display: inline-flex; align-items: center; gap: 4px; white-space: nowrap;
      }
      .sp-m-btn:hover { border-color: rgba(253, 224, 150, 0.58); color: #fff; background: rgba(255, 255, 255, 0.12); }
      .sp-m-btn.primary {
        background: linear-gradient(135deg, #f59e0b, #ea580c);
        border-color: rgba(253, 224, 150, 0.72);
        color: #fff; box-shadow: 0 3px 12px rgba(245, 158, 11, 0.34);
      }
      .sp-m-btn.primary:hover { filter: brightness(1.08); }
      .sp-m-btn.loop-on {
        background: rgba(245, 185, 66, 0.20);
        border-color: rgba(253, 224, 150, 0.65);
        color: #fde68a;
      }
      .sp-m-vol-wrap {
        display: flex; align-items: center; gap: 4px; color: #94a3b8; font-size: 11px;
      }
      .sp-m-vol {
        width: 54px; accent-color: #f5b942; cursor: pointer; height: 3px;
      }

      /* Copyright Attribution Glass Popover */
      .sp-m-copy {
        display: none;
        position: absolute;
        bottom: calc(100% + 10px);
        left: 0; right: 0;
        padding: 12px 13px;
        border-radius: 14px;
        background: linear-gradient(160deg, rgba(10, 16, 32, 0.96), rgba(18, 24, 44, 0.96));
        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(253, 224, 150, 0.42);
        box-shadow: 0 18px 42px rgba(0, 0, 0, 0.76);
        color: #e2e8f0; font-size: 11px; line-height: 1.55;
      }
      .sp-m-copy.open {
        display: block;
        opacity: 1;
      }
      .sp-m-copy-hd {
        display: flex; align-items: center; justify-content: space-between;
        color: #fde68a; font-weight: 700; font-size: 11.5px; margin-bottom: 6px;
      }
      .sp-m-copy-close {
        border: none; background: transparent; color: #94a3b8; cursor: pointer;
        font-size: 13px; padding: 0 3px;
      }
      .sp-m-copy-close:hover { color: #fff; }
      .sp-m-copy-meta {
        padding: 6px 8px; border-radius: 8px; margin-bottom: 7px;
        background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.08);
        font-size: 10.5px; color: #cbd5e1;
      }
      .sp-m-copy-meta b { color: #fff7e6; }
      @media (max-width: 768px) {
        .sp-music { bottom: 64px; width: 274px; }
        .sp-music.pos-right, .sp-music.pos-left { right: 12px; left: auto; }
      }
    `;
    document.head.appendChild(style);
  }

  // ============================================================================
  // 3D SPHERICAL EARTH GREAT-CIRCLE FLIGHT ENGINE (60 FPS Pure Canvas 3D Projection)
  // ============================================================================
  function latLonToVec3(latDeg, lonDeg) {
    const phi = (latDeg * Math.PI) / 180;
    const lam = (lonDeg * Math.PI) / 180;
    return [
      Math.cos(phi) * Math.sin(lam),
      Math.sin(phi),
      Math.cos(phi) * Math.cos(lam),
    ];
  }
  function vec3ToLatLon(v) {
    const r = Math.hypot(v[0], v[1], v[2]) || 1;
    const lat = (Math.asin(Math.max(-1, Math.min(1, v[1] / r))) * 180) / Math.PI;
    const lon = (Math.atan2(v[0] / r, v[2] / r) * 180) / Math.PI;
    return [lat, lon];
  }
  function slerpVec3(a, b, t) {
    const dot = Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]));
    const om = Math.acos(dot);
    if (om < 0.0001) return a.slice();
    const s = Math.sin(om);
    const w0 = Math.sin((1 - t) * om) / s;
    const w1 = Math.sin(t * om) / s;
    return [a[0] * w0 + b[0] * w1, a[1] * w0 + b[1] * w1, a[2] * w0 + b[2] * w1];
  }
  function rotateGlobePoint(v, centerLonDeg, centerLatDeg) {
    const yaw = -(centerLonDeg * Math.PI) / 180;
    const pitch = (centerLatDeg * Math.PI) / 180;
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const x1 = v[0] * cy + v[2] * sy;
    const y1 = v[1];
    const z1 = -v[0] * sy + v[2] * cy;
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    const x2 = x1;
    const y2 = y1 * cp - z1 * sp;
    const z2 = y1 * sp + z1 * cp;
    return [x2, y2, z2];
  }

  function runEarthFlightSimulation(canvas, originCity, destCity, uiRefs, lang, onDone) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = window.innerWidth, h = window.innerHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const cx = w * 0.5, cy = h * 0.50;
    const baseR = Math.min(w, h) * 0.34;
    const vOrig = latLonToVec3(originCity.lat, originCity.lon);
    const vDest = latLonToVec3(destCity.lat, destCity.lon);
    const totalKm = haversineKm(originCity.lat, originCity.lon, destCity.lat, destCity.lon);

    // Precompute deterministic starfield
    const stars = [];
    for (let i = 0; i < 150; i++) {
      const s1 = Math.sin(i * 127.1) * 43758.5453;
      const s2 = Math.sin(i * 311.7) * 43758.5453;
      const s3 = Math.sin(i * 74.7) * 43758.5453;
      stars.push({
        x: (s1 - Math.floor(s1)) * w,
        y: (s2 - Math.floor(s2)) * h,
        r: 0.6 + (s3 - Math.floor(s3)) * 1.4,
        tw: (i % 17) * 0.6,
      });
    }

    // Precompute 3D land polygon vectors
    const landVecs = LAND_POLYS.map((poly) => poly.map(([lon, lat]) => latLonToVec3(lat, lon)));
    const lightVecs = EARTH_CITY_LIGHTS.map(([lon, lat, sz]) => ({ v: latLonToVec3(lat, lon), sz }));

    const TOTAL_MS = 2250;
    const startTs = performance.now();
    let stopped = false;
    const finishGuard = setTimeout(() => {
      if (!stopped) { stopped = true; onDone(); }
    }, TOTAL_MS + 350);

    function project(v3, cLon, cLat, R, altScale = 1.0) {
      const r = rotateGlobePoint([v3[0] * altScale, v3[1] * altScale, v3[2] * altScale], cLon, cLat);
      return { x: cx + r[0] * R, y: cy - r[1] * R, z: r[2] };
    }

    function drawFrame(now) {
      if (stopped) return;
      const rawT = Math.min(1, (now - startTs) / TOTAL_MS);

      // Smooth 3-Phase Flight Envelope:
      // 0.00 -> 0.16: Takeoff orbital pullback over Origin
      // 0.16 -> 0.84: Great-Circle flight across Earth's curvature
      // 0.84 -> 1.00: Dive straight into Destination city beacon!
      let flightT = 0;
      let zoom = 1.0;
      let phaseTxt = '';
      if (rawT < 0.16) {
        const k = rawT / 0.16;
        const e = 1 - Math.pow(1 - k, 3);
        flightT = 0;
        zoom = 1.88 - 0.56 * e;
        phaseTxt = lang === 'en'
          ? `DEPARTING ${originCity.iata} · CLIMBING TO ORBITAL VIEW`
          : `正在从 ${originCity.zh.name} 起飞 · 拉升至高空航线`;
      } else if (rawT < 0.84) {
        const k = (rawT - 0.16) / 0.68;
        flightT = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        zoom = 1.32 - Math.sin(k * Math.PI) * 0.18;
        phaseTxt = lang === 'en'
          ? 'CRUISING GREAT-CIRCLE ROUTE · FL370 · 11,200 M'
          : '正在沿地球大圆航线巡航 · FL370 · 高度 11,200 米';
      } else {
        const k = (rawT - 0.84) / 0.16;
        const e = k * k * k;
        flightT = 1;
        zoom = 1.32 + 1.45 * e;
        phaseTxt = lang === 'en'
          ? `DESCENDING INTO ${destCity.iata} · PREPARING TOUCHDOWN`
          : `正在穿云降落 ${destCity.zh.name} · 准备切入实景`;
      }

      const curVec = slerpVec3(vOrig, vDest, flightT);
      const [curLat, curLon] = vec3ToLatLon(curVec);
      // Center globe slightly south of current aircraft so East Asia / ocean arc fills frame majestically
      const viewLat = curLat - 3.5;
      const viewLon = curLon;
      const R = baseR * zoom;

      // Update live aviation HUD telemetry
      const distNow = Math.round(flightT * totalKm);
      const altMeters = Math.round(Math.sin(Math.min(1, Math.max(0, flightT)) * Math.PI) * 11200);
      if (uiRefs.phaseEl) uiRefs.phaseEl.textContent = phaseTxt;
      if (uiRefs.kmEl) uiRefs.kmEl.textContent = distNow.toLocaleString('en-US');
      if (uiRefs.altEl) uiRefs.altEl.textContent = `${altMeters.toLocaleString('en-US')} m`;
      if (uiRefs.gpsEl) uiRefs.gpsEl.textContent = fmtCoord(curLat, curLon);

      ctx.clearRect(0, 0, w, h);

      // 1. Deep-Space Starfield
      for (let i = 0; i < stars.length; i++) {
        const s = stars[i];
        const a = 0.25 + 0.55 * (0.5 + 0.5 * Math.sin(now * 0.0025 + s.tw));
        ctx.fillStyle = `rgba(210, 232, 255, ${a.toFixed(2)})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
      }

      // 2. Outer Atmospheric Fresnel Rim Halo
      const halo = ctx.createRadialGradient(cx, cy, R * 0.94, cx, cy, R * 1.18);
      halo.addColorStop(0.0, 'rgba(56, 189, 248, 0.34)');
      halo.addColorStop(0.45, 'rgba(59, 130, 246, 0.14)');
      halo.addColorStop(1.0, 'rgba(5, 10, 24, 0.0)');
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, R * 1.18, 0, Math.PI * 2);
      ctx.fill();

      // 3. Clip to 3D Earth Sphere & Paint Night Ocean Shading
      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.clip();

      const oceanGrad = ctx.createRadialGradient(cx - R * 0.28, cy - R * 0.26, R * 0.08, cx, cy, R);
      oceanGrad.addColorStop(0.0, '#12315c');
      oceanGrad.addColorStop(0.55, '#091b38');
      oceanGrad.addColorStop(1.0, '#030a18');
      ctx.fillStyle = oceanGrad;
      ctx.fillRect(cx - R, cy - R, R * 2, R * 2);

      // 4. Spherical Lat/Lon Graticule Lines
      ctx.strokeStyle = 'rgba(125, 211, 252, 0.10)';
      ctx.lineWidth = 0.85;
      for (let lat = -60; lat <= 60; lat += 15) {
        ctx.beginPath();
        let started = false;
        for (let lon = -180; lon <= 180; lon += 6) {
          const p = project(latLonToVec3(lat, lon), viewLon, viewLat, R);
          if (p.z > 0) {
            if (!started) { ctx.moveTo(p.x, p.y); started = true; } else ctx.lineTo(p.x, p.y);
          } else {
            started = false;
          }
        }
        ctx.stroke();
      }
      for (let lon = -180; lon < 180; lon += 15) {
        ctx.beginPath();
        let started = false;
        for (let lat = -84; lat <= 84; lat += 6) {
          const p = project(latLonToVec3(lat, lon), viewLon, viewLat, R);
          if (p.z > 0) {
            if (!started) { ctx.moveTo(p.x, p.y); started = true; } else ctx.lineTo(p.x, p.y);
          } else {
            started = false;
          }
        }
        ctx.stroke();
      }

      // 5. Real Continental Landmasses (Night Slate + Luminous Coastal Rim)
      ctx.fillStyle = 'rgba(24, 52, 82, 0.88)';
      ctx.strokeStyle = 'rgba(125, 211, 252, 0.48)';
      ctx.lineWidth = 1.1;
      for (let pIdx = 0; pIdx < landVecs.length; pIdx++) {
        const poly = landVecs[pIdx];
        ctx.beginPath();
        let visCount = 0;
        for (let i = 0; i < poly.length; i++) {
          const pt = project(poly[i], viewLon, viewLat, R);
          if (pt.z > -0.08) visCount++;
          if (i === 0) ctx.moveTo(pt.x, pt.y);
          else ctx.lineTo(pt.x, pt.y);
        }
        if (visCount >= 2) {
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        }
      }

      // 6. Golden Night City Lights Cluster across Earth
      for (let i = 0; i < lightVecs.length; i++) {
        const pt = project(lightVecs[i].v, viewLon, viewLat, R);
        if (pt.z > 0.05) {
          const gr = 3.2 * lightVecs[i].sz * Math.min(1.4, zoom * 0.75);
          const g = ctx.createRadialGradient(pt.x, pt.y, 0, pt.x, pt.y, gr * 2.2);
          g.addColorStop(0, 'rgba(255, 232, 165, 0.95)');
          g.addColorStop(0.45, 'rgba(251, 191, 36, 0.42)');
          g.addColorStop(1, 'rgba(251, 191, 36, 0)');
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, gr * 2.2, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // Subtle inner limb shading for true 3D spherical volume
      const rimShade = ctx.createRadialGradient(cx - R * 0.2, cy - R * 0.2, R * 0.55, cx, cy, R);
      rimShade.addColorStop(0, 'rgba(0,0,0,0)');
      rimShade.addColorStop(0.84, 'rgba(4, 10, 26, 0.28)');
      rimShade.addColorStop(1.0, 'rgba(56, 189, 248, 0.32)');
      ctx.fillStyle = rimShade;
      ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
      ctx.restore();

      // 7. Ground-Track Shadow Arc & Elevated 3D Great-Circle Flight Arc!
      const STEPS = 56;
      // Ground shadow dotted route
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.20)';
      ctx.lineWidth = 1.2;
      ctx.setLineDash([4, 5]);
      ctx.beginPath();
      for (let i = 0; i <= STEPS; i++) {
        const s = i / STEPS;
        const p = project(slerpVec3(vOrig, vDest, s), viewLon, viewLat, R, 1.002);
        if (i === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      }
      ctx.stroke();
      ctx.restore();

      // Full faint planned elevated arc
      ctx.save();
      ctx.strokeStyle = 'rgba(253, 224, 150, 0.26)';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      for (let i = 0; i <= STEPS; i++) {
        const s = i / STEPS;
        const alt = 1.0 + Math.sin(s * Math.PI) * 0.13;
        const p = project(slerpVec3(vOrig, vDest, s), viewLon, viewLat, R, alt);
        if (i === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      }
      ctx.stroke();

      // Glowing Traveled Golden-to-Sakura Contrail Arc up to aircraft position!
      const pStart = project(vOrig, viewLon, viewLat, R, 1.0);
      const pEnd = project(vDest, viewLon, viewLat, R, 1.0);
      const arcGrad = ctx.createLinearGradient(pStart.x, pStart.y, pEnd.x, pEnd.y);
      arcGrad.addColorStop(0.0, '#fde68a');
      arcGrad.addColorStop(0.55, '#fb923c');
      arcGrad.addColorStop(1.0, '#f472b6');

      ctx.strokeStyle = arcGrad;
      ctx.lineWidth = 3.2;
      ctx.shadowColor = 'rgba(251, 146, 60, 0.85)';
      ctx.shadowBlur = 12;
      ctx.beginPath();
      const maxI = Math.max(1, Math.floor(flightT * STEPS));
      for (let i = 0; i <= maxI; i++) {
        const s = Math.min(flightT, i / STEPS);
        const alt = 1.0 + Math.sin(s * Math.PI) * 0.13;
        const p = project(slerpVec3(vOrig, vDest, s), viewLon, viewLat, R, alt);
        if (i === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      }
      const curAlt = 1.0 + Math.sin(flightT * Math.PI) * 0.13;
      const pPlane = project(curVec, viewLon, viewLat, R, curAlt);
      ctx.lineTo(pPlane.x, pPlane.y);
      ctx.stroke();
      ctx.restore();

      // 8. Origin & Destination Pulsing City Beacons + Crisp Floating Labels
      const drawBeacon = (pt, code, col, isDest) => {
        if (pt.z <= 0) return;
        const pulseR = 6 + ((now * 0.015) % 14);
        ctx.strokeStyle = col;
        ctx.globalAlpha = Math.max(0, 1 - (pulseR - 6) / 14) * 0.85;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pulseR, 0, Math.PI * 2);
        ctx.stroke();
        ctx.globalAlpha = 1;
        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, isDest ? 4.8 : 4.0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#ffffff';
        ctx.font = '700 11px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
        ctx.fillText(code, pt.x + 9, pt.y + 4);
      };
      drawBeacon(pStart, originCity.iata, originCity.accent, false);
      drawBeacon(pEnd, destCity.iata, destCity.accent, true);

      // 9. Illuminated Jet Icon Flying Along Tangent of the 3D Great-Circle Arc!
      const aheadT = Math.min(1, flightT + 0.02);
      const backT = Math.max(0, flightT - 0.02);
      const pAhead = project(slerpVec3(vOrig, vDest, aheadT), viewLon, viewLat, R, 1.0 + Math.sin(aheadT * Math.PI) * 0.13);
      const pBack = project(slerpVec3(vOrig, vDest, backT), viewLon, viewLat, R, 1.0 + Math.sin(backT * Math.PI) * 0.13);
      const headingAng = Math.atan2(pAhead.y - pBack.y, pAhead.x - pBack.x);

      ctx.save();
      ctx.translate(pPlane.x, pPlane.y);
      ctx.rotate(headingAng);
      ctx.shadowColor = 'rgba(255, 224, 150, 0.95)';
      ctx.shadowBlur = 14;
      // Crisp sleek airliner silhouette pointing +X
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.moveTo(13, 0);
      ctx.lineTo(3, -2.2);
      ctx.lineTo(-4, -11.5);
      ctx.lineTo(-7, -11.5);
      ctx.lineTo(-3, -2.0);
      ctx.lineTo(-10, -1.6);
      ctx.lineTo(-13, -5.2);
      ctx.lineTo(-15, -5.2);
      ctx.lineTo(-12.5, 0);
      ctx.lineTo(-15, 5.2);
      ctx.lineTo(-13, 5.2);
      ctx.lineTo(-10, 1.6);
      ctx.lineTo(-3, 2.0);
      ctx.lineTo(-7, 11.5);
      ctx.lineTo(-4, 11.5);
      ctx.lineTo(3, 2.2);
      ctx.closePath();
      ctx.fill();
      // Blinking aviation wingtip strobes
      if (Math.sin(now * 0.025) > 0) {
        ctx.fillStyle = '#fb7185';
        ctx.beginPath(); ctx.arc(-5.5, -11.2, 2.1, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#34d399';
        ctx.beginPath(); ctx.arc(-5.5, 11.2, 2.1, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();

      // Cloud-break luminous dive bloom at end of Phase 3
      if (rawT > 0.88) {
        const f = (rawT - 0.88) / 0.12;
        ctx.fillStyle = `rgba(186, 230, 253, ${(f * 0.35).toFixed(3)})`;
        ctx.fillRect(0, 0, w, h);
      }

      if (rawT < 1) {
        requestAnimationFrame(drawFrame);
      } else {
        stopped = true;
        clearTimeout(finishGuard);
        onDone();
      }
    }

    requestAnimationFrame(drawFrame);
    return () => { stopped = true; clearTimeout(finishGuard); };
  }

  function init(opts) {
    injectStyles();
    const cityId = CITIES.some(c => c.id === opts.city && c.available) ? opts.city : 'shanghai';
    const isTokyo = cityId === 'tokyo';
    const origCity = CITIES.find((c) => c.id === cityId) || CITIES[0];
    const destinations = CITIES.filter(c => c.available && c.id !== cityId);
    let defaultDest = destinations[0];
    let lang = detectInitialLang();

    const mountEl = typeof opts.mount === 'string' ? document.querySelector(opts.mount) : opts.mount;
    const introMountEl = typeof opts.introMount === 'string' ? document.querySelector(opts.introMount) : opts.introMount;

    const copy = {
      zh: {
        eyebrow: '漫游计划 · 跨城直飞',
        flightNo: isTokyo ? '航班 WP-802' : '航班 WP-801',
        duration: '2h 45m',
        tzDiff: isTokyo ? '时差 -1h (CST)' : '时差 +1h (JST)',
        syncHint: '3D 地球航线模拟 · 自动同步昼夜',
        cta: isTokyo ? '✈ 模拟飞往上海陆家嘴 · 同步昼夜' : '✈ 模拟飞往东京港区 · 同步昼夜',
        quickLbl: '快捷直达热门机位',
        worldTitle: '🌍 漫游计划 · 全球 3D 实景',
        worldCount: '3 城已通航',
        worldFoot: '点击目的地 · 体验 3D 地球大圆航线飞行直达',
        curTag: '当前所在',
        flyTag: '✈ 模拟飞行',
        warpEyebrow: '漫游计划 · 3D 地球大圆航线飞行模拟',
        skipBtn: '跳过飞行 ⏭',
        arriveTag: 'WANDER PLAN · 正在穿云降落',
        arriveTitle: isTokyo ? '东京 · 港区实景' : '上海 · 陆家嘴天际线',
        quick: isTokyo
          ? [
              { label: '🔭 546m 118F', params: { mode: '118f' } },
              { label: '🌃 璀璨夜景', params: { tod: 'night' } },
              { label: '🌇 浦江日落', params: { tod: 'sunset' } },
            ]
          : [
              { label: '🌸 四月樱花季', params: { preset: 'sakura_zojoji', sakura: '1', tod: 'day' } },
              { label: '🌅 落日富士山', params: { preset: 'fuji_sunset', tod: 'sunset' } },
              { label: '🌴 夏日晴空', params: { preset: 'fuji', tod: 'summer' } },
            ],
      },
      en: {
        eyebrow: 'WANDER PLAN · EXPRESS',
        flightNo: isTokyo ? 'WP-802' : 'WP-801',
        duration: '2h 45m',
        tzDiff: isTokyo ? '-1h (UTC+8)' : '+1h (UTC+9)',
        syncHint: '3D Earth flight · Syncs sky & lang',
        cta: isTokyo ? '✈ Fly to Shanghai Lujiazui · 3D Globe' : '✈ Fly to Tokyo Minato · 3D Globe',
        quickLbl: 'DIRECT EXPRESS PRESETS',
        worldTitle: '🌍 WANDER PLAN · 3D DESTINATIONS',
        worldCount: '3 CITIES LIVE',
        worldFoot: 'Click a destination for 3D Earth Great-Circle flight',
        curTag: 'HERE',
        flyTag: '✈ FLY NOW',
        warpEyebrow: 'WANDER PLAN · 3D EARTH GREAT-CIRCLE FLIGHT',
        skipBtn: 'Skip ⏭',
        arriveTag: 'WANDER PLAN · CLOUD BREAK',
        arriveTitle: isTokyo ? 'TOKYO · MINATO SKYLINE' : 'SHANGHAI · LUJIAZUI',
        quick: isTokyo
          ? [
              { label: '🔭 546m 118F', params: { mode: '118f' } },
              { label: '🌃 Night Glow', params: { tod: 'night' } },
              { label: '🌇 Bund Sunset', params: { tod: 'sunset' } },
            ]
          : [
              { label: '🌸 April Sakura', params: { preset: 'sakura_zojoji', sakura: '1', tod: 'day' } },
              { label: '🌅 Fuji Sunset', params: { preset: 'fuji_sunset', tod: 'sunset' } },
              { label: '🌴 Summer Sky', params: { preset: 'fuji', tod: 'summer' } },
            ],
      },
    };

    // 1. Build Main Top-Bar Dock (Airline Capsule + Hover Boarding Pass + ZH/EN Pill)
    const dock = document.createElement('div');
    dock.className = 'sp-dock';
    dock.dataset.city = cityId;
    dock.innerHTML = `
      <div class="sp-portal-wrap" id="sp-portal-wrap">
        <button type="button" class="sp-capsule" id="sp-capsule-btn" aria-label="Switch City">
          <span class="sp-node origin">
            ${cityIcon(origCity.id)}
            <span class="sp-code">${origCity.code}</span>
            <span class="sp-clock" id="sp-clk-orig">--:--</span>
          </span>
          <span class="sp-track">
            <span class="sp-track-line"></span>
            ${SVG_PLANE}
          </span>
          <span class="sp-node dest">
            ${cityIcon(defaultDest.id)}
            <span class="sp-code">${defaultDest.code}</span>
            <span class="sp-clock" id="sp-clk-dest">--:--</span>
            <span class="sp-pulse" id="sp-dest-pulse"></span>
            <span class="sp-cap-count" id="sp-cap-count">3 ▾</span>
          </span>
        </button>
        <div class="sp-pass" id="sp-boarding-pass">
          <div class="sp-pass-head">
            <span id="sp-pass-eyebrow"></span>
            <span id="sp-pass-flt"></span>
          </div>
          <div class="sp-pass-dests" id="sp-pass-dests"></div>
          <div class="sp-pass-banner" id="sp-pass-banner">
            <img id="sp-pass-img" src="${defaultDest.preview || ''}" alt="" />
            <div class="sp-pass-banner-scrim">
              <div style="display:flex;justify-content:space-between;align-items:center;font-size:10px;color:rgba(241,245,249,0.88);font-weight:700;">
                <span id="sp-pass-orig-city"></span>
                <span class="sp-pass-arc">✈ 1,760 km</span>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:flex-end;">
                <div>
                  <div class="sp-pass-iata" style="font-size:16px;" id="sp-pass-dest-iata">${origCity.iata} → ${defaultDest.iata}</div>
                  <div class="sp-pass-city" id="sp-pass-dest-city" style="color:#e2e8f0;font-weight:600;"></div>
                </div>
                <div style="text-align:right;font-size:10px;color:#fde68a;font-weight:700;" id="sp-pass-dur">2h 45m</div>
              </div>
            </div>
          </div>
          <div class="sp-pass-meta">
            <span id="sp-pass-tz"></span>
            <span id="sp-pass-sync"></span>
          </div>
          <button type="button" class="sp-pass-cta" id="sp-pass-cta"></button>
          <div class="sp-pass-qlbl" id="sp-pass-qlbl"></div>
          <div class="sp-pass-quick" id="sp-pass-quick"></div>
        </div>
      </div>
      <div class="sp-lang" role="group" aria-label="Language Switch">
        <button type="button" class="sp-lang-btn" data-splang="zh">中</button>
        <button type="button" class="sp-lang-btn" data-splang="en">EN</button>
      </div>
    `;

    if (mountEl) {
      if (opts.insertBefore) {
        const ref = mountEl.querySelector(opts.insertBefore);
        if (ref) mountEl.insertBefore(dock, ref);
        else mountEl.appendChild(dock);
      } else {
        mountEl.appendChild(dock);
      }
    }

    // 2. Build Bottom Cinema City Preview Filmstrip Dock + Fullscreen Hover Crossfade Backdrop + Top-Right Language Pill
    let worldPanel = null;
    let introBgWrap = null;
    if (introMountEl) {
      // Ensure existing intro text/buttons stay cleanly above the hover-preview backdrop!
      Array.from(introMountEl.children).forEach((ch) => {
        if (!ch.style.zIndex) ch.style.zIndex = '2';
        if (getComputedStyle(ch).position === 'static') ch.style.position = 'relative';
      });

      introBgWrap = document.createElement('div');
      introBgWrap.className = 'sp-intro-bg';
      introBgWrap.id = 'sp-intro-bg';
      const liveCities = CITIES.filter((c) => c.available && c.preview);
      introBgWrap.innerHTML =
        liveCities.map((c) => `<img class="sp-intro-bg-img" data-bgcity="${c.id}" src="${c.preview}" alt="" />`).join('') +
        `<div class="sp-intro-bg-vignette"></div>`;
      introMountEl.insertBefore(introBgWrap, introMountEl.firstChild);

      const langBar = document.createElement('div');
      langBar.className = 'sp-intro-langbar';
      langBar.innerHTML = `
        <div class="sp-lang" role="group" aria-label="Intro Language Switch">
          <button type="button" class="sp-lang-btn" data-splang="zh">中</button>
          <button type="button" class="sp-lang-btn" data-splang="en">EN</button>
        </div>
      `;
      introMountEl.appendChild(langBar);

      const brandHead = document.createElement('div');
      brandHead.className = 'sp-intro-brand';
      brandHead.id = 'sp-intro-brand';
      brandHead.innerHTML = `
        <div class="sp-intro-brand-cn" id="sp-intro-brand-cn">漫游计划</div>
        <div class="sp-intro-brand-en" id="sp-intro-brand-en">WANDER PLAN · 全球 1:1 实景</div>
        <div class="sp-intro-brand-line"></div>
      `;
      introMountEl.appendChild(brandHead);

      worldPanel = document.createElement('div');
      worldPanel.className = 'sp-world-panel';
      worldPanel.id = 'sp-world-panel';
      worldPanel.innerHTML = `
        <div class="sp-wp-head">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <div class="sp-wp-title" id="sp-wp-title"></div>
            <div class="sp-wp-regions" id="sp-wp-regions"></div>
          </div>
          <span class="sp-wp-preview-pill" id="sp-wp-preview-pill"></span>
        </div>
        <div class="sp-wp-list" id="sp-wp-list"></div>
      `;
      introMountEl.appendChild(worldPanel);
    }

    // 3. Build Fullscreen 3D Earth Flight Simulator Overlay
    const warp = document.createElement('div');
    warp.id = 'skyline-warp';
    warp.innerHTML = `
      <canvas id="sp-earth-canvas"></canvas>
      <button type="button" class="sp-warp-skip" id="sp-warp-skip"></button>
      <div class="sp-warp-top">
        <div class="sp-warp-eyebrow" id="sp-warp-eyebrow"></div>
        <div class="sp-warp-route-hd">
          <span><span class="sp-warp-iata" id="sp-w-oiata">${origCity.iata}</span><span class="sp-warp-city" id="sp-w-oname"></span></span>
          <span class="sp-warp-arrow">━━ ✈ ━━</span>
          <span><span class="sp-warp-iata" id="sp-w-diata">${defaultDest.iata}</span><span class="sp-warp-city" id="sp-w-dname"></span></span>
        </div>
      </div>
      <div class="sp-warp-bottom">
        <div class="sp-warp-phase" id="sp-warp-phase"></div>
        <div class="sp-warp-stats">
          <span>✈ <b id="sp-warp-km">0</b> km</span>
          <span>·</span>
          <span>ALT <b id="sp-warp-alt">0 m</b></span>
          <span>·</span>
          <span id="sp-warp-gps">--</span>
          <span>·</span>
          <span id="sp-warp-tz"></span>
        </div>
      </div>
    `;
    document.body.appendChild(warp);

    let stopFlightSim = null;
    let pendingNavUrl = '';

    warp.querySelector('#sp-warp-skip').addEventListener('click', () => {
      if (stopFlightSim) stopFlightSim();
      if (pendingNavUrl) { savePlayback(); window.location.href = pendingNavUrl; }
    });

    function triggerFlight(extraParams, destCityObj) {
      const targetCity = destCityObj || defaultDest;
      if (!targetCity || !targetCity.available || !targetCity.route) return;
      const qs = new URLSearchParams();
      qs.set('from', origCity.id);
      qs.set('lang', lang);
      const curTod = typeof opts.getCurrentTod === 'function' ? opts.getCurrentTod() : '';
      if (curTod) qs.set('tod', curTod);
      if (extraParams) {
        Object.keys(extraParams).forEach((k) => {
          if (extraParams[k] !== undefined && extraParams[k] !== null) qs.set(k, String(extraParams[k]));
        });
      }
      pendingNavUrl = `${targetCity.route}?${qs.toString()}`;

      try {
        if (typeof opts.onTakeoff === 'function') opts.onTakeoff();
      } catch (_) {}

      const lKey = lang === 'en' ? 'en' : 'zh';
      warp.querySelector('#sp-w-oiata').textContent = origCity.iata;
      warp.querySelector('#sp-w-oname').textContent = origCity[lKey].name;
      warp.querySelector('#sp-w-diata').textContent = targetCity.iata;
      warp.querySelector('#sp-w-dname').textContent = targetCity[lKey].name;
      warp.querySelector('#sp-warp-tz').textContent = `${origCity.tzLabel} → ${targetCity.tzLabel}`;
      warp.classList.add('active');

      const canvas = warp.querySelector('#sp-earth-canvas');
      if (stopFlightSim) stopFlightSim();
      stopFlightSim = runEarthFlightSimulation(
        canvas,
        origCity,
        targetCity,
        {
          phaseEl: warp.querySelector('#sp-warp-phase'),
          kmEl: warp.querySelector('#sp-warp-km'),
          altEl: warp.querySelector('#sp-warp-alt'),
          gpsEl: warp.querySelector('#sp-warp-gps'),
        },
        lang,
        () => { savePlayback(); window.location.href = pendingNavUrl; }
      );
    }

    function updateClocks() {
      const origEl = dock.querySelector('#sp-clk-orig');
      const destEl = dock.querySelector('#sp-clk-dest');
      if (origEl) origEl.textContent = formatCityClock(origCity.tzOffset);
      if (destEl) destEl.textContent = formatCityClock(defaultDest.tzOffset);
      if (worldPanel) {
        CITIES.forEach((ct) => {
          const el = worldPanel.querySelector(`[data-wp-clk="${ct.id}"]`);
          if (el) el.textContent = formatCityClock(ct.tzOffset);
        });
      }
    }

    let introOrigCopy = null;
    function getIntroCopyEls() {
      const host = worldPanel && worldPanel.parentElement;
      if (!host) return {};
      return {
        enEl: host.querySelector('.intro-en'),
        titleEl: host.querySelector('.intro-title'),
        subEl: host.querySelector('.intro-sub, .intro-description'),
      };
    }

    function setIntroHoverPreview(ct) {
      if (!introBgWrap || !worldPanel) return;
      const pill = worldPanel.querySelector('#sp-wp-preview-pill');
      const en = lang === 'en';
      const lKey = en ? 'en' : 'zh';
      const { enEl, titleEl, subEl } = getIntroCopyEls();

      if (!ct || ct.id === origCity.id) {
        introBgWrap.classList.remove('active');
        introBgWrap.querySelectorAll('.sp-intro-bg-img').forEach((im) => im.classList.remove('show'));
        if (introOrigCopy) {
          if (enEl) enEl.textContent = introOrigCopy.en;
          if (titleEl) titleEl.textContent = introOrigCopy.title;
          if (subEl) subEl.innerHTML = introOrigCopy.sub;
          introOrigCopy = null;
        }
        if (pill) {
          pill.classList.remove('previewing');
          pill.textContent = en
            ? 'Hover a city to preview · Click to fly'
            : '鼠标移上卡片实时预览全屏实景 · 点击立即进入';
        }
        return;
      }

      if (!introOrigCopy) {
        introOrigCopy = {
          en: enEl ? enEl.textContent : '',
          title: titleEl ? titleEl.textContent : '',
          sub: subEl ? subEl.innerHTML : '',
        };
      }
      if (enEl && ct.eyebrow) enEl.textContent = ct.eyebrow;
      if (titleEl) titleEl.textContent = ct[lKey].hero || ct[lKey].name;
      if (subEl) subEl.textContent = ct[lKey].sub;

      introBgWrap.classList.add('active');
      introBgWrap.querySelectorAll('.sp-intro-bg-img').forEach((im) => {
        im.classList.toggle('show', im.dataset.bgcity === ct.id);
      });
      if (pill) {
        const km = haversineKm(origCity.lat, origCity.lon, ct.lat, ct.lon);
        pill.classList.add('previewing');
        pill.textContent = en
          ? `✈ Previewing ${ct.en.name} · Click to fly (${km.toLocaleString('en-US')} km)`
          : `✈ 正在预览 ${ct.zh.name} · 点击 3D 地球飞行直达 (${km.toLocaleString('en-US')} km)`;
      }
    }

    let activeRegion = 'ALL';
    function renderWorldPanel() {
      if (!worldPanel) return;
      const c = copy[lang] || copy.zh;
      const en = lang === 'en';
      const lKey = en ? 'en' : 'zh';
      const liveCnt = CITIES.filter((x) => x.available).length;
      const brandCn = introMountEl && introMountEl.querySelector('#sp-intro-brand-cn');
      const brandEn = introMountEl && introMountEl.querySelector('#sp-intro-brand-en');
      if (brandCn) brandCn.textContent = en ? 'WANDER PLAN' : '漫游计划';
      if (brandEn) brandEn.textContent = en ? '1:1 GLOBAL 3D SKYLINE' : 'WANDER PLAN · 全球 1:1 实景';
      worldPanel.querySelector('#sp-wp-title').textContent = en
        ? `🌍 DESTINATIONS`
        : `🌍 选择目的地`;
      setIntroHoverPreview(null);

      // Build scalable Country / Region Filter Pills dynamically from CITIES!
      const regWrap = worldPanel.querySelector('#sp-wp-regions');
      if (regWrap) {
        const regMap = new Map();
        regMap.set('ALL', en ? `All (${liveCnt})` : `全部 (${liveCnt})`);
        CITIES.forEach((ct) => {
          if (!regMap.has(ct.country)) {
            regMap.set(ct.country, `${ct.flag || ''} ${en ? ct.countryEn : ct.countryZh}`.trim());
          }
        });
        regWrap.innerHTML = '';
        regMap.forEach((label, code) => {
          const rb = document.createElement('button');
          rb.type = 'button';
          rb.className = 'sp-reg-pill' + (activeRegion === code ? ' active' : '');
          rb.textContent = label;
          rb.addEventListener('click', () => { activeRegion = code; renderWorldPanel(); });
          regWrap.appendChild(rb);
        });
      }

      const list = worldPanel.querySelector('#sp-wp-list');
      list.innerHTML = '';
      CITIES.filter((ct) => activeRegion === 'ALL' || ct.country === activeRegion).forEach((ct) => {
        const isCurrent = ct.id === origCity.id;
        const distKm = isCurrent ? 0 : haversineKm(origCity.lat, origCity.lon, ct.lat, ct.lon);
        const card = document.createElement(ct.available ? 'button' : 'div');
        if (card.tagName === 'BUTTON') card.type = 'button';
        card.dataset.dest = ct.id;
        card.style.setProperty('--card-accent', ct.accent || '#fde68a');
        card.className = 'sp-wp-card ' + (
          isCurrent ? 'current' : (ct.available ? 'clickable' : 'locked')
        );

        const pillCls = isCurrent ? 'cur' : (ct.available ? 'fly' : 'soon');
        const pillTxt = isCurrent ? (en ? 'ENTER NOW' : '当前 · 进入') : (ct.available ? (en ? '✈ FLY' : '✈ 模拟飞行') : ct[lKey].tag);
        const metaRight = isCurrent
          ? `<b>${origCity.iata}</b>`
          : (ct.available
              ? `<b>✈ ${distKm.toLocaleString('en-US')} km</b>`
              : `${ct.iata}`);

        card.innerHTML = `
          ${ct.preview ? `<img class="sp-wp-thumb" src="${ct.preview}" alt="" />` : ''}
          <div class="sp-wp-scrim">
            <div class="sp-wp-row1">
              <span class="sp-wp-pill ${pillCls}">${pillTxt}</span>
              <span class="sp-wp-clk" data-wp-clk="${ct.id}">${formatCityClock(ct.tzOffset)}</span>
            </div>
            <div>
              <div class="sp-wp-name">${cityIcon(ct.id)}<span>${ct[lKey].name}</span></div>
              <div class="sp-wp-meta">
                <span>${ct.tzLabel}</span>
                <span>${metaRight}</span>
              </div>
            </div>
          </div>
        `;
        if (ct.available) {
          card.addEventListener('mouseenter', () => setIntroHoverPreview(ct));
          card.addEventListener('focus', () => setIntroHoverPreview(ct));
          card.addEventListener('click', () => {
            if (isCurrent) {
              const enterBtn = document.getElementById('btn-start-3d') || document.getElementById('btn-intro-3d') || document.getElementById('btn-start');
              if (enterBtn) enterBtn.click();
            } else {
              triggerFlight(null, ct);
            }
          });
        }
        card.querySelector(".sp-wp-name").dataset.short=ct[lKey].short;
        list.appendChild(card);
      });
      list.onmouseleave = () => setIntroHoverPreview(null);
    }

    function renderPortalText() {
      const en = lang === 'en';
      const liveCnt = CITIES.filter((x) => x.available).length;
      const km = haversineKm(origCity.lat, origCity.lon, defaultDest.lat, defaultDest.lon);
      const delta = defaultDest.tzOffset - origCity.tzOffset;
      const minutes = Math.round((km / 740 * 60 + 35) / 5) * 5;
      const quickByCity = {
        shanghai: [
          { label: en ? '🔭 546m 118F' : '🔭 546m 118F', params: { mode: '118f' } },
          { label: en ? '🌃 Night Glow' : '🌃 璀璨夜景', params: { tod: 'night' } },
          { label: en ? '🌇 Bund Sunset' : '🌇 浦江日落', params: { tod: 'sunset' } },
        ],
        tokyo: [
          { label: en ? '🌸 April Sakura' : '🌸 四月樱花', params: { preset: 'sakura_zojoji', sakura: '1', tod: 'day' } },
          { label: en ? '🌅 Fuji Sunset' : '🌅 落日富士', params: { preset: 'fuji_sunset', tod: 'sunset' } },
          { label: en ? '🌴 Summer Sky' : '🌴 夏日晴空', params: { preset: 'fuji', tod: 'summer' } },
        ],
        otaru: [
          { label: en ? '🚠 Red Ropeway' : '🚠 红白缆车', params: { preset: 'otaru_ropeway', tod: 'sunset' } },
          { label: en ? '🚕 Snow Street' : '🚕 长焦雪街', params: { preset: 'telephoto_taxi_street', tod: 'day' } },
          { label: en ? '🕯️ Snow Canal' : '🕯️ 雪灯运河', params: { preset: 'asakusa_classic', tod: 'blue' } },
        ],
      };
      const c = {
        ...(copy[lang] || copy.zh),
        worldCount: en ? `${liveCnt} CITIES LIVE` : `${liveCnt} 城已通航`,
        flightNo: (en ? 'WP-' : '航班 WP-') + (801 + CITIES.indexOf(defaultDest)),
        duration: `${Math.floor(minutes / 60)}h ${minutes % 60}m`,
        tzDiff: (en ? 'TZ ' : '时差 ') + (delta >= 0 ? '+' : '') + delta + 'h (' + defaultDest.tzLabel + ')',
        cta: en ? `✈ Fly to ${defaultDest.en.name} · 3D Globe` : `✈ 模拟飞往${defaultDest.zh.name} · 3D 地球`,
        arriveTitle: origCity[en ? 'en' : 'zh'].name,
        quick: quickByCity[defaultDest.id] || [],
      };

      // Sleek Apple-style Segmented Pill Switcher (Hover OR Click switches destination instantly!)
      const tabs = dock.querySelector('#sp-pass-dests');
      tabs.innerHTML = '';
      destinations.forEach((dest) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'sp-dest-pill' + (dest.id === defaultDest.id ? ' active' : '');
        btn.style.setProperty('--dest-accent', dest.accent || '#fde68a');
        btn.dataset.destination = dest.id;
        btn.innerHTML = `<span style="font-size:11px;">${dest.flag || ''}</span><span>${dest[en ? 'en' : 'zh'].short || dest[en ? 'en' : 'zh'].name}</span><small>${dest.iata}</small>`;
        const selectDest = (e) => {
          if (e) e.stopPropagation();
          if (defaultDest.id !== dest.id) {
            defaultDest = dest;
            renderPortalText();
            updateClocks();
          }
        };
        btn.addEventListener('mouseenter', selectDest);
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          if (defaultDest.id === dest.id) triggerFlight(null, dest);
          else selectDest(e);
        });
        tabs.appendChild(btn);
      });

      const capCount = dock.querySelector('#sp-cap-count');
      if (capCount) capCount.textContent = en ? `${liveCnt} ▾` : `${liveCnt}城 ▾`;
      const pulseEl = dock.querySelector('#sp-dest-pulse');
      if (pulseEl) {
        pulseEl.style.background = defaultDest.accent || '#fb7185';
        pulseEl.style.boxShadow = `0 0 8px ${defaultDest.accent || '#fb7185'}`;
      }
      dock.querySelector('.sp-node.dest .sp-code').textContent = defaultDest.code;
      dock.querySelector('.sp-node.dest svg')?.remove();
      dock.querySelector('.sp-node.dest').insertAdjacentHTML('afterbegin', cityIcon(defaultDest.id));
      const destSvg = dock.querySelector('.sp-node.dest .sp-city-ico');
      if (destSvg) destSvg.style.color = defaultDest.accent || '#fde68a';

      const bannerImg = dock.querySelector('#sp-pass-img');
      if (bannerImg && defaultDest.preview && bannerImg.getAttribute('src') !== defaultDest.preview) {
        bannerImg.src = defaultDest.preview;
      }
      const bannerEl = dock.querySelector('#sp-pass-banner');
      if (bannerEl) bannerEl.onclick = (e) => { e.stopPropagation(); triggerFlight(null, defaultDest); };

      const destIataEl = dock.querySelector('#sp-pass-dest-iata');
      if (destIataEl) destIataEl.textContent = `${origCity.iata}  →  ${defaultDest.iata}`;
      dock.querySelector('.sp-pass-arc').textContent = '✈ ' + km.toLocaleString('en-US') + ' km';
      const lKey = en ? 'en' : 'zh';
      dock.querySelector('#sp-pass-eyebrow').textContent = c.eyebrow;
      dock.querySelector('#sp-pass-flt').textContent = c.flightNo;
      dock.querySelector('#sp-pass-orig-city').textContent = origCity[lKey].name;
      dock.querySelector('#sp-pass-dest-city').textContent = defaultDest[lKey].name;
      dock.querySelector('#sp-pass-dur').textContent = c.duration;
      dock.querySelector('#sp-pass-tz').textContent = c.tzDiff;
      dock.querySelector('#sp-pass-sync').textContent = c.syncHint;

      const ctaBtn = dock.querySelector('#sp-pass-cta');
      ctaBtn.textContent = c.cta;
      if (defaultDest.ctaGrad) ctaBtn.style.background = defaultDest.ctaGrad;
      if (defaultDest.ctaText) ctaBtn.style.color = defaultDest.ctaText;
      dock.querySelector('#sp-pass-qlbl').textContent = c.quickLbl;

      const qWrap = dock.querySelector('#sp-pass-quick');
      qWrap.innerHTML = '';
      c.quick.forEach((item) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sp-qbtn';
        b.textContent = item.label;
        b.addEventListener('click', (e) => {
          e.stopPropagation();
          triggerFlight(item.params, defaultDest);
        });
        qWrap.appendChild(b);
      });

      warp.querySelector('#sp-warp-eyebrow').textContent = c.warpEyebrow;
      warp.querySelector('#sp-warp-skip').textContent = c.skipBtn;
      renderWorldPanel();
      if (typeof renderMusicText === 'function') renderMusicText();

      document.querySelectorAll('[data-splang]').forEach((btn) => {
        btn.classList.toggle('active', btn.dataset.splang === lang);
      });
      document.documentElement.lang = lang === 'en' ? 'en' : 'zh-CN';
    }

    // One shared player. Personal audio stays on the listener’s device.
    const TRACK_SRC = './audio/bgm_cathy_sax.mp3?v=1';
    const musicAudio = new Audio(TRACK_SRC);
    musicAudio.preload = 'metadata';

    let musicVol = 0.42;
    let musicPlaying = false;
    let musicResumePending = false;
    let musicPlayAttempt = 0;
    let musicFadeTimer = null;
    try {
      const savedVol = parseFloat(localStorage.getItem('skyline_bgm_vol'));
      if (!isNaN(savedVol) && savedVol >= 0 && savedVol <= 1) musicVol = savedVol;
    } catch (_) {}
    musicAudio.volume = musicVol;

    const musicEl = document.createElement('div');
    musicEl.className = `sp-music ${opts.musicPos === 'bottom-left' ? 'pos-left' : 'pos-right'}`;
    musicEl.id = 'sp-music-player';
    musicEl.innerHTML = `
      <div class="sp-m-copy" id="sp-m-copy" role="dialog" aria-label="Music Copyright">
        <div class="sp-m-copy-hd">
          <span id="sp-mc-title"></span>
          <button type="button" class="sp-m-copy-close" id="sp-mc-close" aria-label="Close">✕</button>
        </div>
        <div class="sp-m-copy-meta" id="sp-mc-meta"></div>
        <div id="sp-mc-desc"></div>
      </div>
      <div class="sp-m-head">
        <div class="sp-m-info" id="sp-m-info" title="Click for copyright notice">
          <div class="sp-m-eq"><span class="sp-m-bar"></span><span class="sp-m-bar"></span><span class="sp-m-bar"></span></div>
          <div class="sp-m-txt">
            <div class="sp-m-title" id="sp-m-title">CATHY (萨克斯纯享版)</div>
            <div class="sp-m-artist">Jellyrose · Ethereasonic</div>
          </div>
        </div>
        <div class="sp-m-head-btns">
          <button type="button" class="sp-m-mini" id="sp-m-copy-btn">© 版权</button>
          <button type="button" class="sp-m-mini" id="sp-m-fold" title="收起 / 展开">—</button>
        </div>
      </div>
      <div class="sp-m-body">
        <div class="sp-m-prog-row">
          <span class="sp-m-time" id="sp-m-cur">00:00</span>
          <div class="sp-m-bar-wrap" id="sp-m-seek">
            <div class="sp-m-track"><div class="sp-m-fill" id="sp-m-fill"></div></div>
          </div>
          <span class="sp-m-time" id="sp-m-dur" style="text-align:right;">--:--</span>
        </div>
        <div class="sp-m-ctrls">
          <div class="sp-m-btns">
            <button type="button" class="sp-m-btn primary" id="sp-m-play">▶ 播放</button>
            <button type="button" class="sp-m-btn" id="sp-m-stop">⏹ 停止</button>
            <button type="button" class="sp-m-btn loop-on" id="sp-m-loop">🔁 循环</button>
          </div>
          <div class="sp-m-vol-wrap">
            <span>🔊</span>
            <input type="range" class="sp-m-vol" id="sp-m-vol" min="0" max="100" step="2" value="${Math.round(musicVol * 100)}" aria-label="Volume" />
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(musicEl);

    function fmtAudioSec(sec) {
      if (!isFinite(sec) || sec < 0) return '--:--';
      const s = Math.floor(sec);
      return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
    }

    const preview = ['localhost','127.0.0.1'].includes(location.hostname);
    let siteSong = './audio/city_hunter.mp3?v=1';
    let secondary = siteSong;
    let secondTitle = 'City Hunter 〜愛よ消えないで〜';
    let secondArtist = '小比類巻かほる';
    let second = false;
    let mode = 'order';
    try {
      const saved = localStorage.getItem('wander_music_mode_v2');
      if (['order','list','repeat','once'].includes(saved)) mode = saved;
    } catch (_) {}
    musicAudio.loop = mode === 'repeat';
    const switcher = document.createElement('button');
    switcher.className='sp-m-mini'; switcher.id='sp-m-next';
    switcher.type='button';
    musicEl.querySelector('.sp-m-head-btns').prepend(switcher);
    const picker = document.createElement('input');
    picker.type='file'; picker.accept='audio/*'; picker.hidden=true;
    musicEl.append(picker);
    // Only an explicit save stores a personal copy, in this origin's browser storage.
    async function songStore(action,file) {
      const db=await new Promise((resolve,reject)=>{
        const open=indexedDB.open('wander-plan-audio',1);
        open.onupgradeneeded=()=>open.result.createObjectStore('songs');
        open.onsuccess=()=>resolve(open.result);
        open.onerror=()=>reject(open.error);
      });
      try {
        return await new Promise((resolve,reject)=>{
          const tx=db.transaction('songs',action==='get'?'readonly':'readwrite');
          const store=tx.objectStore('songs');
          const request=action==='save'?store.put(file,'second'):store[action]('second');
          tx.oncomplete=()=>resolve(request.result);
          tx.onabort=()=>reject(tx.error);
        });
      } finally { db.close(); }
    }
    const remember=document.createElement('button');
    remember.type='button'; remember.className='sp-m-mini'; remember.id='sp-m-remember';
    musicEl.querySelector('#sp-m-copy').append(remember);
    let personalFile, remembered=false;
    const choose=document.createElement('button');
    choose.type='button'; choose.className='sp-m-mini';
    musicEl.querySelector('#sp-m-copy').append(choose);
    function resetSecond(){
      if(second)selectTrack(false,false);
      if(secondary.startsWith('blob:'))URL.revokeObjectURL(secondary);
      personalFile=null;picker.value='';secondary=siteSong;
      secondTitle='City Hunter 〜愛よ消えないで〜';secondArtist='小比類巻かほる';
      renderMusicText();
    }
    choose.onclick=()=>personalFile?resetSecond():picker.click();
    remember.onclick=async()=>{
      remember.disabled=true;
      try {
        await songStore(remembered?'delete':'save',personalFile);
        remembered=!remembered;
        if(!remembered)resetSecond();
        renderMusicText();
      } catch (_) {
        remember.textContent=lang==='en'?'Storage unavailable':'浏览器存储不可用';
      } finally {remember.disabled=false;}
    };
    function selectTrack(next, play=true) {
      musicStop();
      second=next;
      musicAudio.src=next ? secondary : TRACK_SRC;
      musicEl.querySelector('#sp-m-dur').textContent='–:–';
      renderMusicText();
      if(play) musicPlay(true);
    }
    switcher.onclick=()=>secondary ? selectTrack(!second) : picker.click();
    function setPersonalFile(file){
      personalFile=file;
      secondary=URL.createObjectURL(file);
      secondTitle=file.name.replace(/\.[^.]+$/,'');
      secondArtist=/city hunter/i.test(secondTitle)?'小比類巻かほる':'';
    }
    picker.onchange=()=>{
      const file=picker.files[0];
      if(!file)return;
      const replaceCurrent=second;
      setPersonalFile(file);
      mode='order';
      try {localStorage.setItem('wander_music_mode_v2', mode)} catch (_) {}
      musicAudio.loop=false;
      renderMusicText();
      if(replaceCurrent||musicAudio.ended)selectTrack(true);
      else if(!musicPlaying) musicPlay(true);
    };
    musicAudio.addEventListener('error',()=>{
      if(!second)return;
      selectTrack(false,false);
      switcher.textContent=lang==='en'?'Retry':'重试';
      switcher.title=lang==='en'?'Could not load song. Retry or choose your own under Info.':'未能加载第二首。点击重试或在版权菜单选曲。';
    });
    function renderMusicText() {
      const en = lang === 'en';
      const playBtn = musicEl.querySelector('#sp-m-play');
      const stopBtn = musicEl.querySelector('#sp-m-stop');
      const loopBtn = musicEl.querySelector('#sp-m-loop');
      const copyBtn = musicEl.querySelector('#sp-m-copy-btn');
      const titleEl = musicEl.querySelector('#sp-m-title');

      if (titleEl) titleEl.textContent = en ? 'CATHY (Saxophone Pure)' : 'CATHY (萨克斯纯享版)';
      if (playBtn) playBtn.textContent = musicPlaying ? (en ? '⏸ Pause' : '⏸ 暂停') : (musicResumePending ? (en ? '▶ Resume' : '▶ 继续') : (en ? '▶ Play' : '▶ 播放'));
      if (playBtn) playBtn.title = musicResumePending ? (en ? 'Tap the scene to continue your music' : '点击场景即可继续刚才的音乐') : '';
      if (stopBtn) stopBtn.textContent = en ? '⏹ Stop' : '⏹ 停止';
      if (loopBtn) {
        const titles={order:['顺序','Order'],list:['列表循环','Playlist'],repeat:['单曲循环','Repeat'],once:['单次','Once']};
        loopBtn.textContent=titles[mode][Number(en)];
        loopBtn.title=en?'Change playback mode':'点击切换播放模式';
        loopBtn.classList.toggle('loop-on',mode!=='once');
      }
      if (copyBtn) copyBtn.textContent = en ? '© Info' : '© 版权';

      musicEl.querySelector('#sp-mc-title').textContent = en ? '🎷 Music Copyright & Attribution' : '🎷 音乐版权与正版购曲说明';
      musicEl.querySelector('#sp-mc-meta').innerHTML = en
        ? '<b>Track:</b> CATHY (Saxophone Pure Edition)<br><b>Artist:</b> Jellyrose &amp; Ethereasonic'
        : '<b>曲目：</b>CATHY (萨克斯纯享版)<br><b>演奏 / 出品：</b>Jellyrose &amp; Ethereasonic';
      const notice = en ? 'The site owner purchased a legitimate copy of this track for personal use. It is used solely as background music in Wander Plan. All copyrights belong to the original creators and rights holders. If you are a rights holder and object to this use, please contact us via GitHub for immediate removal.' : '本曲目由站长个人正版购买，仅作为漫游计划的场景配乐。音乐完整著作权归原作者及版权方所有。如版权方有任何异议，请通过 GitHub 联系立即下架处理。';
      const desc = musicEl.querySelector('#sp-mc-desc');
      if (second && personalFile) {
        desc.textContent = en ? 'Personal track played on this device.' : '这首音乐由本机播放。';
      } else if (desc.textContent !== notice) {
        desc.innerHTML = notice.replace('GitHub', '<a href="https://github.com/joearkon/wander-plan/issues" target="_blank" rel="noopener noreferrer" style="color:#8bd9ff">GitHub</a>');
      }
      switcher.textContent=secondary ? (en?'Next':'切歌') : (en?'+ Song':'＋选曲');
      switcher.title=secondary ? (second?'CATHY':secondTitle) :
          (en?'Add a second song from this device':'选一首本地音乐，接在 CATHY 后播放');
      switcher.setAttribute('aria-label',switcher.title);
      musicEl.querySelector('.sp-m-artist').textContent=second ? (secondArtist||(en?'Local audio':'本地音乐')) : 'Jellyrose · Ethereasonic';
      if(second){
        titleEl.textContent=/city hunter/i.test(secondTitle)?'City Hunter':secondTitle;
        musicEl.querySelector('#sp-mc-meta').textContent = personalFile ? secondTitle :
          secondTitle + ' · ' + (en ? 'Kahoru Kohiruimaki' : secondArtist);
      }
      choose.style.display=remembered?'none':'inline-block';
      choose.textContent=personalFile ? (en?'Restore playlist':'恢复网站歌单') : (en?'Use a local song':'换成本机歌曲');
      remember.style.display=personalFile?'inline-block':'none';
      remember.textContent=remembered ? (en?'Remove saved song':'移除已保存的第二首') :
        (en?'Save song in this browser':'在此浏览器保存第二首');
      titleEl.title=second?secondTitle:titleEl.textContent;
    }

    function musicPlay(fadeIn = false) {
      const attempt = ++musicPlayAttempt;
      if (musicFadeTimer) { clearInterval(musicFadeTimer); musicFadeTimer = null; }
      if (fadeIn && !musicPlaying) musicAudio.volume = Math.min(0.05, musicVol);
      else musicAudio.volume = musicVol;
      const p = musicAudio.play();
      if (p && p.then) {
        p.then(() => {
          if (attempt !== musicPlayAttempt) return;
          musicResumePending = false;
          musicPlaying = true;
          musicEl.classList.add('playing');
          renderMusicText();
          if (fadeIn && musicVol > 0.06) {
            let v = musicAudio.volume;
            musicFadeTimer = setInterval(() => {
              v = Math.min(musicVol, v + 0.035);
              musicAudio.volume = v;
              if (v >= musicVol || !musicPlaying) { clearInterval(musicFadeTimer); musicFadeTimer = null; }
            }, 65);
          }
        }).catch((error) => {
          if (attempt !== musicPlayAttempt) return;
          musicPlaying = false;
          musicResumePending = error.name === 'NotAllowedError';
          musicEl.classList.remove('playing');
          renderMusicText();
        });
      }
    }

    // A new document may need a fresh user gesture (notably iOS/WeChat).
    // Resume only an explicitly requested/previously playing track; pause cancels it.
    const resumeOnGesture = (e) => {
      if (!e.isTrusted || !musicResumePending || musicEl.contains(e.target)) return;
      musicPlay(true);
    };
    document.addEventListener('pointerup', resumeOnGesture);
    document.addEventListener('keydown', resumeOnGesture);
    document.addEventListener('WeixinJSBridgeReady', () => {
      if (musicResumePending) musicPlay(true);
    });

    function musicPause() {
      ++musicPlayAttempt;
      musicResumePending = false;
      if (musicFadeTimer) { clearInterval(musicFadeTimer); musicFadeTimer = null; }
      musicAudio.pause();
      musicPlaying = false;
      musicEl.classList.remove('playing');
      renderMusicText();
    }

    function musicStop() {
      musicPause();
      try { musicAudio.currentTime = 0; } catch (_) {}
      musicEl.querySelector('#sp-m-cur').textContent = '00:00';
      musicEl.querySelector('#sp-m-fill').style.width = '0%';
    }

    function musicToggle() {
      if (musicPlaying) musicPause();
      else musicPlay(true);
    }

    musicAudio.addEventListener('loadedmetadata', () => {
      musicEl.querySelector('#sp-m-dur').textContent = fmtAudioSec(musicAudio.duration);
    });
    musicAudio.addEventListener('timeupdate', () => {
      const cur = musicAudio.currentTime || 0;
      const dur = musicAudio.duration || 0;
      musicEl.querySelector('#sp-m-cur').textContent = fmtAudioSec(cur);
      if (dur > 0) {
        musicEl.querySelector('#sp-m-dur').textContent = fmtAudioSec(dur);
        musicEl.querySelector('#sp-m-fill').style.width = `${Math.min(100, (cur / dur) * 100).toFixed(2)}%`;
      }
    });
    musicAudio.addEventListener('ended', () => {
      if (secondary && (mode==='list' || (mode==='order'&&!second))) {
        selectTrack(!second);
      } else if(mode==='order'&&second) {
        selectTrack(false,false);
      } else {
        musicPause();
      }
    });

    musicEl.querySelector('#sp-m-play').addEventListener('click', () => musicToggle());
    musicEl.querySelector('#sp-m-stop').addEventListener('click', () => musicStop());
    musicEl.querySelector('#sp-m-loop').addEventListener('click', () => {
      const modes=secondary?['order','list','repeat','once']:['order','repeat','once'];
      mode=modes[(modes.indexOf(mode)+1)%modes.length];
      musicAudio.loop=mode==='repeat';
      try {localStorage.setItem('wander_music_mode_v2',mode)} catch (_) {}
      renderMusicText();
    });
    musicEl.querySelector('#sp-m-vol').addEventListener('input', (e) => {
      musicVol = Math.max(0, Math.min(1, Number(e.target.value) / 100));
      musicAudio.volume = musicVol;
      try { localStorage.setItem('skyline_bgm_vol', String(musicVol)); } catch (_) {}
    });
    musicEl.querySelector('#sp-m-seek').addEventListener('click', (e) => {
      if (!isFinite(musicAudio.duration) || musicAudio.duration <= 0) return;
      const rect = e.currentTarget.getBoundingClientRect();
      const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
      musicAudio.currentTime = ratio * musicAudio.duration;
    });

    const copyPop = musicEl.querySelector('#sp-m-copy');
    const copyBtnEl = musicEl.querySelector('#sp-m-copy-btn');
    const toggleCopyrightPop = (e) => {
      if (e) e.stopPropagation();
      const isOpen = copyPop.classList.toggle('open');
      copyBtnEl.classList.toggle('active', isOpen);
    };
    copyBtnEl.addEventListener('click', toggleCopyrightPop);
    musicEl.querySelector('#sp-m-info').addEventListener('click', () => {
      if (musicEl.classList.contains('collapsed')) {
        musicEl.classList.remove('collapsed');
        musicEl.querySelector('#sp-m-fold').textContent = '—';
      } else {
        toggleCopyrightPop();
      }
    });
    musicEl.querySelector('#sp-mc-close').addEventListener('click', (e) => {
      e.stopPropagation();
      copyPop.classList.remove('open');
      copyBtnEl.classList.remove('active');
    });
    musicEl.querySelector('#sp-m-fold').addEventListener('click', (e) => {
      e.stopPropagation();
      copyPop.classList.remove('open');
      copyBtnEl.classList.remove('active');
      const folded = musicEl.classList.toggle('collapsed');
      e.currentTarget.textContent = folded ? '🎷' : '—';
    });
    document.addEventListener('click', (e) => {
      if (!musicEl.contains(e.target)) {
        copyPop.classList.remove('open');
        copyBtnEl.classList.remove('active');
      }
    });

    // Save playback timestamp before cross-city flight so music resumes seamlessly!
    function savePlayback() {
      try {
        sessionStorage.setItem('skyline_bgm_resume', JSON.stringify({
          playing: musicPlaying || musicResumePending,
          second: second ? secondTitle : '', time: musicAudio.currentTime || 0,
        }));
      } catch (_) {}
    }
    window.addEventListener('beforeunload', savePlayback);
    window.addEventListener('pagehide', savePlayback);

    function setLang(nextLang) {
      if (nextLang !== 'zh' && nextLang !== 'en') return;
      lang = nextLang;
      document.dispatchEvent(new Event('wander:language'));
      try { localStorage.setItem(STORAGE_KEY, lang); } catch (_) {}
      renderPortalText();
      if (typeof opts.onLangChange === 'function') opts.onLangChange(lang);
    }

    // Wire interactions
    const portalWrap = dock.querySelector('#sp-portal-wrap');
    const capsuleBtn = dock.querySelector('#sp-capsule-btn');
    capsuleBtn.addEventListener('click', () => {
      if (window.matchMedia('(pointer: coarse)').matches && !portalWrap.classList.contains('open')) {
        portalWrap.classList.add('open');
        return;
      }
      triggerFlight(null, defaultDest);
    });
    document.addEventListener('click', (e) => {
      if (!portalWrap.contains(e.target)) portalWrap.classList.remove('open');
    });
    dock.querySelector('#sp-pass-cta').addEventListener('click', (e) => {
      e.stopPropagation();
      triggerFlight(null, defaultDest);
    });
    document.querySelectorAll('[data-splang]').forEach((btn) => {
      btn.addEventListener('click', () => setLang(btn.dataset.splang));
    });

    // Inbound flight arrival handling
    const sp = new URLSearchParams(window.location.search);
    const fromCity = sp.get('from');
    const arrivalParams = fromCity
      ? {
          from: fromCity,
          tod: sp.get('tod') || '',
          preset: sp.get('preset') || '',
          sakura: sp.get('sakura') === '1',
          mode: sp.get('mode') || '',
        }
      : null;

    if (arrivalParams) {
      const c = copy[lang] || copy.zh;
      const veil = document.createElement('div');
      veil.id = 'skyline-arrive';
      veil.innerHTML = `<div class="sp-arrive-tag">${c.arriveTag}</div><div class="sp-arrive-title">${origCity[lang === 'en' ? 'en' : 'zh'].name}</div>`;
      document.body.appendChild(veil);
      setTimeout(() => veil.classList.add('gone'), 520);
      setTimeout(() => veil.remove(), 1250);
    }
    async function restorePlaylist(){
      const initialAttempt = musicPlayAttempt;
      // Source-only checkouts can fall back to a device file.
      if(preview){
        const available=url=>fetch(url,{method:'HEAD'})
          .then(r=>r.ok&&r.headers.get('content-type')?.startsWith('audio/')).catch(()=>false);
        if(!await available(siteSong)){
          siteSong=await available('/otaru-personal.mp3')?'/otaru-personal.mp3':'';
          if(!personalFile)secondary=siteSong;
        }
      }
      const file=await songStore('get').catch(()=>null);
      if(file&&!personalFile&&!second){setPersonalFile(file); remembered=true;}
      renderMusicText();
      if(!arrivalParams || initialAttempt !== musicPlayAttempt)return;
      try {
        const st=JSON.parse(sessionStorage.getItem('skyline_bgm_resume'));
        sessionStorage.removeItem('skyline_bgm_resume');
        if(!st || (st.second && (!secondary || st.second!==secondTitle)))return;
        if(st.second)selectTrack(true,false);
        const seek=()=>{
          if(st.time>0&&st.time<musicAudio.duration) musicAudio.currentTime=st.time;
        };
        if(musicAudio.readyState>=1)seek();
        else musicAudio.addEventListener('loadedmetadata',seek,{once:true});
        if(st.playing){ musicResumePending=true; musicAudio.preload="auto"; musicPlay(true); }
      } catch (_) {}
    }
    restorePlaylist();

    renderPortalText();
    updateClocks();
    setInterval(updateClocks, 10000);
    window.mountTouchMenu?.({city:origCity,intro:introMountEl,getLang:()=>lang,setLang});
    if (typeof opts.onLangChange === 'function') opts.onLangChange(lang);

    return {
      getLang: () => lang,
      setLang,
      flyToOtherCity: (params) => triggerFlight(params, defaultDest),
      flyToCity: (id, params) => triggerFlight(params, CITIES.find(c=>c.id===id)),
      arrivalParams,
      cities: CITIES,
      music: {
        play: musicPlay,
        pause: musicPause,
        stop: musicStop,
        toggle: musicToggle,
        isPlaying: () => musicPlaying,
      },
    };
  }

  global.SkylinePortal = { init, getStoredLang: detectInitialLang, CITIES };
})(window);
