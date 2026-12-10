# 確認用：glb を読み、正面と側面を正射影でレンダリング（参考画像と並べるため）
import bpy, sys, math
argv = sys.argv[sys.argv.index('--') + 1:]
glb, out, name = argv[0], argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
root = bpy.data.objects[name]
for o in list(bpy.data.objects):
    if o.type == 'EMPTY' and o is not root and o.parent is None: pass
# 確認用の簡単な素材（ゲームの素材名ごとに色と金属感）
COL = {'gold': (1, .72, .25, 1, .2), 'steel': (.85, .88, .95, 1, .15), 'blue': (.45, .6, 1, .6, .15), 'sapph': (.08, .25, .9, 0, .05), 'grip': (.1, .25, .8, 0, .4)}
def pick(n):
    n = n.lower()
    for k, key in (('gold', 'gold'), ('steel_blue', 'blue'), ('steel', 'steel'), ('sapph', 'sapph'), ('grip', 'grip')):
        if k in n: return COL[key]
    return (.7, .7, .7, 0, .3)
for m in bpy.data.materials:
    c = pick(m.name); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    if b:
        b.inputs['Base Color'].default_value = c[:3] + (1,); b.inputs['Metallic'].default_value = c[3] * .7; b.inputs['Roughness'].default_value = max(.3, c[4])
        b.inputs['Alpha'].default_value = 1
        for l in list(b.inputs['Alpha'].links): m.node_tree.links.remove(l)
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    m.blend_method = 'OPAQUE' if hasattr(m, 'blend_method') else None
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 500; sc.render.resolution_y = 900
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.08, .07, .1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
for ang, en in (((55, 0, 25), 3.5), ((70, 0, -150), 1.5), ((100, 0, 90), 1.2)):
    l = bpy.data.lights.new('l', 'SUN'); l.energy = en; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo)
    lo.rotation_euler = [math.radians(a) for a in ang]
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 3.3
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
for tag, loc, rot in (('front', (0, -6, .45), (90, 0, 0)), ('side', (6, 0, .45), (90, 0, 90))):
    co.location = loc; co.rotation_euler = [math.radians(a) for a in rot]
    sc.render.filepath = out + '_' + tag + '.png'; bpy.ops.render.render(write_still=True)
