#!/bin/bash
# build/kareler + build/ses.wav -> 2K 24 fps mp4 (sonda 0,8 sn kararma)
cd "$(dirname "$0")/build"; ffmpeg -v error -y -framerate 24 -i kareler/%04d.png -i ses.wav -vf "fade=t=out:st=19.2:d=0.8,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 16 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -t 20 -movflags +faststart klavye_tanitim_2k.mp4
