import bpy, math, os
from mathutils import Vector

# Original procedural 3D mythological short: Hanuman on a mountain at sunrise.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 8
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120
scene.render.image_settings.file_format = 'PNG'
os.makedirs('output/frames', exist_ok=True)
scene.render.filepath = os.path.abspath('output/frames/frame_')
scene.world.color = (0.018, 0.025, 0.07)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'

def mat(name, color, metallic=0.0, rough=0.55, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if emission:
        p.inputs['Emission Color'].default_value = (*color, 1)
        p.inputs['Emission Strength'].default_value = emission
    return m

fur = mat('Warm copper fur', (0.42,0.16,0.075), rough=0.82)
skin = mat('Warm divine face', (0.67,0.32,0.17), rough=0.72)
gold = mat('Polished temple gold', (0.95,0.56,0.08), metallic=0.78, rough=0.22)
cloth = mat('Saffron silk dhoti', (0.82,0.16,0.025), rough=0.48)
red = mat('Ruby details', (0.42,0.012,0.018), metallic=0.25)
ivory = mat('Ivory eyes', (1.0,0.91,0.72), rough=0.25)
black = mat('Eyes', (0.012,0.006,0.004), rough=0.18)
stone = mat('Dark mountain stone', (0.055,0.075,0.12), rough=0.95)
cloudmat = mat('Distant cloud', (0.22,0.24,0.34), rough=1)
sunmat = mat('Golden sunrise', (1.0,0.31,0.045), emission=1.8)

def uv(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.shade_smooth(); o.data.materials.append(material)
    if parent: o.parent=parent; o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o

def cyl(name, loc, radius, depth, material, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material
    ); bpy.ops.object.shade_smooth(); return o

def cone(name, loc, r1, r2, depth, material):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r1, radius2=r2, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

# Rugged mountain stage
uv('Mountain summit', (0,0,-0.45), (5.2,4.0,0.9), stone)
for x,y,z,s in [(-3,1,0,1.1),(3,1.5,0.1,1.2),(-2.5,3,0.2,0.8),(2.6,3,0.2,0.9)]:
    uv('Jagged peak',(x,y,z),(s,s*0.8,s*1.7),stone)
# distant horizon and sunrise
uv('Sun',(0,5.0,5.2),(1.35,0.22,1.35),sunmat)
for i in range(7):
    c=uv('Drifting cloud',(-4+i*1.3,3.8,2.0+(i%3)*0.65),(1.0,0.22,0.28),cloudmat)
    c.keyframe_insert(data_path='location',frame=1)
    c.location.x += 1.2
    c.keyframe_insert(data_path='location',frame=192)

# Character root: the assembled character is animated as one heroic figure.
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0.25))
root=bpy.context.object; root.name='Hanuman character root'
# torso, chest and head
uv('Torso',(0,0,1.65),(0.68,0.42,0.92),fur,root)
uv('Broad chest',(0,-0.28,1.95),(0.62,0.22,0.56),fur,root)
uv('Head',(0,-0.02,2.75),(0.53,0.48,0.58),fur,root)
uv('Muzzle',(0,-0.43,2.58),(0.34,0.23,0.25),skin,root)
uv('Nose',(0,-0.63,2.69),(0.13,0.09,0.1),red,root)
for x in [-0.22,0.22]:
    uv('Ear',(x,0.0,2.82),(0.19,0.12,0.27),fur,root)
    uv('Eye white',(x*0.72,-0.445,2.88),(0.105,0.055,0.13),ivory,root)
    uv('Eye pupil',(x*0.72,-0.495,2.88),(0.048,0.025,0.075),black,root)
# golden crown and tilak
cone('Golden crown',(0,-0.02,3.38),0.42,0.08,0.72,gold)
uv('Crown ruby',(0,-0.39,3.28),(0.09,0.045,0.13),red,root)
uv('Divine tilak',(0,-0.50,3.02),(0.035,0.025,0.13),gold,root)
# dhoti and waist ornaments
uv('Saffron dhoti',(0,0,0.98),(0.64,0.46,0.42),cloth,root)
cyl('Golden waist belt',(0,-0.02,1.25),0.52,0.12,gold)
uv('Belt jewel',(0,-0.49,1.25),(0.12,0.05,0.12),red,root)
# legs
legs=[]
for x in [-0.34,0.34]:
    leg=uv('Powerful leg',(x,0,0.48),(0.22,0.27,0.55),fur,root); legs.append(leg)
    uv('Golden anklet',(x,-0.02,0.19),(0.24,0.28,0.07),gold,root)
# arms and bracelets
arms=[]
for x in [-0.72,0.72]:
    arm=uv('Muscular arm',(x,-0.05,1.95),(0.22,0.25,0.62),fur,root)
    arm.rotation_euler[1]=x*0.28; arms.append(arm)
    uv('Golden armlet',(x*1.02,-0.07,2.25),(0.25,0.27,0.10),gold,root)
    uv('Golden wrist cuff',(x*1.05,-0.09,1.55),(0.24,0.26,0.09),gold,root)
# curved tail behind the body
curve=bpy.data.curves.new('Long curling tail','CURVE'); curve.dimensions='3D'; curve.bevel_depth=0.085; curve.bevel_resolution=4
s=curve.splines.new('BEZIER'); s.bezier_points.add(3)
for p,co in zip(s.bezier_points,[(0.42,0.25,1.2),(1.0,0.45,1.45),(1.15,0.55,2.2),(0.75,0.55,2.55)]):
    p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
tail=bpy.data.objects.new('Hanuman tail',curve); scene.collection.objects.link(tail); tail.data.materials.append(fur); tail.parent=root
# gada (mace) at character's right side
handle=cyl('Gada handle',(0.93,-0.1,1.65),0.075,1.55,gold)
handle.parent=root
headm=uv('Gada spherical head',(0.93,-0.1,2.48),(0.36,0.36,0.36),gold,root)
for a in range(8):
    ang=a*math.tau/8
    uv('Gada stud',(0.93+0.34*math.cos(ang),-0.1+0.34*math.sin(ang),2.48),(0.07,0.07,0.07),red,root)
# Neck and chest garland
for i in range(9):
    ang=math.pi + i*math.pi/8
    uv('Golden garland',(0.43*math.cos(ang),-0.48,2.15+0.25*math.sin(ang)),(0.07,0.07,0.09),gold,root)

# Animate a powerful step, rising mace and lifted arm.
root.location=(0,0,0.18); root.keyframe_insert(data_path='location',frame=1)
root.location=(0,0,0.35); root.keyframe_insert(data_path='location',frame=96)
root.location=(0,0,0.18); root.keyframe_insert(data_path='location',frame=192)
for idx,leg in enumerate(legs):
    for f,a in [(1,0),(48,0.32*(-1 if idx==0 else 1)),(96,0),(144,-0.32*(-1 if idx==0 else 1)),(192,0)]:
        leg.rotation_euler[1]=a; leg.keyframe_insert(data_path='rotation_euler',frame=f)
# raise the mace-bearing arm
arms[1].rotation_euler[0]=0; arms[1].keyframe_insert(data_path='rotation_euler',frame=1)
arms[1].rotation_euler[0]=-0.75; arms[1].keyframe_insert(data_path='rotation_euler',frame=96)
arms[1].rotation_euler[0]=-1.05; arms[1].keyframe_insert(data_path='rotation_euler',frame=192)
# camera cinematic slow push-in
bpy.ops.object.camera_add(location=(4.4,-10.5,3.6))
cam=bpy.context.object; cam.data.lens=52
cam.rotation_euler=(Vector((0,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
cam.location=(4.4,-10.5,3.6); cam.keyframe_insert(data_path='location',frame=1)
cam.location=(3.3,-9.0,3.3); cam.keyframe_insert(data_path='location',frame=192)
# warm key light and cool rim
bpy.ops.object.light_add(type='AREA', location=(-4,-5,7))
key=bpy.context.object; key.data.energy=1450; key.data.shape='DISK'; key.data.size=5
key.rotation_euler=(Vector((0,0,1.8))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(3,2,5))
rim=bpy.context.object; rim.data.energy=1800; rim.data.color=(0.25,0.42,1.0); rim.data.size=4
rim.rotation_euler=(Vector((0,0,1.8))-rim.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(0,-4,2.5))
fill=bpy.context.object; fill.data.energy=500; fill.data.color=(1.0,0.55,0.28); fill.data.size=3
fill.rotation_euler=(Vector((0,0,1.8))-fill.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.dof.use_dof=False
scene.camera.data.dof.focus_object=root
scene.camera.data.dof.aperture_fstop=5.6
scene.frame_set(1)
bpy.ops.render.render(animation=True)
