import bpy
bpy.ops.wm.open_mainfile(filepath='bl/poole_models.blend'); N='rider packhorse scout scoutw scouts_sit scouts_sit2 galley cog h_custom belltent'.split()
print([(c.name,len(c.objects)) for c in bpy.data.collections]); import re
def find(n):
    return bpy.data.objects[{'h_custom':'House Custom'}.get(n,n.replace('_',' ').title())]
    for o in bpy.data.objects:
        if o.type=='MESH' and (o.name==n or o.get('model')==n or o.data.name==n): return o
old={n:find(n) for n in N}; print({n:(o.name if o else None) for n,o in old.items()}); print([o.name for o in bpy.data.objects][:75])
with bpy.data.libraries.load('bl2/models2.blend') as (a,b): print('src',a.objects); b.objects=[x for x in a.objects if x in N]
new={o.name.split('.')[0]:o for o in b.objects if o}
for n,o in old.items():
    s=new.get(n)
    if o and s: mt=o.data.materials[0]; o.data=s.data; o.data.materials.clear(); o.data.materials.append(mt); print('swapped',n,len(o.data.polygons))
import numpy as np
ref=bpy.data.objects['Wader'].data; print('ATTR',[a.name for a in ref.color_attributes],[a.name for a in old['cog'].data.color_attributes],[(n.type,getattr(n,'layer_name',None) or getattr(n,'attribute_name',None)) for n in ref.materials[0].node_tree.nodes])
need={getattr(n,'layer_name',None) or getattr(n,'attribute_name',None) for n in ref.materials[0].node_tree.nodes if n.type in('VERTEX_COLOR','ATTRIBUTE')}
for o in old.values():
    me=o.data; ca=me.color_attributes; g=lambda n:(lambda z:(ca[n].data.foreach_get('color',z),z.reshape(-1,4))[1])(np.empty(len(ca[n].data)*4,np.float32))
    names=[a.name for a in ca]; c=g('col'); a=g('ao')[:,:1] if 'ao' in names else np.ones((len(c),1)); x=c.copy(); x[:,:3]*=.42+.58*np.clip(a*1.05,0,1); x[:,3]=1
    for n in need:
        if n and n not in names: q=ca.new(n,'FLOAT_COLOR','CORNER'); q.data.foreach_set('color',x.ravel()); ca.active_color=q
cam=bpy.data.objects['Camera']; print('CAM',cam.data.type,cam.data.lens,cam.data.ortho_scale); cam.data.lens*=.9; cam.data.shift_x=-.04
for s in new.values(): bpy.data.objects.remove(s)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath='deliver/poole_models.blend',compress=True)

sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.render.resolution_x,sc.render.resolution_y=960,540; sc.render.resolution_percentage=100; sc.render.filepath='//view.png'; bpy.ops.render.render(write_still=True)
