// One touch surface across all three cities. Move live controls so desktop and
// touch use the same settings, playback element and event listeners.
window.mountTouchMenu = function ({city, intro, getLang, setLang}) {
  const mq = matchMedia('(max-width:760px), (max-width:1100px) and (max-height:560px), (pointer:coarse) and (max-width:1050px)');
  const $ = s => document.querySelector(s);
  const root = document.createElement('div');
  root.id = 'travel-touch';
  root.hidden = true;
  const paths = {
    view:'M3 7h4l2-3h6l2 3h4v13H3z M16 13a4 4 0 1 0-8 0a4 4 0 1 0 8 0',
    light:'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 0-4 0a2 2 0 1 0 4 0M17 17a2 2 0 1 0-4 0a2 2 0 1 0 4 0',
    lens:'M22 12a10 10 0 1 1-20 0a10 10 0 1 1 20 0M3.3 7.3h11.4l6 10.4M11.8 2.1l5.6 9.9-5.7 9.9M20.6 7.1l-5.9 9.6H3.3M3.4 16.8l5.8-9.5m0 9.4L3.5 7',
    music:'M9 18V6l11-3v13M9 10l11-3M9 18a3 2.4 0 1 1-6 0a3 2.4 0 1 1 6 0M20 16a3 2.4 0 1 1-6 0a3 2.4 0 1 1 6 0',
    hide:'M8 4H4v4m12-4h4v4M4 16v4h4m8 0h4v-4M10 12h4m-2-2v4',
    pin:'M18.5 10C18.5 15 12 21 12 21S5.5 15 5.5 10a6.5 6.5 0 1 1 13 0M14 10a2 2 0 1 1-4 0a2 2 0 1 1 4 0',
    down:'M7 10l5 5 5-5', close:'M6 6l12 12m0-12L6 18'
  };
  const icon = k => '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+paths[k]+'"/></svg>';
  const items = ['view','light','music','hide'];
  if(city.id==='otaru')items.splice(2,0,'lens');
  const texts = {
    lens:['镜头','Lens'],save:['保存','Save'],
    city:['换城','Cities'], view:['机位','Views'], light:city.id==='shanghai'?['实况','Live']:['光影','Light'],
    music:['音乐','Music'], hide:['净景','Hide'], close:['收起菜单','Close menu'], pin:['地标标注','Landmarks']
  };
  const word = k => texts[k][+(getLang()==='en')];
  root.innerHTML = `
    <div class="tm-dismiss"></div>
    <div class="tm-top">
      <button data-tm="city"><img src="/wander.svg" alt=""><b></b><time></time>${icon('down')}</button>
      <div><button data-tm="pin">${icon('pin')}</button><button data-tm="lang"></button></div>
    </div>
    <section id="tm-sheet" aria-labelledby="tm-title" hidden>
      <header><b id="tm-title"></b><button data-tm="save"></button><button data-tm="close">${icon('close')}</button></header>
      <div id="tm-body"></div>
    </section>
    <nav class="tm-tools">${items.map(k=>'<button data-tm="'+k+'">'+icon(k)+'<span></span></button>').join('')}</nav>`;
  document.body.append(root);
  const btn = k => root.querySelector('[data-tm="'+k+'"]');
  const sheet = $('#tm-sheet'), content = $('#tm-body');
  const slots = {
    view:'.mode-switch, .side-panel, #panel-3d, #panel-118f',
    light:'.hud-right, #left-panel>.caption, #tod-buttons, #filter-buttons, .festival, #light-console', music:'#sp-music-player', city:'.sp-dock'
  };
  if(city.id==='otaru')slots.lens='#optics';
  let lensWasOpen;
  btn('save').onclick=()=>$('#btn-screenshot').click();
  const anchors = [], scroll = {};
  let active = '';
  const start = document.createElement('div');
  start.className = 'tm-welcome';
  start.innerHTML = '<small></small><h2></h2><button></button>';
  if(intro){
    intro.style.setProperty('--tm-image', 'url("'+city.preview+'")');
    intro.append(start);
    start.querySelector('button').onclick = () => $('#btn-start,#btn-start-3d,#btn-intro-3d').click();
  }
  function update(){
    const l = getLang(), en=l==='en';
    root.lang=en?'en':'zh-CN';
    btn('city').querySelector('b').textContent=city[l].short;
    btn('city').setAttribute('aria-label',word('city')+' · '+city[l].short);
    btn('lang').textContent=en?'中':'EN';
    btn('lang').setAttribute('aria-label',en?'切换中文':'Switch to English');
    for (const k of ['close','pin']) btn(k).setAttribute('aria-label',word(k));
    for (const k of items) btn(k).querySelector('span').textContent=word(k);
    btn('save').textContent=word('save');
    if(active)$('#tm-title').textContent=word(active);
    start.querySelector('small').textContent=city[en?'zh':'en'].name;
    start.querySelector('h2').textContent=city[l].hero;
    start.querySelector('button').textContent=(en?'Explore '+city.en.short:'走进'+city.zh.short)+'　↗';
  }
  function close(){
    if(!active)return;
    if(active==='lens' && $('#optics'))$('#optics').open=lensWasOpen;
    scroll[active]=content.scrollTop;
    if(content.contains(document.activeElement)||sheet.contains(document.activeElement))btn(active).focus({preventScroll:true});
    for(const [node,anchor] of anchors.splice(0))anchor.replaceWith(node);
    root.removeAttribute('data-panel');
    btn(active).setAttribute('aria-expanded','false');
    sheet.hidden=true;
    active='';
  }
  function toggle(k){
    const prev=active;
    close();
    if(k===prev)return;
    active=k;
    for(const node of document.querySelectorAll(slots[k])){
      const anchor=document.createComment('touch-panel');
      node.before(anchor);
      anchors.push([node,anchor]);
      content.append(node);
    }
    if(k==='lens'){
      const optics=$('#optics');
      lensWasOpen=optics.open;
      optics.open=true;
    }
    root.dataset.panel=k;
    $('#tm-title').textContent=word(k);
    btn(k).setAttribute('aria-expanded','true');
    sheet.hidden=false;
    content.scrollTop=scroll[k]||0;
  }
  for(const k of Object.keys(slots)){
    btn(k).setAttribute('aria-expanded','false');
    btn(k).setAttribute('aria-controls','tm-sheet');
    btn(k).onclick=()=>toggle(k);
  }
  btn('lang').onclick=()=>setLang(getLang()==='zh'?'en':'zh');
  btn('close').onclick=root.querySelector('.tm-dismiss').onclick=close;
  btn('hide').onclick=()=>{close();$('#btn-clean-ui,#btn-hide').click()};
  btn('pin').onclick=()=>{
    const hide=document.body.classList.toggle('tm-no-pins');
    if(!hide && $('#btn-labels') && (city.id==='otaru' ? !window.otaruViewer.state.labels : !$('#btn-labels').classList.contains('active')))$('#btn-labels').click();
    btn('pin').setAttribute('aria-pressed',String(!hide));
  };
  btn('pin').setAttribute('aria-pressed','false');
  document.body.classList.add('tm-no-pins');
  content.addEventListener('click', e=>{
    if(e.target.closest('[data-local],[data-ride],[data-cam],[data-preset],#btn-map,#btn-screenshot,#btn-mode-118f,#btn-mode-3d,#sp-pass-cta,.sp-qbtn'))close();
  });
  content.addEventListener('change',e=>{if(e.target.matches('#cam-select'))close()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&active)close()});
  const head=sheet.querySelector('header');
  let origin;
  head.onpointerdown=e=>{
    if(e.target.closest('button'))return;
    origin=[e.clientX,e.clientY];
    head.setPointerCapture(e.pointerId);
  };
  head.onpointercancel=()=>origin=null;
  head.onpointerup=e=>{
    if(origin&&(e.clientY-origin[1]>40||(innerWidth>innerHeight&&e.clientX-origin[0]>40)))close();
    origin=null;
  };
  const clock=$('#sp-clk-orig');
  function tick(){btn('city').querySelector('time').textContent=clock.textContent}
  new MutationObserver(tick).observe(clock,{childList:true,characterData:true,subtree:true});
  tick();
  function layout(){
    if(!mq.matches)close();
    root.hidden=!mq.matches;
    document.body.classList.toggle('travel-mobile',mq.matches);
    update();
  }
  document.addEventListener('wander:language',update);
  mq.addEventListener('change',layout);
  layout();
};
