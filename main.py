"""Precision AI — local, simulated desktop design preview."""
import sys
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, QTimer, QEvent, QSize
from PySide6.QtGui import QColor, QPixmap, QPalette, QImage, QPainter, QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QFrame, QComboBox, QSlider, QLineEdit, QMessageBox, QColorDialog, QScrollArea, QGridLayout)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput, QVideoSink

from account_visual import AccountVisual, icon

ROOT = Path(__file__).resolve().parent
STYLE = '''
QWidget { color:#d8e0ec; font-family:"Segoe UI", "Arial"; font-size:13px; }
QMainWindow, QWidget#shell, QWidget#scrollBody, QWidget#scrollViewport { background:#0e1923; }
QWidget#installer { background:#181818; }
QFrame#title, QFrame#footer { background:#172b3d; border:1px solid #41566b; }
QWidget#mainNav { background:#0d1c2a; border-bottom:1px solid #40566a; }
QPushButton#discordShortcut { background:transparent; border:0; padding:3px; }
QPushButton#licenseShortcut { background:transparent; border:1px solid #41566b; border-radius:8px; padding:5px 14px; font-size:13px; }
QFrame#titleDivider { background:#506174; }
QPushButton { background:#192631; border:1px solid #4a5969; border-radius:7px; padding:4px 10px; }
QPushButton:hover { background:#283f52; border-color:#55b9fa; }
QPushButton:checked { background:#203c50; border:1px solid #38b4ef; color:#eef7ff; }
QPushButton#primary { background:#43b3f7; color:#072036; border:1px solid #70c9fb; font-weight:600; padding:8px 15px; }
QPushButton#nav { background:transparent; border:0; border-right:1px solid #31465a; border-bottom:3px solid transparent; border-radius:0; padding:11px 3px 8px; color:#dbe4ef; font-size:12px; }
QPushButton#nav:checked { border-bottom:3px solid #38c3fb; color:#ffffff; }
QPushButton#plain { background:transparent; border:0; color:#aeb9ca; }
QLabel#heading { font-size:21px; font-weight:600; }
QLabel#muted { color:#a7b4c5; font-size:12px; }
QFrame#panel { border:1px solid #40515f; border-radius:11px; background:transparent; }
QComboBox, QLineEdit { background:#192631; color:#d8e0ec; border:1px solid #697b8b; border-radius:6px; padding:4px 8px; min-height:21px; }
QComboBox QAbstractItemView { background:#1e2c39; color:white; selection-background-color:#28668a; }
QSlider::groove:horizontal { height:6px; background:#3a4856; border-radius:3px; }
QSlider::sub-page:horizontal { background:#36b6f2; border-radius:3px; }
QSlider::handle:horizontal { background:#e8f8ff; border:3px solid #31a8e6; width:16px; margin:-7px 0; border-radius:10px; }
QToolTip { background:#203443; color:white; }
QScrollBar:vertical { background:#14222d; width:10px; margin:0; }
QScrollBar::handle:vertical { background:#4a6174; min-height:24px; border-radius:4px; }
QScrollBar:horizontal { background:#14222d; height:10px; margin:0; }
QScrollBar::handle:horizontal { background:#4a6174; min-width:24px; border-radius:4px; }
QScrollBar::add-line, QScrollBar::sub-line { width:0; height:0; }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent; }
'''

def box(parent=None, horizontal=False, margins=0, spacing=10):
    w=QWidget(parent); l=(QHBoxLayout if horizontal else QVBoxLayout)(w); l.setContentsMargins(*([margins]*4)); l.setSpacing(spacing); return w,l

def label(text, name=None):
    w=QLabel(text)
    if name: w.setObjectName(name)
    return w

def button(text, fn=None, name=None):
    w=QPushButton(text)
    if name:w.setObjectName(name)
    if fn:w.clicked.connect(fn)
    return w

class AnimationSurface(QWidget):
    """Fit original frames over their own edge color, without black player bars."""
    def __init__(self):
        super().__init__()
        self._sink=QVideoSink(self)
        self._sink.videoFrameChanged.connect(self.accept_frame)
        self.clear()

    def videoSink(self):
        return self._sink

    def clear(self):
        self._image=QImage()
        self._background=QColor('#111011')
        self.update()

    def accept_frame(self,frame):
        if not frame.isValid():return
        image=frame.toImage()
        if image.isNull():return
        self._image=image
        # Sampling at runtime also follows decoder color differences across OSes.
        self._background=image.pixelColor(0,0)
        self.update()

    def paintEvent(self,event):
        painter=QPainter(self)
        painter.fillRect(self.rect(),self._background)
        if not self._image.isNull():
            fitted=self._image.size().scaled(self.size(),Qt.AspectRatioMode.KeepAspectRatio)
            target=self.rect();target.setSize(fitted);target.moveCenter(self.rect().center())
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.drawImage(target,self._image)

class Preview(QMainWindow):
    def __init__(self, animations=True):
        super().__init__(); self.setWindowTitle('Precision AI — Desktop Preview'); self.setWindowIcon(QIcon(str(ROOT/'assets'/'precision-ai.ico'))); self.resize(750,500); self.setMinimumSize(420,320)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.allow_close=False; self.exiting=False; self.animations=animations; self.groups=[]; self.defaults=[]; self.drag_offset=None
        self.stack=QStackedWidget(); self.setCentralWidget(self.stack); self.setMouseTracking(True); QApplication.instance().installEventFilter(self)
        self.main=self.build_main(); self.stack.addWidget(self.main)
        self.license=self.build_support(False); self.support=self.build_support(True)
        self.license=self.scroll_page(self.license);self.support=self.scroll_page(self.support);self.stack.addWidget(self.license); self.stack.addWidget(self.support)
        self.movie=AnimationSurface(); self.stack.addWidget(self.movie)
        self.player=QMediaPlayer(self); self.audio=QAudioOutput(self); self.player.setAudioOutput(self.audio); self.player.setVideoSink(self.movie.videoSink())
        self.player.mediaStatusChanged.connect(self.media_status); self.player.errorOccurred.connect(self.media_error)
        for child in self.findChildren(QWidget):child.setMouseTracking(True)
        if animations:
            self.stack.setCurrentWidget(self.movie);QTimer.singleShot(100,lambda:self.play_movie(False))

    def scroll_page(self, content):
        if not content.objectName():content.setObjectName('scrollBody')
        scroll=QScrollArea();scroll.viewport().setObjectName('scrollViewport');scroll.setFrameShape(QFrame.Shape.NoFrame);scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { background:#0e1923; border:0; }')
        content.setMinimumWidth(650)
        # Preserve the layout's natural height; scroll instead of squeezing controls.
        content.setMinimumHeight(content.minimumSizeHint().height())
        palette=content.palette();palette.setColor(QPalette.ColorRole.Window,QColor('#181818' if content.objectName()=='installer' else '#0e1923'));content.setPalette(palette);content.setAutoFillBackground(True);scroll.viewport().setPalette(palette);scroll.viewport().setAutoFillBackground(True)
        scroll.setWidget(content);return scroll

    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,'tabs'):
            columns=5 if self.width()>=650 else 3
            for i,b in enumerate(self.tabs):self.nav_layout.addWidget(b,i//columns,i%columns)

    def eventFilter(self,obj,event):
        # Native OS resize handles on the frameless design's outer edges.
        if event.type() in (QEvent.Type.MouseMove,QEvent.Type.MouseButtonPress) and isinstance(obj,QWidget) and obj.window() is self:
            point=self.mapFromGlobal(event.globalPosition().toPoint());edges=Qt.Edge(0);margin=6
            if point.x()<margin:edges|=Qt.Edge.LeftEdge
            elif point.x()>=self.width()-margin:edges|=Qt.Edge.RightEdge
            if point.y()<margin:edges|=Qt.Edge.TopEdge
            elif point.y()>=self.height()-margin:edges|=Qt.Edge.BottomEdge
            if edges and event.type()==QEvent.Type.MouseButtonPress and event.button()==Qt.MouseButton.LeftButton:
                handle=self.windowHandle()
                if handle and handle.startSystemResize(edges):return True
            if edges:
                diagonal=bool(edges & (Qt.Edge.LeftEdge|Qt.Edge.RightEdge)) and bool(edges & (Qt.Edge.TopEdge|Qt.Edge.BottomEdge))
                cursor=Qt.CursorShape.SizeFDiagCursor if diagonal and (bool(edges & Qt.Edge.LeftEdge)==bool(edges & Qt.Edge.TopEdge)) else Qt.CursorShape.SizeBDiagCursor if diagonal else Qt.CursorShape.SizeHorCursor if edges & (Qt.Edge.LeftEdge|Qt.Edge.RightEdge) else Qt.CursorShape.SizeVerCursor
                obj.setCursor(cursor)
            else:obj.unsetCursor()
        return super().eventFilter(obj,event)

    def notice(self,text='This action is simulated. No backend operation was performed.'):
        QMessageBox.information(self,'Precision AI — Preview',text)

    def titlebar(self, installer=False):
        w=QFrame(); w.setObjectName('title'); w.setFixedHeight(44)
        l=QHBoxLayout(w); l.setContentsMargins(14,3,12,3); l.setSpacing(12)
        if installer:
            w.setStyleSheet('QFrame#title { background:#131313; border-bottom:1px solid #5a809c; }')
            l.addWidget(label('Precision AI','heading'))
        else:
            brand=QLabel('PRECISION AI')
            brand.setStyleSheet('color:#f2f7ff;font-family:"Segoe UI",Arial;font-size:23px;font-weight:800;letter-spacing:1px;')
            l.addWidget(brand)
        l.addStretch()
        if not installer:
            discord=button('',lambda:self.notice('Discord support link has not been configured in this preview.'),'discordShortcut')
            discord.setIcon(icon('Discord','#f1f6ff'));discord.setIconSize(QSize(26,26))
            discord.setToolTip('Discord support')
            l.addWidget(discord)
            divider=QFrame();divider.setObjectName('titleDivider');divider.setFixedSize(1,23);l.addWidget(divider)
            l.addWidget(button('License',lambda:self.stack.setCurrentWidget(self.license),'licenseShortcut'))
        l.addWidget(button('−',self.showMinimized,'plain'))
        l.addWidget(button('×',self.close,'plain'))
        w.mousePressEvent=self.drag_start; w.mouseMoveEvent=self.drag_move
        return w

    def drag_start(self,e):
        if e.button()==Qt.MouseButton.LeftButton:self.drag_offset=e.globalPosition().toPoint()-self.frameGeometry().topLeft()
    def drag_move(self,e):
        if e.buttons() & Qt.MouseButton.LeftButton and self.drag_offset is not None:self.move(e.globalPosition().toPoint()-self.drag_offset)

    def segment(self,options,selected=0):
        w,l=box(horizontal=True,spacing=0); buttons=[]
        for i,text in enumerate(options):
            b=button(text); b.setCheckable(True); b.setChecked(i==selected); b.setMinimumWidth(44); l.addWidget(b); buttons.append(b)
        def choose(index):
            for i,b in enumerate(buttons):b.setChecked(i==index)
        for i,b in enumerate(buttons):b.clicked.connect(lambda checked=False,i=i:choose(i))
        self.groups.append(buttons); self.defaults.append(lambda:choose(selected)); w.buttons=buttons
        return w

    def row(self,l,text,control,sub=None):
        w,r=box(horizontal=True,spacing=12); names,n=box(spacing=0); n.addWidget(label(text));
        if sub:n.addWidget(label(sub,'muted'))
        r.addWidget(names,1); r.addWidget(control); w.setMinimumHeight(38 if sub else 28); l.addWidget(w)
        line=QFrame();line.setFrameShape(QFrame.Shape.HLine);line.setStyleSheet('color:#354552');l.addWidget(line)
        return w

    def combo(self,options):
        c=QComboBox();c.addItems(options);c.setMinimumWidth(165);self.defaults.append(lambda:c.setCurrentIndex(0));return c

    def pager(self,stack):
        w,l=box(horizontal=True);l.addStretch(); left=button('‹');right=button('›'); w.left=left;w.right=right;stack.pager=w; count=label('1 of 2');l.addWidget(left);l.addWidget(count);l.addWidget(right);l.addStretch()
        def turn(delta):stack.setCurrentIndex((stack.currentIndex()+delta)%2)
        left.clicked.connect(lambda:turn(-1));right.clicked.connect(lambda:turn(1));stack.currentChanged.connect(lambda i:count.setText(f'{i+1} of 2'))
        return w

    def build_main(self):
        w=QWidget();w.setObjectName('shell');l=QVBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(0);l.addWidget(self.titlebar())
        nav=QWidget();nav.setObjectName('mainNav');n=QGridLayout(nav);n.setContentsMargins(0,0,0,0);n.setHorizontalSpacing(0);n.setVerticalSpacing(0);self.nav_layout=n; self.tabs=[]; self.pages=QStackedWidget()
        for column in range(5):n.setColumnStretch(column,1)
        for i,text in enumerate(['DASHBOARD','CONFIGURATIONS','INPUT SUPPORT','ACCOUNT','SETTINGS']):
            b=button(text,name='nav');b.setCheckable(True);b.clicked.connect(lambda checked=False,i=i:self.navigate(i));n.addWidget(b,0,i);self.tabs.append(b)
        l.addWidget(nav);self.pages.addWidget(self.scroll_page(self.build_customer_dashboard()));self.pages.addWidget(QWidget());self.pages.addWidget(self.scroll_page(self.build_input()));self.account_visual=AccountVisual();self.pages.addWidget(self.account_visual);self.pages.addWidget(self.scroll_page(self.build_settings()));l.addWidget(self.pages,1)
        foot=QFrame();foot.setObjectName('footer');f=QHBoxLayout(foot);f.setContentsMargins(12,9,12,9)
        inactive=label('●  INACTIVE');inactive.setStyleSheet('color:#9caec5; border:1px solid #405064; border-radius:7px;padding:4px 8px;');f.addWidget(inactive);f.addStretch();f.addWidget(button('Reset All',self.reset_all,'plain'));f.addWidget(button('Apply Settings',lambda:self.notice('Preview settings applied for this session. No drivers, system settings, or backend services were changed.'),'primary'));l.addWidget(foot)
        self.navigate(0);return w

    def navigate(self,index):
        self.pages.setCurrentIndex(index)
        for i,b in enumerate(self.tabs):b.setChecked(i==index)

    def reset_all(self):
        for reset in self.defaults:reset()
        self.notice('Preview controls reset to their initial values.')

    def build_input(self):
        w,l=box(margins=12,spacing=6);l.addWidget(label('Input Support','heading'))
        panel=QFrame();panel.setObjectName('panel');p=QVBoxLayout(panel);p.setContentsMargins(8,8,8,8)
        self.driver_buttons=[]
        for i,text in enumerate(['●   ViGEmBus Driver\n     Installed v1.17.333.0\n     No controller connected.\n     Older than 1.22.0 - update for the latest fixes','●   Windows SendInput API\n     Native Win32 (winuser.h)\n     Synthesizes keystrokes, mouse motions, and button clicks']):
            b=button(text);b.setCheckable(True);b.setStyleSheet('text-align:left;padding:6px 12px;');b.clicked.connect(lambda checked=False,i=i:self.input_pages.setCurrentIndex(i));p.addWidget(b);self.driver_buttons.append(b)
        self.uninstall=button('Uninstall',lambda:self.notice('Driver removal is simulated. ViGEmBus was not uninstalled.'),'plain');self.uninstall.setParent(self.driver_buttons[0]);self.uninstall.setGeometry(180,20,75,23);self.uninstall.setStyleSheet('color:#55b9fa;text-decoration:underline;background:transparent;border:0;padding:0;font-size:12px;');l.addWidget(panel)
        self.input_pages=QStackedWidget()
        a,al=box(spacing=5);al.addWidget(label('No controller detected','muted'))
        self.row(al,'Controller glyphs',self.segment(['Auto','Xbox','PS'],2));self.row(al,'Input mode',self.segment(['Auto','Xbox','PS','Generic'],2));self.row(al,'Emulated pad (what the game sees)',self.segment(['Auto','Xbox','DS4'],2));self.row(al,'Forward rumble to physical pad',self.segment(['Off','On']))
        al.addStretch();self.input_pages.addWidget(a)
        b,bl=box(spacing=5);self.row(bl,'Keyboard & mouse macros',self.segment(['Off','On'],1));self.row(bl,'Input method',self.segment(['Virtual Key','Scan Code','Both'],1));self.row(bl,'Block physical input during playback',self.segment(['Off','On']));bl.addStretch();self.input_pages.addWidget(b)
        l.addWidget(self.pager(self.input_pages));l.addWidget(self.input_pages,1)
        self.input_pages.currentChanged.connect(self.update_drivers);self.update_drivers(0)
        lang,r=box(horizontal=True);r.addStretch();r.addWidget(label('Language'));r.addWidget(self.combo(['English','Spanish','French','German']));l.addWidget(lang)
        return w

    def update_drivers(self,index):
        for i,b in enumerate(self.driver_buttons):
            b.setChecked(i==index)
            if i==0:b.setText('●   ViGEmBus Driver'+ ('\n     Installed v1.17.333.0\n     No controller connected.\n     Older than 1.22.0 - update for the latest fixes' if index==0 else ''))
            else:b.setText('●   Windows SendInput API'+ ('\n     Native Win32 (winuser.h)\n     Synthesizes keystrokes, mouse motions, and button clicks' if index==1 else ''))
        # Driver management is deliberately unavailable in this preview.
        self.uninstall.setVisible(index==0)
        self.driver_buttons[0].setToolTip('Preview only — no drivers are installed or uninstalled.')

    def build_customer_dashboard(self):
        w,l=box(margins=24,spacing=10);l.addWidget(label('Customer Dashboard','heading'));l.addWidget(label('Logged in as customer01@example.com','muted'))
        area,r=box(horizontal=True);panel=QFrame();panel.setObjectName('panel');panel.setMaximumWidth(360);p=QVBoxLayout(panel);p.setContentsMargins(17,17,17,17);p.setSpacing(10);self.customer_buttons=[]
        def choose(i):
            for j,b in enumerate(self.customer_buttons):b.setChecked(j==i)
            if i==4:self.notice('Logout selected in the preview. No account session was ended.')
        for i,text in enumerate(['Dashboard','Orders','Subscriptions','Tickets','Logout']):
            b=button(text);b.setCheckable(True);b.setChecked(i==0);b.setMinimumHeight(34);b.setStyleSheet('text-align:left;font-size:18px;border:0;');b.clicked.connect(lambda checked=False,i=i:choose(i));p.addWidget(b);self.customer_buttons.append(b)
        r.addWidget(panel);r.addStretch();l.addWidget(area);l.addStretch();return w

    def section(self,l,text):
        l.addWidget(label('━  '+text))

    def build_settings(self):
        w,l=box(margins=12,spacing=5);self.settings_pages=QStackedWidget();self.settings_pages.addWidget(self.build_general());self.settings_pages.addWidget(self.build_debug());l.addWidget(self.settings_pages,1);l.addWidget(self.pager(self.settings_pages));return w

    def build_general(self):
        w,l=box(spacing=5);l.addWidget(label('Settings','heading'));self.section(l,'Appearance');panel=QFrame();panel.setObjectName('panel');panel.setMinimumHeight(66);p=QVBoxLayout(panel);p.setContentsMargins(15,5,15,7);p.addWidget(label('Accent color','muted'));swatches,s=box(horizontal=True,spacing=8);self.swatches=[];names=['Pink','Purple','Blue','Cyan','Green','Yellow','Orange','Red','Custom'];colors=['#f27fc7','#b986f5','#08abf0','#27d4e6','#7bd68b','#fbd260','#ffa66b','#f46c83','#b85bc0'];self.accent_label=label('Blue')
        def choose_color(i):
            if i==8:
                color=QColorDialog.getColor(QColor(colors[i]),self,'Preview accent color')
                if not color.isValid():return
                colors[i]=color.name()
            self.accent_label.setText(names[i])
            for j,b in enumerate(self.swatches):b.setStyleSheet(f'background:{colors[j]};border:{"3px solid #c7efff" if j==i else "1px solid #455564"};')
        for i,c in enumerate(colors):
            b=button('+' if i==8 else '');b.setFixedSize(28,25);b.setToolTip(names[i]);b.clicked.connect(lambda checked=False,i=i:choose_color(i));self.swatches.append(b);s.addWidget(b)
        choose_color(2);s.addStretch();s.addWidget(self.accent_label);p.addWidget(swatches);l.addWidget(panel)
        self.section(l,'Performance');self.row(l,'Ultra Mode',self.segment(['Off','On']),'Prioritize performance over visual effects.')
        self.section(l,'MISC');misc=QFrame();misc.setObjectName('panel');ml=QVBoxLayout(misc);ml.setContentsMargins(12,3,12,3);ml.setSpacing(1);l.addWidget(misc);self.row(ml,'Start with Windows',self.segment(['Off','On']),'Opens Precision AI automatically when Windows starts.')
        for text in ['Streamer mode','Minimize to system tray','Neural Network View']:self.row(ml,text,self.segment(['Off','On']))
        slider,r=box(horizontal=True);self.fps=QSlider(Qt.Orientation.Horizontal);self.fps.setRange(30,300);self.fps.setValue(144);self.fps.setFixedWidth(190);v=label('144 FPS');v.setFixedWidth(95);self.fps.valueChanged.connect(lambda x:v.setText(f'{x} FPS'));r.addWidget(self.fps);r.addWidget(v);self.defaults.append(lambda:self.fps.setValue(144));self.row(ml,'Target FPS',slider)
        self.model=self.combo(['Select a model','160px (preview)','320px (preview)']);self.row(ml,'AI Model',self.model)
        bottom,b=box(horizontal=True);b.addWidget(button('Import',lambda:self.notice('Import is a preview placeholder. No configuration file was loaded.')));b.addWidget(button('Reset',self.reset_all));b.addStretch();b.addWidget(label('Language'));b.addWidget(self.combo(['English','Spanish','French','German']));l.addWidget(bottom);return w

    def build_debug(self):
        w,l=box(spacing=7);head,h=box(horizontal=True);h.addWidget(label('Debug','heading'));h.addStretch();h.addWidget(button('Open debug console',lambda:self.notice('Preview console: backend disconnected. No capture, AI, or driver processes are running.')));l.addWidget(head);l.addWidget(label('Record capture audits and inspect backend logs.','muted'))
        area,r=box(horizontal=True,spacing=14);sessions=QFrame();sessions.setObjectName('panel');sessions.setFixedWidth(190);s=QVBoxLayout(sessions);s.addWidget(label('Saved audit sessions'));self.session_button=button('Capture audit\n15 seconds · Ready');self.session_button.setCheckable(True);self.session_button.setChecked(True);s.addWidget(self.session_button);s.addWidget(button('+ New audit',self.new_audit));s.addStretch();r.addWidget(sessions)
        panel=QFrame();panel.setObjectName('panel');p=QVBoxLayout(panel);self.audit_name=QLineEdit('Capture audit');self.audit_status=label('Ready');name,n=box(horizontal=True);n.addWidget(self.audit_name,1);n.addWidget(self.audit_status);p.addWidget(name)
        audit,ar=box(horizontal=True);ar.addWidget(label('Audit type:'));ar.addWidget(self.segment(['Capture','AI detections','Backend logs']));ar.addStretch();p.addWidget(audit);duration,dr=box(horizontal=True);dr.addWidget(label('Duration:'));dr.addWidget(self.segment(['5 s','15 s','30 s','60 s'],1));dr.addStretch();p.addWidget(duration)
        self.debug_views=QStackedWidget();self.debug_tabs=[];tabs,t=box(horizontal=True)
        for i,text in enumerate(['Capture preview','Neutral network','Logs']):
            b=button(text,name='nav');b.setCheckable(True);b.setChecked(i==0);b.clicked.connect(lambda checked=False,i=i:self.debug_views.setCurrentIndex(i));t.addWidget(b);self.debug_tabs.append(b)
            preview=label(['Start an audit to preview captured frames.','Neural network preview — no model is running.','Preview log: backend disconnected.'][i]);preview.setMinimumHeight(130);preview.setAlignment(Qt.AlignmentFlag.AlignCenter);preview.setWordWrap(True);preview.setStyleSheet('background:black;border:1px solid #3c4c59;border-radius:8px;font-size:12px;padding:10px;');self.debug_views.addWidget(preview)
        self.debug_views.currentChanged.connect(lambda i:[b.setChecked(j==i) for j,b in enumerate(self.debug_tabs)]);p.addWidget(tabs);p.addWidget(self.debug_views,1)
        actions,a=box(horizontal=True);a.addWidget(button('Start audit',self.start_audit,'primary'));a.addWidget(button('Stop',self.stop_audit));a.addWidget(button('Clear preview',self.clear_audit,'plain'));a.addStretch();p.addWidget(actions);p.addWidget(label('Results save locally to your audit folder.','muted'));r.addWidget(panel,1);l.addWidget(area,1)
        actions=QWidget();a=QGridLayout(actions);a.setContentsMargins(0,0,0,0);a.setSpacing(6);self.session_name=QLineEdit();self.session_name.setPlaceholderText('Session name...');a.addWidget(self.session_name,0,0,1,3)
        for index,(text,fn) in enumerate([('Save session',self.save_session),('Open session',self.open_session),('Delete session',self.delete_session),('Open folder',lambda:self.notice()),('Export support report',lambda:self.notice('Preview report only. No report was exported.'))]):a.addWidget(button(text,fn,'primary' if text=='Save session' else None),1+index//3,index%3)
        l.addWidget(actions);self.saved_session=None;return w

    def new_audit(self):
        self.audit_name.setText('New audit');self.audit_status.setText('Ready');self.clear_audit()
    def start_audit(self):
        self.audit_status.setText('Preview');self.debug_views.widget(0).setText('SIMULATED AUDIT\nNo screen frames are captured.');self.debug_views.widget(2).setText('Preview: audit requested.\nBackend disconnected. No capture or AI executed.')
    def stop_audit(self):self.audit_status.setText('Stopped (preview)')
    def clear_audit(self):self.debug_views.widget(0).setText('Start an audit to preview captured frames.');self.audit_status.setText('Ready')
    def save_session(self):
        self.saved_session=self.session_name.text().strip() or self.audit_name.text();self.session_button.setText(self.saved_session+'\nPreview · saved in memory');self.notice('Simulated session saved in memory for this run. No screen data or logs were recorded.')
    def open_session(self):
        if self.saved_session:self.audit_name.setText(self.saved_session)
        else:self.notice('No preview session has been saved yet.')
    def delete_session(self):self.saved_session=None;self.session_button.setText('No saved preview session')

    def build_support(self,details):
        w,l=box(spacing=0);w.setObjectName('installer');l.addWidget(self.titlebar(True));area,a=box(horizontal=True,spacing=0);blank=QWidget();blank.setStyleSheet('background:black;');a.addWidget(blank,46)
        right,r=box(margins=20,spacing=14);a.addWidget(right,54);heading,hl=box(horizontal=True,spacing=18)
        if details:hl.addWidget(button('←',lambda:self.stack.setCurrentWidget(self.main)))
        else:
            icon=QLabel();art=QPixmap(str(ROOT/'assets'/'8-Photo-8.jpg'));icon.setPixmap(art.copy(603,119,55,55).scaled(50,50,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));hl.addWidget(icon)
        hl.addWidget(label('SUPPORT DETAILS' if details else 'LICENSE ACTIVE','heading'));hl.addStretch();r.addWidget(heading)
        r.addWidget(label('Share these with support to speed things up.' if details else 'The update service reports this build is current.','muted'))
        panel=QFrame();panel.setObjectName('panel');p=QVBoxLayout(panel);p.setContentsMargins(24,20,24,20);panel.setMinimumHeight(190 if details else 140)
        data=[('App version','3.2.1'),('Status','AUTHORIZED'),('License','01a0-••••-••••-a917'),('Device ID','c654bb07-da47-6387-d32a-…'),('Last check','2026-11-16 23:45:09')] if details else [('License','01a0-••••-••••-a917'),('Status','License active'),('App version','3.2.1')]
        for key,value in data:
            row,q=box(horizontal=True);q.addWidget(label(key,'muted'),1);q.addWidget(label(value),2);p.addWidget(row)
        r.addWidget(panel)
        if details:
            actions,s=box(horizontal=True);s.addWidget(button('⟳  Check for updates',lambda:self.notice('Preview only — no update service was contacted.')));s.addWidget(button('Client portal ↗',lambda:self.notice('Client portal is a preview placeholder.')));r.addWidget(actions)
        r.addStretch()
        if details:r.addWidget(button('Copy support details',self.copy_support,'primary'))
        else:
            r.addWidget(button('Back to Dashboard',self.back_main,'plain'));r.addWidget(button('➜  Continue',self.back_main,'primary'))
        links,s=box(horizontal=True);s.addStretch();s.addWidget(button('Request removal in portal' if details else 'Support details',lambda:self.notice('Removal is a preview placeholder.') if details else self.stack.setCurrentWidget(self.support),'plain'));s.addWidget(button('Exit application',self.close,'plain'));s.addStretch();r.addWidget(links);l.addWidget(area,1);return w

    def back_main(self):self.navigate(0);self.stack.setCurrentWidget(self.main)
    def copy_support(self):
        QApplication.clipboard().setText('PRECISION AI PREVIEW — simulated support data\nApp version: 3.2.1\nStatus: AUTHORIZED (simulated)\nLicense: 01a0-••••-••••-a917\nDevice ID: c654bb07-da47-6387-d32a-…\nLast check: 2026-11-16 23:45:09 (reference data)');self.notice('Simulated support details copied to the clipboard.')

    def play_movie(self,goodbye):
        self.exiting=goodbye; filename='10-PrecisionAI_Goodbye_Exact_Animation.mov' if goodbye else '9-PrecisionAI_Welcome_Animation_Fixed.mov';path=ROOT/'assets'/filename
        if not path.exists():self.media_error(None,'Missing video: '+filename);return
        self.movie.clear();self.stack.setCurrentWidget(self.movie);self.player.setSource(QUrl.fromLocalFile(str(path)));self.player.play()
    def media_status(self,status):
        if status==QMediaPlayer.MediaStatus.EndOfMedia:
            self.player.stop()
            if self.exiting:self.allow_close=True;self.close()
            else:self.stack.setCurrentWidget(self.main)
    def media_error(self,error,message):
        self.notice('Video playback failed: '+message+'\nOriginal files remain unchanged in assets/.')
        if self.exiting:self.allow_close=True;self.close()
        else:self.stack.setCurrentWidget(self.main)
    def closeEvent(self,event):
        if self.allow_close or not self.animations:event.accept();return
        event.ignore()
        if not self.exiting:self.player.stop();self.play_movie(True)

def configure_windows_identity():
    if sys.platform!='win32':return
    # Windows uses this identity to group our window independently from Python.
    import ctypes
    from ctypes import wintypes
    try:
        shell=ctypes.WinDLL('shell32',use_last_error=True)
        set_id=shell.SetCurrentProcessExplicitAppUserModelID
        set_id.argtypes=[wintypes.LPCWSTR];set_id.restype=ctypes.c_long
        result=set_id('PrecisionAI.DesktopPreview')
        if result!=0:print(f'Windows app identity could not be set: {result}',file=sys.stderr)
    except OSError as error:
        print(f'Windows app identity could not be set: {error}',file=sys.stderr)

def main():
    configure_windows_identity()
    app=QApplication(sys.argv);app.setApplicationName('Precision AI');app.setOrganizationName('Precision AI')
    app.setWindowIcon(QIcon(str(ROOT/'assets'/'precision-ai.ico')))
    app.setStyle('Fusion');app.setStyleSheet(STYLE);window=Preview('--legacy-animation' in sys.argv);window.show();
    if '--electron-managed' in sys.argv:
        QTimer.singleShot(0,lambda:print('PRECISION_AI_UI_READY',flush=True))
    sys.exit(app.exec())
if __name__=='__main__':main()
