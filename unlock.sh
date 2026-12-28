#!/bin/bash
# Usage: ./unlock.sh backup | flash | restore
set -e
cd "$(dirname "$0")"

run() {
  echo "Waiting for the watch. Enter BootROM mode now."
  (cd build && ../spd_dump/spd_dump --wait 3600 skip_confirm 1 timeout 3000 \
    exec_addr 0x4f18 \
    fdl fdl1.bin 0x5000 \
    fdl fdl2.bin 0x9efffe00 exec \
    "$@" reset 2>&1 </dev/null) | tee build/session.log || true
}

# write PREFIX: uboot and trustos are read back and checked before splloader is written
write() {
  run w uboot "$1uboot.bin" w trustos "$1trustos.bin" w splloader "$1splloader.bin"
  for line in "VERIFIED uboot" "VERIFIED trustos" "splloader, target: 0x40000, written: 0x40000"; do
    grep -q "$line" build/session.log || { echo "FAILED: see build/session.log"; exit 1; }
  done
}

[ -x spd_dump/spd_dump ] || { echo "Run ./build.sh first"; exit 1; }

case "$1" in
  backup)
    for part in splloader uboot trustos; do
      [ ! -e "stock/$part.bin" ] || { echo "stock/$part.bin already exists, not overwriting it"; exit 1; }
    done
    python3 patch.py fdl
    run path ../stock r splloader r uboot r trustos
    python3 patch.py boot
    echo "Backup done, files are supported"
    ;;
  flash)
    python3 patch.py fdl
    python3 patch.py boot
    write ""
    echo "Done. Once Android is up, run: adb shell getprop ro.boot.flash.locked"
    ;;
  restore)
    python3 patch.py fdl
    python3 patch.py boot
    write stock-
    echo "Stock files written"
    ;;
  *)
    sed -n 2p "$0" | cut -c3-
    exit 1
    ;;
esac
