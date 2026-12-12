"""
Denoise baked lightmap atlases with Intel Open Image Denoise through Blender's compositor.

  blender -b -P tools/blender/denoise_bakes.py -- <in.npy> [<in.npy> ...]

Writes <name>_dn.npy next to each input (float16, row 0 = bottom, like the bake).
Only texels that belong to UV islands are replaced (mask = non-zero input after
dilation), so the empty atlas space stays black.
"""
import bpy, sys, os
import numpy as np

files = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
sc.use_nodes = True
tree = sc.node_tree
for n in list(tree.nodes):
    tree.nodes.remove(n)
inode = tree.nodes.new('CompositorNodeImage')
den = tree.nodes.new('CompositorNodeDenoise')
den.prefilter = 'ACCURATE'
den.use_hdr = True
comp = tree.nodes.new('CompositorNodeComposite')
tree.links.new(inode.outputs['Image'], den.inputs['Image'])
tree.links.new(den.outputs['Image'], comp.inputs['Image'])
sc.render.image_settings.file_format = 'OPEN_EXR'
sc.render.image_settings.color_depth = '32'
sc.render.image_settings.color_mode = 'RGB'
sc.view_settings.view_transform = 'Standard'
sc.display_settings.display_device = 'sRGB'
sc.sequencer_colorspace_settings.name = 'Linear Rec.709' if 'Linear Rec.709' in [i.name for i in bpy.types.ColorManagedSequencerColorspaceSettings.bl_rna.properties['name'].enum_items] else sc.sequencer_colorspace_settings.name

for f in files:
    a = np.load(f).astype(np.float32)
    h, w, _ = a.shape
    img = bpy.data.images.new('src', w, h, float_buffer=True, alpha=True)
    img.colorspace_settings.name = 'Non-Color'
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = a
    img.pixels.foreach_set(rgba.ravel())
    inode.image = img
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    tmp = f[:-4] + '_dn.exr'
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    out = bpy.data.images.load(tmp)
    out.colorspace_settings.name = 'Non-Color'
    px = np.empty(w * h * 4, np.float32)
    out.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    mask = a.max(axis=2) > 0
    res = np.where(mask[..., None], np.maximum(px, 0), 0)
    np.save(f[:-4] + '_dn.npy', res.astype(np.float16))
    os.remove(tmp)
    bpy.data.images.remove(img)
    bpy.data.images.remove(out)
    print('[denoise]', os.path.basename(f), 'in mean %.3f out mean %.3f' % (a.mean(), res.mean()), flush=True)
