#!/bin/bash
# blander musikken ind under stemmen; musikken dukkes automatisk når der tales
V=/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid01
M=/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/music/music_bed.wav
ffmpeg -v error -y -i $V/VID01_final_AI_ch.mp4 -i $M -filter_complex \
"[0:a]asplit=2[vo][key];[1:a]volume=0.32[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[vo][duck]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]" \
-map 0:v -map "[a]" -c:v libx264 -preset veryfast -crf 23 -maxrate 5M -bufsize 10M -c:a aac -b:a 192k -movflags +faststart $V/VID01_final_AI_musik.mp4
