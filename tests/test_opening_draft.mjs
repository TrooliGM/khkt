import test from 'node:test';
import assert from 'node:assert/strict';
import {saveOpeningDraft,loadOpeningDraft,bindOpeningDraft,clearOpeningDraft} from '../public/assets/opening-draft.js';
const values=new Map();globalThis.sessionStorage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
test('drafts require an owner and never cross owners or sessions',()=>{
 values.clear();saveOpeningDraft(null,'start',null,'unverified');assert.equal(values.size,0);
 saveOpeningDraft('owner-a','start',null,'private typed draft');assert.equal(loadOpeningDraft('owner-b','start',null),null);
 assert.equal(loadOpeningDraft('owner-a','different-entry',null),null);assert.equal(loadOpeningDraft('owner-a','start','different-session'),null);
 assert.equal(loadOpeningDraft('owner-a','start',null),'private typed draft');
 bindOpeningDraft('owner-a','different-entry','s2');assert.equal(loadOpeningDraft('owner-a','start',null),'private typed draft');
 bindOpeningDraft('owner-a','start','s1');assert.equal(loadOpeningDraft('owner-a','start',null),null);
 assert.equal(loadOpeningDraft('owner-a','new-url','s1'),'private typed draft');assert.equal(loadOpeningDraft('owner-a','start','s2'),null);
 clearOpeningDraft('owner-b');assert.equal(loadOpeningDraft('owner-a','new-url','s1'),'private typed draft');
 clearOpeningDraft('owner-a');assert.equal(loadOpeningDraft('owner-a','new-url','s1'),null);
});
test('explicit empty drafts, expiry, clock regression and malformed values are handled',()=>{
 values.clear();saveOpeningDraft('owner','start',null,'');assert.equal(loadOpeningDraft('owner','start',null),'');
 const key='bee.chat-opening-draft.v1.owner';
 for(const data of [{text:'expired',entry:'start',at:Date.now()-7200001},{text:'future',entry:'start',at:Date.now()+10000},{text:'x'.repeat(2001),entry:'start',at:Date.now()}]){
  values.set(key,JSON.stringify(data));assert.equal(loadOpeningDraft('owner','start',null),null);
 }
 values.set(key,'not-json');assert.equal(loadOpeningDraft('owner','start',null),null);
});
