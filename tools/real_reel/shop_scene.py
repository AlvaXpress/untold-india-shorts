"""The 3D boutique behind boutique.py, built from code in Blender (pip install bpy): python shop_scene.py boutique.png 40 100   (picture, samples, size in percent)."""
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
# geometry: camera looks along +y; back wall at y=0
AW,AH=.80,2.78
arch=rrect(AW,0,AH,.42); H=3.75
# wall with arch hole: strips between arch outline and outer rectangle
XW=.93
out=[]
for x,z in arch:
    if z<=AH-.42+1e-6: out.append((math.copysign(XW,x),z))
    else:
        k=max(abs(x)/AW,1e-6); out.append((x*XW/AW,H) if abs(x)<AW-.0 else (math.copysign(XW,x),z))
# robust: triangle fan by ray to outer rectangle from arch centre
cx,cz=0,1.6; out=[]
for x,z in arch:
    dx,dz=x-cx,z-cz; t=1e9
    if abs(dx)>1e-9: t=min(t,XW/abs(dx))
    if dz>1e-9: t=min(t,(H-cz)/dz)
    if dz<-1e-9: t=min(t,(cz)/-dz)
    out.append((cx+dx*t,cz+dz*t))
n=len(arch); v=[(x,0,z) for x,z in arch]+[(x,0,z) for x,z in out]
f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]
# corner fillers
v+=[(-XW,0,H),(XW,0,H),(-XW,0,0),(XW,0,0)]
mesh('wall',v,f,wall)
box(-XW,XW,.012,.02,AH+.02,H,wall)  # behind, closes corner gaps at the top
for s in(-1,1): box(min(s*AW,s*XW),max(s*AW,s*XW),.012,.02,0,H,wall)
D=.42
mesh('reveal',[(x,0,z) for x,z in arch]+[(x,D,z) for x,z in arch],[(i,n+i,n+i+1,i+1) for i in range(n-1)],inner,True)
box(-1.2,1.2,D,D+.05,0,3,inner)
tube([(x*1.012,-.012,z+.006*(z>1)) for x,z in arch],.012,led)
tube([(x*.985,D-.03,z*.994) for x,z in arch],.008,ledsoft)
for s in(-1,1): box(min(s*.70,s*XW),max(s*.70,s*XW),-.003,.0,3.2,H,wall)
# raised frame round the arch
tube([(x*1.07,-.01,z+.055*(z>1)) for x,z in arch],.012,gold)
box(-1.05,1.05,.03,.04,2.85,H,wall)
# pillars
for s in(-1,1):
    X=lambda a,b:(min(s*a,s*b),max(s*a,s*b))
    box(*X(.93,1.02),-.10,.7,0,H,wall,.01)
    tube([(s*1.03,-.09,.25),(s*1.03,-.09,H-.3)],.006,ledsoft)
    box(*X(1.02,2.3),.62,.68,0,H,inner)           # bay back
    box(*X(1.02,2.3),-.05,.62,0,.30,wall,.012)      # plinth
    tube([(s*1.04,-.055,.02),(s*2.3,-.055,.02)],.008,ledsoft)
    tube([(s*1.04,-.052,.305),(s*2.3,-.052,.305)],.005,ledsoft)
    for z in(2.08,2.42):
        box(*X(1.02,2.3),.08,.62,z,z+.03,wood,.004); tube([(s*1.03,.085,z-.006),(s*2.3,.085,z-.006)],.006,led)
    tube([(s*1.02,.26,1.93),(s*2.3,.26,1.93)],.012,gold)
    # folded clothes and boxes on shelves
    for k in range(3):
        for j in range(3): box(*X(1.08+k*.32,1.32+k*.32),.2,.5,2.112+j*.045,2.112+j*.045+.04,mat('fold',random.choice([(.62,.42,.28),(.32,.06,.08),(.75,.62,.45),(.05,.16,.13)]),.85),.014)
    # vase with dried stems
    vx=s*1.28
    prof=[(.03,0),(.07,.04),(.085,.12),(.06,.2),(.028,.25),(.035,.28)]
    vv=[];ff=[];N=24
    for r,z in prof:
        for q in range(N): vv.append((vx+r*math.cos(q*2*math.pi/N),.33+r*math.sin(q*2*math.pi/N),2.45+z))
    for a in range(len(prof)-1):
        for q in range(N): ff.append((a*N+q,a*N+(q+1)%N,(a+1)*N+(q+1)%N,(a+1)*N+q))
    mesh('vase',vv,ff,mat('vase',(.70,.55,.40),.4),True)
    fl=mat('dry',(.72,.50,.28),.9)
    for q in range(34):
        a=random.uniform(0,6.28); r=random.uniform(.03,.20); h=random.uniform(.22,.48)*(1-r*.8)
        p=[(vx+math.cos(a)*r*(t**1.4),.33+math.sin(a)*r*.6*(t**1.4),2.70+h*t) for t in(0,.3,.6,1)]
        tube(p,.0022,fl)
        for w in range(5):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(.007,.014),location=(p[-1][0]+random.gauss(0,.014),p[-1][1]+random.gauss(0,.014),p[-1][2]-w*.018)); bpy.context.object.data.materials.append(fl)
    # clothes on hangers
    cols=[(.015,.10,.075),(.25,.02,.045),(.72,.52,.34),(.02,.05,.16),(.55,.30,.24),(.30,.03,.10),(.78,.64,.48),(.03,.13,.09),(.42,.10,.05)]
    for k in range(13):
        col=cols[(k*4+(s>0)*2)%len(cols)]; gx=1.09+k*.085; L=random.uniform(1.15,1.42); m=mat('cl',col,.55)
        m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.4
        ang=math.radians(52+random.uniform(-7,7)); nu,nv=34,26; vv=[];ff=[]; ph=random.uniform(0,6)
        for j in range(nv+1):
            t=j/nv
            half=.05+.17*min(1,(t/.10))**.6 + .05*t
            for i in range(nu+1):
                u=i/nu*2-1; d=u*half; drop=.075*abs(u)**1.3*(1-min(1,t/.25))
                w=(.006+.022*t)*math.sin(u*10+ph+.8*math.sin(t*3+ph))+.008*t*math.sin(u*23+ph*2)
                vv.append((s*(gx)+ (d*math.cos(ang)+w*math.sin(ang)),.26-d*math.sin(ang)+w*math.cos(ang),1.90-drop-t*L))
        for j in range(nv):
            for i in range(nu): a=j*(nu+1)+i; ff.append((a,a+1,a+nu+2,a+nu+1))
        mesh('cloth',vv,ff,m,True)
        # gold hem
        mesh('hem',[(x,y-.002,z) for x,y,z in vv[(nv-1)*(nu+1):]],[(i,i+1,nu+2+i,nu+1+i) for i in range(nu)],gold,True)
        tube([(s*gx,.26,1.90),(s*gx,.26,1.945)],.003,gold)
# round stage the outfit stands on: 4 m from the camera, 7 cm high, light strip under its edge
stage=mat('stage',(.60,.47,.34),.32,0,0,2.2)
bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=.66,depth=.052,location=(0,-7.1,.044)); o=bpy.context.object; o.data.materials.append(stage)
b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=3; b.limit_method='ANGLE'
bpy.ops.object.shade_auto_smooth()
tube([(.66*math.cos(a),-7.1+.66*math.sin(a),.074-.012) for a in [math.pi*2*i/160 for i in range(160)]],.004,gold,True)
tube([(.625*math.cos(a),-7.1+.625*math.sin(a),.010) for a in [math.pi*2*i/160 for i in range(160)]],.009,led,True)
# floor, ceiling, side
box(-6,6,-14,1,-.05,0,floor); box(-6,6,-14,1,H,H+.05,ceil)
for x in(-1.55,1.55):
    box(x-.03,x+.03,-4,0,H-.10,H,wood); 
for y in(-.35,-1.3,-2.3):
    for x in(-1.25,-.62,.62,1.25):
        bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=.01,location=(x,y,H-.004)); bpy.context.object.data.materials.append(led)
        l=bpy.data.lights.new('s','SPOT'); l.energy=70; l.spot_size=1.1; l.spot_blend=.8; l.shadow_soft_size=.06; l.color=(1,.80,.58); o=bpy.data.objects.new('s',l); o.location=(x,y,H-.03); C.objects.link(o)
tube([(-.92,-.03,H-.22),(.92,-.03,H-.22)],.006,ledsoft)
# sign
t=bpy.data.curves.new('sign','FONT'); t.body='ALVAX'; t.font=bpy.data.fonts.load('/home/user/untold-india-shorts/tools/real_reel/assets/Poppins-SemiBold.ttf'); t.size=.31; t.extrude=.02; t.align_x='CENTER'; t.space_character=1.28
o=bpy.data.objects.new('sign',t); C.objects.link(o); o.location=(.04,-.05,2.97); o.rotation_euler=(math.pi/2,0,0); t.materials.append(sign)
l=bpy.data.lights.new('sg','AREA'); l.energy=1.0; l.size=1.4; l.size_y=.1; l.shape='RECTANGLE'; l.color=(1,.8,.5); o=bpy.data.objects.new('sg',l); o.location=(0,-.15,3.05); o.rotation_euler=(math.pi/2,0,0); C.objects.link(o)
def area(loc,rot,e,sx,sy,c=(1,.84,.66)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sx; l.size_y=sy; l.shape='RECTANGLE'; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=rot; o.visible_glossy=False; C.objects.link(o)
area((0,-3.5,3.4),(math.radians(50),0,0),34,3,1.5)
area((0,-7.4,3.6),(0,0,0),46,1.4,1.4)  # light over the stage
area((0,.15,2.6),(math.radians(-8),0,0),14,.9,.2)
# camera
c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); C.objects.link(cam); cam.location=(0,-11.1,1.15); cam.rotation_euler=(math.radians(90),0,0); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=55.9; c.shift_y=-140/1920
S.camera=cam
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.7,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.12
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=int(sys.argv[2]); S.cycles.use_denoising=True; S.cycles.max_bounces=6
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=int(sys.argv[3]); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.name for l in []] else 'None'
S.view_settings.exposure=-.45
S.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
