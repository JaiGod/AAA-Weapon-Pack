
import bpy, json, sys
root=[o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type=='EMPTY'][0]
g={}
for o in root.children_recursive:
    if o.type=='MESH' and not o.hide_render:
        g.setdefault(o.get("grp","body"),[]).append(o.name)
d=[o.dimensions for o in [root]]
mn=[1e9]*3; mx=[-1e9]*3
for o in root.children_recursive:
    if o.type=='MESH' and not o.hide_render:
        for c in o.bound_box:
            w=o.matrix_world @ __import__("mathutils").Vector(c)
            for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
print("GRP"+json.dumps({"groups":{k:len(v) for k,v in g.items()},"sample":{k:v[:6] for k,v in g.items()},"mn":mn,"mx":mx, "frames":[bpy.context.scene.frame_start,bpy.context.scene.frame_end], "actions":[a.name for a in bpy.data.actions]}))
