const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('splashBridge', {
  done: (mode) => {
    if (mode === 'intro' || mode === 'outro') ipcRenderer.send('precision-splash-done', mode);
  }
});
