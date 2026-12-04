"""Inspect the base approach and walking cycle. Optional --movie records the WebGL frames."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,subprocess,sys
out=Path('qa_otaru/yard');out.mkdir(parents=True,exist_ok=True)
url='http://localhost:8765/otaru?from=shanghai&preset=otaru_ropeway&tod=day&lang=zh&clean=1&'
setup="""async () => {
  window.w=otaruViewer;window.r=w.ride;window.y=r.yard;
  const {run}=await import('/tengu.js?v=28');
  const {Vector3:V}=await import('three');
  const local=(x,h,z)=>r.stations[1].localToWorld(new V(x,h,z));
  const lot=(x,h,z)=>new V(x-2164,h,z+2193);
  document.body.classList.add("ui-hidden");
  window.frame=(scene,t,move=0)=>{
    const top=(x,h,z)=>r.stations[0].localToWorld(new V(x,h,z));
    if(t>=300){r.startExchange(false,t-300);if(!r.paused)document.querySelector('#ride-pause').click();}
    else{
      if(r.sample.back){r.startExchange(true,0);if(!r.paused)document.querySelector('#ride-pause').click();}
      r.seek(run(t).d);
    }
    w.setPreset("otaru_ropeway",true);
    if(scene==='ride')return;
    const left=y.positions[0].clone(),s=move;
    const [eye,aim,fov]=scene==='summit'?
      [top(-4-s*2,-7,25+s*2),top(-13,-8.7,14.1+s*2.2),36]:
      scene==='upper'?[top(26-s*6,9,43),top(-10,-2,5),43]:
      scene==='bus'?[local(-31+s*5,0-s,45),local(-12.1,-7.32,23.58),37]:
      scene==='cars'?[local(-27+s*1.8,-5,34),local(-21,-8.8,23.8),31]:
      scene==='gate'?
      [local(-5.75-s*1.65,-4.6,25.5-s),local(-13,-6.74,15.18),34]:
      scene==='back'?[lot(-36.5+s*1.35,205.9,11),lot(-27.75+s*1.35,202.9,3.31),32]:
      [lot(-20+s*1.35,206.9-s*.47,13.22),lot(-28.11+s*1.8,202.43,2.33+s*.75),34];
    w.camera.position.copy(eye);w.controls.target.copy(aim);w.camera.fov=fov;
    w.controls.update();w.camera.updateProjectionMatrix();
  };
  window.grab=([scene,t,u])=>new Promise(resolve=>{
    frame(scene,t,u);
    requestAnimationFrame(()=>resolve(w.renderer.domElement.toDataURL("image/jpeg",.945).split(',')[1]));
  });
  const b=r.stations[1], inv=b.matrixWorld.clone().invert();
  const parked=w.scene.getObjectByName('Mogami street').children[0];
  const {Matrix4}=await import('three');
  const spaces=Array.from({length:parked.count},(_,i)=>{
    let m=new Matrix4();parked.getMatrixAt(i,m);return m.invert();
  });
  let nearest=999,carGap=999,doorMin=1,inward=0,outward=0;
  let prev=[];
  for(let t=0;t<=2880;t+=.125){
    y.update(t,true);
    y.positions.forEach((p,j)=>{
      const q=p.clone().applyMatrix4(inv);
      for(let i=0;i<j;i++)nearest=Math.min(nearest,p.distanceTo(y.positions[i]));
      for(const m of spaces){
        const a=p.clone().applyMatrix4(m);
        carGap=Math.min(carGap,Math.hypot(Math.max(0,Math.abs(a.x)-.84),Math.max(0,Math.abs(a.z)-2.02)));
      }
      if(Math.abs(q.x+13)<1.19&&Math.abs(q.z-12.3)<.68){
        doorMin=Math.min(doorMin,y.openness);
        if(prev[j]>=12.3&&q.z<12.3)inward++;
        if(prev[j]<12.3&&q.z>=12.3)outward++;
      }
      prev[j]=q.z;
    });
  }
  let inTop=0,outTop=0;
  const ti=r.stations[0].matrixWorld.clone().invert();prev=[];
  for(let t=.1;t<=2880.11;t+=.125){
    r.summit.update(t,true);
    r.summit.positions.forEach((p,j)=>{
      const q=p.clone().applyMatrix4(ti);
      for(let k=0;k<j;k++)nearest=Math.min(nearest,p.distanceTo(r.summit.positions[k]));
      if(Math.abs(q.z-12.30)<.65){
        doorMin=Math.min(doorMin,r.summit.openness);
        if(prev[j]>=12.30&&q.z<12.30)inTop++;
        if(prev[j]<12.30&&q.z>=12.30)outTop++;
      }
      prev[j]=q.z;
    });
  }
  return {inTop,outTop,nearest,carGap,doorMin,inward,outward,length:y.curve.getLength()};
}"""
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
 pg=b.new_page(viewport={'width':1280,'height':800})
 errors=[]
 def err(e):errors.append(str(e));print(str(e)[:450],flush=True)
 pg.on('console',lambda m:err(m.text) if m.type=='error' else None)
 pg.on('pageerror',err)
 pg.goto(url+'scene=arrival&still=1',wait_until='domcontentloaded')
 pg.wait_for_function('window.otaruViewer?.ready && !otaruViewer.isTransitioning()',timeout=65000)
 check=pg.evaluate(setup)
 print(check,flush=True)
 def grab(scene,t,u=0):
    return base64.b64decode(pg.evaluate('params=>grab(params)',[scene,t,u]))
 for scene,ts in [('ride',[282,284,287]),('lot',[284]),('back',[283,288]),('gate',[281,284,287,289,292]),('summit',[320,324,327,331]),('upper',[330]),('bus',[284]),('cars',[284])]:
    for t in ts:
        (out/f'{scene}{t}.jpg').write_bytes(grab(scene,t))
        assert pg.evaluate('w.cameraSafe()')
 print('errors',errors,flush=True)
 assert not errors
 assert check['nearest']>.72 and check['carGap']>.37 and check['doorMin']>.99
 assert check['inTop']==check['outTop']==98
 assert check['inward']==check['outward']==122
 if '--movie' in sys.argv:
    fps=24
    proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','pipe:0','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-preset','veryfast','-movflags','+faststart',str(out/'Tengu.mp4')],stdin=subprocess.PIPE)
    for scene,t,duration in [('ride',281,6),('lot',282,5),('cars',281,3),('bus',281,5),('gate',281,7),('upper',325,4),('summit',322,10)]:
        for i in range(fps*duration):
            proc.stdin.write(grab(scene,t+i/fps,i/(fps*duration)))
        print(scene,flush=True)
    proc.stdin.close();assert proc.wait()==0
 b.close()
