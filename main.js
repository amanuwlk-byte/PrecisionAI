// Precision AI: Electron owns the transparent splash; PySide6 owns the existing tabs.
const { app, BrowserWindow, ipcMain } = require('electron');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const root = __dirname;
const python = path.join(root, '.venv', 'Scripts', 'python.exe');
let splash = null;
let backend = null;
let introFinished = false;
let uiReady = false;
let shuttingDown = false;
let outroStarted = false;
let pendingExit = false;

function splashFile(name) {
  return path.join(root, 'assets', name);
}

// Animated WebP ANIM.loopCount: 0 = infinite, 1 = play exactly once.
// Safely repair only the two splash animations in the app's own assets.
function enforceOneShotWebP(filename) {
  const filenameOnDisk = splashFile(filename);
  if (!fs.existsSync(filenameOnDisk)) return;
  const data = fs.readFileSync(filenameOnDisk);
  if (data.toString('ascii', 0, 4) !== 'RIFF' ||
      data.toString('ascii', 8, 12) !== 'WEBP') {
    console.error('Invalid animated WebP:', filename);
    return;
  }
  let offset = 12;
  while (offset + 8 <= data.length) {
    const tag = data.toString('ascii', offset, offset + 4);
    const length = data.readUInt32LE(offset + 4);
    if (length > data.length - offset - 8) break;
    if (tag === 'ANIM' && length >= 6) {
      const loopAt = offset + 12;
      if (data.readUInt16LE(loopAt) !== 1) {
        data.writeUInt16LE(1, loopAt);
        try { fs.writeFileSync(filenameOnDisk, data); }
        catch (error) { console.error('Cannot set WebP to one-shot:', error); }
      }
      return;
    }
    offset += 8 + length + (length & 1);
  }
  console.error('Missing ANIM chunk:', filename);
}

function closeSplash() {
  if (splash && !splash.isDestroyed()) splash.destroy();
  splash = null;
}

function createSplash(mode) {
  const filename = mode === 'outro'
    ? 'precision-ai-disassemble.webp'
    : 'precision-ai-assemble.webp';

  if (!fs.existsSync(splashFile(filename))) {
    console.error('Missing splash asset:', splashFile(filename));
    return false;
  }

  closeSplash();
  splash = new BrowserWindow({
    width: 300, height: 300, center: true, show: false,
    frame: false, transparent: true, backgroundColor: '#00000000',
    alwaysOnTop: true, skipTaskbar: true, resizable: false,
    hasShadow: false,
    webPreferences: {
      preload: path.join(root, 'splash-preload.js'),
      contextIsolation: true, nodeIntegration: false, sandbox: false,
      backgroundThrottling: false
    }
  });
  splash.setMenuBarVisibility(false);
  splash.webContents.once('did-finish-load', () => {
    if (splash && !splash.isDestroyed()) splash.showInactive();
  });
  splash.webContents.on('did-fail-load', (_e, _code, reason) => {
    console.error('Splash failed:', reason);
    if (mode === 'intro') {
      introFinished = true;
      startPython();
    } else app.quit();
  });
  splash.loadFile(path.join(root, 'splash.html'), { query: { mode } });
  return true;
}

function handoffIfReady() {
  if (!introFinished || !uiReady || shuttingDown) return;
  closeSplash();
}

function startPython() {
  if (backend || shuttingDown) return;
  if (!fs.existsSync(python)) {
    console.error('Python environment missing:', python);
    console.error('Run Launch-Preview.bat to prepare the Python environment.');
    closeSplash();
    app.quit();
    return;
  }
  backend = spawn(python, ['-u', path.join(root, 'main.py'), '--no-animation', '--electron-managed'], {
    cwd: root, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe']
  });
  let stdoutBuffer = '';
  backend.stdout.on('data', (chunk) => {
    stdoutBuffer += chunk.toString();
    let end;
    while ((end = stdoutBuffer.indexOf('\n')) !== -1) {
      const line = stdoutBuffer.slice(0, end).trim();
      stdoutBuffer = stdoutBuffer.slice(end + 1);
      if (line === 'PRECISION_AI_UI_READY') {
        uiReady = true;
        handoffIfReady();
      } else if (line) console.log('[PrecisionAI]', line);
    }
  });
  backend.stderr.on('data', (chunk) => process.stderr.write(chunk));
  backend.on('error', (error) => {
    console.error('Unable to start Python launcher:', error);
    backend = null;
    startOutro();
  });
  backend.on('exit', (code) => {
    backend = null;
    if (code && !shuttingDown) console.error('Python launcher exited:', code);
    startOutro();
  });
}

function startOutro() {
  if (outroStarted) return;
  shuttingDown = true;
  outroStarted = true;
  closeSplash();
  if (!createSplash('outro')) app.quit();
}

app.whenReady().then(() => {
  enforceOneShotWebP('precision-ai-assemble.webp');
  enforceOneShotWebP('precision-ai-disassemble.webp');
  // Only the splash renderer may report animation completion.
  ipcMain.on('precision-splash-done', (event, mode) => {
    if (!splash || splash.isDestroyed() || event.sender !== splash.webContents) return;
    if (mode === 'intro' && !shuttingDown) {
      introFinished = true;
      startPython();
      handoffIfReady();
    } else if (mode === 'outro' && shuttingDown) {
      closeSplash();
      pendingExit = true;
      app.quit();
    }
  });

  // The Python window is created only after the intro assembles.
  if (!createSplash('intro')) {
    introFinished = true;
    startPython();
  }
});

app.on('before-quit', (event) => {
  if (pendingExit) return;
  if (backend) {
    event.preventDefault();
    // Do not terminate the user's PySide6 app without its normal close handling.
    // Close it using its own X button; Electron exits when Python finishes.
    console.log('Close the Precision AI window to exit.');
  }
});
app.on('window-all-closed', () => {
  // Electron's splash window may close before the Python window.
  // Keep the Electron controller alive until the Python app exits.
});
