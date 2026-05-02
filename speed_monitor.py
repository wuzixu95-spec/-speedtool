import psutil
import time
import threading
import tkinter as tk
from PIL import Image, ImageDraw
import pystray


class NetworkMonitor:
    def __init__(self):
        self._last_recv = psutil.net_io_counters().bytes_recv
        self._last_sent = psutil.net_io_counters().bytes_sent
        self._last_time = time.time()
        self.download_speed = 0.0
        self.upload_speed = 0.0

    def update(self):
        counters = psutil.net_io_counters()
        now = time.time()
        elapsed = now - self._last_time
        if elapsed < 0.1:
            return
        self.download_speed = (counters.bytes_recv - self._last_recv) / elapsed
        self.upload_speed = (counters.bytes_sent - self._last_sent) / elapsed
        self._last_recv = counters.bytes_recv
        self._last_sent = counters.bytes_sent
        self._last_time = now

    @staticmethod
    def format_speed(bytes_per_sec):
        if bytes_per_sec < 1024:
            return f"{bytes_per_sec:.0f} B/s"
        elif bytes_per_sec < 1024 * 1024:
            return f"{bytes_per_sec / 1024:.1f} KB/s"
        elif bytes_per_sec < 1024 * 1024 * 1024:
            return f"{bytes_per_sec / (1024 * 1024):.2f} MB/s"
        else:
            return f"{bytes_per_sec / (1024 * 1024 * 1024):.2f} GB/s"


class SpeedOverlay:
    BG_COLOR = "#1e1e2e"
    UP_COLOR = "#f38ba8"
    DOWN_COLOR = "#89b4fa"
    FONT_FAMILY = "Consolas"
    FONT_SIZE = 8

    def __init__(self, monitor: NetworkMonitor):
        self.monitor = monitor
        self.root = tk.Tk()
        self.visible = True
        self._setup_window()
        self._create_widgets()
        self._bind_events()

    def _setup_window(self):
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.88)
        self.root.configure(bg=self.BG_COLOR)
        w, h = 96, 38
        sx = self.root.winfo_screenwidth() - w - 12
        sy = 40
        self.root.geometry(f"{w}x{h}+{sx}+{sy}")

    def _create_widgets(self):
        frame = tk.Frame(self.root, bg=self.BG_COLOR, padx=5, pady=2)
        frame.pack(fill="both", expand=True)
        font = (self.FONT_FAMILY, self.FONT_SIZE, "bold")
        self.down_label = tk.Label(
            frame, text="↓ 0 B/s", fg=self.DOWN_COLOR,
            bg=self.BG_COLOR, font=font, anchor="w"
        )
        self.down_label.pack(fill="x")
        self.up_label = tk.Label(
            frame, text="↑ 0 B/s", fg=self.UP_COLOR,
            bg=self.BG_COLOR, font=font, anchor="w"
        )
        self.up_label.pack(fill="x")

    def _bind_events(self):
        self._drag_data = {"x": 0, "y": 0}

        def start_drag(event):
            self._drag_data["x"] = event.x
            self._drag_data["y"] = event.y

        def do_drag(event):
            x = self.root.winfo_x() + event.x - self._drag_data["x"]
            y = self.root.winfo_y() + event.y - self._drag_data["y"]
            self.root.geometry(f"+{x}+{y}")

        def double_click(event):
            self.hide()

        for widget in (self.root, self.down_label, self.up_label):
            widget.bind("<Button-1>", start_drag)
            widget.bind("<B1-Motion>", do_drag)
            widget.bind("<Double-Button-1>", double_click)

    def update_display(self):
        down = NetworkMonitor.format_speed(self.monitor.download_speed)
        up = NetworkMonitor.format_speed(self.monitor.upload_speed)
        self.down_label.config(text=f"↓ {down}")
        self.up_label.config(text=f"↑ {up}")

    def show(self):
        self.root.deiconify()
        self.visible = True

    def hide(self):
        self.root.withdraw()
        self.visible = False

    def toggle(self):
        if self.visible:
            self.hide()
        else:
            self.show()

    def destroy(self):
        self.root.destroy()


def create_tray_icon():
    img = Image.new("RGBA", (64, 64), (30, 30, 46, 255))
    draw = ImageDraw.Draw(img)
    draw.polygon([(32, 50), (16, 30), (26, 30), (26, 12), (38, 12), (38, 30), (48, 30)], fill=(137, 180, 250))
    draw.polygon([(32, 14), (48, 34), (38, 34), (38, 52), (26, 52), (26, 34), (16, 34)], fill=(243, 139, 168))
    return img


class TrayManager:
    def __init__(self, overlay: SpeedOverlay, on_quit):
        self.overlay = overlay
        self.on_quit = on_quit
        self.icon = None

    def _create_menu(self):
        return pystray.Menu(
            pystray.MenuItem(
                "显示/隐藏悬浮窗", lambda: self.overlay.toggle(), default=True
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", self._quit),
        )

    def _quit(self):
        if self.icon:
            self.icon.stop()
        self.on_quit()

    def run(self):
        tray_icon = create_tray_icon()
        self.icon = pystray.Icon(
            "speed_monitor", tray_icon, "网速监控", self._create_menu()
        )
        threading.Thread(target=self.icon.run, daemon=True).start()


def main():
    monitor = NetworkMonitor()
    overlay = SpeedOverlay(monitor)

    def quit_all():
        overlay.destroy()

    tray = TrayManager(overlay, quit_all)
    tray.run()

    def tick():
        monitor.update()
        overlay.update_display()
        overlay.root.after(1000, tick)

    overlay.root.after(100, tick)
    overlay.root.mainloop()


if __name__ == "__main__":
    main()
