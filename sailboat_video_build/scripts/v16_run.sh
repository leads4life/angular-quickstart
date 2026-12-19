#!/bin/bash
set -e
VB=/tmp/claude-0/s/650815323670/scratchpad/vb; cd $VB
/tmp/claude-0/s/650815323670/scratchpad/kokoro_work/venv/bin/python -I scripts/v7_audio.py > v7/audio.log 2>&1
rm -rf v14/clips && mkdir -p v14/clips
python3 -I scripts/v14_video.py
python3 -I scripts/v15_xfade.py
cd v15
../scripts/film_light.sh video_xf.mp4 video_film.mp4
ffmpeg -v error -y -i video_film.mp4 -i ../v7/voice_v7.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 160k -ar 48000 -movflags +faststart sailboat_cut_v16.mp4
ffmpeg -v error -y -i sailboat_cut_v16.mp4 -c:v libx264 -preset medium -crf 30 -c:a copy -movflags +faststart sailboat_cut_v16_small.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 sailboat_cut_v16_small.mp4
echo V16_DONE
