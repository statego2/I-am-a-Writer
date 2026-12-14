#!/bin/bash
set -euo pipefail
umask 077
BASE="$HOME/Library/Application Support/I am a Writer"
CODE="$BASE/Code"
APP="$HOME/Applications/I am a Writer.app"
REMOTE="https://github.com/statego2/I-am-a-Writer.git"
PYTHON="$(command -v python3)"
mkdir -p "$BASE" "$HOME/Applications"
if [[ ! -d "$CODE/.git" ]]; then
  git clone --depth 1 "$REMOTE" "$CODE"
else
  git -C "$CODE" fetch --no-tags --depth=1 "$REMOTE" refs/heads/main
  git -C "$CODE" merge --ff-only FETCH_HEAD
fi
"$PYTHON" -m py_compile "$CODE/server.py"
mkdir -p "$APP/Contents/MacOS"
printf '%s\n' "$PYTHON" > "$BASE/python-path"
cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>I am a Writer</string>
<key>CFBundleDisplayName</key><string>I am a Writer</string>
<key>CFBundleIdentifier</key><string>com.statego2.iamawriter</string>
<key>CFBundleExecutable</key><string>Writer</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>4</string>
<key>LSUIElement</key><true/>
</dict></plist>
PLIST
cat > "$APP/Contents/MacOS/Writer" <<'LAUNCHER'
#!/bin/bash
set -eu
BASE="$HOME/Library/Application Support/I am a Writer"
PYTHON="$(cat "$BASE/python-path")"
URL="http://localhost:8000"
dialog() { /usr/bin/osascript -e 'on run argv' -e 'display alert (item 1 of argv) message (item 2 of argv)' -e 'end run' "$1" "$2" >/dev/null; }
healthy() { /usr/bin/curl -fsS --max-time 2 "$URL/api/project" | "$PYTHON" -c 'import json,sys; p=json.load(sys.stdin); assert "token" in p and "revision" in p and "project" in p' >/dev/null 2>&1; }
if healthy; then /usr/bin/open "$URL"; exit 0; fi
if /usr/bin/curl -s --max-time 2 "$URL/" >/dev/null 2>&1; then
  dialog "Η θύρα 8000 χρησιμοποιείται" "Κλείσε τον παλιό Python server (Ctrl+C στο Terminal του) και άνοιξε ξανά το I am a Writer. Δεν θα τερματίσουμε εμείς άλλη εφαρμογή."
  exit 1
fi
nohup "$PYTHON" "$BASE/Code/server.py" </dev/null >>"$BASE/server.log" 2>&1 &
for i in {1..30}; do
  if healthy; then /usr/bin/open "$URL"; exit 0; fi
  sleep 0.3
done
dialog "Δεν ξεκίνησε το Writer" "Έλεγξε το server.log στον φάκελο Library/Application Support/I am a Writer."
exit 1
LAUNCHER
chmod 700 "$APP/Contents/MacOS/Writer"
echo "Installed: $APP"
echo "If your old development server is running, stop it with Ctrl+C before opening the app."
/usr/bin/open "$APP"
