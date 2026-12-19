#!/bin/bash
# lighter 70s/80s TV look. usage: film_light.sh in.mp4 out.mp4
VB=/tmp/claude-0/s/650815323670/scratchpad/vb
ffmpeg -v error -y -i "$1" -loop 1 -framerate 25 -i $VB/v12/scan_light.png -filter_complex \
"[0:v]eq=saturation=0.93:contrast=1.03:gamma=1.02,curves=r='0/0.015 0.5/0.52 1/0.985':g='0/0.01 0.5/0.50 1/0.97':b='0/0.025 0.5/0.475 1/0.93',gblur=sigma=0.45,rgbashift=rh=1:bh=-1:edge=smear,noise=alls=7:allf=t,vignette=angle=PI/9,eq=brightness='0.006*sin(2*PI*t*9)+0.004*sin(2*PI*t*2.3)':eval=frame,format=rgba[a];[a][1:v]overlay=0:0:shortest=1,format=yuv420p[o]" \
-map "[o]" -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p "$2"
