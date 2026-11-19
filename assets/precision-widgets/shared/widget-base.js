/* Dock / collapse / move API for Performance, Visuals and Key Binds. Dragging itself is not implemented yet:
   the launcher attaches pointer handling to [data-drag-handle] and calls moveTo/undock/dock.
   Emits a bubbling 'pai:widget' event ({id,type,docked,collapsed,x,y}) on every change. */
(function(){
  const NS=window.PrecisionAI=window.PrecisionAI||{};
  NS.makeWidget=function(el,{id}={}){
    el.dataset.widget=id; el.dataset.docked='true'; el.dataset.collapsed='false';
    const num=n=>parseFloat(el.style.getPropertyValue(n))||0;
    const emit=type=>el.dispatchEvent(new CustomEvent('pai:widget',{bubbles:true,detail:{id,type,
      docked:el.dataset.docked==='true',collapsed:el.dataset.collapsed==='true',x:num('--pai-x'),y:num('--pai-y')}}));
    const handle=el.querySelector('[data-drag-handle]');
    const sync=()=>handle&&handle.setAttribute('aria-expanded',String(el.dataset.collapsed!=='true'));
    const api={id,el,handle,
      collapse(){el.dataset.collapsed='true';sync();emit('collapse')},
      expand(){el.dataset.collapsed='false';sync();emit('expand')},
      toggleCollapse(){el.dataset.collapsed==='true'?api.expand():api.collapse()},
      moveTo(x,y){el.style.setProperty('--pai-x',x+'px');el.style.setProperty('--pai-y',y+'px');emit('move')},
      undock(x=0,y=0){el.dataset.docked='false';api.moveTo(x,y);emit('undock')},
      dock(){el.dataset.docked='true';el.style.removeProperty('--pai-x');el.style.removeProperty('--pai-y');emit('dock')}};
    sync(); return api;
  };
})();
