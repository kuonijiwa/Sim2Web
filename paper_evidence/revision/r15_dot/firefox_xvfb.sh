#!/usr/bin/env bash
# Run in the same executor invocation as Firefox so the display is reachable.
set -euo pipefail
display_num="${R15_X_DISPLAY_NUM:-104}"
export DISPLAY="127.0.0.1:$display_num"
export XAUTHORITY="$(mktemp)"
export LIBGL_ALWAYS_SOFTWARE=1
cookie="$(python -c 'import secrets; print(secrets.token_hex(16))')"
xauth add "$DISPLAY" . "$cookie"
unset cookie
"${R15_XVFB:-Xvfb}" ":$display_num" -screen 0 1600x900x24 -nolisten local -nolisten unix -listen tcp -auth "$XAUTHORITY" &
display_pid=$!
trap 'kill "$display_pid" 2>/dev/null || true; rm -f "$XAUTHORITY"' EXIT
for _ in {1..30}; do
  if xdpyinfo >/dev/null 2>&1; then break; fi
  sleep .2
done
xdpyinfo >/dev/null
python "$(dirname "$0")/measure_browser.py" --browser firefox --headed-firefox "$@"
