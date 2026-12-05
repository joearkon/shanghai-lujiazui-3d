import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

for (const entry of ['index.html','fast.html']) {
 const html=readFileSync(new URL(`../web_viewer/${entry}`,import.meta.url),'utf8');
 const dismiss=html.slice(html.indexOf('function dismissIntro('),html.indexOf("document.getElementById('btn-start-3d')"));
 for (const mode of ['3d','118f']) {
  for (const arrival of [false,true]) {
   test(`${entry}: ${mode} ${arrival?'flight arrival preserves shared playback':'manual entry starts music'}`,()=>{
    let plays=0;
    const context={introActive:true,controls:{},document:{body:{classList:{remove(){}}},getElementById(){return null}},startBgmSafe(){plays++},setMode(){},applyPreset(){}};
    runInNewContext(dismiss+`dismissIntro('${mode}'${arrival?',false':''});`,context);
    assert.equal(plays,arrival?0:1);
    assert.equal(context.introActive,false);
   });
  }
 }
}
