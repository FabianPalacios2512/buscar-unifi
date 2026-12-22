#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
TARGET_DIR="${HOME}/.local/bin"

echo "==> Instalando buscar-unifi desde: $REPO_DIR"

mkdir -p "$TARGET_DIR"
chmod +x "$REPO_DIR/bin/buscar" "$REPO_DIR/bin/buscar-unifi"

ln -sf "$REPO_DIR/bin/buscar" "$TARGET_DIR/buscar"
ln -sf "$REPO_DIR/bin/buscar-unifi" "$TARGET_DIR/buscar-unifi"

echo "✓ Enlaces creados en $TARGET_DIR:"
echo "  - $TARGET_DIR/buscar -> $REPO_DIR/bin/buscar"
echo "  - $TARGET_DIR/buscar-unifi -> $REPO_DIR/bin/buscar-unifi"

# Verificar dependencias
if ! command -v python3 >/dev/null 2>&1; then
    echo "⚠ Falta python3. Instálalo con tu gestor de paquetes." >&2
fi

if ! command -v tshark >/dev/null 2>&1; then
    echo "⚠ Falta 'tshark' (wireshark-cli). Instálalo según tu distro:"
    echo "    Fedora/RHEL:   sudo dnf install wireshark-cli"
    echo "    Ubuntu/Debian: sudo apt install tshark"
    echo "    Arch Linux:    sudo pacman -S wireshark-cli"
else
    echo "✓ tshark detectado: $(command -v tshark)"
fi

if ! id -nG "$USER" | tr ' ' '\n' | grep -qx "wireshark"; then
    echo "ℹ Para ejecutar 'buscar unifi' sin sudo, agrega tu usuario al grupo wireshark:"
    echo "    sudo usermod -aG wireshark $USER"
    echo "  (luego cierra sesión y vuelve a entrar)"
else
    echo "✓ Usuario '$USER' ya pertenece al grupo 'wireshark' (captura sin sudo lista)"
fi

if [[ ":$PATH:" != *":$TARGET_DIR:"* ]]; then
    echo "⚠ '$TARGET_DIR' no está en tu PATH. Agrega esta línea a tu ~/.bashrc o ~/.zshrc:"
    echo "    export PATH=\"\$HOME/.local/bin:\$PATH\""
fi

echo ""
echo "✅ Instalación completa. Prueba ejecutar:"
echo "   buscar unifi --info"
echo "   buscar unifi"
