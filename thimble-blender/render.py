"""usage: python render.py OUTDIR FRAMES(e.g. 1,30,60 or 1-144) [percent] [samples]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
out, frs = a[0], a[1]; pct = int(a[2]) if len(a) > 2 else 100; spp = int(a[3]) if len(a) > 3 else 0
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thimble_proof.blend'))
sc = bpy.context.scene; sc.render.resolution_percentage = pct
if spp: sc.cycles.samples = spp
frames = []
for part in frs.split(','):
    if '-' in part: x, y = map(int, part.split('-')); frames += list(range(x, y + 1))
    else: frames.append(int(part))
os.makedirs(out, exist_ok=True)
for f in frames:
    p = os.path.join(out, f'f{f:04d}.png')
    if os.path.exists(p): continue
    t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t:.1f}s', flush=True)
