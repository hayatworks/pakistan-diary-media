#!/bin/bash
set -e
cd /home/claude/rd
TOTAL=164.0
cuts="20.3 51.5 75.2 97.5 104.5 126.8 147.2 158.8"
af="[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,adelay=2000|2000,apad[vo];[vo]asplit=2[vo1][key];"
af="$af[3:a]aresample=48000,volume=-2.5dB,afade=t=in:d=1.2,afade=t=out:st=162.4:d=2.2[mu];[mu][key]sidechaincompress=threshold=0.025:ratio=7:attack=80:release=900:makeup=1[mud];"
af="$af[4:a]volume=-5dB,adelay=250|250[b0];[4:a]volume=-13dB,adelay=158800|158800[b1];"
j=0; wl=""; for c in $cuts; do ms=$(echo "($c-0.45)*1000/1"|bc); af="$af[5:a]volume=-15dB,adelay=$ms|$ms[w$j];"; wl="$wl[w$j]"; j=$((j+1)); done
af="$af[6:a]volume=-9dB,adelay=37300|37300[t0];[6:a]volume=-13dB,adelay=127200|127200[t1];"
af="$af[vo1][mud][b0][b1]$wl[t0][t1]amix=inputs=$((6+j)):normalize=0:duration=longest,apad=whole_dur=$TOTAL,atrim=0:$TOTAL,alimiter=limit=0.89[a]"
vf="[1:v]scale=300:-1,format=rgba,colorchannelmixer=aa=0.92[lg];[0:v][lg]overlay=48:44:enable='between(t,0.6,158.7)',format=yuv420p[v]"
ffmpeg -y -hide_banner -loglevel error -i /home/claude/rd2/seg/video.mp4 -loop 1 -i a/logo_bug.png -i a/vo.mp3 -i a/music.mp3 -i sfx/boom.wav -i sfx/whoosh.wav -i sfx/thud.wav \
 -filter_complex "$vf;$af" -map "[v]" -map "[a]" -t $TOTAL -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart /home/claude/rd2/reko_diq_report_v2.mp4
echo done
