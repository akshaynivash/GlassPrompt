import sys

from PySide6.QtCore import Qt, QTimer, QObject, Signal, QSettings
from PySide6.QtGui import QFont, QTextDocument, QColor
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QSlider,
    QLabel,
    QCheckBox,
    QTextEdit,
    QFileDialog,
    QSpinBox,
)

try:
    import keyboard as _keyboard
    HOTKEYS_AVAILABLE = True
except ImportError:
    _keyboard = None
    HOTKEYS_AVAILABLE = False

DEFAULT_TEXT = (
    "Paste or load your script in the control panel, then click "
    "\"Apply to Prompter\".\n\nUse the speed slider to auto-scroll, "
    "drag the overlay to reposition it, and enable click-through "
    "when you want it to sit invisibly on top of other windows."
)

HOTKEY_PLAY_PAUSE = "ctrl+alt+space"
HOTKEY_CLICK_THROUGH = "ctrl+alt+c"
HOTKEY_RESET = "ctrl+alt+r"

SETTINGS = QSettings(QSettings.IniFormat, QSettings.UserScope, "GlassPrompt", "GlassPrompt")


class HotkeyBridge(QObject):
    triggered = Signal(str)


class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(700, 300)
        self.move(200, 100)

        self.document = QTextDocument()
        self.document.setDefaultFont(QFont("Segoe UI", 28))
        self.document.setPlainText(DEFAULT_TEXT)
        self.document.setTextWidth(self.width())

        self.bg_alpha = 90
        self.text_color = QColor(255, 255, 255)
        self.mirrored = False
        self.scroll_offset = 0.0
        self.scroll_speed = 50  # pixels per second
        self.playing = False

        self._drag_pos = None

        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._tick)

    def set_text(self, text: str):
        self.document.setPlainText(text)
        self.update()

    def set_font_size(self, size: int):
        font = self.document.defaultFont()
        font.setPointSize(size)
        self.document.setDefaultFont(font)
        self.update()

    def set_opacity(self, percent: int):
        self.bg_alpha = int(255 * percent / 100)
        self.update()

    def set_mirrored(self, mirrored: bool):
        self.mirrored = mirrored
        self.update()

    def set_click_through(self, enabled: bool):
        self.setAttribute(Qt.WA_TransparentForMouseEvents, enabled)

    def set_speed(self, speed: int):
        self.scroll_speed = speed

    def set_playing(self, playing: bool):
        self.playing = playing
        if playing:
            self.timer.start()
        else:
            self.timer.stop()

    def reset_scroll(self):
        self.scroll_offset = 0.0
        self.update()

    def _tick(self):
        self.scroll_offset += self.scroll_speed * (self.timer.interval() / 1000.0)
        self.update()

    def resizeEvent(self, event):
        self.document.setTextWidth(self.width())
        super().resizeEvent(event)

    def paintEvent(self, event):
        from PySide6.QtGui import QPainter

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, self.bg_alpha))

        painter.save()
        if self.mirrored:
            painter.translate(self.width(), 0)
            painter.scale(-1, 1)
        painter.translate(0, -self.scroll_offset)

        ctx = self.document.documentLayout()
        painter.setPen(self.text_color)
        self.document.drawContents(painter)
        painter.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)


class ControlPanel(QWidget):
    def __init__(self, overlay: Overlay):
        super().__init__()
        self.overlay = overlay
        self.setWindowTitle("GlassPrompt Controls")
        self.resize(420, 480)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Script"))
        self.editor = QTextEdit()
        self.editor.setPlainText(DEFAULT_TEXT)
        layout.addWidget(self.editor)

        script_buttons = QHBoxLayout()
        load_btn = QPushButton("Load File...")
        load_btn.clicked.connect(self.load_file)
        apply_btn = QPushButton("Apply to Prompter")
        apply_btn.clicked.connect(self.apply_text)
        script_buttons.addWidget(load_btn)
        script_buttons.addWidget(apply_btn)
        layout.addLayout(script_buttons)

        speed_row, self.speed_slider = self._slider_row(
            "Scroll speed", 0, 300, 50, self.on_speed_changed)
        opacity_row, self.opacity_slider = self._slider_row(
            "Opacity", 10, 100, 35, self.on_opacity_changed)
        font_row, self.font_slider = self._slider_row(
            "Font size", 12, 96, 28, self.on_font_size_changed)
        layout.addWidget(speed_row)
        layout.addWidget(opacity_row)
        layout.addWidget(font_row)

        toggles = QHBoxLayout()
        self.mirror_check = QCheckBox("Mirror")
        self.mirror_check.toggled.connect(self.overlay.set_mirrored)
        self.click_through_check = QCheckBox("Click-through")
        self.click_through_check.toggled.connect(self.overlay.set_click_through)
        toggles.addWidget(self.mirror_check)
        toggles.addWidget(self.click_through_check)
        layout.addLayout(toggles)

        transport = QHBoxLayout()
        self.play_btn = QPushButton("Play")
        self.play_btn.setCheckable(True)
        self.play_btn.toggled.connect(self.on_play_toggled)
        reset_btn = QPushButton("Reset Scroll")
        reset_btn.clicked.connect(self.overlay.reset_scroll)
        transport.addWidget(self.play_btn)
        transport.addWidget(reset_btn)
        layout.addLayout(transport)

        hotkey_note = (
            f"Hotkeys: {HOTKEY_PLAY_PAUSE} play/pause, "
            f"{HOTKEY_CLICK_THROUGH} click-through, {HOTKEY_RESET} reset scroll"
            if HOTKEYS_AVAILABLE
            else "Hotkeys unavailable (install the 'keyboard' package)"
        )
        hotkey_label = QLabel(hotkey_note)
        hotkey_label.setWordWrap(True)
        hotkey_label.setStyleSheet("color: gray; font-size: 11px;")
        layout.addWidget(hotkey_label)

        self.overlay.set_opacity(35)
        self.overlay.set_font_size(28)
        self.overlay.set_speed(50)

        self.load_settings()
        self.setup_hotkeys()

    def setup_hotkeys(self):
        if not HOTKEYS_AVAILABLE:
            return
        self.hotkey_bridge = HotkeyBridge()
        self.hotkey_bridge.triggered.connect(self.handle_hotkey)
        try:
            _keyboard.add_hotkey(
                HOTKEY_PLAY_PAUSE,
                lambda: self.hotkey_bridge.triggered.emit("play_pause"),
            )
            _keyboard.add_hotkey(
                HOTKEY_CLICK_THROUGH,
                lambda: self.hotkey_bridge.triggered.emit("click_through"),
            )
            _keyboard.add_hotkey(
                HOTKEY_RESET,
                lambda: self.hotkey_bridge.triggered.emit("reset"),
            )
        except Exception:
            pass

    def handle_hotkey(self, name):
        if name == "play_pause":
            self.play_btn.toggle()
        elif name == "click_through":
            self.click_through_check.toggle()
        elif name == "reset":
            self.overlay.reset_scroll()

    def load_settings(self):
        geometry = SETTINGS.value("overlay/geometry")
        if geometry is not None:
            self.overlay.restoreGeometry(geometry)

        script_text = SETTINGS.value("script_text")
        if script_text:
            self.editor.setPlainText(script_text)
            self.apply_text()

        self.speed_slider.setValue(int(SETTINGS.value("speed", 50)))
        self.opacity_slider.setValue(int(SETTINGS.value("opacity", 35)))
        self.font_slider.setValue(int(SETTINGS.value("font_size", 28)))
        self.mirror_check.setChecked(SETTINGS.value("mirror", False, type=bool))
        self.click_through_check.setChecked(
            SETTINGS.value("click_through", False, type=bool)
        )

    def save_settings(self):
        SETTINGS.setValue("overlay/geometry", self.overlay.saveGeometry())
        SETTINGS.setValue("script_text", self.editor.toPlainText())
        SETTINGS.setValue("speed", self.speed_slider.value())
        SETTINGS.setValue("opacity", self.opacity_slider.value())
        SETTINGS.setValue("font_size", self.font_slider.value())
        SETTINGS.setValue("mirror", self.mirror_check.isChecked())
        SETTINGS.setValue("click_through", self.click_through_check.isChecked())

    def _slider_row(self, label, lo, hi, default, on_change):
        container = QWidget()
        row = QHBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(QLabel(label))
        slider = QSlider(Qt.Horizontal)
        slider.setRange(lo, hi)
        slider.setValue(default)
        value_label = QLabel(str(default))
        value_label.setFixedWidth(36)

        def handle(v):
            value_label.setText(str(v))
            on_change(v)

        slider.valueChanged.connect(handle)
        row.addWidget(slider)
        row.addWidget(value_label)
        return container, slider

    def load_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load script", "", "Text files (*.txt *.md);;All files (*)"
        )
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.editor.setPlainText(f.read())
            self.apply_text()

    def apply_text(self):
        self.overlay.set_text(self.editor.toPlainText())

    def on_speed_changed(self, value):
        self.overlay.set_speed(value)

    def on_opacity_changed(self, value):
        self.overlay.set_opacity(value)

    def on_font_size_changed(self, value):
        self.overlay.set_font_size(value)

    def on_play_toggled(self, checked):
        self.play_btn.setText("Pause" if checked else "Play")
        self.overlay.set_playing(checked)

    def closeEvent(self, event):
        self.save_settings()
        if HOTKEYS_AVAILABLE:
            try:
                _keyboard.unhook_all()
            except Exception:
                pass
        QApplication.instance().quit()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    overlay = Overlay()
    overlay.show()

    panel = ControlPanel(overlay)
    panel.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
