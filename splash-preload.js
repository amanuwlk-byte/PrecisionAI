const {contextBridge,ipcRenderer}=require('electron');
const allowed=new Set(['intro-ready','outro-ready','outro-ended','error']);
contextBridge.exposeInMainWorld('splashBridge',{notify(state){if(allowed.has(state))ipcRenderer.send('precision-splash',state)}});
