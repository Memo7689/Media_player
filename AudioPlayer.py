import sys, os, json, random, hashlib, math
from pathlib import Path
from PyQt6.QtWidgets import *
from PyQt6.QtMultimedia import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *                                             
BG          = "#05040a"
SURFACE     = "#0d0a1a"
SURFACE_2   = "#161129"
ELEVATED    = "#1f183b"
CARD_HOVER  = "rgba(176, 38, 255, 0.12)"
TEXT        = "#f8f6ff"
TEXT_DIM    = "#a596d4"
TEXT_MUTED  = "#5c4d85"
ACCENT      = "#bf40ff"
ACCENT_HOV  = "#d480ff"
ACCENT_DEEP = "#4d1a80"
ACCENT_2    = "#33e6ff"
SEPARATOR   = "rgba(255, 255, 255, 0.04)"

SAVE_FILE = Path.home() / ".aurora_player_playlist.json"

                                                   
def make_icon(kind: str, size: int = 18, color: str = TEXT) -> QPixmap:
    pm = QPixmap(size, size); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = QColor(color)
    pen = QPen(c); pen.setWidthF(1.7)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen); p.setBrush(Qt.BrushStyle.NoBrush)
    s = size; m = s * 0.18

    if kind == "home":
        path = [QPointF(m, s*0.55), QPointF(s/2, m), QPointF(s-m, s*0.55),
                QPointF(s-m, s-m), QPointF(m, s-m), QPointF(m, s*0.55)]
        p.drawPolyline(QPolygonF(path))
    elif kind == "search":
        r = s*0.30
        p.drawEllipse(QPointF(s*0.42, s*0.42), r, r)
        p.drawLine(QPointF(s*0.64, s*0.64), QPointF(s-m*0.6, s-m*0.6))
    elif kind == "library":
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        for x in (s*0.20, s*0.40):
            p.drawRoundedRect(QRectF(x, m, s*0.07, s-2*m), 2, 2)
        p.drawRoundedRect(QRectF(s*0.66, m, s*0.10, s-2*m), 2, 2)
    elif kind == "plus":
        p.drawLine(QPointF(s/2, m), QPointF(s/2, s-m))
        p.drawLine(QPointF(m, s/2), QPointF(s-m, s/2))
    elif kind == "trash":
        p.drawLine(QPointF(m*0.8, s*0.30), QPointF(s-m*0.8, s*0.30))
        p.drawRoundedRect(QRectF(s*0.25, s*0.30, s*0.50, s*0.55), 2, 2)
        p.drawLine(QPointF(s*0.40, s*0.20), QPointF(s*0.60, s*0.20))
    elif kind == "play":
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        tri = QPolygonF([QPointF(s*0.32, m), QPointF(s-m, s/2), QPointF(s*0.32, s-m)])
        p.drawPolygon(tri)
    elif kind == "pause":
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(s*0.30, m, s*0.14, s-2*m), 1.5, 1.5)
        p.drawRoundedRect(QRectF(s*0.56, m, s*0.14, s-2*m), 1.5, 1.5)
    elif kind in ("next", "prev"):
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        if kind == "next":
            tri = QPolygonF([QPointF(s*0.22, m), QPointF(s*0.70, s/2), QPointF(s*0.22, s-m)])
            p.drawPolygon(tri); p.drawRoundedRect(QRectF(s*0.74, m, s*0.08, s-2*m), 1, 1)
        else:
            tri = QPolygonF([QPointF(s*0.78, m), QPointF(s*0.30, s/2), QPointF(s*0.78, s-m)])
            p.drawPolygon(tri); p.drawRoundedRect(QRectF(s*0.18, m, s*0.08, s-2*m), 1, 1)
    elif kind == "shuffle":
        p.drawLine(QPointF(m, s*0.32), QPointF(s*0.40, s*0.32))
        p.drawLine(QPointF(s*0.40, s*0.32), QPointF(s-m, s*0.70))
        p.drawLine(QPointF(m, s*0.70), QPointF(s*0.40, s*0.70))
        p.drawLine(QPointF(s*0.40, s*0.70), QPointF(s-m, s*0.32))
        p.drawLine(QPointF(s-m, s*0.32), QPointF(s-m*1.6, s*0.22))
        p.drawLine(QPointF(s-m, s*0.32), QPointF(s-m*1.6, s*0.42))
        p.drawLine(QPointF(s-m, s*0.70), QPointF(s-m*1.6, s*0.60))
        p.drawLine(QPointF(s-m, s*0.70), QPointF(s-m*1.6, s*0.80))
    elif kind in ("repeat", "repeat_one"):
        p.drawArc(QRectF(m, m, s-2*m, s-2*m), 30*16, 300*16)
        p.drawLine(QPointF(s-m, s*0.30), QPointF(s-m*1.7, s*0.18))
        p.drawLine(QPointF(s-m, s*0.30), QPointF(s-m*1.7, s*0.42))
        if kind == "repeat_one":
            f = QFont("Segoe UI", int(size*0.40)); f.setBold(True)
            p.setFont(f); p.setPen(QPen(c))
            p.drawText(QRectF(0,0,s,s), Qt.AlignmentFlag.AlignCenter, "1")
    elif kind == "queue":
        for y in (s*0.30, s*0.50, s*0.70):
            p.drawLine(QPointF(s*0.18, y), QPointF(s-m, y))
    elif kind in ("vol_high", "vol_low", "vol_mute"):
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        spk = QPolygonF([QPointF(m, s*0.40), QPointF(s*0.32, s*0.40),
                         QPointF(s*0.50, s*0.22), QPointF(s*0.50, s*0.78),
                         QPointF(s*0.32, s*0.60), QPointF(m, s*0.60)])
        p.drawPolygon(spk)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(pen)
        if kind == "vol_high":
            p.drawArc(QRectF(s*0.55, s*0.30, s*0.18, s*0.40), -60*16, 120*16)
            p.drawArc(QRectF(s*0.62, s*0.22, s*0.28, s*0.56), -60*16, 120*16)
        elif kind == "vol_low":
            p.drawArc(QRectF(s*0.55, s*0.30, s*0.18, s*0.40), -60*16, 120*16)
        else:
            p.drawLine(QPointF(s*0.60, s*0.35), QPointF(s*0.85, s*0.65))
            p.drawLine(QPointF(s*0.85, s*0.35), QPointF(s*0.60, s*0.65))
    elif kind == "music":
        p.drawLine(QPointF(s*0.38, s*0.20), QPointF(s*0.38, s*0.72))
        p.drawLine(QPointF(s*0.72, s*0.14), QPointF(s*0.72, s*0.66))
        p.drawLine(QPointF(s*0.38, s*0.20), QPointF(s*0.72, s*0.14))
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(s*0.30, s*0.74), s*0.10, s*0.08)
        p.drawEllipse(QPointF(s*0.64, s*0.68), s*0.10, s*0.08)
    elif kind == "heart":
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        path = QPolygonF([
            QPointF(s/2, s*0.82), QPointF(m, s*0.42), QPointF(s*0.30, s*0.20),
            QPointF(s/2, s*0.36), QPointF(s*0.70, s*0.20), QPointF(s-m, s*0.42)
        ])
        p.drawPolygon(path)
    p.end()
    return pm


                                                 
def color_for(name: str):
    h = hashlib.md5(name.encode("utf-8")).digest()
    palettes = [
        ("#b026ff", "#2e1065"), ("#7c3aed", "#1e1b4b"), ("#d946ef", "#4c1d95"),
        ("#22d3ee", "#0e3a52"), ("#8b5cf6", "#1e1b4b"), ("#f472b6", "#4c1d95"),
        ("#a855f7", "#3b0764"), ("#06b6d4", "#1e1b4b"),
    ]
    return palettes[h[0] % len(palettes)]


def gradient_pixmap(name: str, size: int, radius: int = 6) -> QPixmap:
    c1, c2 = color_for(name)
    pm = QPixmap(size, size); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0, QColor(c1)); grad.setColorAt(1, QColor(c2))
    p.setBrush(QBrush(grad)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(QRectF(0, 0, size, size), radius, radius)
    p.setOpacity(0.30)
    glyph = make_icon("music", int(size*0.45), "#ffffff")
    p.drawPixmap(int(size*0.275), int(size*0.275), glyph)
    p.end()
    return pm


                                           
class WaveformCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(220)
        random.seed(42)
        self._bars = [random.uniform(0.15, 1.0) for _ in range(64)]

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        bg = QLinearGradient(0, 0, w, h)
        bg.setColorAt(0, QColor("#1a0a30")); bg.setColorAt(1, QColor("#08060f"))
        p.setBrush(QBrush(bg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(0, 0, w, h), 18, 18)

        rg = QRadialGradient(w*0.30, h*0.5, w*0.55)
        rg.setColorAt(0.0, QColor(176, 38, 255, 130))
        rg.setColorAt(1.0, QColor(176, 38, 255, 0))
        p.setBrush(QBrush(rg)); p.drawEllipse(QPointF(w*0.30, h*0.5), w*0.55, w*0.55)

        rg2 = QRadialGradient(w*0.85, h*0.7, w*0.4)
        rg2.setColorAt(0.0, QColor(34, 211, 238, 110))
        rg2.setColorAt(1.0, QColor(34, 211, 238, 0))
        p.setBrush(QBrush(rg2)); p.drawEllipse(QPointF(w*0.85, h*0.7), w*0.4, w*0.4)

        n = len(self._bars)
        pad = 28
        avail = w - pad*2
        bw = max(2.0, avail / (n*1.6))
        gap = (avail - bw*n) / (n-1)
        cy = h * 0.55
        max_h = h * 0.58
        for i, v in enumerate(self._bars):
            x = pad + i*(bw+gap)
            bh = max_h * v
            grad = QLinearGradient(0, cy-bh/2, 0, cy+bh/2)
            grad.setColorAt(0, QColor(ACCENT_HOV))
            grad.setColorAt(0.5, QColor(ACCENT))
            grad.setColorAt(1, QColor(ACCENT_2))
            p.setBrush(QBrush(grad)); p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(x, cy-bh/2, bw, bh), bw/2, bw/2)

        pen = QPen(QColor(255,255,255,40)); pen.setWidthF(1)
        p.setPen(pen); p.drawLine(QPointF(pad, cy), QPointF(w-pad, cy))
        p.end()


                                                 
class Playlist:
    def __init__(self):
        self.tracks = []
        self.current_idx = -1

    def __len__(self):
        return len(self.tracks)

    def append(self, path):
        self.tracks.append(path)

    def to_list(self):
        return self.tracks

    def clear(self):
        self.tracks = []
        self.current_idx = -1

    def remove(self, index):
        if 0 <= index < len(self.tracks):
            if index == self.current_idx:
                self.current_idx = -1
            elif index < self.current_idx:
                self.current_idx -= 1
            self.tracks.pop(index)

    def move(self, from_idx, to_idx):
        if from_idx == to_idx: return
        path = self.tracks.pop(from_idx)
        self.tracks.insert(to_idx, path)
        if self.current_idx == from_idx:
            self.current_idx = to_idx
        elif from_idx < self.current_idx <= to_idx:
            self.current_idx -= 1
        elif to_idx <= self.current_idx < from_idx:
            self.current_idx += 1


                                             
class SidebarButton(QPushButton):
    def __init__(self, text, icon_kind=None, parent=None):
        super().__init__("   " + text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True); self.setFixedHeight(44)
        self._kind = icon_kind
        if icon_kind:
            self.setIcon(QIcon(make_icon(icon_kind, 20, TEXT_DIM)))
            self.setIconSize(QSize(20, 20))
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {TEXT_DIM};
                border: none; border-radius: 10px;
                padding: 0 16px; text-align: left;
                font-size: 14px; font-weight: 500;
            }}
            QPushButton:hover {{ color: {TEXT}; background: {SURFACE_2}; }}
            QPushButton:checked {{
                color: {TEXT};
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {ACCENT_DEEP}, stop:1 {ACCENT});
                font-weight: 700;
            }}
        """)
        self.toggled.connect(self._refresh_icon)
    def _refresh_icon(self, checked):
        if self._kind:
            self.setIcon(QIcon(make_icon(self._kind, 20, TEXT if checked else TEXT_DIM)))


class IconButton(QPushButton):
    def __init__(self, kind, size=32, icon_size=18, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._kind = kind; self._icon_size = icon_size
        self._active = False; self._refresh()
        self.setStyleSheet(f"""
            QPushButton {{ background: transparent; border: none; border-radius: {size//2}px; }}
            QPushButton:hover {{ background: rgba(176,38,255,0.20); }}
        """)
    def set_kind(self, kind): self._kind = kind; self._refresh()
    def set_active(self, active): self._active = active; self._refresh()
    def _refresh(self):
        col = ACCENT_HOV if self._active else (TEXT if self._kind in ("play","pause") else TEXT_DIM)
        self.setIcon(QIcon(make_icon(self._kind, self._icon_size, col)))
        self.setIconSize(QSize(self._icon_size, self._icon_size))


class PrimaryPlayButton(QPushButton):
    def __init__(self, size=44, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._kind = "play"; self._size = size; self._refresh()
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {ACCENT}, stop:1 {ACCENT_2});
                border: none; border-radius: {size//2}px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {ACCENT_HOV}, stop:1 #67e8f9);
            }}
        """)
        eff = QGraphicsDropShadowEffect(self); eff.setBlurRadius(28)
        eff.setColor(QColor(176,38,255,200)); eff.setOffset(0, 4)
        self.setGraphicsEffect(eff)
    def set_kind(self, kind): self._kind = kind; self._refresh()
    def _refresh(self):
        self.setIcon(QIcon(make_icon(self._kind, 18, "#ffffff")))
        self.setIconSize(QSize(18, 18))


class TrackItem(QFrame):
    def __init__(self, index, filename, parent=None):
        super().__init__(parent)
        self.setFixedHeight(60)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 6, 16, 6); layout.setSpacing(14)

        self.index_label = QLabel(str(index))
        self.index_label.setFixedWidth(24)
        self.index_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.index_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 13px; font-weight: 600;")
        layout.addWidget(self.index_label)

        self.cover = QLabel(); self.cover.setFixedSize(44, 44)
        self.cover.setPixmap(gradient_pixmap(filename, 44, 6))
        layout.addWidget(self.cover)

        info = QVBoxLayout(); info.setSpacing(2); info.setContentsMargins(0,0,0,0)
        self.title_label = QLabel(filename)
        self.title_label.setStyleSheet(f"color: {TEXT}; font-size: 14px; font-weight: 600;")
        info.addWidget(self.title_label)
        self.artist_label = QLabel("Local file")
        self.artist_label.setStyleSheet(f"color: {TEXT_DIM}; font-size: 12px;")
        info.addWidget(self.artist_label)
        layout.addLayout(info, 1)
        self._normal()
        self.playlist_index = index - 1          
        self._drag_start_pos = None

    def mousePressEvent(self, ev):
        if ev.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = ev.position().toPoint()
        super().mousePressEvent(ev)

    def mouseMoveEvent(self, ev):
        if not self._drag_start_pos: return
        if not (ev.buttons() & Qt.MouseButton.LeftButton): return
        if (ev.position().toPoint() - self._drag_start_pos).manhattanLength() < QApplication.startDragDistance():
            return

        drag = QDrag(self)
        mime = QMimeData()
        mime.setData("application/x-track-index", str(self.playlist_index).encode())
        drag.setMimeData(mime)

        pixmap = self.grab()
        drag.setPixmap(pixmap)
        drag.setHotSpot(ev.position().toPoint())
        drag.exec(Qt.DropAction.MoveAction)

    def _normal(self):
        self.setStyleSheet(f"""
            TrackItem {{ background: transparent; border: none; border-radius: 12px; }}
            TrackItem:hover {{ background: {CARD_HOVER}; }}
        """)
    def set_active(self, active):
        if active:
            self.setStyleSheet(f"""
                TrackItem {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 rgba(191,64,255,0.15), stop:1 rgba(51,230,255,0.05));
                    border: none; border-radius: 12px;
                }}
            """)
            self.index_label.setStyleSheet(f"color: {ACCENT_HOV}; font-size: 13px; font-weight: 800;")
            self.title_label.setStyleSheet(f"color: {ACCENT_HOV}; font-size: 14px; font-weight: 700;")
        else:
            self._normal()
            self.index_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 13px; font-weight: 600;")
            self.title_label.setStyleSheet(f"color: {TEXT}; font-size: 14px; font-weight: 600;")


class ReorderablePlaylistWidget(QWidget):
    def __init__(self, player, parent=None):
        super().__init__(parent)
        self.player = player
        self.setAcceptDrops(True)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 8, 0, 8)
        self.layout.setSpacing(2)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)

    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat("application/x-track-index"):
            e.acceptProposedAction()
        elif e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if e.mimeData().hasFormat("application/x-track-index") or e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        if e.mimeData().hasFormat("application/x-track-index"):
            from_idx = int(e.mimeData().data("application/x-track-index").data().decode())
            pos = e.position()
            to_idx = 0
            for i in range(self.layout.count()):
                widget = self.layout.itemAt(i).widget()
                if widget and pos.y() > widget.y() + widget.height() / 2:
                    to_idx = i + 1
            if from_idx < to_idx: to_idx -= 1
            self.player.move_track(from_idx, to_idx)
            e.acceptProposedAction()
        elif e.mimeData().hasUrls():
            files = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
            if files: self.player.add_files(files)
            e.acceptProposedAction()


class SeekSlider(QSlider):
    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setRange(0, 1000); self.setFixedHeight(16)
        self.setMouseTracking(True); self._apply_style(False)
    def _apply_style(self, hover):
        handle = "12px" if hover else "0px"
        self.setStyleSheet(f"""
            QSlider::groove:horizontal {{ background: {SURFACE_2}; height: 4px; border: none; border-radius: 2px; }}
            QSlider::sub-page:horizontal {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT_2});
                height: 4px; border: none; border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: {TEXT}; width: {handle}; height: {handle};
                border: none; border-radius: 6px; margin: -6px 0;
            }}
        """)
    def enterEvent(self, e): self._apply_style(True);  super().enterEvent(e)
    def leaveEvent(self, e): self._apply_style(False); super().leaveEvent(e)
    def mousePressEvent(self, ev):
        if ev.button() == Qt.MouseButton.LeftButton:
            ratio = ev.position().x() / max(1, self.width())
            self.setValue(int(self.minimum() + ratio * (self.maximum() - self.minimum())))
            self.sliderReleased.emit(); ev.accept()
        super().mousePressEvent(ev)


class VolumeSlider(SeekSlider):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRange(0, 100); self.setValue(70); self.setFixedWidth(110)


                                            
class Player(QMainWindow):
    REPEAT_OFF, REPEAT_ALL, REPEAT_ONE = 0, 1, 2

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Aurora — Player")
        self.resize(1440, 920)
        self.setStyleSheet(f"background: {BG};")
        self.setAcceptDrops(True)

        self.playlist = Playlist()
        self.track_items = []
        self.search_query = ""

        self.shuffle_on = False; self.repeat_mode = self.REPEAT_OFF
        self.previous_volume = 70; self.muted = False; self.liked = False

        self.player = QMediaPlayer()
        self.audio = QAudioOutput()
        self.player.setAudioOutput(self.audio); self.audio.setVolume(0.7)

        self.build_ui(); self.connect_signals(); self.install_shortcuts()

        self.timer = QTimer(); self.timer.timeout.connect(self.update_progress); self.timer.start(250)
        self.player.mediaStatusChanged.connect(self.handle_status)
        self.player.positionChanged.connect(self.on_position_changed)
        self.player.durationChanged.connect(self.on_duration_changed)
        self.player.playbackStateChanged.connect(self.on_playback_state_changed)
        self.load_saved_playlist()

                              
    def build_ui(self):
        root = QWidget(); self.setCentralWidget(root)
        rv = QVBoxLayout(root); rv.setContentsMargins(10,10,10,10); rv.setSpacing(10)
        body = QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(10)

                             
        sidebar = QWidget(); sidebar.setFixedWidth(260)
        sidebar.setStyleSheet(f"background: {SURFACE}; border: none; border-radius: 20px;")
        sl = QVBoxLayout(sidebar); sl.setContentsMargins(16,20,16,20); sl.setSpacing(8)

              
        logo_row = QHBoxLayout(); logo_row.setSpacing(10); logo_row.setContentsMargins(6,0,0,12)
        dot = QLabel(); dot.setFixedSize(30,30)
        pm = QPixmap(30,30); pm.fill(Qt.GlobalColor.transparent)
        pp = QPainter(pm); pp.setRenderHint(QPainter.RenderHint.Antialiasing)
        rg = QRadialGradient(15,15,15)
        rg.setColorAt(0, QColor(ACCENT_HOV)); rg.setColorAt(1, QColor(ACCENT_DEEP))
        pp.setBrush(QBrush(rg)); pp.setPen(Qt.PenStyle.NoPen); pp.drawEllipse(0,0,30,30); pp.end()
        dot.setPixmap(pm); logo_row.addWidget(dot)
        logo = QLabel("Aurora")
        logo.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:900;")
        logo_row.addWidget(logo); logo_row.addStretch()
        wrap = QWidget(); wrap.setLayout(logo_row); sl.addWidget(wrap)
        sl.addSpacing(6)

        self.btn_home    = SidebarButton("Home",    "home")
        self.btn_search  = SidebarButton("Search",  "search")
        self.btn_library = SidebarButton("Library", "library")
        self.btn_home.setChecked(True)
        for b in (self.btn_home, self.btn_search, self.btn_library):
            sl.addWidget(b)
        for btn, idx in ((self.btn_home,0),(self.btn_search,1),(self.btn_library,2)):
            btn.clicked.connect(lambda _=False, i=idx: self.switch_page(i))

        sl.addSpacing(20)
        header = QLabel("COLLECTION")
        header.setStyleSheet(f"color:{TEXT_MUTED};font-size:10px;font-weight:800;padding:4px 14px;")
        sl.addWidget(header)
        add_btn   = SidebarButton("Add files",      "plus")
        clear_btn = SidebarButton("Clear playlist", "trash")
        add_btn.setCheckable(False); clear_btn.setCheckable(False)
        add_btn.clicked.connect(self.open_files); clear_btn.clicked.connect(self.clear_playlist)
        sl.addWidget(add_btn); sl.addWidget(clear_btn)
        sl.addStretch()

                          
        status = QFrame(); status.setFixedHeight(110)
        status.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {ACCENT_DEEP}, stop:1 {ACCENT_2});
                border: none; border-radius: 16px;
            }}
        """)
        eff = QGraphicsDropShadowEffect(status); eff.setBlurRadius(30)
        eff.setColor(QColor(176,38,255,140)); eff.setOffset(0, 6)
        status.setGraphicsEffect(eff)
        st = QVBoxLayout(status); st.setContentsMargins(14,12,14,12); st.setSpacing(2)
        s1 = QLabel("⌁  Drop zone"); s1.setStyleSheet("color:white;font-size:14px;font-weight:900;background:transparent;")
        s2 = QLabel("Drop audio or video files\nanywhere in the window.")
        s2.setStyleSheet("color:rgba(255,255,255,0.85);font-size:11px;background:transparent;")
        st.addWidget(s1); st.addWidget(s2)
        sl.addWidget(status)

                             
        content = QWidget(); content.setStyleSheet(f"background: {SURFACE}; border: none; border-radius: 20px;")
        cv = QVBoxLayout(content); cv.setContentsMargins(0,0,0,0); cv.setSpacing(0)

        top = QWidget(); top.setFixedHeight(64); top.setStyleSheet("background: transparent;")
        tl = QHBoxLayout(top); tl.setContentsMargins(28,0,20,0); tl.setSpacing(12)
        self.page_title = QLabel("Home")
        self.page_title.setStyleSheet(f"color:{TEXT};font-size:22px;font-weight:800;")
        tl.addWidget(self.page_title); tl.addStretch()
        avatar = QLabel("◆"); avatar.setFixedSize(36,36)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {ACCENT}, stop:1 {ACCENT_2});
            color:white;border:none;border-radius:18px;font-size:14px;font-weight:900;
        """)
        tl.addWidget(avatar)
        cv.addWidget(top)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.build_home_page())
        self.stack.addWidget(self.build_search_page())
        self.stack.addWidget(self.build_library_page())
        cv.addWidget(self.stack, 1)

        body.addWidget(sidebar); body.addWidget(content, 1)
        body_w = QWidget(); body_w.setLayout(body)
        rv.addWidget(body_w, 1)
        rv.addWidget(self.build_now_playing_bar())

                                       
    def build_home_page(self):
        outer = QWidget(); outer.setStyleSheet("background: transparent;")
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(self._scroll_style())
        inner = QWidget(); inner.setStyleSheet("background: transparent;")
        v = QVBoxLayout(inner); v.setContentsMargins(28,4,28,28); v.setSpacing(18)

        cap = QLabel("DASHBOARD  ·  TONIGHT")
        cap.setStyleSheet(f"color:{ACCENT_HOV};font-size:11px;font-weight:800;")
        v.addWidget(cap)
        title = QLabel("Tune the night.")
        title.setStyleSheet(f"color:{TEXT};font-size:38px;font-weight:900;")
        v.addWidget(title)

        grid = QGridLayout(); grid.setSpacing(16)
        wave = WaveformCanvas()
        grid.addWidget(wave, 0, 0, 2, 2)

        mood = QFrame()
        mood.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {ACCENT_DEEP}, stop:1 {ACCENT});
                border: none; border-radius: 16px;
            }}
        """)
        ml = QVBoxLayout(mood); ml.setContentsMargins(20,18,20,18)
        m1 = QLabel("NOW MOOD"); m1.setStyleSheet("color:rgba(255,255,255,0.85);font-size:10px;font-weight:800;background:transparent;")
        m2 = QLabel("Neon\nDreamscape"); m2.setStyleSheet("color:white;font-size:26px;font-weight:900;background:transparent;")
        m3 = QLabel("synth · ambient · 84 bpm"); m3.setStyleSheet("color:rgba(255,255,255,0.85);font-size:11px;font-weight:600;background:transparent;")
        ml.addWidget(m1); ml.addWidget(m2); ml.addStretch(); ml.addWidget(m3)
        grid.addWidget(mood, 0, 2, 1, 1)

        stat = QFrame()
        stat.setStyleSheet(f"""
            QFrame {{ background: {SURFACE_2}; border: none; border-radius: 16px; }}
            QFrame:hover {{ background: {ELEVATED}; }}
        """)
        sl2 = QVBoxLayout(stat); sl2.setContentsMargins(20,18,20,18)
        s1 = QLabel("LIBRARY"); s1.setStyleSheet(f"color:{TEXT_MUTED};font-size:10px;font-weight:800;background:transparent;")
        self.home_count = QLabel(f"{len(self.playlist)}"); self.home_count.setStyleSheet(f"color:{TEXT};font-size:42px;font-weight:900;background:transparent;")
        s3 = QLabel("tracks ready to play"); s3.setStyleSheet(f"color:{TEXT_DIM};font-size:12px;background:transparent;")
        sl2.addWidget(s1); sl2.addWidget(self.home_count); sl2.addStretch(); sl2.addWidget(s3)
        grid.addWidget(stat, 1, 2, 1, 1)

        grid.setColumnStretch(0, 2); grid.setColumnStretch(1, 1); grid.setColumnStretch(2, 1)
        grid.setRowStretch(0, 1); grid.setRowStretch(1, 1)
        v.addLayout(grid)

        actions = QHBoxLayout(); actions.setSpacing(10)
        cta = QPushButton("＋  Add files")
        cta.setCursor(Qt.CursorShape.PointingHandCursor); cta.setFixedHeight(48); cta.setFixedWidth(180)
        cta.clicked.connect(self.open_files)
        cta.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT_2});
                color:white; border:none; border-radius:24px; padding:0 26px;
                font-weight:800; font-size:13px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT_HOV}, stop:1 #67e8f9);
            }}
        """)
        ghost = QPushButton("Open library →")
        ghost.setCursor(Qt.CursorShape.PointingHandCursor); ghost.setFixedHeight(48); ghost.setFixedWidth(170)
        ghost.clicked.connect(lambda: self.switch_page(2))
        ghost.setStyleSheet(f"""
            QPushButton {{ background:transparent; color:{TEXT};
                border:none; border-radius:24px; padding:0 22px;
                font-weight:700; font-size:13px; }}
            QPushButton:hover {{ color:{ACCENT_HOV}; }}
        """)
        actions.addWidget(cta); actions.addWidget(ghost); actions.addStretch()
        v.addLayout(actions)

        sec = QLabel("Channels"); sec.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:800;padding-top:6px;")
        v.addWidget(sec)

        channels = [
            ("01", "Midnight Drive", "synth · 124 bpm",  "#7c3aed", "#1e1b4b"),
            ("02", "Velvet Lounge",  "jazz  · 88 bpm",   "#d946ef", "#4c1d95"),
            ("03", "Cyber Bloom",    "edm   · 132 bpm",  "#22d3ee", "#0e3a52"),
            ("04", "Ghost Light",    "ambient · 60 bpm", "#a855f7", "#3b0764"),
        ]
        ch_row = QHBoxLayout(); ch_row.setSpacing(14)
        for num, name, meta, c1, c2 in channels:
            card = QFrame(); card.setMinimumHeight(110)
            card.setStyleSheet(f"""
                QFrame {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {c1}, stop:1 {c2});
                    border: none; border-radius: 14px;
                }}
            """)
            eff = QGraphicsDropShadowEffect(card); eff.setBlurRadius(18); eff.setOffset(0,4)
            eff.setColor(QColor(0,0,0,120)); card.setGraphicsEffect(eff)
            cl = QVBoxLayout(card); cl.setContentsMargins(16,12,16,12)
            n = QLabel(num); n.setStyleSheet("color:rgba(255,255,255,0.65);font-size:10px;font-weight:800;background:transparent;")
            t = QLabel(name); t.setStyleSheet("color:white;font-size:18px;font-weight:900;background:transparent;")
            m = QLabel(meta); m.setStyleSheet("color:rgba(255,255,255,0.80);font-size:11px;font-weight:600;background:transparent;")
            cl.addWidget(n); cl.addStretch(); cl.addWidget(t); cl.addWidget(m)
            ch_row.addWidget(card, 1)
        v.addLayout(ch_row)

        tip = QLabel("⌘  Space play  ·  Ctrl+→ next  ·  Ctrl+← prev  ·  Ctrl+M mute  ·  Ctrl+O open")
        tip.setStyleSheet(f"color:{TEXT_MUTED};font-size:11px;padding:14px 4px 0 4px;")
        v.addWidget(tip)
        v.addStretch()

        scroll.setWidget(inner)
        wl = QVBoxLayout(outer); wl.setContentsMargins(0,0,0,0); wl.addWidget(scroll)
        return outer

    def build_search_page(self):
        w = QWidget(); w.setStyleSheet("background: transparent;")
        v = QVBoxLayout(w); v.setContentsMargins(28,4,28,16); v.setSpacing(16)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search your library…")
        self.search_input.setFixedHeight(48)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background:{SURFACE_2}; color:{TEXT}; border:none;
                border-radius:24px; padding:0 22px; font-size:14px; font-weight:500;
            }}
            QLineEdit:focus {{ border:none; background:{ELEVATED}; }}
        """)
        self.search_input.textChanged.connect(self.on_search_changed)
        v.addWidget(self.search_input)
        self.search_scroll, self.search_layout = self._make_track_scroll()
        v.addWidget(self.search_scroll, 1)
        return w

    def build_library_page(self):
        w = QWidget(); w.setStyleSheet("background: transparent;")
        v = QVBoxLayout(w); v.setContentsMargins(28,4,28,16); v.setSpacing(0)

        hero = QFrame(); hero.setFixedHeight(150)
        hero.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {ACCENT_DEEP}, stop:0.6 #4c1d95, stop:1 {SURFACE});
            border: none; border-radius: 16px;
        """)
        hl = QHBoxLayout(hero); hl.setContentsMargins(22,18,22,18); hl.setSpacing(20)
        cov = QLabel(); cov.setFixedSize(114,114); cov.setPixmap(gradient_pixmap("Aurora Library", 114, 8))
        hl.addWidget(cov)
        info = QVBoxLayout(); info.setSpacing(4); info.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        k = QLabel("PLAYLIST"); k.setStyleSheet("color:rgba(255,255,255,0.85);font-size:11px;font-weight:800;background:transparent;")
        big = QLabel("Your Library"); big.setStyleSheet(f"color:{TEXT};font-size:38px;font-weight:900;background:transparent;")
        self.lib_meta = QLabel("Local files"); self.lib_meta.setStyleSheet(f"color:{TEXT_DIM};font-size:12px;background:transparent;")
        info.addWidget(k); info.addWidget(big); info.addWidget(self.lib_meta)
        hl.addLayout(info, 1)
        v.addWidget(hero); v.addSpacing(14)

        hdr = QHBoxLayout(); hdr.setContentsMargins(16,8,16,8); hdr.setSpacing(14)
        idx_l = QLabel("#"); idx_l.setFixedWidth(24); idx_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        idx_l.setStyleSheet(f"color:{TEXT_MUTED};font-size:11px;font-weight:700;")
        spacer = QLabel(""); spacer.setFixedWidth(44)
        title_l = QLabel("TITLE"); title_l.setStyleSheet(f"color:{TEXT_MUTED};font-size:11px;font-weight:700;")
        hdr.addWidget(idx_l); hdr.addWidget(spacer); hdr.addWidget(title_l); hdr.addStretch()
        v.addLayout(hdr)

        sep = QFrame(); sep.setFixedHeight(1); sep.setStyleSheet(f"background:{SEPARATOR}; border:none;")
        v.addWidget(sep)

        self.library_scroll, self.library_layout = self._make_track_scroll(True)
        v.addWidget(self.library_scroll, 1)
        return w

    def _scroll_style(self):
        return f"""
            QScrollArea {{ border:none; background:transparent; }}
            QScrollBar:vertical {{ background:transparent; width:12px; margin:4px; border:none; }}
            QScrollBar::handle:vertical {{ background:{ELEVATED}; border:none; border-radius:6px; min-height:30px; }}
            QScrollBar::handle:vertical:hover {{ background:{ACCENT_DEEP}; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; border:none; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background:transparent; border:none; }}
        """

    def _make_track_scroll(self, reorderable=False):
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(self._scroll_style())
        if reorderable:
            inner = ReorderablePlaylistWidget(self)
        else:
            inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        if not reorderable:
            lay = QVBoxLayout(inner); lay.setContentsMargins(0,8,0,8); lay.setSpacing(2)
            lay.setAlignment(Qt.AlignmentFlag.AlignTop)
        else:
            lay = inner.layout
        scroll.setWidget(inner)
        return scroll, lay

    def build_now_playing_bar(self):
        bar = QWidget(); bar.setFixedHeight(100)
        bar.setStyleSheet(f"""
            background: rgba(13, 10, 26, 0.75);
            border: none; border-radius: 24px;
        """)
                                                                               
                                                            
        h = QHBoxLayout(bar); h.setContentsMargins(24,12,24,12); h.setSpacing(24)

              
        left = QHBoxLayout(); left.setSpacing(14)
        self.album_art = QLabel(); self.album_art.setFixedSize(64,64)
        self._set_album_art_default(); left.addWidget(self.album_art)
        info = QVBoxLayout(); info.setSpacing(2); info.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self.np_title = QLabel("Nothing playing")
        self.np_title.setStyleSheet(f"color:{TEXT};font-size:14px;font-weight:700;")
        self.np_artist = QLabel("Add files to begin")
        self.np_artist.setStyleSheet(f"color:{TEXT_DIM};font-size:11px;")
        info.addWidget(self.np_title); info.addWidget(self.np_artist)
        left.addLayout(info)
        self.like_btn = IconButton("heart", 30, 16); self.like_btn.clicked.connect(self.toggle_like)
        left.addSpacing(10); left.addWidget(self.like_btn); left.addStretch()
        lw = QWidget(); lw.setLayout(left); lw.setMinimumWidth(260)
        h.addWidget(lw, 1)

                
        center = QVBoxLayout(); center.setSpacing(8); center.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row = QHBoxLayout(); btn_row.setSpacing(20); btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.shuffle_btn = IconButton("shuffle", 32, 16)
        self.prev_btn    = IconButton("prev",    32, 16)
        self.play_btn    = PrimaryPlayButton(42)
        self.next_btn    = IconButton("next",    32, 16)
        self.repeat_btn  = IconButton("repeat",  32, 16)
        for b in (self.shuffle_btn, self.prev_btn, self.play_btn, self.next_btn, self.repeat_btn):
            btn_row.addWidget(b)
        center.addLayout(btn_row)

        seek_row = QHBoxLayout(); seek_row.setSpacing(10)
        self.time_current = QLabel("0:00")
        self.time_current.setStyleSheet(f"color:{TEXT_MUTED};font-size:11px;min-width:40px;")
        self.time_current.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.seek_slider = SeekSlider()
        self.time_total = QLabel("0:00")
        self.time_total.setStyleSheet(f"color:{TEXT_MUTED};font-size:11px;min-width:40px;")
        seek_row.addWidget(self.time_current); seek_row.addWidget(self.seek_slider, 1); seek_row.addWidget(self.time_total)
        center.addLayout(seek_row)
        cw = QWidget(); cw.setLayout(center); cw.setMinimumWidth(420); cw.setMaximumWidth(720)
        h.addWidget(cw, 2)

               
        right = QHBoxLayout(); right.setSpacing(8); right.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.queue_btn = IconButton("queue",    30, 16)
        self.mute_btn  = IconButton("vol_high", 30, 16)
        self.vol_slider = VolumeSlider()
        right.addStretch()
        right.addWidget(self.queue_btn); right.addWidget(self.mute_btn); right.addWidget(self.vol_slider)
        rw = QWidget(); rw.setLayout(right); rw.setMinimumWidth(240)
        h.addWidget(rw, 1)
        return bar

    def _set_album_art_default(self):
        pm = QPixmap(64,64); pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rg = QRadialGradient(32,32,32)
        rg.setColorAt(0, QColor(ACCENT_DEEP)); rg.setColorAt(1, QColor(SURFACE_2))
        p.setBrush(QBrush(rg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(0,0,64,64), 8, 8)
        glyph = make_icon("music", 28, TEXT_DIM)
        p.drawPixmap(18,18, glyph); p.end()
        self.album_art.setPixmap(pm)

    def _set_album_art_for(self, name):
        self.album_art.setPixmap(gradient_pixmap(name, 64, 8))

                                   
    def connect_signals(self):
        self.play_btn.clicked.connect(self.toggle_play)
        self.next_btn.clicked.connect(self.next_track)
        self.prev_btn.clicked.connect(self.prev_track)
        self.shuffle_btn.clicked.connect(self.toggle_shuffle)
        self.repeat_btn.clicked.connect(self.cycle_repeat)
        self.queue_btn.clicked.connect(lambda: self.switch_page(2))
        self.mute_btn.clicked.connect(self.toggle_mute)
        self.vol_slider.valueChanged.connect(self.on_volume_changed)
        self.seek_slider.sliderReleased.connect(self.seek_audio)

    def install_shortcuts(self):
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, activated=self.toggle_play)
        QShortcut(QKeySequence("Ctrl+Right"), self, activated=self.next_track)
        QShortcut(QKeySequence("Ctrl+Left"),  self, activated=self.prev_track)
        QShortcut(QKeySequence("Ctrl+M"),     self, activated=self.toggle_mute)
        QShortcut(QKeySequence("Ctrl+O"),     self, activated=self.open_files)

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)
        self.page_title.setText(["Home", "Search", "Library"][index])
        self.btn_home.setChecked(index == 0)
        self.btn_search.setChecked(index == 1)
        self.btn_library.setChecked(index == 2)
        if index == 1: self.search_input.setFocus()

    def open_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Add Files", "",
            "Media Files (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.mp4 *.avi *.mkv *.mov);;All Files (*)"
        )
        if files: self.add_files(files)

    def add_files(self, files):
        for f in files: self.playlist.append(f)
        if self.playlist.current_idx == -1 and self.playlist.tracks:
            self.playlist.current_idx = 0
        self.rebuild_track_lists(); self.save_playlist(); self.switch_page(2)

    def clear_playlist(self):
        self.player.stop(); self.playlist.clear()
        self.np_title.setText("Nothing playing"); self.np_artist.setText("Add files to begin")
        self._set_album_art_default()
        self.rebuild_track_lists(); self.save_playlist()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction()
    def dropEvent(self, e):
        files = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        if files: self.add_files(files)

    def rebuild_track_lists(self):
        for layout in (self.library_layout, self.search_layout):
            while layout.count():
                item = layout.takeAt(0)
                if item.widget(): item.widget().deleteLater()
        self.track_items.clear()

        if hasattr(self, "lib_meta"):
            n = len(self.playlist)
            self.lib_meta.setText(f"Local files  ·  {n} track{'s' if n != 1 else ''}")
        if hasattr(self, "home_count"):
            self.home_count.setText(str(len(self.playlist)))

        for i, path in enumerate(self.playlist.tracks):
            idx = i + 1
            filename = os.path.basename(path)
            ti = TrackItem(idx, filename)
            ti.mousePressEvent = self._make_click_handler(i)
            ti.customContextMenuRequested.connect(self._make_context_menu(i))
            self.library_layout.addWidget(ti)
            self.track_items.append(ti)
            if self.search_query and self.search_query.lower() in filename.lower():
                clone = TrackItem(idx, filename)
                clone.mousePressEvent = self._make_click_handler(i)
                self.search_layout.addWidget(clone)

        if not self.search_query:
            empty = QLabel("Type above to search your library.")
            empty.setStyleSheet(f"color:{TEXT_MUTED};font-size:13px;padding:20px 16px;")
            self.search_layout.addWidget(empty)
        elif self.search_layout.count() == 0:
            empty = QLabel(f"No results for \u201c{self.search_query}\u201d.")
            empty.setStyleSheet(f"color:{TEXT_MUTED};font-size:13px;padding:20px 16px;")
            self.search_layout.addWidget(empty)

        if not self.track_items:
            empty = QLabel("Your library is empty. Add files to get started.")
            empty.setStyleSheet(f"color:{TEXT_MUTED};font-size:13px;padding:20px 16px;")
            self.library_layout.addWidget(empty)

        self.highlight_current_track()

    def _make_click_handler(self, index):
        def handler(_):
            self.playlist.current_idx = index; self.load(index); self.highlight_current_track()
        return handler

    def _make_context_menu(self, index):
        def show_menu(pos):
            sender = self.sender()
            menu = QMenu(self)
            menu.setStyleSheet(f"""
                QMenu {{ background:{ELEVATED}; color:{TEXT}; border:none; padding:4px; border-radius:8px; }}
                QMenu::item {{ padding:8px 24px; border-radius:6px; }}
                QMenu::item:selected {{ background:{ACCENT_DEEP}; }}
            """)
            a1 = QAction("Play", self); a1.triggered.connect(lambda: (setattr(self.playlist,'current_idx',index), self.load(index), self.highlight_current_track()))
            a2 = QAction("Remove from playlist", self); a2.triggered.connect(lambda: self.remove_index(index))
            menu.addAction(a1); menu.addAction(a2)
            menu.exec(sender.mapToGlobal(pos))
        return show_menu

    def remove_index(self, index):
        was_current = (index == self.playlist.current_idx)
        self.playlist.remove(index)
        if was_current:
            self.player.stop()
            if self.playlist.current_idx != -1: self.load(self.playlist.current_idx)
            else:
                self.np_title.setText("Nothing playing"); self.np_artist.setText("Add files to begin")
                self._set_album_art_default()
        self.rebuild_track_lists(); self.save_playlist()

    def highlight_current_track(self):
        for i, ti in enumerate(self.track_items):
            ti.set_active(i == self.playlist.current_idx)

    def move_track(self, from_idx, to_idx):
        self.playlist.move(from_idx, to_idx)
        self.rebuild_track_lists(); self.save_playlist()

    def on_search_changed(self, text):
        self.search_query = text.strip(); self.rebuild_track_lists()

    def load(self, index):
        if not (0 <= index < len(self.playlist)): return
        path = self.playlist.tracks[index]
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()
        name = os.path.basename(path)
        self.np_title.setText(name); self.np_artist.setText("Local file")
        self._set_album_art_for(name)

    def toggle_play(self):
        if self.player.source().isEmpty() and self.playlist.tracks:
            self.playlist.current_idx = 0 if self.playlist.current_idx == -1 else self.playlist.current_idx
            self.load(self.playlist.current_idx); self.highlight_current_track(); return
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def on_playback_state_changed(self, state):
        self.play_btn.set_kind("pause" if state == QMediaPlayer.PlaybackState.PlayingState else "play")

    def next_track(self):
        nxt = self._pick_next()
        if nxt != -1:
            self.playlist.current_idx = nxt; self.load(nxt); self.highlight_current_track()

    def prev_track(self):
        if self.player.position() > 3000:
            self.player.setPosition(0); return
        if self.playlist.current_idx > 0:
            self.playlist.current_idx -= 1
            self.load(self.playlist.current_idx); self.highlight_current_track()

    def _pick_next(self):
        cur = self.playlist.current_idx
        if cur == -1: return -1
        if self.shuffle_on:
            choices = [i for i in range(len(self.playlist)) if i != cur]
            return random.choice(choices) if choices else -1
        if cur < len(self.playlist) - 1: return cur + 1
        if self.repeat_mode == self.REPEAT_ALL: return 0
        return -1

    def toggle_shuffle(self):
        self.shuffle_on = not self.shuffle_on
        self.shuffle_btn.set_active(self.shuffle_on)

    def cycle_repeat(self):
        self.repeat_mode = (self.repeat_mode + 1) % 3
        if self.repeat_mode == self.REPEAT_OFF:
            self.repeat_btn.set_kind("repeat"); self.repeat_btn.set_active(False)
        elif self.repeat_mode == self.REPEAT_ALL:
            self.repeat_btn.set_kind("repeat"); self.repeat_btn.set_active(True)
        else:
            self.repeat_btn.set_kind("repeat_one"); self.repeat_btn.set_active(True)

    def toggle_like(self):
        self.liked = not self.liked
        self.like_btn.set_active(self.liked)

    def toggle_mute(self):
        if self.muted:
            self.muted = False; self.vol_slider.setValue(self.previous_volume)
        else:
            self.previous_volume = self.vol_slider.value()
            self.muted = True; self.vol_slider.setValue(0)

    def on_volume_changed(self, v):
        self.audio.setVolume(v / 100)
        if v == 0: self.muted = True; self.mute_btn.set_kind("vol_mute")
        else:
            self.muted = False
            self.mute_btn.set_kind("vol_high" if v > 50 else "vol_low")

    def seek_audio(self):
        if self.player.duration() > 0:
            pos = int(self.seek_slider.value() / 1000 * self.player.duration())
            self.player.setPosition(pos)

    def on_position_changed(self, pos): self.time_current.setText(self.format_time(pos))
    def on_duration_changed(self, dur): self.time_total.setText(self.format_time(dur))

    @staticmethod
    def format_time(ms):
        if ms < 0: return "0:00"
        s = ms // 1000; return f"{s//60}:{s%60:02d}"

    def handle_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            if self.repeat_mode == self.REPEAT_ONE and self.playlist.current_idx != -1:
                self.player.setPosition(0); self.player.play(); return
            nxt = self._pick_next()
            if nxt != -1:
                self.playlist.current_idx = nxt; self.load(nxt); self.highlight_current_track()

    def update_progress(self):
        if self.player.duration() > 0:
            v = int(self.player.position() / self.player.duration() * 1000)
            self.seek_slider.blockSignals(True); self.seek_slider.setValue(v); self.seek_slider.blockSignals(False)

    def save_playlist(self):
        try: SAVE_FILE.write_text(json.dumps({"tracks": self.playlist.to_list()}))
        except Exception: pass

    def load_saved_playlist(self):
        if not SAVE_FILE.exists(): return
        try:
            data = json.loads(SAVE_FILE.read_text())
            tracks = [t for t in data.get("tracks", []) if os.path.exists(t)]
            if tracks:
                for t in tracks: self.playlist.append(t)
                self.playlist.current_idx = 0
                self.rebuild_track_lists()
        except Exception: pass

                                         
if __name__ == "__main__":
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10); font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)
    win = Player(); win.show()
    sys.exit(app.exec())
