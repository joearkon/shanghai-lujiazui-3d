// Keep the outgoing frame over the WebGL canvas until the first destination
// frame is drawn. The compositor can animate the cover during shader uploads.
export function shotDissolve(renderer) {
  const source = renderer.domElement, host = source.parentElement;
  const photo = document.createElement('canvas');
  photo.className = 'shot-photo';
  photo.setAttribute('aria-hidden', 'true');
  const badge = document.createElement('div');
  badge.className = 'shot-loading';
  badge.setAttribute('role', 'status');
  badge.innerHTML = '<i aria-hidden="true"></i><span></span>';
  document.body.append(badge);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const gl = renderer.getContext();
  let current, cover, reveal, sync;
  function clearFence() {
    if (sync) gl.deleteSync(sync);
    sync = null;
  }
  function finish(job) {
    if (current !== job) return;
    clearFence();
    cover?.cancel();
    reveal?.cancel();
    photo.remove();
    document.body.classList.remove('shot-changing');
    host.removeAttribute('aria-busy');
    badge.lastChild.textContent = '';
    current = null;
  }
  function go(key, title, apply) {
    const reuse = current && !current.fading;
    const job = current = {key};
    clearFence();
    reveal?.cancel();
    if (!reuse) {
      cover?.cancel();
      const scale = Math.min(1, 1200 / Math.max(source.width, source.height));
      photo.width = Math.max(1, Math.round(source.width * scale));
      photo.height = Math.max(1, Math.round(source.height * scale));
      photo.getContext('2d', {alpha:false})?.drawImage(source,0,0,photo.width,photo.height);
      host.append(photo);
      cover = photo.animate(reduced.matches ? [{opacity:1},{opacity:1}] : [
        {transform:'scale(1)', filter:'blur(0) brightness(1)'},
        {transform:'scale(1.045)', filter:'blur(6px) brightness(.68)'}
      ], {duration:reduced.matches?0:155,fill:'forwards',easing:'ease-out'});
    }
    badge.lastChild.textContent = title;
    document.body.classList.add('shot-changing');
    host.setAttribute('aria-busy','true');
    // A second click supersedes any outstanding switch.
    cover.finished.then(()=>{
      if (job !== current) return;
      try { apply(); job.applied = true; }
      catch (err) { finish(job); console.error(err); }
    }, ()=>{});
  }
  function rendered(now) {
    const job = current;
    if (!job?.applied || job.fading) return;
    if (!job.submitted) {
      job.submitted = now;
      sync = gl.fenceSync?.(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
      if (sync) gl.flush();
      return;
    }
    if (sync && now-job.submitted<1800 && gl.clientWaitSync(sync,0,0)===gl.TIMEOUT_EXPIRED) return;
    clearFence();
    job.fading = true;
    document.body.classList.remove('shot-changing');
    reveal = photo.animate([{opacity:1},{opacity:0}], {
      duration:reduced.matches?0:320,easing:'cubic-bezier(.2,.55,.32,1)',fill:'forwards'
    });
    reveal.finished.then(()=>finish(job),()=>{});
  }
  source.addEventListener('webglcontextlost',()=>{if(current)finish(current)});
  return {go,rendered,get key(){return current?.key;}};
}
