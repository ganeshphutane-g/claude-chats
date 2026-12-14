"""usage: python qc_proof.py FRAMEDIR
Smoothness QC for a 24 fps frame sequence:
- mean absolute difference between consecutive frames (0-255 scale), flags pops > 3x the rolling median
- black / blown frames (mean luma < 8 or > 235)
- duplicate frames (diff < 0.05), which would read as a stall at 24 fps
Writes diff.csv and sheet.png (every 6th frame) next to the frames."""
import sys, os, glob
import numpy as np
from PIL import Image

d = sys.argv[1]
fs = sorted(glob.glob(os.path.join(d, 'f*.png')))
def load(p, w=180):
    im = Image.open(p).convert('RGB'); h = int(im.height * w / im.width)
    return np.asarray(im.resize((w, h), Image.BILINEAR), dtype=np.float32)
arr = [load(p) for p in fs]
diffs = [0.0] + [float(np.abs(arr[i] - arr[i - 1]).mean()) for i in range(1, len(arr))]
lum = [float(a.mean()) for a in arr]
with open(os.path.join(d, 'diff.csv'), 'w') as fh:
    fh.write('frame,diff,luma\n')
    for p, df, l in zip(fs, diffs, lum): fh.write(f'{os.path.basename(p)},{df:.3f},{l:.1f}\n')
flags = []
for i in range(1, len(diffs)):
    win = diffs[max(1, i - 6):i] + diffs[i + 1:i + 7]
    med = float(np.median(win)) if win else 0
    if diffs[i] > max(3 * med, 2.0): flags.append(f'POP  {os.path.basename(fs[i])} diff={diffs[i]:.2f} median={med:.2f}')
    if diffs[i] < 0.05: flags.append(f'DUP  {os.path.basename(fs[i])} diff={diffs[i]:.3f}')
for i, l in enumerate(lum):
    if l < 8 or l > 235: flags.append(f'LUMA {os.path.basename(fs[i])} mean={l:.1f}')
print(f'{len(fs)} frames, diff mean={np.mean(diffs[1:]):.2f} max={max(diffs):.2f}, luma {min(lum):.0f}-{max(lum):.0f}')
print('\n'.join(flags) if flags else 'no flags')
# contact sheet
pick = fs[::6]; th = [Image.open(p).convert('RGB') for p in pick]
w = 180; h = int(th[0].height * w / th[0].width); cols = 8; rows = (len(th) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * h), 'black')
for k, im in enumerate(th): sheet.paste(im.resize((w, h)), ((k % cols) * w, (k // cols) * h))
sheet.save(os.path.join(d, 'sheet.png'))
