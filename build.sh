#!/bin/bash
# Download spd_dump, apply our changes and build it.
set -e
cd "$(dirname "$0")"

REPO=https://github.com/TomKing062/spreadtrum_flash.git
COMMIT=f2fc779210d9e4b5ca1904c79a49cc5e114b58f3

if command -v brew >/dev/null; then
  export CPATH="$(brew --prefix)/include" LIBRARY_PATH="$(brew --prefix)/lib"
fi

if [ ! -d spd_dump ]; then
  git clone "$REPO" spd_dump
  git -C spd_dump checkout -q "$COMMIT"
  git -C spd_dump apply ../spd_dump.patch
fi
make -C spd_dump
echo "Built spd_dump/spd_dump"
