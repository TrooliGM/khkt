// Only the public career catalog. Never cache conversations or authenticated data.
const results=new Map();
export async function careerResults(q,category,signal,request=fetch){
  signal?.throwIfAborted();
  const key=JSON.stringify([q,category]),cached=results.get(key);
  if(cached&&Date.now()-cached.at<60000)return cached.items;
  const page=async offset=>{
    const params=new URLSearchParams({q,category_id:category,offset:String(offset),limit:'24'});
    const response=await request('/api/career-library?'+params,{signal});
    const body=await response.json();
    if(!response.ok)throw new Error(typeof body.detail==='string'?body.detail:'Chưa tải được dữ liệu.');
    return body;
  };
  const first=await page(0),items=[...first.items];
  // Preserve catalog order while fetching at most three remaining pages together.
  for(let offset=24;offset<first.total;offset+=72){
    const offsets=[offset,offset+24,offset+48].filter(n=>n<first.total);
    const pages=await Promise.all(offsets.map(page));
    for(const data of pages)items.push(...data.items);
  }
  signal?.throwIfAborted();
  results.delete(key);results.set(key,{at:Date.now(),items});
  while(results.size>8)results.delete(results.keys().next().value);
  return items;
}
