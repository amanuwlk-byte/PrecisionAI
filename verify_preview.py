"""Exercise the real Qt widgets and decode the supplied animations (headless capable)."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import hashlib, json
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtTest import QTest
from main import Preview, STYLE, ROOT

app=QApplication([]);app.setStyle('Fusion');app.setStyleSheet(STYLE)
w=Preview(animations=False);notices=[];w.notice=lambda text='Preview only':notices.append(text);w.show();app.processEvents()
assert (w.width(),w.height())==(750,500)
results={'default_window_size':'750 x 500'}
for width,height in [(420,850),(1000,400),(750,500)]:
    w.resize(width,height);app.processEvents();assert (w.width(),w.height())==(width,height)
    for b in w.tabs:
        QTest.mouseClick(b, __import__('PySide6.QtCore',fromlist=['Qt']).Qt.MouseButton.LeftButton)
        assert b.isChecked()
results['narrow_tall_and_wide_short_resize']='PASS'
w.navigate(4);app.processEvents()
settings_scroll=w.pages.widget(4);assert settings_scroll.verticalScrollBar().maximum()>0
settings_scroll.verticalScrollBar().setValue(settings_scroll.verticalScrollBar().maximum())
assert settings_scroll.verticalScrollBar().value()>0
settings_scroll.verticalScrollBar().setValue(0)
results['internal_scroll']='PASS'

for i,b in enumerate(w.tabs):
    b.click();app.processEvents();assert w.pages.currentIndex()==i and b.isChecked()
results['five_tabs']='PASS'
assert w.pages.widget(1).layout() is None
assert w.pages.widget(3) is w.account_visual
assert [b.text() for b in w.account_visual.sidebar_buttons]==["Profile","Downloads","Community","Referrals","Settings","Support"]
assert w.account_visual.save_button.receivers("2clicked(bool)")==0
assert w.account_visual.reset_button.receivers("2clicked(bool)")==0
from PySide6.QtWidgets import QLabel
dashboard_text=[x.text() for x in w.pages.widget(0).findChildren(QLabel)]
assert 'Customer Dashboard' in dashboard_text
assert 'Logged in as customer01@example.com' in dashboard_text
assert not any('gmail.com' in x for x in dashboard_text)
results['customer_dashboard_and_visual_only_account']='PASS'
for stack in [w.input_pages,w.settings_pages]:
    for i in [1,0]:stack.pager.right.click();app.processEvents();assert stack.currentIndex()==i
    stack.pager.left.click();assert stack.currentIndex()==1;stack.pager.left.click();assert stack.currentIndex()==0
results['two_input_and_two_settings_pages']='PASS'
for group in w.groups:
    group[-1].click();assert group[-1].isChecked() and sum(b.isChecked() for b in group)==1
w.navigate(0);w.navigate(2);assert all(group[-1].isChecked() for group in w.groups)
w.fps.setValue(200);w.navigate(0);w.navigate(4);assert w.fps.value()==200
w.model.setCurrentIndex(1);assert w.model.currentIndex()==1
for b in w.customer_buttons:b.click();assert b.isChecked()
results['controls_and_navigation_persistence']='PASS'
w.stack.setCurrentWidget(w.license)
next(b for b in w.license.findChildren(__import__('PySide6.QtWidgets',fromlist=['QPushButton']).QPushButton) if b.text()=='Support details').click();assert w.stack.currentWidget()==w.support
w.back_main();assert w.stack.currentWidget()==w.main
w.stack.setCurrentWidget(w.support);w.back_main();assert w.stack.currentWidget()==w.main
results['support_navigation']='PASS'
for i in range(3):w.debug_views.setCurrentIndex(i);assert w.debug_tabs[i].isChecked()
w.start_audit();assert w.audit_status.text()=='Preview';w.stop_audit();w.session_name.setText('Test session');w.save_session();w.open_session();assert w.audit_name.text()=='Test session';w.delete_session();assert w.saved_session is None
results['debug_subtabs_and_simulated_sessions']='PASS'
w.reset_all();w.customer_buttons[0].click();w.audit_name.setText('Capture audit');w.session_button.setText('Capture audit\n15 seconds · Ready');w.session_name.clear();w.clear_audit();w.debug_views.setCurrentIndex(0)
shots=ROOT/'verification';shots.mkdir(exist_ok=True)
for name,tab,page in [('dashboard',0,0),('input-1',2,0),('input-2',2,1),('account',3,0),('general',4,0),('debug',4,1)]:
    w.navigate(tab)
    if tab==2:w.input_pages.setCurrentIndex(page)
    if tab==4:w.settings_pages.setCurrentIndex(page)
    app.processEvents();w.grab().save(str(shots/(name+'.png')))
for name,screen in [('license',w.license),('support',w.support)]:w.stack.setCurrentWidget(screen);app.processEvents();w.grab().save(str(shots/(name+'.png')))
# Real QMediaPlayer decode: collect frames and require EndOfMedia for each original.
w.stack.setCurrentWidget(w.movie)
for filename in ['9-PrecisionAI_Welcome_Animation_Fixed.mov','10-PrecisionAI_Goodbye_Exact_Animation.mov']:
    frames=[];statuses=[];errors=[];surface_checks=[];loop=QEventLoop()
    def frame(f):
        if f.isValid():frames.append(f.startTime())
    def status(s):
        statuses.append(s)
        if s==QMediaPlayer.MediaStatus.EndOfMedia:loop.quit()
    def error(e,msg):errors.append(msg);loop.quit()
    sink=w.movie.videoSink();sink.videoFrameChanged.connect(frame);w.player.mediaStatusChanged.connect(status);w.player.errorOccurred.connect(error)
    from PySide6.QtCore import QUrl
    w.movie.clear();w.stack.setCurrentWidget(w.movie)
    def check_surface():
        assert not w.movie._image.isNull()
        shot=w.movie.grab().toImage()
        edge=w.movie._image.pixelColor(0,0)
        for x,y in [(0,0),(shot.width()-1,0),(0,shot.height()-1),(shot.width()-1,shot.height()-1)]:
            assert shot.pixelColor(x,y)==edge, (filename,shot.pixelColor(x,y).name(),edge.name())
        w.grab().save(str(shots/('welcome.png' if filename.startswith('9-') else 'goodbye.png')))
        surface_checks.append(True)
    w.player.setSource(QUrl.fromLocalFile(str(ROOT/'assets'/filename)));w.player.play();QTimer.singleShot(600,check_surface);QTimer.singleShot(12000,loop.quit);loop.exec()
    assert not errors,errors
    assert surface_checks==[True],(filename,surface_checks)
    assert frames and QMediaPlayer.MediaStatus.EndOfMedia in statuses,(filename,len(frames),statuses)
    results[filename]={'matched_video_background':True,'decoded_frames':len(frames),'end_of_media':True,'sha256':hashlib.sha256((ROOT/'assets'/filename).read_bytes()).hexdigest()}
    sink.videoFrameChanged.disconnect(frame);w.player.mediaStatusChanged.disconnect(status);w.player.errorOccurred.disconnect(error)
w.animations=True;w.play_movie(False)
QTest.qWait(3500);assert w.stack.currentWidget()==w.main
w.close();assert w.exiting;QTest.qWait(2800);assert not w.isVisible()
results['launch_welcome_and_close_goodbye_flow']='PASS'
print(json.dumps(results,indent=2));(shots/'results.json').write_text(json.dumps(results,indent=2))
