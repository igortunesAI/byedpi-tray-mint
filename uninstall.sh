#!/usr/bin/env bash
set -e

APP_NAME="byedpi-tray"
INSTALL_DIR="$HOME/.local/share/$APP_NAME"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
CONFIG_DIR="$HOME/.config/$APP_NAME"

echo "=== 1. Остановка запущенных процессов ==="
pkill -f "$INSTALL_DIR/byedpi-tray.py" 2>/dev/null || true
pkill -x "ciadpi" 2>/dev/null || true
pkill -x "ciadpi-x86_64" 2>/dev/null || true

echo "=== 2. Удаление файлов программы и ярлыков ==="
rm -rf "$INSTALL_DIR"
rm -f "$BIN_DIR/$APP_NAME"
rm -f "$DESKTOP_DIR/$APP_NAME.desktop"
rm -f "$AUTOSTART_DIR/$APP_NAME.desktop"

update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true

# Опционально: удаление настроек (flags.conf)
if [ -d "$CONFIG_DIR" ]; then
    read -r -p "Удалить папку с настройками ($CONFIG_DIR)? [y/N]: " ans_conf
    if [[ "$ans_conf" =~ ^[YyДд]$ ]]; then
        rm -rf "$CONFIG_DIR"
        echo "Настройки удалены."
    else
        echo "Настройки сохранены."
    fi
fi

# Опционально: удаление бинарника ciadpi из ~/.local/bin
for bin_name in ciadpi ciadpi-x86_64 ciadpi-aarch64; do
    if [ -f "$BIN_DIR/$bin_name" ]; then
        read -r -p "Удалить бинарник $BIN_DIR/$bin_name? [y/N]: " ans_bin
        if [[ "$ans_bin" =~ ^[YyДд]$ ]]; then
            rm -f "$BIN_DIR/$bin_name"
            echo "Бинарник $bin_name удалён."
        fi
    fi
done

echo ""
echo "✅ ByeDPI Tray полностью удалён из системы."
