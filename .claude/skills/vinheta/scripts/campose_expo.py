import bpy, sys, json
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s = bpy.context.scene; c = s.objects['Cam']; out = {}
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    out[f] = [round(v, 5) for row in c.matrix_world for v in row] + [round(s.view_settings.exposure, 4)]
json.dump(out, open(sys.argv[2], 'w'))
