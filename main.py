import math
import os
import random

from kivy.app import App
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import (
    Color, Ellipse, Line, PopMatrix, PushMatrix, Rectangle, Rotate, Scale,
    RoundedRectangle, Triangle,
)
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def asset(name):
    """Path absolut ke file di folder proyek (aman di PC, Pydroid, dan APK)."""
    return os.path.join(BASE_DIR, name)


# ---------- WARNA ----------
BG = (0.05, 0.03, 0.04, 1)
PANEL = (0.10, 0.06, 0.07, 1)
ROSE = (0.80, 0.12, 0.20, 1)
ROSE_DARK = (0.42, 0.03, 0.08, 1)
GOLD = (0.88, 0.72, 0.40, 1)
GOLD_LIGHT = (0.98, 0.90, 0.66, 1)
PAPER = (0.95, 0.90, 0.80, 1)
INK = (0.30, 0.16, 0.10, 1)
WHITE = (1, 1, 1, 1)

# ---------- TEKS ----------
TITLE = "DEAR AZZAHRA"
SUBTITLE = "A LOVE LETTER BY IKI"
QUOTE = '"Karena kamu adalah segalanya."'

LETTER_TEXT = """Untuk Azzahra,

Ada banyak hal di dunia ini yang bisa berubah dalam sekejap, tapi perasaanku padamu tidak pernah berubah sejak pertama kali aku mengenalmu.

Terima kasih sudah hadir dalam hidupku. Kamu adalah alasan kenapa aku terus berusaha menjadi lebih baik.

Aku berjanji akan selalu jujur padamu, akan menjaga hatimu sebaik aku menjaga hatiku sendiri, dan akan tetap ada saat kamu butuh seseorang untuk mendengarkan.

Mungkin tidak semua hari kita akan sempurna. Tapi aku ingin kita selalu kembali untuk saling memahami.

Aku akan selalu di sini, untukmu, hari ini dan nanti.

I Love You

- Iki -
"""

SECRET_TEXT = """Azzahra,

Kamu bukan hanya
yang aku cintai,
tapi juga alasan
aku bahagia.

Aku sayang kamu.

- Iki -"""

# ---------- FOTO & MUSIK ----------
PHOTOS = ["couple1.jpg", "couple2.jpg", "couple3.jpg"]
FRAME_CREAM = "frame_cream.jpg"
FRAME_SCRAP = "frame_scrap.jpg"
FRAME_RATIO = 736 / 1104  # rasio asli gambar bingkai

# Lapisan foto (PNG transparan) yang sudah disesuaikan dengan sudut jendela bingkai
SLIDES = [
    (FRAME_CREAM, ["ov_cream_top.png", "ov_cream_bottom.png"]),
    (FRAME_SCRAP, ["ov_scrap.png"]),
]
LETTER_BG = "letter_bg.jpg"
MUSIC_FILE = "background.mp3"
MUSIC_VOLUME = 0.5


# ---------- HELPER ----------
def paint_bg(widget, color):
    """Mengecat latar belakang widget dengan warna solid."""
    with widget.canvas.before:
        Color(*color)
        rect = Rectangle(pos=widget.pos, size=widget.size)

    def update(*_):
        rect.pos = widget.pos
        rect.size = widget.size

    widget.bind(pos=update, size=update)


def make_label(text, size, color=GOLD_LIGHT, bold=False, italic=False):
    """Label tengah yang membungkus teks sesuai lebar dan tingginya mengikuti isi."""
    lbl = Label(
        text=text, font_size=sp(size), color=color, bold=bold, italic=italic,
        halign="center", valign="middle", size_hint_y=None,
    )

    def fit_width(instance, width):
        if width > 0:  # hindari wrap per huruf saat lebar belum diketahui
            instance.text_size = (width, None)

    def fit_height(instance, texture_size):
        instance.height = texture_size[1]

    lbl.bind(width=fit_width, texture_size=fit_height)
    return lbl


def centered(widget):
    """Menaruh widget di tengah secara horizontal dalam satu baris."""
    row = BoxLayout(size_hint_y=None, height=widget.height)
    row.add_widget(Widget())
    row.add_widget(widget)
    row.add_widget(Widget())
    return row


# ---------- WIDGET KUSTOM ----------
class RoundButton(Button):
    """Tombol bergaya gold dengan sudut membulat."""

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("color", GOLD_LIGHT)
        kwargs.setdefault("font_size", sp(17))
        super().__init__(**kwargs)
        with self.canvas.before:
            self._fill_color = Color(*ROSE_DARK)
            self._fill = RoundedRectangle(radius=[dp(24)])
            Color(*GOLD)
            self._line = Line(width=dp(1.2))
        self.bind(pos=self._redraw, size=self._redraw, state=self._on_state)
        self._redraw()

    def _redraw(self, *_):
        self._fill.pos = self.pos
        self._fill.size = self.size
        self._line.rounded_rectangle = (
            self.x, self.y, self.width, self.height, dp(24)
        )

    def _on_state(self, *_):
        self._fill_color.rgba = ROSE if self.state == "down" else ROSE_DARK


class Heart(Widget):
    """Lingkaran bercahaya yang berdenyut pelan."""
    pulse = NumericProperty(1.0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(120), dp(120))
        with self.canvas:
            Color(ROSE[0], ROSE[1], ROSE[2], 0.25)
            self.glow = Ellipse()
            Color(*ROSE)
            self.shape = Ellipse()
        self.bind(pos=self._update, size=self._update, pulse=self._update)
        self._update()
        Clock.schedule_interval(self.beat, 1.2)

    def _update(self, *_):
        d = dp(50) * self.pulse
        g = d * 1.6
        cx, cy = self.center
        self.shape.size = (d, d)
        self.shape.pos = (cx - d / 2, cy - d / 2)
        self.glow.size = (g, g)
        self.glow.pos = (cx - g / 2, cy - g / 2)

    def beat(self, dt):
        (
            Animation(pulse=1.25, duration=0.4, t="out_quad")
            + Animation(pulse=1.0, duration=0.4, t="in_quad")
        ).start(self)


class Crown(Widget):
    """Mahkota emas sederhana dari bentuk dasar."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(70), dp(48))
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        x, y, w, h = self.x, self.y, self.width, self.height
        base = h * 0.3
        with self.canvas:
            Color(*GOLD)
            Rectangle(pos=(x, y), size=(w, base))
            for cx in (0.15, 0.5, 0.85):
                px = x + w * cx
                Triangle(points=[
                    px - w * 0.15, y + base,
                    px, y + h,
                    px + w * 0.15, y + base,
                ])


class LockIcon(Widget):
    """Ikon gembok untuk layar pesan rahasia."""

    def __init__(self, tint=GOLD, **kwargs):
        self.tint = tint
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(40), dp(48))
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        x, y, w, h = self.x, self.y, self.width, self.height
        with self.canvas:
            Color(*self.tint)
            Line(circle=(x + w / 2, y + h * 0.68, w * 0.3), width=dp(2))
            RoundedRectangle(pos=(x, y), size=(w, h * 0.55), radius=[dp(4)])


class LoadBar(Widget):
    """Bar progres untuk layar splash."""
    progress = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(220), dp(8))
        with self.canvas:
            Color(0.2, 0.12, 0.14, 1)
            self._track = Rectangle()
            Color(*ROSE)
            self._fill = Rectangle()
        self.bind(pos=self._draw, size=self._draw, progress=self._draw)
        self._draw()

    def _draw(self, *_):
        self._track.pos = self.pos
        self._track.size = self.size
        self._fill.pos = self.pos
        self._fill.size = (self.width * self.progress, self.height)


class FrameSlide(FloatLayout):
    """Satu slide galeri: gambar bingkai dengan foto di jendelanya."""

    def __init__(self, frame, windows, **kwargs):
        super().__init__(**kwargs)
        self.photos = []
        self.size_hint = (1, 1)
        self.pos_hint = {"center_x": 0.5, "center_y": 0.5}
        self.add_widget(Image(
            source=asset(frame), allow_stretch=True, keep_ratio=False,
            size_hint=(1, 1), pos_hint={"x": 0, "y": 0},
        ))
        for overlay in windows:
            img = Image(
                source=asset(overlay), allow_stretch=True, keep_ratio=False,
                size_hint=(1, 1), pos_hint={"x": 0, "y": 0},
            )
            self.photos.append(img)
            self.add_widget(img)


class Sparkles(Widget):
    """Kilauan emas kecil yang melayang pelan di atas galeri."""

    def __init__(self, n=24, **kwargs):
        super().__init__(**kwargs)
        self.dots = [self._new(random.random()) for _ in range(n)]
        self._event = None

    def _new(self, y):
        return {
            "x": random.random(), "y": y,
            "s": random.uniform(dp(2), dp(5)),
            "v": random.uniform(0.02, 0.06),
            "ph": random.random() * 6.28,
        }

    def start(self):
        self.stop()
        self._event = Clock.schedule_interval(self._tick, 1 / 30)

    def stop(self):
        if self._event:
            self._event.cancel()
            self._event = None

    def _tick(self, dt):
        w, h = self.size
        self.canvas.clear()
        if w <= 0 or h <= 0:
            return
        with self.canvas:
            for d in self.dots:
                d["y"] += d["v"] * dt
                d["ph"] += dt * 2.2
                if d["y"] > 1.0:
                    d.update(self._new(0.0))
                alpha = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(d["ph"]))
                Color(1, 0.86, 0.5, alpha * 0.9)
                s = d["s"]
                cx = self.x + d["x"] * w
                cy = self.y + d["y"] * h
                Ellipse(pos=(cx - s / 2, cy - s / 2), size=(s, s))


class ShowCase(FloatLayout):
    """Galeri: slide berganti dengan fade + zoom lembut, foto muncul bertahap."""
    INTERVAL = 4.5

    def __init__(self, slides, **kwargs):
        super().__init__(**kwargs)
        self.slides = slides
        self.idx = -1
        self.current = None
        self.sparkles = Sparkles()
        self._timer = None

    def start(self):
        self.stop()
        self.idx = -1
        self.current = None
        self.clear_widgets()
        self.show(0)
        self.sparkles.start()
        self._timer = Clock.schedule_interval(lambda dt: self.step(1), self.INTERVAL)

    def stop(self):
        if self._timer:
            self._timer.cancel()
            self._timer = None
        self.sparkles.stop()

    def step(self, d):
        self.show((self.idx + d) % len(self.slides))

    def show(self, idx):
        if idx == self.idx:
            return
        old, new = self.current, self.slides[idx]
        self.idx, self.current = idx, new
        if old is not None:
            fade = Animation(opacity=0, size_hint=(1.04, 1.04), duration=0.7, t="in_quad")
            fade.bind(on_complete=lambda *_, o=old: self.remove_widget(o))
            fade.start(old)
        new.opacity = 0
        new.size_hint = (0.92, 0.92)
        self.add_widget(new)
        if self.sparkles.parent is self:
            self.remove_widget(self.sparkles)
        self.add_widget(self.sparkles)  # kilauan selalu di paling atas
        Animation(opacity=1, size_hint=(1, 1), duration=1.2, t="out_cubic").start(new)
        for i, photo in enumerate(new.photos):
            photo.opacity = 0
            Clock.schedule_once(
                lambda dt, p=photo: Animation(opacity=1, duration=1.0).start(p),
                0.35 + 0.35 * i,
            )

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.ud["sx"] = touch.x
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        sx = touch.ud.get("sx")
        if sx is not None:
            dx = touch.x - sx
            if abs(dx) > dp(50):
                self.step(-1 if dx > 0 else 1)
        return super().on_touch_up(touch)


class RatioBox(FloatLayout):
    """Menaruh child dengan rasio tetap di tengah, tanpa terpotong."""

    def __init__(self, child, **kwargs):
        super().__init__(**kwargs)
        child.size_hint = (None, None)
        self.child = child
        self.add_widget(child)
        self.bind(pos=self._fit, size=self._fit)

    def _fit(self, *_):
        w, h = self.size
        if w <= 0 or h <= 0:
            return
        cw = min(w, h * FRAME_RATIO)
        ch = cw / FRAME_RATIO
        self.child.size = (cw, ch)
        self.child.pos = (self.x + (w - cw) / 2, self.y + (h - ch) / 2)


# ---------- FOTO HIASAN (pengganti mahkota) ----------
class PhotoCrest(Image):
    """Gambar siluet putri bermahkota yang tampil di posisi mahkota lama."""

    def __init__(self, **kwargs):
        super().__init__(
            source=asset("crown.jpg"), allow_stretch=True, keep_ratio=True,
            size_hint=(None, None), size=(dp(115), dp(150)), **kwargs,
        )


# ---------- MAWAR MEKAR ----------
# (jumlah kelopak, panjang relatif, lebar relatif, warna, sudut awal) dari luar ke dalam
ROSE_LAYERS = [
    (5, 1.00, 0.80, (0.40, 0.02, 0.07, 1), 0),
    (5, 0.90, 0.78, (0.55, 0.04, 0.11, 1), 36),
    (6, 0.78, 0.74, (0.70, 0.07, 0.14, 1), 12),
    (5, 0.64, 0.70, (0.84, 0.12, 0.21, 1), 48),
    (5, 0.50, 0.66, (0.92, 0.20, 0.29, 1), 24),
]


class Rose(Widget):
    """Mawar merah yang mekar perlahan lalu kembali menutup, berulang."""
    bloom = NumericProperty(0.0)  # 0 = kuncup, 1 = mekar penuh

    def __init__(self, dia=230, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(dia), dp(dia))
        self.bind(pos=self._draw, size=self._draw, bloom=self._draw)
        self._draw()
        self._cycle()

    def _cycle(self, *_):
        seq = (
            Animation(bloom=1.0, duration=2.6, t="out_cubic")
            + Animation(duration=1.6)
            + Animation(bloom=0.15, duration=2.4, t="in_out_quad")
            + Animation(duration=0.9)
        )
        seq.bind(on_complete=self._cycle)
        seq.start(self)

    def _draw(self, *_):
        self.canvas.clear()
        if self.width <= 0:
            return
        x, y, w, h = self.x, self.y, self.width, self.height
        cx = x + w / 2
        R = w * 0.30                 # jari-jari kepala mawar
        hx, hy = cx, y + h * 0.66    # pusat kepala mawar
        b = self.bloom
        with self.canvas:
            # batang
            Color(0.20, 0.40, 0.16, 1)
            Line(points=[hx, hy - R * 0.7, hx, y + h * 0.02], width=dp(3.5))
            # daun kiri dan kanan
            ly = y + h * 0.28
            for angle, color in ((35, (0.24, 0.48, 0.20, 1)), (-35, (0.18, 0.40, 0.15, 1))):
                Color(*color)
                lw, lh = w * 0.20, w * 0.36
                PushMatrix()
                Rotate(angle=angle, origin=(hx, ly))
                Ellipse(pos=(hx - lw / 2, ly), size=(lw, lh))
                PopMatrix()
            # kelopak berlapis
            for n, length, wid, color, start in ROSE_LAYERS:
                Color(*color)
                ph = R * length * (0.35 + 0.65 * b)
                pw = ph * wid
                d = ph * 0.5 + R * 0.02
                for i in range(n):
                    PushMatrix()
                    Rotate(angle=start + i * 360 / n, origin=(hx, hy))
                    Ellipse(pos=(hx - pw / 2, hy + d - ph / 2), size=(pw, ph))
                    PopMatrix()
            # lipatan kelopak (lengkung gelap)
            Color(0.28, 0.01, 0.04, 0.55)
            for k in range(3):
                rr = R * (0.20 + 0.14 * k) * (0.5 + 0.5 * b)
                a0 = k * 70 + 20
                Line(circle=(hx, hy, rr, a0, a0 + 150), width=dp(1.1))
            # pusat bunga
            Color(0.30, 0.02, 0.05, 1)
            r = R * 0.12 * (0.5 + 0.5 * b)
            Ellipse(pos=(hx - r, hy - r), size=(r * 2, r * 2))


# ---------- LAYAR ----------
class SplashScreen(Screen):
    """Layar 1: logo dan bar loading, lalu masuk ke Home otomatis."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        paint_bg(self, BG)

        root = BoxLayout(orientation="vertical", padding=dp(30), spacing=dp(12))
        root.add_widget(Widget())
        root.add_widget(make_label(QUOTE, 15, color=GOLD, italic=True))
        root.add_widget(centered(PhotoCrest()))
        root.add_widget(make_label("DEAR\nAZZAHRA", 36, color=GOLD_LIGHT, bold=True))
        root.add_widget(make_label(SUBTITLE, 12, color=PAPER))
        root.add_widget(Widget(size_hint_y=None, height=dp(24)))
        self.bar = LoadBar()
        root.add_widget(centered(self.bar))
        root.add_widget(make_label("Loading...", 13, color=GOLD))
        root.add_widget(Widget())
        self.add_widget(root)

    def on_enter(self, *_):
        Animation.cancel_all(self.bar)
        self.bar.progress = 0
        anim = Animation(progress=1, duration=3)
        anim.bind(on_complete=self._go_home)
        anim.start(self.bar)

    def on_leave(self, *_):
        Animation.cancel_all(self.bar)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._go_home()
            return True
        return super().on_touch_down(touch)

    def _go_home(self, *_):
        if self.manager and self.manager.current == "splash":
            self.manager.current = "home"


class Divider(Widget):
    """Garis emas tipis dengan titik di tengah sebagai pemisah judul dan teks."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(240), dp(16))
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        x, w = self.x, self.width
        y = self.y + self.height / 2
        with self.canvas:
            Color(*GOLD)
            Line(points=[x, y, x + w * 0.38, y], width=dp(0.8))
            Line(points=[x + w * 0.62, y, x + w, y], width=dp(0.8))
            Ellipse(pos=(x + w / 2 - dp(3), y - dp(3)), size=(dp(6), dp(6)))


class HomeScreen(Screen):
    """Layar 2: mawar yang mekar, judul, dan tombol Buka Surat."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        paint_bg(self, BG)

        root = BoxLayout(orientation="vertical", padding=[dp(34), dp(30)], spacing=dp(6))
        root.add_widget(Widget(size_hint_y=2))
        root.add_widget(centered(Rose(dia=200)))
        root.add_widget(Widget(size_hint_y=None, height=dp(8)))
        root.add_widget(make_label("Dear\nAzzahra", 46, color=GOLD_LIGHT, italic=True))
        root.add_widget(centered(Divider()))
        root.add_widget(make_label(
            "Ada sesuatu yang\ningin aku sampaikan...", 15, color=PAPER, italic=True))
        root.add_widget(Widget(size_hint_y=None, height=dp(26)))

        buka = RoundButton(text="Buka Surat", size_hint=(None, None), size=(dp(220), dp(56)))
        buka.bind(on_release=lambda *_: setattr(self.manager, "current", "letter"))
        root.add_widget(centered(buka))

        root.add_widget(Widget(size_hint_y=None, height=dp(22)))
        root.add_widget(make_label("- Iki -", 12, color=GOLD))
        root.add_widget(Widget(size_hint_y=1.4))
        self.add_widget(root)


class LetterScreen(Screen):
    """Layar 3: surat yang diketik perlahan di atas background kertas."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        paint_bg(self, BG)
        self.full_text = LETTER_TEXT
        self.idx = 0
        self.typing = False
        self._event = None

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        # Kertas: background gambar dengan padding agar teks tidak menabrak hiasan
        paper = BoxLayout(
            orientation="vertical",
            padding=[dp(34), dp(56), dp(64), dp(48)],  # kiri, atas, kanan, bawah
        )
        with paper.canvas.before:
            bg = asset(LETTER_BG)
            if os.path.exists(bg):
                Color(*WHITE)
                self._paper = Rectangle(source=bg)
            else:
                Color(*PAPER)  # warna kertas jika gambar belum ada
                self._paper = Rectangle()
        paper.bind(pos=self._redraw_paper, size=self._redraw_paper)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.text = Label(
            text="", color=INK, font_size=sp(16),
            halign="left", valign="top", size_hint_y=None,
        )
        self.text.bind(
            width=lambda i, w: setattr(i, "text_size", (w, None)) if w > 0 else None,
            texture_size=lambda i, v: setattr(i, "height", v[1]),
        )
        self.scroll.add_widget(self.text)
        paper.add_widget(self.scroll)
        root.add_widget(paper)

        nxt = RoundButton(text="Next >", size_hint=(None, None), size=(dp(130), dp(44)))
        nxt.bind(on_release=lambda *_: setattr(self.manager, "current", "gallery"))
        row = BoxLayout(size_hint_y=None, height=dp(50))
        row.add_widget(Widget())
        row.add_widget(nxt)
        root.add_widget(row)

        self.add_widget(root)

    def _redraw_paper(self, widget, *_):
        self._paper.pos = widget.pos
        self._paper.size = widget.size

    def on_enter(self, *_):
        self._stop_timer()
        self.idx = 0
        self.text.text = ""
        self.typing = True
        self._event = Clock.schedule_interval(self._type_step, 1 / 30)

    def on_leave(self, *_):
        self._stop_timer()

    def _type_step(self, dt):
        self.idx = min(self.idx + 3, len(self.full_text))
        self.text.text = self.full_text[:self.idx]
        if self.idx >= len(self.full_text):
            self.finish_typing()

    def finish_typing(self):
        self._stop_timer()
        self.typing = False
        self.text.text = self.full_text
        self.scroll.scroll_y = 1

    def _stop_timer(self):
        if self._event:
            self._event.cancel()
            self._event = None

    def on_touch_down(self, touch):
        # Sentuh saat mengetik untuk langsung menampilkan seluruh surat
        if self.typing and self.collide_point(*touch.pos):
            self.finish_typing()
            return True
        return super().on_touch_down(touch)


class GalleryScreen(Screen):
    """Layar 4: galeri bingkai scrapbook dengan transisi lembut dan kilauan emas."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        paint_bg(self, BG)

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
        root.add_widget(make_label("Our Memories", 26, color=GOLD, italic=True))

        self.showcase = ShowCase([FrameSlide(f, w) for f, w in SLIDES])
        root.add_widget(RatioBox(self.showcase))

        nav = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        back = RoundButton(text="< Back")
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "letter"))
        nxt = RoundButton(text="Next >")
        nxt.bind(on_release=lambda *_: setattr(self.manager, "current", "secret"))
        nav.add_widget(back)
        nav.add_widget(nxt)
        root.add_widget(nav)

        self.add_widget(root)

    def on_enter(self, *_):
        self.showcase.start()

    def on_leave(self, *_):
        self.showcase.stop()


class SecretScreen(Screen):
    """Layar 5: pesan rahasia dalam kartu gelap di atas latar bunga."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Image(
            source=asset("secret_bg.jpg"), allow_stretch=True, keep_ratio=False,
            size_hint=(1, 1), pos_hint={"x": 0, "y": 0},
        ))

        root = BoxLayout(orientation="vertical", padding=dp(28), spacing=dp(14))
        root.add_widget(Widget())
        root.add_widget(centered(LockIcon(tint=ROSE_DARK)))
        root.add_widget(make_label("A Secret\nMessage", 24, color=ROSE_DARK,
                                   bold=True, italic=True))

        card = BoxLayout(orientation="vertical", padding=dp(22),
                         size_hint_y=None, height=dp(300))
        with card.canvas.before:
            Color(0.10, 0.06, 0.07, 0.88)
            self._card_bg = RoundedRectangle(radius=[dp(16)])
            Color(*GOLD)
            self._card_line = Line(width=dp(1.2))
        card.bind(pos=self._redraw_card, size=self._redraw_card)
        card.add_widget(make_label(SECRET_TEXT, 17, color=GOLD_LIGHT))
        root.add_widget(card)

        tutup = RoundButton(text="Tutup", size_hint=(None, None), size=(dp(140), dp(44)))
        tutup.bind(on_release=lambda *_: setattr(self.manager, "current", "ending"))
        root.add_widget(centered(tutup))
        root.add_widget(Widget())
        self.add_widget(root)

    def _redraw_card(self, card, *_):
        self._card_bg.pos = card.pos
        self._card_bg.size = card.size
        self._card_line.rounded_rectangle = (
            card.x, card.y, card.width, card.height, dp(16)
        )


class EndingScreen(Screen):
    """Layar 6: penutup I LOVE YOU dengan mawar dan tombol Mulai Lagi."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        paint_bg(self, BG)

        root = BoxLayout(orientation="vertical", padding=[dp(30), dp(24)], spacing=dp(8))
        root.add_widget(Widget(size_hint_y=1))
        root.add_widget(centered(PhotoCrest()))
        root.add_widget(make_label("I LOVE\nYOU", 50, color=GOLD_LIGHT, bold=True))
        root.add_widget(centered(Divider()))
        root.add_widget(centered(Rose(dia=230)))
        root.add_widget(make_label("Forever Yours,\nAzzahra", 20, color=PAPER, italic=True))
        root.add_widget(make_label("- Iki -", 24, color=GOLD, italic=True))

        again = RoundButton(text="Mulai Lagi", size_hint=(None, None), size=(dp(190), dp(50)))
        again.bind(on_release=lambda *_: setattr(self.manager, "current", "splash"))
        root.add_widget(centered(again))
        root.add_widget(Widget(size_hint_y=0.5))
        self.add_widget(root)


# ---------- APLIKASI ----------
class DearAzzahraApp(App):
    def build(self):
        self.title = TITLE
        Window.clearcolor = BG
        Window.bind(on_keyboard=self._on_key)

        self.music = SoundLoader.load(asset(MUSIC_FILE))
        if self.music:
            self.music.loop = True
            self.music.volume = MUSIC_VOLUME

        self.sm = ScreenManager(transition=FadeTransition(duration=0.6))
        self.sm.add_widget(SplashScreen(name="splash"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(LetterScreen(name="letter"))
        self.sm.add_widget(GalleryScreen(name="gallery"))
        self.sm.add_widget(SecretScreen(name="secret"))
        self.sm.add_widget(EndingScreen(name="ending"))
        return self.sm

    def on_start(self):
        # Musik langsung diputar otomatis, tanpa tombol
        self._play_music()
        self.sm.get_screen("splash").on_enter()

    def on_pause(self):
        if self.music:
            self.music.stop()
        return True

    def on_resume(self):
        self._play_music()

    def _play_music(self):
        if self.music:
            self.music.play()

    def _on_key(self, window, key, *args):
        # Tombol Back Android (keycode 27) kembali ke layar sebelumnya
        back_to = {
            "letter": "home",
            "gallery": "letter",
            "secret": "gallery",
            "ending": "secret",
        }
        if key == 27 and self.sm.current in back_to:
            self.sm.current = back_to[self.sm.current]
            return True
        return False


if __name__ == "__main__":
    DearAzzahraApp().run()
