import test from 'node:test';
import assert from 'node:assert/strict';
import {withLoadTimeout} from '../web_viewer/otaru_loading.js';

test('a stalled scene dependency reports the failed stage',async()=>{
 await assert.rejects(withLoadTimeout(()=>new Promise(()=>{}),'cable car',15),error=>error.name==='TimeoutError'&&error.message==='cable car');
});
test('a completed asset returns unchanged and cancels its deadline',async()=>{
 const asset={scene:'full model'};
 assert.equal(await withLoadTimeout(()=>Promise.resolve(asset),'model'),asset);
});
test('an actual asset failure keeps its original error',async()=>{
 const error=new Error('texture: HTTP 404');
 await assert.rejects(withLoadTimeout(()=>Promise.reject(error),'forest',50),e=>e===error);
});
