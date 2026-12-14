#!/usr/bin/env bash
# Full-page + viewport screenshots of the README previews via system chromium.
# Usage: bash capture_screenshots.sh
set -u
ROOT=/home/pratik/GitHub/profile-improvement
OUT=$ROOT/previews/screenshots
PAGES=$ROOT/previews/pages
mkdir -p "$OUT"
CHROME="chromium --headless=new --disable-gpu --no-sandbox --disable-dev-shm-usage --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=4000"

# Full-content heights per viewport width (measured from rendered pages; layout
# is identical across variants because every canvas shares the same dimensions).
declare -A FULLH=( [1440]=3631 [1920]=3631 [768]=2990 [390]=2596 )

for v in quantum-cyberpunk retro-terminal interstellar-lab; do
  for m in dark light; do
    url="file://$PAGES/preview-$v-$m.html"
    for w in 1440 1920 768 390; do
      $CHROME --window-size=$w,${FULLH[$w]} --screenshot="$OUT/full-$v-$m-$w.png" "$url" 2>/dev/null
    done
    if [ "$v" = "quantum-cyberpunk" ]; then
      for wh in 1440:1200 1920:1080 768:1024 390:844; do
        w=${wh%%:*}; h=${wh##*:}
        $CHROME --window-size=$w,$h --screenshot="$OUT/vp-$v-$m-$w.png" "$url" 2>/dev/null
      done
    fi
  done
done
echo "CAPTURED: $(ls "$OUT"/*.png | wc -l)"