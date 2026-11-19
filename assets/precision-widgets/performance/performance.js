(function(){const NS=PrecisionAI,E=NS.esc;
const DEF={aiFps:144,gameFps:144,input:'SendInput',inputs:['SendInput'],
  regular:{strength:80,confidence:20},ads:{strength:80,confidence:20},
  rows:[{id:'aim-smoothing',label:'Aim Smoothing',value:30},{id:'regular-fov',label:'Regular FOV',value:86},
        {id:'ads-fov',label:'ADS FOV',value:87},{id:'confidence',label:'Confidence',value:25}]};
const CHEV='<svg viewBox="0 0 24 24"><path d="M7 9.5 12 4.5l5 5M7 14.5l5 5 5-5"/></svg>';
const tile=(t,o)=>`<div class="perf-tile"><div class="t">${t}</div><div class="big">${o.strength}</div><div class="c"><span>Confidence</span><b>${o.confidence}</b></div></div>`;
NS.widgets.performance={defaults:DEF,mount(host,props={}){
  const p=Object.assign({},DEF,props);
  host.innerHTML=`<section class="pai-card pai-perf">
  <header class="perf-head" data-drag-handle>
    <div class="perf-col"><span class="perf-lab">AI FPS</span><span class="perf-num" data-bind="aiFps">${p.aiFps}</span></div>
    <div class="perf-mid"><span class="perf-in">Input:</span><div class="pai-select"><select data-bind="input" aria-label="Input method">${p.inputs.map(o=>`<option${o===p.input?' selected':''}>${E(o)}</option>`).join('')}</select>${CHEV}</div></div>
    <div class="perf-col right"><span class="perf-lab">In-Game FPS</span><span class="perf-num" data-bind="gameFps">${p.gameFps}</span></div>
  </header>
  <div data-widget-body>
    <div class="perf-tiles">${tile('Regular Strength',p.regular)}${tile('ADS Strength',p.ads)}</div>
    <ul class="perf-rows">${p.rows.map(r=>`<li data-feature="${E(r.id)}"><span class="pai-dot"></span><span>${E(r.label)}</span><b>${r.value}</b></li>`).join('')}</ul>
  </div></section>`;
  const el=host.firstElementChild,widget=NS.makeWidget(el,{id:'performance'}),unbind=NS.status.bind(el);
  const sel=el.querySelector('select');sel.onchange=()=>el.dispatchEvent(new CustomEvent('pai:input',{bubbles:true,detail:sel.value}));
  return{el,widget,update(v){for(const k in v){const n=el.querySelector(`[data-bind="${k}"]`);if(n&&n.tagName!=='SELECT')n.textContent=v[k]}},destroy(){unbind();host.innerHTML=''}};
}};})();
