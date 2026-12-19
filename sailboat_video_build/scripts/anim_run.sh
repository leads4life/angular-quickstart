#!/bin/bash
set -e
VB=/tmp/claude-0/s/650815323670/scratchpad/vb; cd $VB
python3 -I scripts/anim_render.py
cd v17
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy video_cut.mp4
../scripts/film_light.sh video_cut.mp4 video_film.mp4
S=$(python3 -I -c "import json;d=json.load(open('slice.json'));print(d['start'])"); L=$(python3 -I -c "import json;d=json.load(open('slice.json'));print(d['length'])")
ffmpeg -v error -y -i video_film.mp4 -ss $S -t $L -i ../v7/voice_v7.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 160k -ar 48000 -movflags +faststart level6_animated.mp4
ffmpeg -v error -y -i level6_animated.mp4 -c:v libx264 -preset medium -crf 23 -c:a copy -movflags +faststart level6_animated_small.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 level6_animated_small.mp4
echo ANIM_DONE
