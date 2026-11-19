"""Preview-only demo of both transparent Precision AI animations.

Run from the project folder on Windows:
    .\\.venv\\Scripts\\python.exe preview_splash.py

Unlike a real application launch, this preview simulates loading so it can be
viewed independently without changing your existing main.py.
"""
import sys

from precision_splash import PrecisionSplash, QApplication, QTimer


def main():
    app = QApplication(sys.argv)
    splash = PrecisionSplash("startup")
    splash.show()

    state = {"percent": 0}
    progress_timer = QTimer()
    progress_timer.setInterval(45)

    def update_demo():
        state["percent"] += 1
        splash.set_progress(state["percent"])
        if state["percent"] >= 100:
            progress_timer.stop()
            QTimer.singleShot(650, show_goodbye)

    def show_goodbye():
        splash.close()
        goodbye = PrecisionSplash("goodbye")
        goodbye.show()
        app.goodbye_window = goodbye  # Keep Python reference alive.
        QTimer.singleShot(2200, app.quit)

    progress_timer.timeout.connect(update_demo)
    QTimer.singleShot(900, progress_timer.start)
    sys.exit(app.exec() if hasattr(app, "exec") else app.exec_())


if __name__ == "__main__":
    main()
