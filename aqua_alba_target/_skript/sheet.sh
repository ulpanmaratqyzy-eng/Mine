#!/bin/bash
# usage: sheet.sh out.jpg files...
out=$1; shift; rows=()
for v in "$@"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v"); args=""
  for fr in 0.08 0.3 0.55 0.75 0.95; do t=$(python3 -c "print($d*$fr)"); args="$args -ss $t -i $v"; done
  r=/tmp/claude-0/s/758915067978/scratchpad/frames/row_$(basename $v .mp4).jpg
  ffmpeg -v error -y $args -filter_complex "[0]scale=216:384[a];[1]scale=216:384[b];[2]scale=216:384[c];[3]scale=216:384[d];[4]scale=216:384[e];[a][b][c][d][e]hstack=5" -frames:v 1 $r
  rows+=(-i $r)
done
n=$(( ${#rows[@]} / 2 ))
ffmpeg -v error -y "${rows[@]}" -filter_complex "vstack=$n" $out
