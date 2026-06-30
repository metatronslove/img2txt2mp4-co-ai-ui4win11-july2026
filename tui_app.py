#!/usr/bin/env python3
import urwid
import threading
import logging
from tkinter import filedialog, Tk
from config import DEFAULT_NUM_FRAMES, DEFAULT_FPS
from orchestrator import Orchestrator

class TuiLogHandler(logging.Handler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback
    def emit(self, record):
        self.callback(self.format(record))

class VideoTUI:
    def __init__(self):
        self.log_walker = urwid.SimpleListWalker([])
        self.log_box = urwid.ListBox(self.log_walker)

        self.positive_edit = urwid.Edit("Pozitif Prompt: ", "")
        self.negative_edit = urwid.Edit("Negatif Prompt: ", "")
        self.start_image_edit = urwid.Edit("Başlangıç Görseli: ", "")
        self.char_images_edit = urwid.Edit("Karakter Görselleri (virgülle): ", "")

        self.resolution_radio = urwid.RadioGroup([
            urwid.RadioButton([], label="240p", state=True),
            urwid.RadioButton([], label="480p")
        ])
        self.aspect_radio = urwid.RadioGroup([
            urwid.RadioButton([], label="9:16", state=True),
            urwid.RadioButton([], label="16:9")
        ])

        self.frames_edit = urwid.Edit("Kare Sayısı: ", str(DEFAULT_NUM_FRAMES))
        self.fps_edit = urwid.Edit("FPS: ", str(DEFAULT_FPS))

        self.start_button = urwid.Button("▶ Başlat", self.on_start)
        self.start_button = urwid.AttrMap(self.start_button, 'button', 'button_focus')
        self.select_start_btn = urwid.Button("📂 Seç", self.on_select_start_image)
        self.select_char_btn = urwid.Button("📂 Seç", self.on_select_char_images)

        self.progress = urwid.ProgressBar('normal', 'complete')
        self.status_text = urwid.Text("Hazır")

        inputs = [
            urwid.Divider(),
            self.positive_edit,
            self.negative_edit,
            urwid.Columns([self.start_image_edit, urwid.Padding(self.select_start_btn, width=10, align='right')]),
            urwid.Columns([self.char_images_edit, urwid.Padding(self.select_char_btn, width=10, align='right')]),
            urwid.Divider(),
            urwid.Text("Çözünürlük:", align='left'),
            urwid.Columns([self.resolution_radio[0], self.resolution_radio[1]]),
            urwid.Text("Aspect Oranı:", align='left'),
            urwid.Columns([self.aspect_radio[0], self.aspect_radio[1]]),
            self.frames_edit,
            self.fps_edit,
            urwid.Divider(),
            urwid.Padding(self.start_button, align='center', width=20),
        ]
        left_panel = urwid.LineBox(urwid.ListBox(urwid.SimpleListWalker(inputs)), title="🎬 Kontroller")
        right_panel = urwid.LineBox(self.log_box, title="📋 Log")
        columns = urwid.Columns([('weight', 1, left_panel), ('weight', 2, right_panel)], dividechars=1)

        footer = urwid.Pile([
            urwid.AttrMap(self.progress, 'progress'),
            urwid.AttrMap(self.status_text, 'status')
        ])
        footer = urwid.LineBox(footer, title="Durum")

        main = urwid.Frame(
            header=urwid.Text("🎥 Text-to-Video + Image-to-Text | Çift GPU (0: T2V, 1: I2T)", align='center'),
            body=urwid.Filler(columns, valign='top'),
            footer=footer
        )

        palette = [
            ('normal', 'white', 'black'),
            ('complete', 'white', 'dark green'),
            ('button', 'white', 'dark blue'),
            ('button_focus', 'black', 'light gray'),
            ('progress', 'white', 'dark blue'),
            ('status', 'white', 'black'),
        ]
        self.loop = urwid.MainLoop(main, palette, unhandled_input=lambda k: self.loop.quit() if k in ('q','Q') else None)
        self.logger = logging.getLogger()
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(TuiLogHandler(self.add_log))
        self.orchestrator = Orchestrator(
            status_callback=self.set_status,
            log_callback=self.add_log,
            progress_callback=self.set_progress
        )

    def add_log(self, msg):
        self.log_walker.append(urwid.Text(msg))
        self.log_box.set_focus(len(self.log_walker)-1)

    def set_status(self, msg):
        self.status_text.set_text(msg)
        self.loop.draw_screen()

    def set_progress(self, current, total):
        self.progress.set_completion(current/total*100)
        self.loop.draw_screen()

    def on_select_start_image(self, _):
        root=Tk(); root.withdraw(); path=filedialog.askopenfilename(filetypes=[("Image files","*.png *.jpg *.jpeg *.bmp")]); root.destroy()
        if path: self.start_image_edit.set_edit_text(path)

    def on_select_char_images(self, _):
        root=Tk(); root.withdraw(); paths=filedialog.askopenfilenames(filetypes=[("Image files","*.png *.jpg *.jpeg *.bmp")]); root.destroy()
        if paths: self.char_images_edit.set_edit_text(",".join(paths))

    def on_start(self, _):
        positive = self.positive_edit.get_edit_text().strip()
        if not positive:
            self.add_log("❌ Pozitif prompt boş olamaz!")
            return
        try: num_frames = int(self.frames_edit.get_edit_text())
        except: num_frames = DEFAULT_NUM_FRAMES
        try: fps = int(self.fps_edit.get_edit_text())
        except: fps = DEFAULT_FPS

        res = "240p" if self.resolution_radio[0].state else "480p"
        asp = "9:16" if self.aspect_radio[0].state else "16:9"
        h = 240 if res=="240p" else 480
        w = int(h * 9/16) if asp=="9:16" else int(h * 16/9)

        start_img = self.start_image_edit.get_edit_text().strip() or None
        char_imgs = self.char_images_edit.get_edit_text().strip()
        char_list = [p.strip() for p in char_imgs.split(",") if p.strip()] if char_imgs else None

        self.start_button.base_widget.set_label("⏳ Çalışıyor...")
        self.loop.draw_screen()

        def worker():
            try:
                self.orchestrator.run(
                    positive_prompt=positive,
                    negative_prompt=self.negative_edit.get_edit_text().strip(),
                    start_image_path=start_img,
                    char_image_paths=char_list,
                    num_frames=num_frames, fps=fps,
                    height=h, width=w
                )
            except Exception as e:
                self.add_log(f"❌ Hata: {e}")
                self.set_status("Hata!")
            finally:
                self.loop.set_alarm_in(0, lambda loop, user_data: self.start_button.base_widget.set_label("▶ Başlat"))
        threading.Thread(target=worker, daemon=True).start()

    def run(self):
        self.loop.run()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s", handlers=[logging.FileHandler("app.log")])
    VideoTUI().run()
