#!/bin/bash
# Сборка Winge OS: Debian 13 (trixie) + KDE Plasma + live-build.
# Запускается внутри контейнера debian:trixie (см. .github/workflows/build-iso.yml)
set -euo pipefail
cd "$(dirname "$0")"

# Если кадров анимации нет (например, загрузили без них) — сгенерировать
if [ ! -f config/includes.chroot/usr/share/plymouth/themes/winge/frame-000.png ]; then
  python3 tools/make_bird.py
fi
chmod +x config/hooks/live/*.hook.chroot config/includes.chroot/usr/local/bin/* || true

lb clean --purge || true

lb config \
  --distribution trixie \
  --architectures amd64 \
  --archive-areas "main contrib non-free non-free-firmware" \
  --binary-images iso-hybrid \
  --debian-installer none \
  --apt-recommends false \
  --memtest none \
  --security true --updates true \
  --iso-application "Winge OS" \
  --iso-publisher "Winge OS" \
  --iso-volume "WINGE_OS" \
  --chroot-squashfs-compression-type zstd \
  --bootappend-live "boot=live components quiet splash locales=ru_RU.UTF-8 keyboard-layouts=us,ru keyboard-options=grp:alt_shift_toggle"

lb build
ls -lh ./*.iso
