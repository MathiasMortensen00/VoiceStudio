#!/bin/bash
# Endelig: billede + 15s outro (frys + fade som VID-01 v7) + brændte ASS-undertekster + lydmiks
B=/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02/build
BODY=$(cat $B/end.txt); FST=$(python3 -c "print($BODY+0.8)")
ffmpeg -v error -y -i $B/video.mp4 -f f32le -ar 48000 -ac 2 -i $B/mix.f32 \
 -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=15,fade=t=out:st=$FST:d=4:color=black,subtitles=$B/subs.ass[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart ${1:-$B/../0_VIDEO_VID02_FINAL.mp4}
