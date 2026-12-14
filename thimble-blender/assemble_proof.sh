#!/usr/bin/env bash
# usage: assemble_proof.sh FRAMEDIR OUT.mp4
# 144 Cycles frames (720x1280) -> 1080x1920 lanczos + light unsharp, captions c00-c04, proof_audio.wav.
# Caption windows = old reel cuts + 0.04 s (VO offset 0.6 here vs 0.56 in the old reel).
set -e
cd "$(dirname "$0")"
FR=$1; OUT=$2; CAPS=../thimble-3d/reel/caps
ffmpeg -y -loglevel error -framerate 24 -i "$FR/f%04d.png" \
  -i $CAPS/c00.png -i $CAPS/c01.png -i $CAPS/c02.png -i $CAPS/c03.png -i $CAPS/c04.png -i proof_audio.wav \
  -filter_complex "[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,format=yuv420p[v0];\
[v0][1]overlay=enable='between(t,0.68,1.84)'[v1];[v1][2]overlay=enable='between(t,1.84,2.64)'[v2];\
[v2][3]overlay=enable='between(t,2.64,4.09)'[v3];[v3][4]overlay=enable='between(t,4.68,5.20)'[v4];\
[v4][5]overlay=enable='between(t,5.20,6.0)',format=yuv420p[v]" \
  -map "[v]" -map 6:a -af "volume=-1dB" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate,nb_frames -of compact "$OUT"
