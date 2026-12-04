"""Seekable local Route 9 and summit review. Optional --movie records WebGL."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,subprocess,base64
out=Path('qa_otaru/bus');out.mkdir(exist_ok=True,parents=True)
url='http://localhost:8765/otaru?from=shanghai&preset=otaru_ropeway&lang=zh&tod=day&scene=bus&motion=1'
setup="""async()=>{
  const {Vector3:V}=await import('three');
  window.w=otaruViewer;window.r=w.ride;window.b=r.bus;
  window.grab=([t,mode='bus'])=>new Promise(resolve=>{
    if(mode==='tour')r.seekTour(t);
    else r.seekBus((['top','photo','friends'].includes(mode)?480:0)+t);
    w.setPreset('otaru_ropeway',true);
    const st=r.stations[0],loc=(x,y,z)=>st.localToWorld(new V(x,y,z));
    function eye(p,q,f=43){
      w.camera.position.copy(p);w.controls.target.copy(q);w.camera.fov=f;
      w.controls.update();w.camera.updateProjectionMatrix();
    }
    if(mode==='over')eye(new V(-2207,232,2073),new V(-2194,196,2111),55);
    if(mode==='village')eye(new V(-2211,209,2147),new V(-2217,198.9,2123),44);
    if(mode==='studio')eye(new V(-2135,196,2139),new V(-2139,192,2122),39);
    if(mode==='facade')eye(new V(-2144,196,2139),new V(-2140,192,2122),42);
    if(mode==='top')eye(loc(19,15,51),loc(-10,-10,24),44);
    if(mode==='photo')eye(...r.photoPose());
    if(mode==='friends'){
      const p=r.summit.positions[0].clone().lerp(r.summit.positions[3],.46);
      eye(p.clone().add(loc(6,3.1,9).sub(loc(0,0,0))),p.setY(p.y+.96),18);
    }
    if(mode==='walk'){
      const p=b.positions[0].clone();eye(p.clone().add(new V(10,5,-7)),p.setY(p.y+.86),39);
    }
    requestAnimationFrame(()=>resolve(w.renderer.domElement.toDataURL('image/jpeg',.934).split(',')[1]));
  });
  const d={length:b.walks.getLength(),nearest:[999],topGap:[999],gate:[],moveOpen:0,poleGap:[999],arrivals:[0,0]};
  for(let t=0;t<144;t+=.2){
    b.update(b.epoch+t,true);r.yard.update(b.epoch+t,true,b.diag.gate);r.summit.update(t,true);
    const a=b.diag;
    for(const [x,z] of [[-86,-68],[-54.4,-62.3],[-6,-61],[18,-58],[43,-62],[-11,-76],[-10,-69],[-16,-98],[-21,-103],[-37,-102],[-42,-94],[-53,-65]]){
      const p=b.coach.worldToLocal(new V(x-2164,b.coach.position.y,z+2193));
      const gap=Math.hypot(Math.max(Math.abs(p.x)-5.39,0),Math.max(Math.abs(p.z)-1.42,0));
      if(gap<d.poleGap[0])d.poleGap=[gap,x,z,t];
    }
    for(let j=0;j<2;j++){
      const q=r.stations[1].worldToLocal(b.positions[j].clone());
      if(t>115&&Math.abs(q.z-12.3)<.45&&Math.abs(q.x+13)<1&&r.yard.openness>.99)d.arrivals[j]++;
    }
    if(a.front+a.middle>.001&&b.coach.position.distanceTo(b.stop.position)>.04)d.moveOpen++;
    if(a.gate>.99)d.gate.push(t);
    if(t>=34&&t<143){
      for(let j=0;j<2;j++)for(let k=0;k<8;k++){
        const p=b.positions[j],gap=p.distanceTo(r.yard.positions[k]);
        if(gap<d.nearest[0])d.nearest=[gap,t,j,k];
      }
    }
    for(let i=0;i<6;i++)for(let j=0;j<i;j++){
      const gap=r.summit.positions[i].distanceTo(r.summit.positions[j]);
      if(gap<d.topGap[0])d.topGap=[gap,t,i,j];
    }
  }
  d.skiToVisitor=[999];
  for(let t=0;t<2880;t+=.25){
    b.update(t,true);r.yard.update(t,true,b.diag.gate);
    if(b.diag.t<90||b.diag.t>137)continue;
    for(let i=0;i<2;i++)for(let j=6;j<8;j++){
      const gap=r.yard.positions[j].distanceTo(b.positions[i]);
      if(gap<d.skiToVisitor[0])d.skiToVisitor=[gap,t,j,i];
    }
  }
  // A party may be inside an unmodelled station corridor. It must never
  // be on the platform/in a cabin AND on either outdoor path simultaneously.
  d.duplicates=0;d.legs=[];
  for(let t=0;t<2880;t++){
    r.seekBus(t-b.epoch);
    const ids=r.exchange.diagnostics.guests.flat();
    if(t%720===400)d.legs.push(r.exchange.diagnostics.guests.map(g=>g.slice()));
    for(const [yard,indexes,top] of [[r.summit,[0,3],true],[r.yard,[6,7],false]]){
      const bothHome=t===727||t===2167;
      indexes.forEach((j,i)=>{
        if(yard.ids[j]!== (top?8:10)+i)throw Error('wrong group at photo spot');
        if(yard.positions[j].y>0)ids.push(yard.ids[j]);
        else if(bothHome||(top&&t===1435))throw Error('missing visitor');
      });
    }
    if(new Set(ids).size<ids.length)d.duplicates++;
  }
  d.gate=[d.gate[0],d.gate.at(-1)];return d;
}"""
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",args=['--use-angle=d3d11'])
 pg=b.new_page(viewport={'width':1280,'height':800})
 errs=[]
 def error(e):errs.append(str(e));print(str(e)[:550],flush=True)
 pg.on('pageerror',error);pg.on('console',lambda m:error(m.text) if m.type=='error' else None)
 pg.goto(url,wait_until='domcontentloaded')
 pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=60000)
 pg.evaluate('document.getElementById("ride-pause").click();document.body.classList.add("ui-hidden")')
 d=pg.evaluate(setup);print(d,flush=True)
 def grab(t,m='bus'):return base64.b64decode(pg.evaluate('o=>grab(o)',[t,m]))
 for m,ts in [('studio',[31]),('facade',[31]),('bus',[0,13,19,23,26,32,36,39,47,53,62,69,75,82,92,104,113,122,132,138]),('over',[38]),('walk',[61,72,85,95]),('village',[38]),('top',[56,63]),('tour',[5,14,22,31,41,46,51,63,77,93,108,118,123,129]),('friends',[38,44,50,61]),('photo',[54,58,63,71])]:
    for t in ts:
        (out/f'{m}{t}.jpg').write_bytes(grab(t,m))
        assert pg.evaluate('w.cameraSafe()')
 print('errors',errs,flush=True);assert not errs
 assert not d['moveOpen'] and min(d['arrivals'])>0 and d['poleGap'][0]>1
 assert d['duplicates']==0 and d['legs']==[[[8,9],[]],[[10,11],[]],[[],[10,11]],[[],[8,9]]]
 assert min(d[k][0] for k in ('skiToVisitor','nearest','topGap'))>.72
 if '--movie' in sys.argv or '--spots' in sys.argv:
    def movie(name,scenes):
        fps=24
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','pipe:0','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-preset','veryfast','-movflags','+faststart',str(out/(name+'.mp4'))],stdin=subprocess.PIPE)
        for mode,t0,t1,duration in scenes:
            for i in range(fps*duration):
                proc.stdin.write(grab(t0+(t1-t0)*i/(duration*fps),mode))
            print(name,mode,t0,flush=True)
        proc.stdin.close();assert proc.wait()==0
    if '--spots' in sys.argv:
        movie('PhotoSpots',[('tour',60,67,4),('tour',71,79,5),('tour',.4,7.9,5)])
        assert not errs
 if '--movie' in sys.argv:
    movie('Visitors',[
        ('tour',.65,7,4),('tour',11,19,3),('tour',30,38,5),('tour',38,48,4),
        ('tour',49,59,4),('tour',61,70,5),('tour',71,81,5),
        ('tour',91,99,4),('tour',99,109,4),('tour',109,119,4),('tour',120,129,3),
        ('tour',.5,6,3),('friends',44,52,4),('photo',54,64,6)])
    movie('Route9',[('bus',15,25,4),('village',25,32,4),('bus',32,43,7),
          ('bus',43,56.5,7),('bus',57,68,5),('over',68,78,4),('bus',78,86,3),
          ('bus',108,115,3),('bus',125,137,6)])
    assert not errs
 b.close()
