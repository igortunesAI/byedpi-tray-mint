#!/usr/bin/env python3
import os
import subprocess
import shlex
import gi

gi.require_version('Gtk', '3.0')
gi.require_version('AyatanaAppIndicator3', '0.1')
from gi.repository import Gtk, AyatanaAppIndicator3, GLib

BASE_DIR = os.path.expanduser("~/byedpi")
BIN_PATH = os.path.join(BASE_DIR, "ciadpi-x86_64")
CONF_PATH = os.path.join(BASE_DIR, "flags.conf")

DEFAULT_FLAGS = "--ip 127.0.0.1 --port 1080 --split 1 --tlsrec 1+s"

PRESETS = {
    "Базовый (split + tlsrec)": "--ip 127.0.0.1 --port 1080 --split 1 --tlsrec 1+s",
    "Для видео (oob + disorder)": "--ip 127.0.0.1 --port 1080 --oob 1 --disorder 1 --tlsrec 1+s",
    "Агрессивный (fake + split)": "--ip 127.0.0.1 --port 1080 --fake -1 --ttl 8 --split 1 --tlsrec 1+s",
}

HELP_TEXT = """Основные флаги ciadpi:
• --ip 127.0.0.1 --port 1080  — адрес и порт локального SOCKS5-прокси
• --split 1                   — разрезает TCP-пакет после 1-го байта
• --disorder 1                — отправляет разрезанные части в обратном порядке
• --oob 1                     — добавляет 1 байт срочных данных (Out-Of-Band)
• --tlsrec 1+s                — дробит TLS-заголовок прямо перед полем SNI
• --fake -1 --ttl 8           — шлёт ложный пакет с малым TTL (не доходит до сервера, но путает DPI)
• --auto=torst                — автоматически меняет метод при сбросе соединения (RST)"""

class ByeDPITray:
    def __init__(self):
        self.process = None
        self.flags = self.load_flags()

        self.indicator = AyatanaAppIndicator3.Indicator.new(
            "byedpi-tray",
            "network-vpn-symbolic",
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self.build_menu()
        self.start_proxy()

    def load_flags(self):
        if os.path.exists(CONF_PATH):
            with open(CONF_PATH, "r", encoding="utf-8") as f:
                data = f.read().strip()
                if data:
                    return data
        self.save_flags(DEFAULT_FLAGS)
        return DEFAULT_FLAGS

    def save_flags(self, flags):
        self.flags = flags.strip()
        with open(CONF_PATH, "w", encoding="utf-8") as f:
            f.write(self.flags)

    def build_menu(self):
        menu = Gtk.Menu()

        self.status_item = Gtk.MenuItem(label="Статус: Остановлен")
        self.status_item.set_sensitive(False)
        menu.append(self.status_item)

        menu.append(Gtk.SeparatorMenuItem())

        item_restart = Gtk.MenuItem(label="🔄 Перезапустить")
        item_restart.connect("activate", self.on_restart)
        menu.append(item_restart)

        item_stop = Gtk.MenuItem(label="⏹ Остановить")
        item_stop.connect("activate", self.on_stop)
        menu.append(item_stop)

        # Подменю с готовыми пресетами
        presets_item = Gtk.MenuItem(label="⚡ Быстрые пресеты")
        presets_menu = Gtk.Menu()
        for name, cmd in PRESETS.items():
            p_item = Gtk.MenuItem(label=name)
            p_item.connect("activate", self.on_preset_selected, cmd)
            presets_menu.append(p_item)
        presets_item.set_submenu(presets_menu)
        menu.append(presets_item)

        item_edit = Gtk.MenuItem(label="⚙ Настроить флаги (с подсказкой)")
        item_edit.connect("activate", self.on_edit_flags)
        menu.append(item_edit)

        menu.append(Gtk.SeparatorMenuItem())

        item_quit = Gtk.MenuItem(label="❌ Выход")
        item_quit.connect("activate", self.on_quit)
        menu.append(item_quit)

        menu.show_all()
        self.indicator.set_menu(menu)

    def start_proxy(self):
        self.stop_proxy()
        if not os.path.isfile(BIN_PATH):
            self.status_item.set_label("Ошибка: не найден ~/byedpi/ciadpi")
            self.indicator.set_icon_full("dialog-error-symbolic", "Error")
            return

        try:
            args = [BIN_PATH] + shlex.split(self.flags)
            self.process = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.status_item.set_label(f"Работает (PID: {self.process.pid})")
            self.indicator.set_icon_full("network-transmit-receive-symbolic", "Active")
        except Exception as e:
            self.status_item.set_label(f"Ошибка запуска: {e}")
            self.indicator.set_icon_full("dialog-error-symbolic", "Error")

    def stop_proxy(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.process = None
        self.status_item.set_label("Статус: Остановлен")
        self.indicator.set_icon_full("network-offline-symbolic", "Stopped")

    def on_restart(self, _):
        self.start_proxy()

    def on_stop(self, _):
        self.stop_proxy()

    def on_preset_selected(self, _, cmd):
        self.save_flags(cmd)
        self.start_proxy()

    def on_edit_flags(self, _):
        dialog = Gtk.Dialog(
            title="Настройка параметров запуска ciadpi",
            flags=Gtk.DialogFlags.MODAL
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            "Сохранить и перезапустить", Gtk.ResponseType.OK
        )
        dialog.set_default_size(620, 320)

        box = dialog.get_content_area()
        box.set_spacing(10)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_margin_start(12)
        box.set_margin_end(12)

        lbl = Gtk.Label(label="Текущие флаги запуска:")
        lbl.set_xalign(0)
        box.add(lbl)

        entry = Gtk.Entry()
        entry.set_text(self.flags)
        box.add(entry)

        help_lbl = Gtk.Label(label=HELP_TEXT)
        help_lbl.set_xalign(0)
        help_lbl.set_selectable(True)
        box.add(help_lbl)

        dialog.show_all()
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            new_flags = entry.get_text().strip()
            if new_flags:
                self.save_flags(new_flags)
                self.start_proxy()
        dialog.destroy()

    def on_quit(self, _):
        self.stop_proxy()
        Gtk.main_quit()

if __name__ == "__main__":
    app = ByeDPITray()
    Gtk.main()
