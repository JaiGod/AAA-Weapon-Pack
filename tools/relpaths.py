import bpy
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
print('REL', bpy.data.filepath, [i.filepath for i in bpy.data.images][:3])
