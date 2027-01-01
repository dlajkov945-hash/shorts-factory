from gorka import *
s,tr,rig,legs,arms,cam=scene(9,4); s.render.resolution_percentage=50
print(pose(9,tr,rig,legs,arms,cam,2.0)); bpy.context.view_layer.update(); print(rig.matrix_world.translation,cam.matrix_world.translation, [o.name for o in rig.children][:5], rig.children[0].matrix_world.translation)
still(HERE+'/pv/d0.png'); 
rig.location.y+=1343; cam.location.y+=1343; still(HERE+'/pv/d1.png')
