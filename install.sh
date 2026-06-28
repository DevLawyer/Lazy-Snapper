#!/usr/bin/env bash
set -euo pipefail

APP="lazy-snapper"

echo "==> $APP — Instalación"
echo ""

# ── Dependencias del sistema ──
if ! command -v snapper &>/dev/null; then
    echo "[!] snapper no está instalado."
    echo "    Instálalo según tu distro:"
    echo "      • Arch:  sudo pacman -S snapper"
    echo "      • openSUSE: sudo zypper install snapper"
    echo "      • Debian/Ubuntu: sudo apt install snapper"
    echo "      • Fedora: sudo dnf install snapper"
    echo ""
    echo "    Luego ejecuta este script de nuevo."
    exit 1
fi

# ── Python ──
PYTHON="python3"
if ! command -v "$PYTHON" &>/dev/null; then
    PYTHON="python"
fi

PYVER=$("$PYTHON" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
REQUIRED="3.12"

if [ "$(printf '%s\n' "$REQUIRED" "$PYVER" | sort -V | head -n1)" != "$REQUIRED" ]; then
    echo "[!] Se necesita Python >= $REQUIRED (tienes $PYVER)"
    echo "    Instálalo desde https://python.org o con tu gestor de paquetes."
    exit 1
fi

echo "  • Python: $PYVER"
echo "  • snapper: $(snapper --version 2>&1 | head -1)"
echo ""

# ── pipx (recomendado) / pip ──
if command -v pipx &>/dev/null; then
    echo "==> Instalando con pipx…"
    pipx install .
    echo ""
    echo "✔ Listo. Ejecuta con:  lzs"
    echo "  (y 'sudo lzs' para operaciones que requieran root)"
elif command -v "$PYTHON" -m pip &>/dev/null; then
    echo "==> Instalando con pip…"
    "$PYTHON" -m pip install --user .
    echo ""
    echo "✔ Listo."
    echo ""
    echo "  Asegúrate de que ~/.local/bin esté en tu PATH."
    echo "  Añade esta línea a ~/.bashrc o ~/.zshrc:"
    echo ""
    echo '    export PATH="$HOME/.local/bin:$PATH"'
    echo ""
    echo "  Ejecuta con:  lzs"
    echo "  (y 'sudo lzs' para operaciones que requieran root)"
else
    echo "[!] No se encontró pip. Instálalo con:"
    echo "    $PYTHON -m ensurepip --upgrade"
    exit 1
fi
