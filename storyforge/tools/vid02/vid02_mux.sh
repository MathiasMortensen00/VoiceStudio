#!/bin/bash
# Endelig: billede + 15s outro (frys + fade som VID-01 v7) + brændte ASS-undertekster + lydmiks
B=/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02/build
BODY=$(cat $B/end.txt); FST=$(python3 -c "print($BODY+13.3)"); D0=$(python3 -c "print($BODY+0.3)")
ffmpeg -v error -y -i $B/video.mp4 -f f32le -ar 48000 -ac 2 -i $B/mix.f32 \
 -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=15,eq=eval=frame:brightness='-0.22*min(1,max(0,(t-$D0)/2))':saturation='1-0.5*min(1,max(0,(t-$D0)/2))',fade=t=out:st=$FST:d=1.7:color=black,subtitles=$B/subs.ass[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -af "volume=${GAIN:-5.0}dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 256k -shortest -movflags +faststart ${1:-$B/../0_VIDEO_VID02_FINAL.mp4}
