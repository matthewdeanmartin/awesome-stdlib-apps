#!/bin/sh
# Inside the container: copy the app somewhere writable, start a virtual screen, open the app.
# usage: open_app.sh FOLDER MODULE_OR_SCRIPT [ARGS...]
set -e
mkdir -p /work/app "$HOME"
cp -r /src/. /work/app
cd "/work/app/$1"
shift
Xvfb :9 -screen 0 1280x800x24 -nolisten tcp 2>/dev/null &
export DISPLAY=:9 DRIVE_SCREENSHOT=1
while [ ! -e /tmp/.X11-unix/X9 ]; do sleep 0.1; done
openbox 2>/dev/null &
exec python /drive.py "$@"
