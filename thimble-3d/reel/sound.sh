#!/usr/bin/env bash
# Synthesises the sound bed locally (no samples): drone, clock ticks, impacts at cuts, eye ping, thread twang, needle tink, hand rumble, riser.
set -e
cd "$(dirname "$0")/audio/sfx"
SR=44100; D=34.5
f() { ffmpeg -y -loglevel error "$@"; }
# drone: stacked low sines + slow tremolo + dark noise
f -f lavfi -i "aevalsrc='0.5*sin(2*PI*55*t)+0.3*sin(2*PI*55.4*t)+0.28*sin(2*PI*82.4*t)+0.16*sin(2*PI*110.3*t)*(0.6+0.4*sin(2*PI*0.11*t))':d=$D:s=$SR" -af "lowpass=f=260,volume=0.9" drone_a.wav
f -f lavfi -i "anoisesrc=d=$D:c=brown:a=0.5:r=$SR" -af "lowpass=f=180,volume=1.2" drone_b.wav
f -i drone_a.wav -i drone_b.wav -filter_complex "[0][1]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st=32:d=2.5,volume=0.55" drone.wav
# clock tick (1 per second, quiet, fades out into the CTA)
f -f lavfi -i "aevalsrc='0.9*sin(2*PI*2300*t)*exp(-140*mod(t,1))+0.3*sin(2*PI*900*t)*exp(-90*mod(t,1))':d=$D:s=$SR" -af "afade=t=in:st=0:d=2,afade=t=out:st=21:d=3,volume=0.35" ticks.wav
# impact (cut hit): falling sine + noise thump
f -f lavfi -i "aevalsrc='sin(2*PI*(38*t+14*(1-exp(-18*t))/18*3))*exp(-6*t)*1.0':d=0.9:s=$SR" -af "lowpass=f=300" hit_a.wav
f -f lavfi -i "anoisesrc=d=0.5:c=pink:a=0.6:r=$SR" -af "lowpass=f=700,afade=t=out:st=0.0:d=0.5,volume=0.5" hit_b.wav
f -i hit_a.wav -i hit_b.wav -filter_complex "[0][1]amix=inputs=2:normalize=0,volume=1.2" hit.wav
# eye ping (glass), thread twang, needle tink, hand rumble, riser
f -f lavfi -i "aevalsrc='(0.6*sin(2*PI*1568*t)+0.3*sin(2*PI*2352*t))*exp(-5*t)':d=1.6:s=$SR" ping.wav
f -f lavfi -i "aevalsrc='sin(2*PI*196*t+3*sin(2*PI*7*t)*exp(-3*t))*exp(-3.2*t)':d=1.6:s=$SR" -af "volume=0.8" twang.wav
f -f lavfi -i "aevalsrc='(0.7*sin(2*PI*3520*t)+0.4*sin(2*PI*5210*t))*exp(-16*t)':d=0.7:s=$SR" tink.wav
f -f lavfi -i "anoisesrc=d=2.4:c=brown:a=0.9:r=$SR" -af "lowpass=f=240,afade=t=in:d=1.2,afade=t=out:st=1.4:d=1.0,volume=1.3" rumble.wav
f -f lavfi -i "anoisesrc=d=1.0:c=white:a=0.5:r=$SR" -af "highpass=f=1500,lowpass=f=7000,afade=t=in:d=0.95,volume=0.5" riser.wav
f -f lavfi -i "aevalsrc='0.5*sin(2*PI*(220+420*t/1.0)*t)':d=1.0:s=$SR" -af "afade=t=in:d=0.9,volume=0.35" riser2.wav
# place events on the timeline (ms)
CUTS=(4200 6900 9300 11200 13000 16200 20600 24000 29400)
inputs=(-i drone.wav -i ticks.wav -i ping.wav -i twang.wav -i tink.wav -i rumble.wav -i riser.wav -i riser2.wav)
fc="[0]anull[d];[1]anull[tk];[2]adelay=4650|4650,volume=0.7[pg];[3]adelay=7050|7050,volume=0.6[tw];[4]adelay=11450|11450,volume=0.7[tn];[5]adelay=18300|18300,volume=0.85[rm];[6]adelay=22900|22900[r1];[7]adelay=22900|22900[r2]"
mix="[d][tk][pg][tw][tn][rm][r1][r2]"
i=8
for c in "${CUTS[@]}"; do inputs+=(-i hit.wav); v=0.9; [ "$c" = 24000 ] && v=1.15; fc+=";[$i]adelay=$c|$c,volume=$v[h$i]"; mix+="[h$i]"; i=$((i+1)); done
n=$((i))
f "${inputs[@]}" -filter_complex "$fc;${mix}amix=inputs=$n:normalize=0,atrim=0:$D,apad=whole_dur=$D,alimiter=limit=0.9" -ar $SR -ac 1 sfx_bed.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 sfx_bed.wav
