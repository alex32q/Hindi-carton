import bpy, math, os
from mathutils import Vector

# Original stylized 3D baby elephant and bouncing ball.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 192
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
os.makedirs('output/frames', exist_ok=True)
scene.render.filepath = os.path.abspath('output/frames/frame_')
scene.world.color = (0.12, 0.18, 0.24)

def mat(name, color, rough=0.65):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.roughness = rough
    return m

gray = mat('Elephant soft gray', (0.42, 0.52, 0.58))
pink = mat('Ear warm pink', (0.9, 0.42, 0.48))
white = mat('Eye ivory', (1.0, 0.96, 0.82))
black = mat('Pupil', (0.015, 0.02, 0.03))
yellow = mat('Sunny yellow ball', (1.0, 0.72, 0.05))
green = mat('Grass', (0.12, 0.42, 0.19))
trunkmat = gray

def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o

# Ground and soft forest backdrop
uv('Meadow', (0, 0, -0.45), (8, 8, 0.35), green)
for x in [-3.2, 3.2]:
    for y in [1.0, 3.0]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.22, depth=2.4, location=(x,y,0.7))
        trunk = bpy.context.object
        trunk.data.materials.append(mat('Tree bark '+str(x)+str(y), (0.28,0.13,0.06)))
        uv('Tree canopy', (x,y,2.2), (1.05,1.0,1.1), mat('Leaf '+str(x)+str(y), (0.08,0.48,0.22)))

# Elephant body, head, ears, legs, trunk and face
uv('Body', (0, 0, 1.35), (0.88,0.65,0.78), gray)
head = uv('Head', (0, -0.05, 2.25), (0.78,0.68,0.76), gray)
for x in [-0.72, 0.72]:
    ear = uv('Ear', (x,-0.12,2.28), (0.48,0.18,0.58), gray)
    ear.rotation_euler[1] = x * 0.24
    uv('Ear pink', (x*1.02,-0.29,2.28), (0.32,0.055,0.41), pink)
for x in [-0.48, 0.48]:
    for y in [-0.35, 0.38]:
        uv('Leg', (x,y,0.65), (0.22,0.25,0.48), gray)
for x in [-0.28, 0.28]:
    uv('Eye white', (x,-0.66,2.43), (0.16,0.09,0.2), white)
    uv('Eye pupil', (x,-0.745,2.42), (0.075,0.045,0.11), black)
trunk = uv('Curly trunk', (0,-0.72,1.98), (0.19,0.22,0.48), gray)
trunk.rotation_euler[0] = math.radians(-18)
uv('Trunk tip', (0,-0.78,1.56), (0.2,0.2,0.18), gray)
uv('Cheek', (-0.48,-0.64,2.02), (0.18,0.07,0.12), pink)
uv('Cheek', (0.48,-0.64,2.02), (0.18,0.07,0.12), pink)

ball = uv('Bouncing ball', (1.55,-0.2,0.8), (0.38,0.38,0.38), yellow)
for frame, z in [(1,0.55),(24,1.8),(48,0.55),(72,1.35),(96,0.55),(120,1.7),(144,0.55),(168,1.2),(192,0.55)]:
    ball.location.z = z
    ball.keyframe_insert(data_path='location', frame=frame)
for frame, angle in [(1,0),(48,math.tau),(96,math.tau*2),(144,math.tau*3),(192,math.tau*4)]:
    head.rotation_euler[2] = angle * 0.05
    head.keyframe_insert(data_path='rotation_euler', frame=frame)

# Camera and lighting
bpy.ops.object.camera_add(location=(0,-10,3.2))
camera = bpy.context.object
camera.data.lens = 48
camera.rotation_euler = (Vector((0,0,1.55)) - camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera = camera
bpy.ops.object.light_add(type='AREA', location=(-4,-5,7))
light = bpy.context.object
light.data.energy = 850
light.data.shape = 'DISK'
light.data.size = 5
light.rotation_euler = (Vector((0,0,1.2))-light.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.render.filepath = os.path.abspath('output/elephant_raw.mp4')
scene.frame_set(1)
bpy.ops.render.render(animation=True)
