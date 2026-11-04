// Approved demo: same selected grid slot, shorter button. Explore only.
export function insertCompactBack(host,{categories,category,columns,onBack}){
  const index=categories.findIndex(g=>g.category_id===category);
  if(index<0)return null;
  const slot=document.createElement('div');slot.className='bee-compact-back-slot';
  slot.style.gridRow=String(Math.floor(index/columns)+1);slot.style.gridColumn=String(index%columns+1);
  const button=document.createElement('button');button.type='button';button.className='bee-compact-back';button.dataset.mobileBack=category;
  button.setAttribute('aria-label','Quay về 12 nhóm nghề từ nhóm '+categories[index].name);
  const title=document.createElement('strong');title.textContent='← Quay về';
  const name=document.createElement('small');name.textContent=categories[index].name;
  button.append(title,name);slot.append(button);host.insertBefore(slot,host.children[index]||null);
  button.addEventListener('click',()=>{onBack();requestAnimationFrame(()=>host.querySelector(`[data-mobile-group="${CSS.escape(category)}"]`)?.focus({preventScroll:true}));});
  return button;
}
