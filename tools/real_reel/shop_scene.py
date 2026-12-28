"""The 3D boutique behind boutique.py (our own room: brown wall, ring light, bulbs, palms, shelves, ALVAX in gold), built from code in Blender (pip install bpy): python shop_scene.py boutique.png 40 100   (picture, samples, size in percent)."""
import bpy,math,random,sys
from mathutils import Vector
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context.collection
def mat(name,col,rough=.6,metal=0,emit=0,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if noise:
        t=m.node_tree; nx=t.nodes.new('ShaderNodeTexNoise'); nx.inputs['Scale'].default_value=noise; nx.inputs['Detail'].default_value=8
        r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.7
        r.color_ramp.elements[0].color=(*[c*.72 for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*1.15) for c in col],1)
        g=t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'],nx.inputs['Vector']); t.links.new(nx.outputs['Fac'],r.inputs['Fac']); t.links.new(r.outputs['Color'],b.inputs['Base Color'])
    return m
wall=mat('wall',(.55,.40,.25),.75); inner=mat('inner',(.62,.46,.30),.8); floor=mat('floor',(.50,.40,.30),.16,0,0,1.6)
gold=mat('gold',(.80,.52,.22),.28,1); led=mat('led',(1,.72,.36),.5,0,9); ledsoft=mat('ledsoft',(1,.70,.36),.5,0,4.5); sign=mat('sign',(1,.84,.58),.5,0,5); wood=mat('wood',(.20,.11,.055),.45); ceil=mat('ceil',(.42,.30,.19),.8)
def mesh(name,v,f,m,smooth=False):
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); o=bpy.data.objects.new(name,d); C.objects.link(o); d.materials.append(m)
    if smooth:
        for p in d.polygons: p.use_smooth=True
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    o=mesh('b',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def tube(pts,r,m,closed=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=closed; o=bpy.data.objects.new('t',c); C.objects.link(o); c.materials.append(m); return o
def rrect(hw,z0,z1,r,n=14):
    p=[(-hw,z0)]
    p+=[(-hw+r-r*math.cos(a),z1-r+r*math.sin(a)) for a in [math.pi/2*i/n for i in range(n+1)]]
    p+=[(hw-r+r*math.sin(a),z1-r+r*math.cos(a)) for a in [math.pi/2*i/n for i in range(n+1)]]
    return p+[(hw,z0)]
# 1 m is 532 px on the back wall (y=0) and 745 px where the outfit stands (y=-1.6)
plaster=mat('plaster',(.30,.165,.080),.85,0,0,1.1); dark=mat('dark',(.10,.045,.020),.30,0,0,3); leafy=[mat('leaf%d'%i,c,.45) for i,c in enumerate([(.030,.085,.022),(.045,.12,.030),(.020,.060,.018)])]
ground=mat('ground',(.34,.215,.125),.30,0,0,1.3); pot=mat('pot',(.62,.52,.42),.6); brass=mat('brass',(.86,.58,.26),.30,1); glow=mat('glow',(1,.62,.27),.5,0,26); filament=mat('filament',(1,.55,.18),.5,0,60); cord=mat('cord',(.02,.012,.008),.6)
glass=mat('glass',(1,.80,.52),.05); g=glass.node_tree.nodes['Principled BSDF']; g.inputs['Transmission Weight'].default_value=1; g.inputs['IOR'].default_value=1.12
box(-4,4,0,.1,0,4,plaster); box(-6,6,-10,.1,-.05,0,ground); box(-4,4,-.02,0,0,.10,mat('skirt',(.22,.12,.06),.6),.004)
# ring light on the wall
RX,RZ,RR=-.44,1.56,.50
ring=[(RX+RR*math.cos(a),-.05,RZ+RR*math.sin(a)) for a in [math.pi*2*i/160 for i in range(160)]]
tube(ring,.013,glow,True); tube([(x,-.03,z) for x,_,z in ring],.019,brass,True)
# upright wooden slats
for i in range(3): box(.765+i*.032,.781+i*.032,-.028,0,.10,4,mat('slat',(.20,.105,.050),.5),.003)
# shelves with folded fabric on the right edge
box(.86,.875,-.34,0,0,4,dark); tube([(.852,-.345,.1),(.852,-.345,3.6)],.005,glow)
cloth=[(.36,.02,.03),(.05,.11,.05),(.42,.20,.05),(.20,.02,.06),(.03,.06,.13),(.45,.32,.18)]
for j,z in enumerate((.42,.78,1.14,1.50,1.86,2.22)):
    box(.875,1.6,-.32,0,z,z+.022,wood,.003); tube([(.88,-.30,z-.008),(1.6,-.30,z-.008)],.006,led)
    for k in range(3):
        for q in range(4+(j+k)%2): box(.89+k*.21,1.08+k*.21,-.27,-.05,z+.024+q*.030,z+.024+q*.030+.027,mat('fold',random.choice(cloth),.75),.010)
# hanging bulbs
for x,y,z,r in((-.90,-.35,2.12,.050),(-.76,-.42,2.26,.046),(-.61,-.30,2.17,.048)):
    tube([(x,y,z+.13),(x,y,4)],.0035,cord)
    bpy.ops.mesh.primitive_cylinder_add(radius=.019,depth=.07,location=(x,y,z+.095)); bpy.context.object.data.materials.append(brass)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,1.22); o.data.materials.append(glass); bpy.ops.object.shade_smooth()
    tube([(x-.010,y,z+.04),(x-.008,y,z-.022),(x,y,z-.030),(x+.008,y,z-.022),(x+.010,y,z+.04)],.0028,filament)
    l=bpy.data.lights.new('b','POINT'); l.energy=3.2; l.color=(1,.66,.34); l.shadow_soft_size=.04; o=bpy.data.objects.new('b',l); o.location=(x,y-.07,z); C.objects.link(o)
# palms: curved stems with narrow leaflets
def palm(px,py,pz,size,n,lean):
    for k in range(n):
        a=lean+random.uniform(-1.9,1.9); L=size*random.uniform(.75,1.1); up=random.uniform(.55,1.25); m=random.choice(leafy); pts=[]
        for i in range(25):
            t=i/24; out=L*(t**1.15)*math.cos(up)*1.15; pts.append(Vector((px+math.cos(a)*out,py+math.sin(a)*out*.55,pz+L*(t*math.sin(up)*1.25-.62*t**2.6))))
        tube([tuple(p) for p in pts],.0035,m); vv=[];ff=[]
        for i in range(4,25):
            t=i/24; d=(pts[i]-pts[i-1]).normalized(); side=d.cross(Vector((0,1,.25))).normalized(); w=L*.30*math.sin(math.pi*min(1,t*.92+.10))**.7
            for sgn in(-1,1):
                tip=pts[i]+side*sgn*w*.85+d*w*.75+Vector((0,random.uniform(-.02,.02),-w*.22)); mid=(pts[i]+tip)/2+Vector((0,0,w*.05)); h=d*.0085*(.6+size)
                q=len(vv); vv+=[tuple(pts[i]-h*.5),tuple(mid-h),tuple(tip),tuple(mid+h),tuple(pts[i]+h*.5)]; ff+=[(q,q+1,q+3,q+4),(q+1,q+2,q+3)]
        mesh('leafs',vv,ff,m)
def planter(x,y,r,h):
    N=48; prof=[(r*.72,0),(r*.92,h*.35),(r,h*.8),(r,h),(r*.9,h),(r*.86,h*.9)]; vv=[(x+a*math.cos(q*2*math.pi/N),y+a*math.sin(q*2*math.pi/N),z) for a,z in prof for q in range(N)]
    mesh('pot',vv,[(a*N+q,a*N+(q+1)%N,(a+1)*N+(q+1)%N,(a+1)*N+q) for a in range(len(prof)-1) for q in range(N)],pot,True)
planter(-.90,-.55,.15,.30); palm(-.90,-.55,.28,.72,26,math.pi*.5)
planter(.74,-.50,.13,.26); palm(.74,-.50,.25,.66,22,math.pi*.5)
# low round base of dark wood under the outfit
bpy.ops.mesh.primitive_cylinder_add(vertices=180,radius=.62,depth=.045,location=(0,-1.6,.0475)); o=bpy.context.object; o.data.materials.append(dark)
b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=4; b.limit_method='ANGLE'; bpy.ops.object.shade_auto_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=180,radius=.585,depth=.026,location=(0,-1.6,.013)); bpy.context.object.data.materials.append(brass)
# the name in soft gold
t=bpy.data.curves.new('sign','FONT'); t.body='ALVAX'; t.font=bpy.data.fonts.load(str(__import__('pathlib').Path(__file__).resolve().parent/'assets/PlayfairDisplay-wght.ttf')); t.size=.235; t.extrude=.010; t.bevel_depth=.0012; t.align_x='CENTER'; t.space_character=1.16
name=mat('name',(1,.70,.34),.35,.6,1.1)
o=bpy.data.objects.new('sign',t); C.objects.link(o); o.location=(.41,-.016,1.93); o.rotation_euler=(math.pi/2,0,0); t.materials.append(name)
for x0,x1 in((.13,.33),(.49,.69)): tube([(x0,-.008,1.865),(x1,-.008,1.865)],.0022,name)
bpy.ops.mesh.primitive_cube_add(size=.020,location=(.41,-.010,1.865),rotation=(0,math.pi/4,0)); bpy.context.object.data.materials.append(name)
def area(loc,rot,e,sx,sy,c=(1,.84,.66),spec=False):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sx; l.size_y=sy; l.shape='RECTANGLE'; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=rot; o.visible_glossy=spec; C.objects.link(o)
area((.42,-.75,2.75),(math.radians(28),0,0),5,.5,.3,(1,.74,.44))   # small spot light on the name
area((0,-2.6,3.3),(math.radians(12),0,0),34,1.6,1.2)                 # light over the outfit
area((-1.0,-4.2,2.4),(math.radians(62),0,math.radians(-18)),20,1.6,1.6)  # soft light from the front
# camera
c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); C.objects.link(cam); cam.location=(0,-5.6,1.15); cam.rotation_euler=(math.radians(90),0,0); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=55.9; c.shift_y=-140/1920
S.camera=cam
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.72,.46,1); w.node_tree.nodes['Background'].inputs[1].default_value=.10
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=int(sys.argv[2]); S.cycles.use_denoising=True; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=int(sys.argv[3]); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.name for l in []] else 'None'
S.view_settings.exposure=-.45
S.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
