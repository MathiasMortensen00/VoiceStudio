#!/bin/bash
# Stemme-kæde "klar og crispy": rumble-cut, mudder-cut, nærvær, luft, de-esser, kompressor, loudness
ffmpeg -v error -y -i "$1" -af "highpass=f=85,equalizer=f=280:t=q:w=1.2:g=-3.5,equalizer=f=650:t=q:w=1.5:g=-1.5,equalizer=f=3800:t=q:w=1.4:g=3.5,highshelf=f=9000:g=3,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=7" -ar 48000 "$2"
