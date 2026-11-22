import bpy, sys, os, time
blend, outdir, frames = sys.argv[1], sys.argv[2], sys.argv[3]
bpy.ops.wm.open_mainfile(filepath=blend)
s=bpy.context.scene
if os.environ.get('RX'): s.render.resolution_x=int(os.environ['RX']); s.render.resolution_y=int(os.environ['RY'])
if os.environ.get('SAMPLES'): s.cycles.samples=int(os.environ['SAMPLES'])
s.render.threads_mode='AUTO'
os.makedirs(outdir,exist_ok=True)
if '-' in frames and ',' not in frames:
    a,b=map(int,frames.split('-')); fl=range(a,b+1)
else: fl=[int(x) for x in frames.split(',')]
for f in fl:
    out=os.path.join(outdir,'f%04d.png'%f)
    if os.path.exists(out) and os.environ.get('SKIP'): continue
    t=time.time(); s.frame_set(f); s.render.filepath=out
    bpy.ops.render.render(write_still=True)
    print('FRAME',f,round(time.time()-t,1),flush=True)
