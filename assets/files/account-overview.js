(function(){const NS=PrecisionAI,E=NS.esc;
const IC={dashboard:'<rect x="3" y="3" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="2"/><rect x="3" y="13.5" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="2"/>',
 orders:'<path d="M12 3 3 8l9 5 9-5-9-5Z"/><path d="m3 12.5 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
 subscriptions:'<rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M6.5 14.5h4"/>',
 tickets:'<path d="M3 8.5A2.5 2.5 0 0 1 5.5 6h13A2.5 2.5 0 0 1 21 8.5V10a2 2 0 0 0 0 4v1.5a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 15.5V14a2 2 0 0 0 0-4Z"/>',
 logout:'<path d="M9 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h3"/><path d="M10 12h10m-4-4 4 4-4 4"/>'};
const DEF={title:'Account Overview',email:'user@precisionai.com',selected:'dashboard',
 items:[{id:'dashboard',label:'Dashboard'},{id:'orders',label:'Orders'},{id:'subscriptions',label:'Subscriptions'},{id:'tickets',label:'Tickets'},{id:'logout',label:'Logout'}]};
// Fixed widget: no drag handle, no collapse/dock API, never detaches.
NS.widgets.accountOverview={defaults:DEF,mount(host,props={}){
  const p=Object.assign({},DEF,props);
  host.innerHTML=`<section class="pai-card pai-acc" data-widget="account-overview" data-fixed="true">
  <header class="acc-head"><span class="acc-avatar"><svg viewBox="0 0 100 100" aria-label="Default profile picture"><circle cx="50" cy="50" r="50" fill="#2b3440"/><circle cx="50" cy="38" r="17" fill="#8d97a5"/><path d="M16 88c3-20 18-30 34-30s31 10 34 30a50 50 0 0 1-68 0Z" fill="#8d97a5"/></svg></span>
  <span class="acc-sep"></span><div class="acc-id"><h2>${E(p.title)}</h2><p>Logged in as ${E(p.email)}</p></div></header>
  <div class="acc-rule"></div>
  <nav class="acc-nav" aria-label="Account">${p.items.map(i=>`<button type="button" data-nav="${E(i.id)}"${i.id===p.selected?' aria-current="page"':''}><svg viewBox="0 0 24 24" aria-hidden="true">${IC[i.id]||''}</svg><i></i>${E(i.label)}</button>`).join('')}</nav></section>`;
  const el=host.firstElementChild;
  el.querySelectorAll('[data-nav]').forEach(b=>b.onclick=()=>{
    el.querySelectorAll('[data-nav]').forEach(x=>x.removeAttribute('aria-current'));b.setAttribute('aria-current','page');
    el.dispatchEvent(new CustomEvent('pai:account-nav',{bubbles:true,detail:b.dataset.nav}));});
  return{el,destroy(){host.innerHTML=''}};
}};})();
