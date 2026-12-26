#!/usr/bin/env bash
# Stabilise, colour-normalise and compress the clips for the web.
# usage: build_videos.sh <ffmpeg> <originals dir> <output dir> <temp dir>
# -map_metadata -1 strips GPS coordinates and device info from the published files.
set -e
FF="$1"; IN="$2"; OUT="$3"; TMP="$4"; mkdir -p "$OUT" "$TMP"; cd "$TMP"
X="-map 0:v:0 -map_metadata -1 -map_chapters -1 -c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -movflags +faststart -g 60"
STAB="smoothing=20:optzoom=1:interpol=bicubic"
(
  "$FF" -v error -y -i "$IN/IMG_0108.MOV" -vf vidstabdetect=shakiness=5:accuracy=12:result=a.trf -an -f null -
  "$FF" -v error -y -i "$IN/IMG_0108.MOV" -an -vf "vidstabtransform=input=a.trf:$STAB,unsharp=5:5:0.35:5:5:0" $X -crf 25 -maxrate 6M -bufsize 12M "$OUT/valley.mp4"
) &
(
  "$FF" -v error -y -i "$IN/IMG_0113.MOV" -vf vidstabdetect=shakiness=5:accuracy=12:result=b.trf -an -f null -
  "$FF" -v error -y -i "$IN/IMG_0113.MOV" -an -vf "vidstabtransform=input=b.trf:$STAB,scale=1080:1440:in_range=pc:out_range=tv:flags=lanczos,unsharp=5:5:0.3:5:5:0,format=yuv420p" $X -colorspace smpte170m -color_range tv -crf 25 -maxrate 5M -bufsize 10M "$OUT/river.mp4"
) &
wait
# Light, silent hero loops: the last second dissolves into the first so the loop has no jump.
H="-map_metadata -1 -an -c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -movflags +faststart"
"$FF" -v error -y -i "$OUT/valley.mp4" -filter_complex "[0:v]scale=1600:900,split[a][b];[a]trim=1:20.3,setpts=PTS-STARTPTS[m];[b]trim=0:1,setpts=PTS-STARTPTS[s];[m][s]xfade=transition=fade:duration=0.96:offset=18.3,format=yuv420p[v]" -map "[v]" $H -crf 29 -maxrate 3200k -bufsize 6400k "$OUT/hero-wide.mp4" &
"$FF" -v error -y -i "$OUT/river.mp4" -filter_complex "[0:v]scale=720:960,split[a][b];[a]trim=1:8.6,setpts=PTS-STARTPTS[m];[b]trim=0:1,setpts=PTS-STARTPTS[s];[m][s]xfade=transition=fade:duration=0.96:offset=6.6,format=yuv420p[v]" -map "[v]" $H -crf 28 -maxrate 2400k -bufsize 4800k "$OUT/hero-tall.mp4" &
wait
