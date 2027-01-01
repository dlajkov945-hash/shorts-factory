from gorka import *
s,tr,rig,legs,arms,cam=scene(8,4); s.render.resolution_percentage=50
print(pose(8,tr,rig,legs,arms,cam,2.0)); bpy.context.view_layer.update(); print(rig.matrix_world.translation,cam.matrix_world.translation, [o.name for o in rig.children][:5], rig.children[0].matrix_world.translation)
still(HERE+'/pv/e0.png'); 
