(function(){const NS=PrecisionAI,E=NS.esc;
// col 1/2 on one shared row grid. Left: 5 rows. Right: 6 rows. key:null = a setting (toggle only, no key cap).
const DEF={title:'Key Binds',binds:[
 {id:'regular',label:'Regular Hotkey',key:'F1',on:true,col:1,row:1},{id:'ads2',label:'ADS Hotkey 2',key:'F2',on:false,col:1,row:2},
 {id:'sticky',label:'Sticky Aim Hotkey',key:'T',on:true,col:1,row:3},{id:'crosshair',label:'Crosshair Activation Hotkey',key:'C',on:false,col:1,row:4},
 {id:'disable-all',label:'Disable All Settings Hotkey',key:'F6',on:false,col:1,row:5},
 {id:'minimize',label:'Minimize Hotkey',key:'M',on:true,col:2,row:1},{id:'minimize-overlay',label:'Minimize Overlay Hotkey',key:'Insert',on:true,col:2,row:2},
 {id:'ignore-my-player',label:'Ignore My Player',key:null,on:true,col:2,row:3},{id:'ignore-non-enemy-class',label:'Ignore Non-Enemy Class',key:null,on:true,col:2,row:4},
 {id:'streamer',label:'Streamer Mode Hotkey',key:'F8',on:false,col:2,row:5},{id:'glider',label:'Glider Mode Hotkey',key:'G',on:true,col:2,row:6}]};
NS.widgets.keyBinds={defaults:DEF,mount(host,props={}){
  const p=Object.assign({},DEF,props);
  host.innerHTML=`<section class="pai-card pai-kb">
  <h2 class="kb-title" data-drag-handle>${E(p.title)}</h2>
  <div data-widget-body class="kb-grid">${p.binds.map(b=>`<div class="kb-row" data-bind-id="${E(b.id)}" style="grid-column:${b.col};grid-row:${b.row}"><span class="lab">${E(b.label)}</span><button type="button" class="pai-toggle" role="switch" aria-checked="${!!b.on}" aria-label="${E(b.label)}"></button>${b.key?`<span class="kb-key${b.key.length>3?' sm':''}">${E(b.key)}</span>`:'<span class="kb-key-slot"></span>'}</div>`).join('')}</div></section>`;
  const el=host.firstElementChild,widget=NS.makeWidget(el,{id:'key-binds'});
  el.querySelectorAll('.pai-toggle').forEach(t=>t.onclick=()=>{const on=t.getAttribute('aria-checked')!=='true';t.setAttribute('aria-checked',on);
    el.dispatchEvent(new CustomEvent('pai:toggle',{bubbles:true,detail:{bind:t.closest('.kb-row').dataset.bindId,enabled:on}}));});
  return{el,widget,destroy(){host.innerHTML=''}};
}};})();
