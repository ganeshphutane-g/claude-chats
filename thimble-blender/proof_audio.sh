#!/usr/bin/env bash
# 6.0 s audio for the Blender proof shot: VO (0.6 s offset) + synth SFX matched to the eye animation.
# Frame f is at t=(f-1)/24 s. Eye flicker f9-17 (0.33-0.67 s), full power f22 (0.88 s), flare f133 (5.5 s).
set -e
cd "$(dirname "$0")"
VO=../thimble-3d/reel/audio/vo.mp3
T=/tmp/proof_audio; mkdir -p $T
SR=48000; D=6.0
f() { ffmpeg -y -loglevel error "$@"; }
# room drone
f -f lavfi -i "aevalsrc='0.5*sin(2*PI*55*t)+0.3*sin(2*PI*55.4*t)+0.25*sin(2*PI*82.4*t)':d=$D:s=$SR" -af "lowpass=f=260" $T/da.wav
f -f lavfi -i "anoisesrc=d=$D:c=brown:a=0.5:r=$SR" -af "lowpass=f=180" $T/db.wav
f -i $T/da.wav -i $T/db.wav -filter_complex "[0][1]amix=inputs=2:normalize=0,afade=t=in:d=0.6,afade=t=out:st=5.4:d=0.6,volume=0.45" $T/drone.wav
# power-on whine: rising sweep 180->1400 Hz with a stuttering gate during the flicker, then settles
f -f lavfi -i "aevalsrc='0.45*sin(2*PI*(180*t+1220*t*t/1.2))*(gte(t,0.68)+between(t,0.34,0.68)*gt(sin(2*PI*14*t),-0.2))*exp(-1.1*max(t-0.9,0))':d=2.2:s=$SR" -af "highpass=f=120,afade=t=out:st=1.4:d=0.8" $T/whine.wav
# relay clicks at each flicker frame (f9, f12, f15)
f -f lavfi -i "anoisesrc=d=0.05:c=white:a=0.9:r=$SR" -af "highpass=f=2000,afade=t=out:d=0.05" $T/click.wav
# flare ping on "new eye" + soft swell
f -f lavfi -i "aevalsrc='(0.6*sin(2*PI*1568*t)+0.3*sin(2*PI*2352*t))*exp(-4*t)':d=1.2:s=$SR" $T/ping.wav
# VO: first two lines only (VO 0-5.45 s), delayed 0.6 s
f -i $VO -af "atrim=0:5.45,afade=t=out:st=5.2:d=0.25,aresample=$SR" -ac 1 $T/vo.wav
f -i $T/vo.wav -af "loudnorm=I=-15:TP=-2:LRA=7" -ar $SR $T/vo_n.wav
f -i $T/vo_n.wav -i $T/drone.wav -i $T/whine.wav -i $T/click.wav -i $T/click.wav -i $T/click.wav -i $T/ping.wav -filter_complex \
"[0]adelay=600|600[v];[1]anull[d];[2]volume=0.35[w];[3]adelay=333|333,volume=0.5[c1];[4]adelay=458|458,volume=0.4[c2];[5]adelay=583|583,volume=0.45[c3];[6]adelay=5420|5420,volume=0.35[p];\
[v][d][w][c1][c2][c3][p]amix=inputs=7:normalize=0,atrim=0:$D,apad=whole_dur=$D,alimiter=limit=0.85" -ar $SR -ac 2 proof_audio.wav
ffmpeg -hide_banner -i proof_audio.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
