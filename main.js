// Transparent Precision AI splash, driven by actual events rather than timers.
const {app,BrowserWindow,ipcMain}=require('electron');
const {spawn}=require('child_process');
const fs=require('fs'),path=require('path');
const root=__dirname,python=path.join(root,'.venv','Scripts','python.exe');
let splash,backend,uiReady=false,splashReady=false,exiting=false,quitting=false;
function closeSplash(){if(splash&&!splash.isDestroyed())splash.destroy();splash=null;}
function finish(){quitting=true;closeSplash();app.quit();}
function startSplash(mode){
 const asset=mode==='outro'?'precision-ai-disassemble-once.webm':'precision-ai-pingpong-loop.webp';
 if(!fs.existsSync(path.join(root,'assets',asset))){console.error('Missing animation:',asset);return false;}
 closeSplash();splashReady=false;
 splash=new BrowserWindow({width:300,height:300,center:true,show:false,frame:false,transparent:true,
 backgroundColor:'#00000000',alwaysOnTop:true,skipTaskbar:true,resizable:false,hasShadow:false,
 webPreferences:{preload:path.join(root,'splash-preload.js'),contextIsolation:true,nodeIntegration:false,
 sandbox:false,backgroundThrottling:false}});
 splash.setMenuBarVisibility(false);
 splash.webContents.on('did-fail-load',(_e,_c,reason)=>{console.error(reason);if(mode==='outro')finish();else startPython();});
 splash.loadFile(path.join(root,'splash.html'),{query:{mode}}).catch(e=>{console.error(e);if(mode==='outro')finish();else startPython();});
 return true;
}
function showMain(){if(uiReady&&splashReady&&!exiting)closeSplash();}
function startPython(){
 if(backend||exiting)return;
 if(!fs.existsSync(python)){console.error('Missing Python:',python);finish();return;}
 backend=spawn(python,['-u',path.join(root,'main.py'),'--no-animation','--electron-managed'],
 {cwd:root,windowsHide:true,stdio:['ignore','pipe','pipe']});
 let text='';backend.stdout.on('data',buf=>{
 text+=buf.toString();let i;while((i=text.indexOf('\n'))>=0){const line=text.slice(0,i).trim();text=text.slice(i+1);
 if(line==='PRECISION_AI_UI_READY'){uiReady=true;showMain();}else if(line)console.log('[Python]',line);}
 });
 backend.stderr.on('data',buf=>process.stderr.write(buf));
 backend.on('error',error=>{console.error(error);backend=null;startOutro();});
 backend.on('exit',code=>{backend=null;if(code)console.error('Python exited:',code);startOutro();});
}
function startOutro(){if(exiting)return;exiting=true;if(!startSplash('outro'))finish();}
app.whenReady().then(()=>{
 ipcMain.on('precision-splash',(event,state)=>{
 if(!splash||splash.isDestroyed()||event.sender!==splash.webContents)return;
 if(state==='intro-ready'&&!exiting){splashReady=true;splash.showInactive();startPython();showMain();}
 else if(state==='outro-ready'&&exiting)splash.showInactive();
 else if(state==='outro-ended'&&exiting)finish();
 else if(state==='error'){if(exiting)finish();else startPython();}
 });
 if(!startSplash('intro'))startPython();
});
app.on('before-quit',event=>{if(!quitting&&backend)event.preventDefault();});
app.on('window-all-closed',()=>{});
