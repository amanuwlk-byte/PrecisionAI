(function(){const NS=PrecisionAI,E=NS.esc;
const DEF={title:'Visuals',
  toggles:[{id:'fov-circle',label:'FOV Circle',on:true},{id:'target-boxes',label:'Target Boxes',on:true},
           {id:'target-tracers',label:'Target Tracers',on:true},{id:'draw-outlines',label:'Draw Outlines',on:true}],
  selects:[{id:'aim-bone',label:'Aim Bone',value:'Head',options:['Head']},{id:'boxes-type',label:'Boxes Type',value:'Regular',options:['Regular']}]};
const CHEV='<svg viewBox="0 0 24 24"><path d="M7 9.5 12 4.5l5 5M7 14.5l5 5 5-5"/></svg>';
NS.widgets.visuals={defaults:DEF,mount(host,props={}){
  const p=Object.assign({},DEF,props);
  host.innerHTML=`<section class="pai-card pai-vis">
  <h2 class="vis-title" data-drag-handle>${E(p.title)}</h2>
  <div data-widget-body>
    <ul class="vis-rows">${p.toggles.map(t=>`<li data-feature="${E(t.id)}" data-enabled="${!!t.on}"><span class="pai-dot"></span><span>${E(t.label)}</span><button type="button" class="pai-toggle" role="switch" aria-checked="${!!t.on}" aria-label="${E(t.label)}"></button></li>`).join('')}</ul>
    <div class="vis-rule"></div>
    ${p.selects.map(s=>`<div class="vis-sel"><span>${E(s.label)}</span><div class="pai-select"><select data-select="${E(s.id)}" aria-label="${E(s.label)}">${s.options.map(o=>`<option${o===s.value?' selected':''}>${E(o)}</option>`).join('')}</select>${CHEV}</div></div>`).join('')}
  </div></section>`;
  const el=host.firstElementChild,widget=NS.makeWidget(el,{id:'visuals'}),unbind=NS.status.bind(el);
  el.querySelectorAll('.pai-toggle').forEach(b=>b.onclick=()=>{
    const row=b.closest('li'),on=b.getAttribute('aria-checked')!=='true';
    b.setAttribute('aria-checked',on);row.dataset.enabled=on;NS.status.report(row.dataset.feature,null); // wait for backend confirmation
    el.dispatchEvent(new CustomEvent('pai:toggle',{bubbles:true,detail:{feature:row.dataset.feature,enabled:on}}));});
  el.querySelectorAll('select').forEach(s=>s.onchange=()=>el.dispatchEvent(new CustomEvent('pai:select',{bubbles:true,detail:{id:s.dataset.select,value:s.value}})));
  return{el,widget,destroy(){unbind();host.innerHTML=''}};
}};})();
