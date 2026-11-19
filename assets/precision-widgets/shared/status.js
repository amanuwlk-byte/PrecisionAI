/* Backend-driven status. A toggle alone never produces green.
   Backend calls:  PrecisionAI.status.report(featureId, 'active' | 'error' | 'pending')   (null clears)
   Dot state: feature off -> inactive (gray); on + no confirmation -> pending (pulsing gray);
   on + 'active' -> green; on + 'error' -> red. Footer/overall health is separate from per-feature status. */
(function(){
  const NS=window.PrecisionAI=window.PrecisionAI||{};
  const LABELS={active:'Active',inactive:'Inactive',pending:'Starting…',error:'Error'};
  const reports={},subs=new Set();
  const status=NS.status={
    LABELS,
    report(id,state){ if(state==null) delete reports[id]; else if(state in LABELS) reports[id]=state; status.refresh(); },
    resolve(id,enabled=true){ if(!enabled) return 'inactive'; const r=reports[id]; return r==='active'||r==='error'?r:'pending'; },
    subscribe(fn){ subs.add(fn); return ()=>subs.delete(fn); },
    refresh(){ subs.forEach(fn=>fn()); },
    bind(root){
      const paint=()=>root.querySelectorAll('[data-feature]').forEach(row=>{
        const dot=row.querySelector('.pai-dot'); if(!dot) return;
        const s=status.resolve(row.dataset.feature,row.dataset.enabled!=='false');
        dot.dataset.state=s; dot.setAttribute('role','img'); dot.setAttribute('aria-label',LABELS[s]); dot.title=LABELS[s];
      });
      paint(); return status.subscribe(paint);
    }
  };
  NS.esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  NS.widgets=NS.widgets||{};
})();
