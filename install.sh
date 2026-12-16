#!/usr/bin/env bash
set -e

APP_NAME="byedpi-tray"
INSTALL_DIR="$HOME/.local/share/$APP_NAME"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== 1. Проверка и установка зависимостей Python / GTK ==="
sudo apt update
sudo apt install -y python3 python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1

echo "=== 2. Копирование файлов программы ==="
mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$DESKTOP_DIR"
cp "$SCRIPT_DIR/byedpi-tray.py" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/byedpi-tray.py"

# Копируем иконку, если она есть в проекте
if [ -f "$SCRIPT_DIR/icon.png" ]; then
    cp "$SCRIPT_DIR/icon.png" "$INSTALL_DIR/"
    ICON_PATH="$INSTALL_DIR/icon.png"
else
    ICON_PATH="network-vpn"
fi

# Копируем ciadpi, если пользователь положил его рядом перед установкой
if [ -f "$SCRIPT_DIR/ciadpi" ]; then
    cp "$SCRIPT_DIR/ciadpi" "$BIN_DIR/ciadpi"
    chmod +x "$BIN_DIR/ciadpi"
fi

echo "=== 3. Создание команды запуска ==="
cat <<EOF > "$BIN_DIR/$APP_NAME"
#!/usr/bin/env bash
exec python3 "$INSTALL_DIR/byedpi-tray.py" "\$@"
EOF
chmod +x "$BIN_DIR/$APP_NAME"

echo "=== 4. Создание ярлыка в меню приложений ==="
cat <<EOF > "$DESKTOP_DIR/$APP_NAME.desktop"
[Desktop Entry]
Type=Application
Name=ByeDPI Tray
Comment=Управление локальным прокси ByeDPI (ciadpi) из трея
Exec=$BIN_DIR/$APP_NAME
Icon=$ICON_PATH
Terminal=false
Categories=Network;Utility;
StartupNotify=false
EOF

update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true

echo "=== Готово! ==="
echo "Запустите программу из меню приложений (ByeDPI Tray) или командой: $APP_NAME"
