// Precision AI — transparent Electron splash screen.
// If index.html is not present, runs a self-contained splash test only.
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');

let splash = null;
let mainWindow = null;
let introComplete = false;
let mainReady = false;
let quitting = false;

function openSplash(mode) {
  splash = new BrowserWindow({
    width: 300,
    height: 300,
    center: true,
    frame: false,
    transparent: true,
    backgroundColor: '#00000000',
    resizable: false,
    show: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    hasShadow: false,
    webPreferences: { nodeIntegration: false, contextIsolation: true, sandbox: false, preload: path.join(__dirname, 'splash-preload.js') }
  });
  splash.setMenuBarVisibility(false);
  splash.webContents.once('did-finish-load', () => {
    if (splash && !splash.isDestroyed()) splash.showInactive();
  });
  splash.loadFile(path.join(__dirname, 'splash.html'), { query: { mode } });
}

function closeSplash() {
  if (splash && !splash.isDestroyed()) splash.destroy();
  splash = null;
}

function showMainWhenReady() {
  if (!introComplete || !mainReady || !mainWindow || mainWindow.isDestroyed()) return;
  closeSplash();
  mainWindow.show();
  mainWindow.focus();
}

function startOutro() {
  if (quitting) return;
  quitting = true;
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.hide();
    mainWindow.destroy();
    mainWindow = null;
  }
  closeSplash();
  openSplash('outro');
}

app.whenReady().then(() => {
  ipcMain.on('precision-splash-done', (_event, mode) => {
    // Only accept messages from the actual splash window.
    if (!splash || splash.isDestroyed() || _event.sender !== splash.webContents) return;
    if (mode === 'intro') {
      introComplete = true;
      if (mainWindow) showMainWhenReady();
      else setTimeout(startOutro, 900); // Standalone test: show both animations.
    } else if (mode === 'outro') {
      closeSplash();
      app.quit();
    }
  });

  // Open splash first so it can render while the main UI loads.
  openSplash('intro');

  const mainPage = path.join(__dirname, 'index.html');
  if (!fs.existsSync(mainPage)) {
    console.log('No index.html found: playing splash test (assemble, hold, disassemble).');
    return;
  }

  // This automatically supports index.html if you add your real launcher later.
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    show: false,
    backgroundColor: '#080C14',
    webPreferences: { nodeIntegration: false, contextIsolation: true }
  });
  const mainLoaded = () => { mainReady = true; showMainWhenReady(); };
  mainWindow.once('ready-to-show', mainLoaded);
  mainWindow.webContents.once('did-finish-load', mainLoaded);
  mainWindow.webContents.on('did-fail-load', (_event, code, description) => {
    console.error('Main page failed to load:', code, description);
  });
  mainWindow.on('close', (event) => {
    if (!quitting) {
      event.preventDefault();
      startOutro();
    }
  });
  mainWindow.loadFile(mainPage);
});

app.on('window-all-closed', () => {
  // Do not quit between main-window dismissal and outro creation.
  if (quitting) return;
});
