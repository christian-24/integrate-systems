#!/bin/bash
# Składa klatki out/ w film, dokleja planszę końcową, robi wersję bez muzyki i z muzyką (drop na wjeździe do studia).
set -e
D=/home/agent/praca-a6/zywy; K=/home/agent/praca-sq7/seg/karta.mp4; MP3=/home/agent/praca-sq7/thunder.mp3
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$D/out/*.jpg" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p "$D/obraz.mp4"
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$D/obraz.mp4")
OFF=$(python3 -c "print(round($L-0.35,3))")
ffmpeg -v error -y -i "$D/obraz.mp4" -i "$K" -filter_complex "[0:v]settb=1/30,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1,settb=1/30[k];[a][k]xfade=transition=fadeblack:duration=0.35:offset=$OFF[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p "$D/pelny.mp4"
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$D/pelny.mp4")
DROP=$(python3 -c "print(round(14.75-24*60/129.5,3))")
mkdir -p "$D/wynik"
ffmpeg -v error -y -i "$D/pelny.mp4" -f lavfi -t "$T" -i anullsrc=r=44100:cl=stereo -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k \
  -movflags +faststart -t "$T" "$D/wynik/zywy-bez-muzyki.mp4"
ffmpeg -v error -y -i "$D/pelny.mp4" -ss "$DROP" -i "$MP3" -af "afade=t=in:d=0.2,afade=t=out:st=$(python3 -c "print($T-1.5)"):d=1.5,loudnorm=I=-14:TP=-1.5" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -t "$T" "$D/wynik/zywy-z-muzyka.mp4"
echo GOTOWE "$T"
