"""Run with Blender in background mode. Units are meters, seconds and kg."""
import json
import math
import sys
from pathlib import Path
import bpy as b
from mathutils import Vector

job = json.loads(Path(sys.argv[sys.argv.index('--') + 1]).read_text(encoding="utf-8"))
out = Path(job["out"])
out.mkdir(exist_ok=True, parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
N = job["count"]
rate = 60
s.render.fps = rate
s.frame_end = 600
end = (N-1)*0.57

def box(name, p, size, material=None, bevel=0, parent=None):
    b.ops.mesh.primitive_cube_add(size=1, location=p)
    o = b.context.object
    o.name = name
    o.dimensions = size
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, material, bevel, parent)

def finish(o, material, bevel, parent):
    if parent:
        o.parent = parent
    if material:
        o.data.materials.append(material)
    if bevel:
        m = o.modifiers.new("Round edges", "BEVEL")
        m.width, m.segments, m.harden_normals = bevel, 4, True
        o.modifiers.new("Surface", "WEIGHTED_NORMAL")
    return o

def body(o, mass=None, shape="BOX"):
    b.context.view_layer.objects.active = o
    b.ops.rigidbody.object_add()
    r = o.rigid_body
    r.type = 'ACTIVE' if mass else 'PASSIVE'
    r.collision_shape = shape
    r.mass = mass or 1
    r.use_margin = True
    r.collision_margin = 0.001
    r.friction, r.restitution = .72, .04
    r.linear_damping = r.angular_damping = .025
    return o

floor = body(box("Stage", (end/2-2,0,-.2), (end+32,22,.4)))
a,L = .285,4.25
tip = -.65
def ramp_point(x,y,z):
    return (tip+math.cos(a)*x+math.sin(a)*z,y,-math.sin(a)*x+math.cos(a)*z)
ramp = box("Ramp", ramp_point(-L/2,0,-.09), (L,1.33,.18))
ramp.rotation_euler.y = a
body(ramp)
b.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.41, location=ramp_point(-3.87,0,.411))
ball = body(b.context.object, 4.2, 'SPHERE')
b.ops.object.shade_smooth()
tiles = [body(box("Domino %02d"%i,(i*.57,0,.7),(.23,.82,1.4)),1) for i in range(N)]
actors = [ball]+tiles
world = s.rigidbody_world
world.substeps_per_frame, world.solver_iterations = 8, 24
world.point_cache.frame_end = s.frame_end
b.ops.ptcache.bake_all(bake=True)
poses, events = [], [None]*N
min_z = 1
for frame in range(1,s.frame_end+1):
    s.frame_set(frame)
    pose = [o.matrix_world.copy() for o in actors]
    poses.append(pose)
    min_z = min(min_z, pose[0][2][3]-.41)
    for i,m in enumerate(pose[1:]):
        min_z = min(min_z,m[2][3]-sum(abs(m[2][j])*d for j,d in enumerate((.115,.41,.7))))
        if m[2][2] < math.cos(.1) and events[i] is None:
            events[i] = (frame-1)/rate
report = dict(onsets=events, min_height=min_z, end_angle_deg=[round(math.degrees(math.acos(max(-1,min(1,m[2][2])))),2) for m in poses[-1][1:]], gravity=list(s.gravity), fps=rate, substeps=8)
print("PHYSICS",report,flush=True)
(out/"physics.json").write_text(json.dumps(report, indent=2))
if None in events or any(x>=y for x,y in zip(events,events[1:])) or min_z<-.03 or min(report["end_angle_deg"])<40:
    raise ValueError("Invalid domino simulation")
if job.get("physics_only"):
    sys.exit(0)
b.ops.rigidbody.world_remove()
for o in actors:
    o.rotation_mode = "QUATERNION"
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = job["samples"]
s.cycles.use_denoising = False
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.sample_clamp_indirect = 3
s.render.resolution_x,s.render.resolution_y = job["size"]
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.use_persistent_data = True
s.world = b.data.worlds.new("Studio")
s.world.color = (.12,.17,.24)
try:
    s.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass

def material(name, color, metal, rough):
    mat = b.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color,1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    return mat

gold = material("Honey brass",(.89,.46,.105),.89,.21)
rim = material("Champagne",(.98,.70,.35),.73,.29)
ivory = material("Porcelain",(.95,.80,.53),.045,.26)
ink = material("Midnight",(.007,.022,.038),.12,.29)
petrol = material("Jade",(.009,.16,.155),.32,.21)
coral = material("Vermilion",(.54,.044,.016),.23,.23)
table = material("Slate",(.019,.056,.061),.32,.32)
wall = material("Backdrop",(.018,.064,.085),.15,.44)
finish(floor,table,0,None)
finish(ball,gold,0,None)
finish(ramp,ink,.026,None)
for side in [-1,1]:
    for y,w in [(1.05,.018),(1.15,.006),(2.72,.025)]:
        box("Inlay",(end/2,side*y,-.005),(end+24,w,.012),rim)
    for z in [-.055,-.135]:
        strip=box("Ramp trim",ramp_point(-L/2,side*.666,z),(L-.09,.009,.016),rim)
        strip.rotation_euler.y=a
for x in [-4.47,-3.93,-3.39,-2.85,-2.31,-1.77]:
    h = (tip-x)*math.tan(a)-.14
    box("Support",(x,0,h/2),(.19,1.07,h),gold,.028)
for i,t in enumerate(tiles):
    dark = i%4 in (0,1)
    coat = (coral if job["color"]=="red" else petrol) if dark else ivory
    if i==N-1:
        coat = coral
        dark = True
    finish(t,coat,.034,None)
    dots = rim if dark else ink
    for face in [-1,1]:
        box("Divider",(.115*face,0,0),(.004,.68,.016),dots,.001,t)
        for half in [-1,1]:
            num=1+(i*5+half*2)%6
            spots = [(0,0)] if num%2 else []
            if num>=2: spots += [(-.186,-.155),(.186,.155)]
            if num>=4: spots += [(-.186,.155),(.186,-.155)]
            if num==6: spots += [(-.186,0),(.186,0)]
            for y,z in spots:
                b.ops.mesh.primitive_cylinder_add(vertices=20, radius=.063, depth=.005, location=(.115*face,y,half*.34+z),rotation=(0,math.pi/2,0))
                finish(b.context.object,dots,.001,t)
box("Cyclorama",(3,6.2,5),(54,.3,13),wall)
for i in range(-40,58):
    x = i*.55
    box("Flute",(x,6,4),(.415,.27,9),petrol if i%6==0 else wall,.095)
    if i%6==0:
        box("Pinstripe",(x,5.85,4),(.04,.04,9),rim,.01)
for x in [-8,-2,5,12,19]:
    for r in [1.6,1.77]:
        b.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=8,major_radius=r,minor_radius=.025,location=(x,5.63,.03),rotation=(math.pi/2,0,0))
        finish(b.context.object,gold,0,None)
def aim(o, point):
    o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,target,power,size,h,col):
    b.ops.object.light_add(type="AREA",location=pos)
    o=b.context.object
    o.data.shape="RECTANGLE"
    o.data.size,o.data.size_y,o.data.energy,o.data.color=size,h,power,col
    aim(o,target)
light((1,-4,7),(2,0,0),1500,9,3,(1,.77,.51))
light((end*.65,3.6,5),(end*.57,0,0),2100,12,1.1,(.62,.84,1))
light((-5,2,3),(-2,0,1),690,2,4,(1,.64,.33))
light((end+3,-2,4),(end,0,1),850,3,3,(1,.67,.43))
light((3,-7,2),(4,0,1),500,12,1.3,(.55,.8,1))
b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop=0.55
seconds = events[-1]+1.12
count = job["frames"]
report.update(sim_seconds=seconds, duration=job["duration"], clicks=[round(t*job["duration"]/seconds,4) for t in events])
(out/"physics.json").write_text(json.dumps(report,indent=2))
def focus(pos,target,lens):
    cam.location = pos
    aim(cam,target)
    cam.data.lens=lens
    cam.data.dof.focus_distance=(Vector(pos)-Vector(target)).length
for k in job.get("select",range(count)):
    path=out/("%05d.png"%k)
    if path.exists() and path.stat().st_size>0:
        continue
    t=k/(count-1)*seconds
    u=int(t*rate)
    for o,m,n in zip(actors,poses[u],poses[u+1]):
        mat=m.lerp(n,t*rate-u)
        o.location=mat.translation
        o.rotation_quaternion=mat.to_quaternion()
    x=ball.location.x
    z=ball.location.z
    if t<1.62:
        focus((x+2.65,-4.22+.41*t,z+1.21),(x+.44,0,z-.03),53+5*t)
    elif t<events[2]+.23:
        focus((-3.43,-4.51+.4*(t-1.62),1.82),(.08,0,.72),47)
    elif t<events[max(3,N-5)]:
        # Follow the wave using the measured onset times.
        j=next(i for i,v in enumerate(events) if v>=t)
        front=.57*(j-1+(t-events[j-1])/(events[j]-events[j-1]))
        focus((front-2.05,-3.86,2.12+.13*math.sin(t)),(front+.21,0,.68),50)
    else:
        q=(t-events[max(3,N-5)])/(seconds-events[max(3,N-5)])
        focus((end+3.72+q*1.4,-4.8-2*q,2.46+2*q),(end-.88-q,0,.58-.23*q),42)
    s.render.filepath = str(path)
    b.ops.render.render(write_still=True)
