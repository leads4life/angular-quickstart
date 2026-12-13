#!/bin/bash
# Overlay text onto every Blender frame, then encode with the ASMR soundtrack.
set -e
cd "$(dirname "$0")"
python3 overlay.py --src out/all2 --meta out/meta2 --out out/final
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i out/final/o%04d.png -i out/asmr_full_soundtrack.wav \
  -t 43.958 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  out/spitfire_3d_full_preview.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact out/spitfire_3d_full_preview.mp4
