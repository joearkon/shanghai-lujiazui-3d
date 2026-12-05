// Bound network waits without skipping any scene content.
export async function withLoadTimeout(work,stage,timeoutMs=60_000){
 let timer;
 try{
  return await Promise.race([
   Promise.resolve().then(work),
   new Promise((_,reject)=>{timer=setTimeout(()=>{const error=new Error(stage);error.name='TimeoutError';reject(error)},timeoutMs)})
  ]);
 }finally{clearTimeout(timer)}
}
export function createOtaruLoading(getLang){
 const pct=document.querySelector('#load-progress'),bar=document.querySelector('#load-bar'),msg=document.querySelector('#load-msg');
 const SLOW_AFTER=15_000,RETRY_AFTER=30_000;
 const status=document.createElement('small'),hint=document.createElement('div'),actions=document.createElement('div');
 status.id='load-status';hint.id='load-hint';hint.setAttribute('aria-live','polite');status.style.cssText='font-size:12px;color:#adc6d8';hint.style.cssText='font-size:12px;line-height:1.6;color:#bed0dc;max-width:310px;padding:0 20px';
 pct.after(status,hint,actions);
 let failed=false,current='',value=0,stageStart=performance.now();
 const en=()=>getLang()==='en';
 const retry=document.createElement('button');retry.type='button';retry.style.cssText='min-height:44px;padding:8px 18px;font-size:13px';retry.dataset.loadRetry='';retry.onclick=()=>location.reload();
 const updateWait=()=>{const elapsed=performance.now()-stageStart;status.textContent=en()?`Waiting ${Math.floor(elapsed/1000)} s`:`已等待 ${Math.floor(elapsed/1000)} 秒`;const text=elapsed>=RETRY_AFTER?(en()?'Still preparing. You can keep waiting or reload.':'仍在准备，可以继续等待，也可以重新加载。'):elapsed>=SLOW_AFTER?(en()?'First visits or slower connections may take longer. Keep this page in the foreground.':'首次打开或网络较慢时可能需要久一些，请保持页面在前台。'):'';if(hint.textContent!==text)hint.textContent=text;if(elapsed>=RETRY_AFTER&&!retry.parentElement){retry.textContent=en()?'Reload':'重新加载';actions.append(retry)}};
 const ticker=setInterval(updateWait,1000);
 function progress(p){
  if(failed)return;
  value=Math.max(value,Math.min(100,Math.round(p)));
  pct.textContent=value+'%';bar.style.width=value+'%';
 }
 async function stage(p,zh,english){
  if(failed)throw new Error(current);
  current=en()?english:zh;stageStart=performance.now();retry.remove();hint.textContent='';updateWait();progress(p);msg.textContent=current+(en()?'…':'……');
  // Let the loading screen paint before synchronous geometry construction.
  await new Promise(resolve=>requestAnimationFrame(()=>setTimeout(resolve,0)));
 }
 return {
  progress,stage,
  async step(p,zh,english,work){await stage(p,zh,english);return withLoadTimeout(work,current)},
  complete(){if(failed)throw new Error(current);clearInterval(ticker);status.textContent=en()?'Ready':'准备完成';hint.textContent='';retry.remove();progress(100)},
  fail(error){
   if(failed)return;failed=true;clearInterval(ticker);hint.textContent=en()?'Reload to start a new attempt.':'重新加载后会重新尝试。';
   msg.textContent=error.name==='TimeoutError'
    ?(en()?`${current} timed out. Check your connection and retry.`:`${current}加载超时，请检查网络后重试。`)
    :error.name==='WebGLContextLostError'
     ?(en()?'The graphics connection was interrupted. Reload to retry.':'图形环境中断，请重新加载。')
     :(en()?`Could not finish ${current||'the winter scene'}. Reload to retry.`:`${current||'冬日场景'}未能完成，请重新加载。`);
   retry.textContent=en()?'Reload':'重新加载';
   pct.replaceChildren(retry);
  }
 };
}
