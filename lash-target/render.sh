#!/usr/bin/env bash
# Шебердің исходник видеоларынан таргетке 9:16 жарнама видеолар жинайды.
#
# Қолдану:
#   1) source/ папкасына 3+ видео салыңыз (ресницалар жақын планда, до/после, процесс).
#      Аттары алфавит бойынша ретпен алынады: 01.mp4, 02.mp4, 03.mp4 ...
#   2) python3 make_graphics.py
#   3) ./render.sh          ->  out/video/ad_A.mp4, ad_B.mp4, ad_C.mp4
#
# Әр видео: 0-4с HOOK  |  4-10с OFFER (8 000 ₸)  |  10-15с CTA. Дыбыссыз (музыканы
# Ads Manager / CapCut ішінде trend-дыбыспен қосыңыз).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/video out/tmp

mapfile -t SRC < <(find source -maxdepth 1 -type f \( -iname '*.mp4' -o -iname '*.mov' -o -iname '*.m4v' \) | sort)
if [ "${#SRC[@]}" -lt 1 ]; then
  echo "source/ папкасында видео жоқ. Шебердің видеоларын салыңыз." >&2; exit 1
fi
[ -f out/overlays/1_hook.png ] || python3 make_graphics.py

# 9:16, 1080x1920, 30fps, қара жолақсыз (ортасынан кесу), сәл ашықтық/контраст
VF="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=contrast=1.06:saturation=1.12:brightness=0.02,format=yuv420p"

seg() { # seg <input> <start> <dur> <overlay.png> <out>
  ffmpeg -loglevel error -y -ss "$2" -t "$3" -i "$1" -loop 1 -t "$3" -i "$4" \
    -filter_complex "[0:v]${VF},setsar=1[v];[1:v]format=rgba,fade=in:st=0:d=0.35:alpha=1[o];[v][o]overlay=0:0,format=yuv420p" \
    -an -c:v libx264 -preset medium -crf 19 -r 30 "$5"
}

pick() { echo "${SRC[$(( $1 % ${#SRC[@]} ))]}"; }

build() { # build <name> <i_hook> <i_offer> <i_cta> <start_offset>
  local n=$1 o=$5
  seg "$(pick "$2")" "$o" 4 out/overlays/1_hook.png  out/tmp/${n}_1.mp4
  seg "$(pick "$3")" "$o" 6 out/overlays/2_offer.png out/tmp/${n}_2.mp4
  seg "$(pick "$4")" "$o" 5 out/overlays/3_cta.png   out/tmp/${n}_3.mp4
  printf "file '%s'\n" "$PWD/out/tmp/${n}_1.mp4" "$PWD/out/tmp/${n}_2.mp4" "$PWD/out/tmp/${n}_3.mp4" > out/tmp/${n}.txt
  ffmpeg -loglevel error -y -f concat -safe 0 -i out/tmp/${n}.txt -c copy -movflags +faststart "out/video/ad_${n}.mp4"
  echo "  out/video/ad_${n}.mp4"
}

echo "Видеолар жиналуда..."
build A 0 1 2 0     # 3 түрлі видео ретімен
build B 1 2 0 1     # басқа комбинация, 1с кейін басталады
build C 2 0 1 2
rm -rf out/tmp
echo "Дайын. A/B/C нұсқаларын бір жарнама тобында тестілеңіз."
