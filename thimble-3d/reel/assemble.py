#!/usr/bin/env python3
"""Assembles the reel: per-shot stop-motion segments (12 poses/s on a 24fps timeline) with slow push-ins,
captions lane, CTA overlays, and the mixed audio (ElevenLabs VO + local sound bed with ducking)."""
import json, subprocess, os, sys
R = os.path.dirname(os.path.abspath(__file__)); os.chdir(R)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'thimble_reel.mp4'
tl = json.load(open('timeline.json')); ticks = tl['ticks']; shots = {s['n']: s for s in tl['shots']}
cuts = json.load(open('caps/cuts.json'))
os.makedirs('seg', exist_ok=True)
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
segs = []
for n, sh in shots.items():
    tt = [t for t in ticks if t['shot'] == n]
    dur = len(tt) / 12
    with open(f'seg/{n}.txt', 'w') as f:
        for t in tt: f.write(f"file '../frames/{t['frame']}.png'\nduration {1/12:.5f}\n")
        f.write(f"file '../frames/{tt[-1]['frame']}.png'\n")
    z = sh['zoom']
    vf = (f"fps=24,scale=w='trunc(1080*(1+{z-1:.4f}*t/{dur:.3f})/2)*2':h='trunc(1920*(1+{z-1:.4f}*t/{dur:.3f})/2)*2':eval=frame:flags=bicubic,"
          f"crop=1080:1920:x='(iw-1080)/2+2.5*sin(floor(n/2)*2.3)':y='(ih-1920)/2+2.5*cos(floor(n/2)*1.9)',setsar=1,format=yuv420p")
    run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'seg/{n}.txt', '-vf', vf, '-r', '24', '-t', f'{dur:.4f}', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'seg/{n}.mp4')
    segs.append(f'seg/{n}.mp4')
open('seg/all.txt', 'w').write(''.join(f"file '{os.path.basename(s)}'\n" for s in segs))
run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'seg/all.txt', '-c', 'copy', 'seg/video_raw.mp4')
# captions + CTA overlays
cta0, cta1 = cuts['cta']; e0, e1 = cuts['end']
fc = (f"[0:v][1:v]overlay=0:0:format=auto[a];[a][2:v]overlay=0:0:enable='between(t,{cta0},{cta1})'[b];"
      f"[b][3:v]overlay=0:0:enable='between(t,{e0+0.4},{e1})'[v]")
run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'seg/video_raw.mp4', '-f', 'concat', '-safe', '0', '-i', 'caps/caps.txt', '-loop', '1', '-i', 'caps/cta.png', '-loop', '1', '-i', 'caps/end.png',
    '-filter_complex', fc, '-map', '[v]', '-r', '24', '-t', '34.5', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'seg/video_cap.mp4')
# audio: VO (delayed 0.6s, levelled) + bed ducked under it
af = ("[0:a]adelay=600|600,highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=8:release=120,equalizer=f=3200:t=q:w=1.2:g=2.5,loudnorm=I=-15:TP=-1.5:LRA=7,apad=whole_dur=34.5,asplit=2[vo][vsc];"
      "[1:a]volume=0.9[bed];[bed][vsc]sidechaincompress=threshold=0.02:ratio=7:attack=15:release=350[duck];"
      "[vo][duck]amix=inputs=2:normalize=0:weights=1 0.85,alimiter=limit=0.89,atrim=0:34.5[a]")
run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'audio/vo.mp3', '-i', 'audio/sfx/sfx_bed.wav', '-filter_complex', af, '-map', '[a]', '-ar', '44100', '-ac', '2', 'seg/audio.wav')
run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'seg/video_cap.mp4', '-i', 'seg/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT)
print('wrote', OUT)
