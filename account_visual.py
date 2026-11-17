"""Approved Account presentation only; actions intentionally have no handlers."""
from pathlib import Path
from PySide6.QtCore import Qt, QByteArray, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPixmap, QIcon, QPen, QColor
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget, QFrame, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout, QScrollArea

ROOT=Path(__file__).resolve().parent
PATHS={
 'Profile':'<circle cx="12" cy="7" r="4"/><path d="M4 22v-3a8 7 0 0 1 16 0v3"/>',
 'Downloads':'<path d="M12 2v13m-5-5 5 5 5-5M3 16v5h18v-5"/>',
 'Community':'<circle cx="9" cy="7" r="4"/><path d="M2 22v-3a7 6 0 0 1 14 0v3m0-19a4 4 0 0 1 0 8m3 5a5 5 0 0 1 3 6"/>',
 'Referrals':'<circle cx="5" cy="12" r="3"/><circle cx="19" cy="4" r="3"/><circle cx="19" cy="20" r="3"/><path d="m8 10 8-5M8 14l8 5"/>',
 'Settings':'<path d="m9 2 6 0 1 3 3 1 3 4-2 3 1 4-4 3-3-1-3 2-4-2-1-3-3-2 1-5 3-2Z"/><circle cx="12" cy="12" r="4"/>',
 'Support':'<circle cx="12" cy="12" r="10"/><path d="M9 8a3 3 0 1 1 4 3c-1 1-1 2-1 3m0 3v1"/>',
 'collapse':'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18m8-14-4 5 4 5"/>',
 'Discord':'<path d="M5 5 9 4l1 2h4l1-2 4 1 3 13-5 2-2-3H9l-2 3-5-2Z"/><circle cx="8" cy="12" r="1"/><circle cx="16" cy="12" r="1"/>'}

def icon(name,color='#d8e0ec'):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><g fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{PATHS[name]}</g></svg>'
    pix=QPixmap(24,24);pix.fill(Qt.GlobalColor.transparent);p=QPainter(pix);QSvgRenderer(QByteArray(svg.encode())).render(p);p.end();return QIcon(pix)

class Avatar(QLabel):
    def __init__(self,size,parent=None):
        super().__init__(parent);self.setFixedSize(size,size)
        photo=QPixmap(str(ROOT/'assets'/'account-cover-reference.jpg')).copy(121,346,219,219)
        pix=QPixmap(size,size);pix.fill(Qt.GlobalColor.transparent)
        painter=QPainter(pix);painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        area=QRectF(2,2,size-4,size-4);clip=QPainterPath();clip.addEllipse(area);painter.setClipPath(clip)
        painter.drawPixmap(area.toRect(),photo);painter.setClipping(False)
        painter.setPen(QPen(QColor('#0e1923'),2));painter.setBrush(Qt.BrushStyle.NoBrush);painter.drawEllipse(area);painter.end()
        self.setPixmap(pix)

class Cover(QWidget):
    def __init__(self):
        super().__init__();self.setFixedHeight(64)
        self.banner=QFrame(self);self.banner.setStyleSheet('background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #21194d,stop:1 #4036bc);border-radius:7px;')
        self.avatar=Avatar(38,self)
    def resizeEvent(self,event):
        self.banner.setGeometry(0,0,self.width(),49);self.avatar.move(12,27);self.avatar.raise_()

class AccountVisual(QWidget):
    def __init__(self):
        super().__init__();self.setObjectName('accountVisual')
        self.setStyleSheet('''QWidget#accountVisual {background:#0e1923;}
        QWidget#accountVisual QLabel {font-size:11px;}
        QLabel#accountHeading {font-weight:600;font-size:12px;}
        QPushButton#accountLink {color:#43b3f7;background:transparent;border:0;padding:0;font-size:10px;}
        QPushButton#accountAction {background:#1680ee;color:white;border:1px solid #2389f2;border-radius:5px;padding:5px 11px;font-size:11px;}
        QPushButton#accountReset {background:transparent;border:1px solid #4a5969;border-radius:5px;padding:5px 9px;font-size:11px;}
        ''')
        layout=QHBoxLayout(self);layout.setContentsMargins(0,0,0,0);layout.setSpacing(0)
        side=QFrame();side.setFixedWidth(148);side.setStyleSheet('QFrame {border:0;border-right:1px solid #40515f;}');sl=QVBoxLayout(side);sl.setContentsMargins(9,12,9,8);sl.setSpacing(5)
        identity=QWidget();il=QHBoxLayout(identity);il.setContentsMargins(0,0,0,9);il.setSpacing(4);il.addWidget(Avatar(20));name=QLabel('itzbullseye.exe');name.setStyleSheet('font-size:10px;font-weight:600;border:0;');il.addWidget(name,1);collapse=QPushButton();collapse.setIcon(icon('collapse'));collapse.setFixedSize(18,20);collapse.setStyleSheet('border:0;background:transparent;padding:0;');il.addWidget(collapse);sl.addWidget(identity)
        self.sidebar_buttons=[]
        for text in ['Profile','Downloads','Community','Referrals','Settings','Support']:
            b=QPushButton(text);b.setIcon(icon(text));b.setFixedHeight(29);b.setStyleSheet('text-align:left;border:0;border-radius:5px;padding:5px 8px;font-size:12px;background:'+('#29475d' if text=='Profile' else 'transparent')+';');sl.addWidget(b);self.sidebar_buttons.append(b)
        sl.addStretch();layout.addWidget(side)
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QFrame.Shape.NoFrame);scroll.viewport().setObjectName('scrollViewport');layout.addWidget(scroll,1)
        content=QWidget();content.setObjectName('scrollBody');content.setMinimumWidth(530);cl=QVBoxLayout(content);cl.setContentsMargins(12,8,12,8);cl.setSpacing(3)
        crumb=QLabel('Account   ›   <b>Profile</b>');cl.addWidget(crumb);cl.addWidget(Cover())
        notice=QFrame();notice.setStyleSheet('QFrame {border:1px solid #405c72;border-radius:5px;background:#101e2a;}');nl=QHBoxLayout(notice);nl.setContentsMargins(8,3,8,3);notice_text=QLabel('⚠  Set a password for desktop access');notice_text.setStyleSheet('color:#ffc33b;border:0;font-size:10px;');nl.addWidget(notice_text,1);nl.addWidget(self.link('Set now'));cl.addWidget(notice)
        overview=QLabel('Overview');overview.setFixedHeight(23);overview.setStyleSheet('font-weight:600;border-bottom:2px solid #38b4ef;');cl.addWidget(overview)
        details=QWidget();grid=QGridLayout(details);grid.setContentsMargins(0,0,0,0);grid.setHorizontalSpacing(20);grid.setVerticalSpacing(8)
        grid.addWidget(self.group('Personal details',[
            ('Username','itzbullseye.exe',''),('Email','customer01@example.com','Change'),('Bio','Write a short bio...','')]),0,0)
        grid.addWidget(self.group('Account details',[
            ('Account Created','Nov 17, 2026',''),('Last Login','Nov 17, 2026',''),('Verification','Unverified','Verify'),('Time Zone','America/Toronto','Change')]),0,1)
        grid.addWidget(self.group('Security',[
            ('Last Password Reset','Never','Reset ↗'),('HWID','Not Linked',''),('RP2040 / RP2350','Not Linked','Request Reset')]),1,0)
        grid.addWidget(self.group('Connections',[
            ('Discord','itzbullseye.exe','Connect'),('Google','Not connected','Connect')]),1,1)
        grid.setColumnStretch(0,1);grid.setColumnStretch(1,1);cl.addWidget(details);cl.addStretch()
        actions=QWidget();al=QHBoxLayout(actions);al.setContentsMargins(0,4,0,0);al.addStretch();self.reset_button=QPushButton('Reset Changes');self.reset_button.setObjectName('accountReset');al.addWidget(self.reset_button);self.save_button=QPushButton('Save Changes');self.save_button.setObjectName('accountAction');al.addWidget(self.save_button);cl.addWidget(actions)
        scroll.setWidget(content);self.content_scroll=scroll

    def link(self,text):
        b=QPushButton(text);b.setObjectName('accountLink');return b

    def group(self,title,rows):
        w=QWidget();l=QVBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(0);h=QLabel(title);h.setObjectName('accountHeading');l.addWidget(h);l.addSpacing(3)
        for index,(key,value,action) in enumerate(rows):
            row=QWidget();r=QHBoxLayout(row);r.setContentsMargins(0,3,0,3);r.setSpacing(6)
            if key=='Discord':
                mark=QLabel();mark.setPixmap(icon('Discord','#8276f9').pixmap(14,14));r.addWidget(mark)
            elif key=='Google':
                mark=QLabel('G');mark.setStyleSheet('color:#4285f4;font-weight:700;');r.addWidget(mark)
            name=QLabel(key);name.setStyleSheet('font-size:10px;');r.addWidget(name,1)
            val=QLabel(value);val.setStyleSheet('font-size:10px;'+('color:#ffc33b;background:#493b14;border:1px solid #8c6d21;border-radius:7px;padding:1px 5px;' if value=='Unverified' else ''))
            r.addWidget(val)
            if action:r.addWidget(self.link(action))
            l.addWidget(row)
            if index<len(rows)-1:
                line=QFrame();line.setFixedHeight(1);line.setStyleSheet('background:#40515f;border:0;');l.addWidget(line)
        l.addStretch();return w
