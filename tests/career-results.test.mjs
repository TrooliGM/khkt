import test from 'node:test';
import assert from 'node:assert/strict';
import {careerResults} from '../public/assets/career-results.js';

test('public catalog pages keep offset order despite out of order responses and reuse a completed result',async()=>{
  const calls=[];let inFlight=0,peak=0;
  const request=async url=>{
    const p=new URL(url,'http://localhost').searchParams,offset=Number(p.get('offset'));
    calls.push(offset);peak=Math.max(peak,++inFlight);
    await new Promise(r=>setTimeout(r,offset===24?12:1));inFlight--;
    return {ok:true,json:async()=>({total:100,items:Array.from({length:Math.min(24,100-offset)},(_,n)=>({career_id:String(offset+n)}))})};
  };
  const a=await careerResults('ordering-test','',new AbortController().signal,request);
  assert.deepEqual(a.map(x=>x.career_id),Array.from({length:100},(_,i)=>String(i)));
  assert.equal(peak,3);assert.deepEqual(calls,[0,24,48,72,96]);
  assert.deepEqual(await careerResults('ordering-test','',undefined,()=>assert.fail('Unexpected repeat request')),a);
});
test('cancelled or failed responses cannot populate the result cache',async()=>{
  const controller=new AbortController();
  const request=async()=>{controller.abort();return {ok:true,json:async()=>({total:1,items:[{career_id:'obsolete'}]})};};
  await assert.rejects(careerResults('cancel-test','',controller.signal,request),{name:'AbortError'});
  let retried=0;
  const result=await careerResults('cancel-test','',undefined,async()=>{retried++;return {ok:true,json:async()=>({total:1,items:[{career_id:'current'}]})};});
  assert.equal(retried,1);assert.equal(result[0].career_id,'current');
  await assert.rejects(careerResults('failure-test','',undefined,async()=>({ok:false,json:async()=>({detail:'Try again'})})),/Try again/);
});
