/* DEMO ONLY (used by the preview pages): pretends the backend confirmed these features. Do not ship. */
setTimeout(()=>['aim-smoothing','regular-fov','ads-fov','confidence','fov-circle','target-boxes','target-tracers','draw-outlines']
  .forEach(id=>PrecisionAI.status.report(id,'active')),900);
