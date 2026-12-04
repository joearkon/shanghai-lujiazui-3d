"""Blender 5.3 headless: real GSI terrain + OSM Otaru town and detailed winter landmarks."""
import bpy,bmesh,json,math,random,sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
HERE=Path(__file__).resolve().parent;WEB=HERE.parent/'web_viewer'
sys.path.insert(0,str(HERE));from geography import HeightField
data=json.loads((HERE/'map_compiled.json').read_text(encoding='utf8'))
hf=HeightField(json.loads((HERE/'terrain_grid.json').read_text()))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
col=bpy.data.collections.new('OTARU_City');scene.collection.children.link(col)
rng=random.Random(731)
M={};G={}
def mat(key,color,rough=.8,emit=0,metal=0):
    m=bpy.data.materials.new('OT_'+key);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
    M[key]=m;G[key]=[[],[]];return m
for k,c in {'TerrainSnow':(.64,.73,.83),'TownStone':(.29,.36,.38),'TownPlaster':(.48,.53,.52),'TownTimber':(.22,.27,.29),'SnowRoof':(.85,.91,.96),'Road':(.31,.39,.44),'Sidewalk':(.61,.69,.76),'CanalStoneWall':(.25,.29,.30),'CanalBed':(.018,.04,.045),'StoneWarehouse':(.43,.43,.38),'RedBrickWarehouse':(.36,.18,.13),'DarkTimber':(.075,.12,.13),'Metal':(.09,.13,.15),'Icicles':(.57,.76,.86),'Rail':(.20,.24,.25),'Bark':(.19,.17,.14),'SkiSnow':(.75,.84,.91)}.items():mat(k,c)
mat('WarmWin',(1,.59,.22),.45,2.4);mat('GasLampGlow',(1,.59,.18),.25,4.5);mat('WinterBlueLED',(.17,.57,1),.3,3);mat('CandleGlow',(1,.44,.1),.3,4)
def image_node(mat,filename,data=False):
    image=bpy.data.images.load(str(WEB/'tex'/filename),check_existing=True)
    if data:image.colorspace_settings.name='Non-Color'
    image.pack();node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=image;return node
for key in ['TerrainSnow','SnowRoof','Sidewalk']:
    m=M[key];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    norm=image_node(m,'otaru_snow_normal.png',True);normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.24;m.node_tree.links.new(norm.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs['Normal'],p.inputs['Normal'])
    rough=image_node(m,'otaru_snow_rough.png',True);m.node_tree.links.new(rough.outputs['Color'],p.inputs['Roughness'])
    p.inputs['Subsurface Weight'].default_value=.035;p.inputs['Subsurface Radius'].default_value=(.08,.13,.18)
for key in ['CanalStoneWall','StoneWarehouse']:
    m=M[key];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');color=image_node(m,'otaru_stone_albedo.png');m.node_tree.links.new(color.outputs['Color'],p.inputs['Base Color']);norm=image_node(m,'otaru_stone_normal.png',True);normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.55;m.node_tree.links.new(norm.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs['Normal'],p.inputs['Normal'])
def face(k,pts):
    v,f=G[k];a=len(v);v.extend([tuple(p) for p in pts]);f.append(tuple(range(a,a+len(pts))))
def box(k,c,s,a=0):
    x,y,z=c;dx,dy,dz=[v/2 for v in s];ca,sa=math.cos(a),math.sin(a)
    p=[(x+u*ca-v*sa,y+u*sa+v*ca,z+w) for u,v,w in [(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]]
    vs,fs=G[k];start=len(vs);vs.extend(p)
    for ids in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:fs.append(tuple(start+i for i in ids))
def rod(k,a,b,r=.1,r2=None,n=6):
    a,b=Vector(a),Vector(b);t=(b-a).normalized();s=t.cross(Vector((0,0,1)) if abs(t.z)<.95 else Vector((0,1,0))).normalized();q=t.cross(s);r2=r if r2 is None else r2
    aa=[a+(s*math.cos(i*math.tau/n)+q*math.sin(i*math.tau/n))*r for i in range(n)];bb=[b+(s*math.cos(i*math.tau/n)+q*math.sin(i*math.tau/n))*r2 for i in range(n)]
    vs,fs=G[k];start=len(vs);vs.extend([tuple(p) for p in aa+bb])
    for i in range(n):j=(i+1)%n;fs.append((start+i,start+j,start+n+j,start+n+i))
    fs.append(tuple(start+i for i in reversed(range(n))));fs.append(tuple(start+n+i for i in range(n)))
def ribbon(k,pts,width,offset=0):
    for a,b in zip(pts,pts[1:]):
        # The mountain uses a terrain-bound road material. Remove buried strips.
        if k in ('Road','Sidewalk') and all(-4775<p[0]<-730 and -4775<p[1]<-730 for p in (a,b)):continue
        dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy)
        if l<.01:continue
        nx,ny=-dy/l,dx/l
        face(k,[(a[0]+nx*(offset-width/2),a[1]+ny*(offset-width/2),a[2]),(b[0]+nx*(offset-width/2),b[1]+ny*(offset-width/2),b[2]),(b[0]+nx*(offset+width/2),b[1]+ny*(offset+width/2),b[2]),(a[0]+nx*(offset+width/2),a[1]+ny*(offset+width/2),a[2])])
def path_sample(d):
    path=data['path'];acc=0
    for a,b in zip(path,path[1:]):
        ll=math.dist(a,b)
        if acc+ll>=d:
            t=(d-acc)/ll;return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),( (b[0]-a[0])/ll,(b[1]-a[1])/ll )
        acc+=ll
    return tuple(path[-1]),(0,1)
def text(label,p,size,k='DarkTimber',a=0,name='Sign'):
    cu=bpy.data.curves.new(name,'FONT');cu.body=label;cu.size=size;cu.extrude=.005;cu.align_x='CENTER';cu.align_y='CENTER'
    ob=bpy.data.objects.new('SM_'+name,cu);col.objects.link(ob);ob.location=p;ob.rotation_euler=(math.pi/2,0,a);cu.materials.append(M[k])
    # Converted and batched below; readable graphic typography survives Draco export.
    return ob
print('BUILD terrain and real town',flush=True)
G['TerrainSnow']=[data['terrain']['v'],data['terrain']['f']]
def build_footprint(b):
    p=b['p'];z=b['z'];h=b['h'];k=['TownStone','TownPlaster','TownTimber'][b['id']%3]
    for a,c in zip(p,p[1:]+p[:1]):face(k,[(a[0],a[1],b['bottom']-3),(c[0],c[1],b['bottom']-3),(c[0],c[1],z+h),(a[0],a[1],z+h)])
    if b['roof']:
        # Respect the actual building azimuth: an axis-aligned box roof would
        # jut beyond rotated facades and float over narrow Japanese streets.
        rect=b['roof_rect'];rect=rect if math.dist(rect[0],rect[1])>=math.dist(rect[1],rect[2]) else rect[1:]+rect[:1]
        pitch=min(2.6,math.dist(rect[1],rect[2])*.24)
        corners=[(x,y,z+h) for x,y in rect]
        r0=((rect[0][0]+rect[3][0])/2,(rect[0][1]+rect[3][1])/2,z+h+pitch);r1=((rect[1][0]+rect[2][0])/2,(rect[1][1]+rect[2][1])/2,z+h+pitch)
        face('SnowRoof',[corners[0],corners[1],r1,r0]);face('SnowRoof',[r0,r1,corners[2],corners[3]])
        face(k,[corners[0],r0,corners[3]]);face(k,[corners[1],corners[2],r1])
    else:
        vs=[Vector((x,y,z+h+.05)) for x,y in p]
        for tri in tessellate_polygon([vs]):face(k,[vs[v] if isinstance(v,int) else v for v in tri])
for b in data['buildings']:build_footprint(b)
for r in data['roads']:
    # On steep slopes each sampled cross-section is grounded independently.
    ribbon('Road',r['p'],r['w'])
    if r['kind'] in ['primary','secondary','tertiary']:
        ribbon('Sidewalk',[(x,y,z+.07) for x,y,z in r['p']],1.2,r['w']/2+1)
        ribbon('Sidewalk',[(x,y,z+.07) for x,y,z in r['p']],1.2,-r['w']/2-1)
for p in data['rail']:
    ribbon('Rail',p,.14,-.72);ribbon('Rail',p,.14,.72)
print('BUILD canal, walls and detailed warehouses',flush=True)
# Canal bed and stone walls follow the actual OSM water polygon, not a straight ribbon.
water=data['canal'];base=[Vector((x,y,-3)) for x,y in water[:-1]]
for tri in tessellate_polygon([base]):face('CanalBed',[base[v] if isinstance(v,int) else v for v in tri])
for a,b in zip(water,water[1:]):
    face('CanalStoneWall',[(a[0],a[1],-2.5),(b[0],b[1],-2.5),(b[0],b[1],1.8),(a[0],a[1],1.8)])
    rod('SnowRoof',(a[0],a[1],1.95),(b[0],b[1],1.95),.32,n=6)
path=[[x,y,2.14] for x,y in data['path']];ribbon('Sidewalk',path,5,19.5)
def warehouse(c,t,length=40,width=16,idx=0):
    x,y=c;a=math.atan2(t[1],t[0]);z=2.05;h=7.7+(idx%3)*.7
    def pt(u,v,w):return(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+w)
    k='RedBrickWarehouse' if idx%4==1 else 'StoneWarehouse'
    box(k,pt(0,0,h/2),(length,width,h),a)
    # Deep plinths, cornices and quoins create real silhouettes at street distance.
    box('CanalStoneWall',pt(0,0,.4),(length+.4,width+.4,.8),a)
    for u in [-length/2+.2,length/2-.2]:box('StoneWarehouse',pt(u,0,h/2),(.65,width+.25,h),a)
    for side in [-1,1]:
        box('StoneWarehouse',pt(0,side*(width/2+.13),h-.35),(length+.4,.42,.45),a)
        for u in range(int(-length/2+3),int(length/2-1),6):
            box('DarkTimber',pt(u,side*(width/2+.12),3.8),(2.05,.22,3.2),a)
            box('WarmWin',pt(u,side*(width/2+.25),3.8),(1.75,.06,2.9),a)
            box('DarkTimber',pt(u,side*(width/2+.30),3.8),(.11,.08,3.0),a)
            box('DarkTimber',pt(u,side*(width/2+.30),3.8),(1.9,.08,.12),a)
            box('StoneWarehouse',pt(u,side*(width/2+.31),2.25),(2.4,.35,.2),a)
        # Snow blanket overhang, slate lower edge and a crystal icicle row.
        face('DarkTimber',[pt(-length/2-.6,side*(width/2+.8),h),pt(length/2+.6,side*(width/2+.8),h),pt(length/2+.6,0,h+3),pt(-length/2-.6,0,h+3)])
        # Six curved snow strips form a rounded, overhanging blanket, not a flat roof decal.
        for seg in range(6):
            v0=side*(width/2+1)*seg/6;v1=side*(width/2+1)*(seg+1)/6
            z0=h+.45+3.1*(1-(abs(v0)/(width/2+1))**1.32);z1=h+.45+3.1*(1-(abs(v1)/(width/2+1))**1.32)
            face('SnowRoof',[pt(-length/2-.8,v0,z0),pt(length/2+.8,v0,z0),pt(length/2+.8,v1,z1),pt(-length/2-.8,v1,z1)])
        for u in np_range(-length/2,length/2,.8):rod('Icicles',pt(u,side*(width/2+.85),h+.26),pt(u,side*(width/2+.85),h-rng.uniform(.35,1.4)),.055,.008,n=4)
    for u in [-1,1]:face(k,[pt(u*length/2,-width/2,h),pt(u*length/2,width/2,h),pt(u*length/2,0,h+3.1)])
    box('DarkTimber',pt(-length/2+4,-width/2-.8,2.3),(4.6,2.2,.23),a)
def np_range(a,b,s):
    while a<b:yield a;a+=s
# Detailed landmarks follow real canal stationing. Remove background footprints in
# the same band to prevent duplicate warehouse geometry.
for i in range(16):
    p,t=path_sample(45+i*64);c=(p[0]+t[1]*35,p[1]-t[0]*35);warehouse(c,t,44 if i%3 else 51,17,i)
# Bridges and promenade handrails, snow-covered coping stones.
for d in [28,515]:
    p,t=path_sample(d);a=math.atan2(t[1],t[0]);
    box('CanalStoneWall',(p[0],p[1],1.5),(8,54,1.3),a);box('Sidewalk',(p[0],p[1],2.2),(8,54,.18),a)
    for u in [-4.2,4.2]:
        pp=(p[0]+t[0]*u,p[1]+t[1]*u,3.35);box('SnowRoof',pp,(.75,55,.45),a)
        for v in range(-26,27,3):box('CanalStoneWall',(p[0]+t[0]*u-t[1]*v,p[1]+t[1]*u+t[0]*v,2.7),(.5,.5,1.3),a)
lamps=json.loads((WEB/'otaru_lamps.json').read_text())
for x,z,minus_y in lamps:
    y=-minus_y;rod('Metal',(x,y,z),(x,y,z+3.8),.13,.075,8);box('Metal',(x,y,z+.15),(.6,.6,.3))
    for s in [-1,1]:
        rod('Metal',(x,y,z+3.3),(x+s*.85,y,z+3.7),.06)
        rod('GasLampGlow',(x+s*.85,y,z+3.5),(x+s*.85,y,z+4.1),.20,n=6);rod('Metal',(x+s*.85,y,z+4.1),(x+s*.85,y,z+4.34),.29,.035,n=6);rod('SnowRoof',(x+s*.85,y,z+4.3),(x+s*.85,y,z+4.42),.25,.03,n=6)
    rod('WinterBlueLED',(x-.9,y,z+2.7),(x+.9,y,z+2.7),.028,n=4)
for i in range(165):
    p,t=path_sample(i*7.1+10);x,y=p[0]-t[1]*15,p[1]+t[0]*15
    rod('Metal',(x,y,2),(x,y,3.05),.07)
    p2,t2=path_sample(i*7.1+17.1)
    rod('WinterBlueLED',(x,y,2.85),(p2[0]-t2[1]*15,p2[1]+t2[0]*15,2.85),.025,n=4)
    if i%2==0:box('CandleGlow',(x,y,2.25),(.19,.19,.35))
print('BUILD JR station and telephoto slope',flush=True)
sx,sy,sz=data['manifest']['station']
# Station platform lives at the true Otaru station, behind the actual railway line.
box('CanalStoneWall',(sx-30,sy,sz+.55),(14,130,1.1));box('SnowRoof',(sx-30,sy,sz+1.2),(14.2,130,.2))
for dy in range(-55,61,14):
    box('Metal',(sx-30,sy+dy,sz+3.1),(.22,.3,4.0));box('Metal',(sx-30,sy+dy,sz+5.15),(15,.2,.25))
    rod('Metal',(sx-30,sy+dy,sz+4),(sx-24,sy+dy,sz+5.1),.07)
box('DarkTimber',(sx-30,sy,sz+5.35),(15,132,.3));box('SnowRoof',(sx-30,sy,sz+5.65),(15.5,133,.3))
box('Sidewalk',(sx-36,sy-15,sz+3.15),(.25,7,2.2));box('WinterBlueLED',(sx-36-.15,sy-15,sz+2.9),(.05,7,.45))
box('DarkTimber',(sx-36,sy-15,sz+4.35),(.5,7.6,.25));box('SnowRoof',(sx-36,sy-15,sz+4.58),(.75,8,.35))
# Bilingual station typography is rendered from a crisp canvas atlas by the viewer.
box('RedBrickWarehouse',(sx-35,sy+16,sz+2.5),(1.2,1.5,2.7));box('WarmWin',(sx-34.36,sy+16,sz+2.7),(.06,1.12,1.65))
# Real Funamizaka street direction with surveyed gradient; utility lines trace it.
street=[(-860,102),(-790,127),(-720,152),(-650,177),(-580,202),(-510,227)]
for side in [-1,1]:
    poles=[]
    for i,(x,y) in enumerate(street):
        x-=side*3;y+=side*9;z=hf.at(x,y);poles.append((x,y,z+10.5))
        rod('TownStone',(x,y,z),(x,y,z+10.6),.18,.12,8);box('Metal',(x,y,z+9.8),(3.4,.12,.16),.34)
        if side==1:
            box('Sidewalk',(x+2,y-2,z+5.1),(1.4,.2,3.6),.34)
            for j in range(4):box('DarkTimber',(x+2,y-2.12,z+4+j*.7),(.65,.1,.4),.34)
    for p,q in zip(poles,poles[1:]):
        for off in [-1,0,1]:
            mid=((p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2-.9)
            rod('Metal',(p[0]+off,p[1],p[2]),(mid[0]+off,mid[1],mid[2]),.025,n=4);rod('Metal',(mid[0]+off,mid[1],mid[2]),(q[0]+off,q[1],q[2]),.025,n=4)
# Ropeway and both stations are local-origin assets (build_tengu.py).
print('MESH batching and Draco export',flush=True)
objects=[]
for key,(verts,faces) in G.items():
    if not verts:continue
    print('MESH',key,len(verts),len(faces),flush=True)
    clean=[]
    for f in faces:
        if len(set(f))<3:continue
        a=Vector(verts[f[0]]);area=Vector((0,0,0))
        for j in range(1,len(f)-1):area+=(Vector(verts[f[j]])-a).cross(Vector(verts[f[j+1]])-a)
        if area.length<.00002:continue
        if any((Vector(verts[f[j]])-Vector(verts[f[(j+1)%len(f)]])).length<.0001 for j in range(len(f))):continue
        clean.append(tuple(reversed(f)) if key=='TerrainSnow' and area.z<0 else f)
    faces=clean
    mesh=bpy.data.meshes.new('SM_OT_'+key);mesh.from_pydata(verts,[],faces);mesh.update()
    if key!='TerrainSnow':
        bm=bmesh.new();bm.from_mesh(mesh)
        # Keep closed primitives separate; global welding makes touching joints non-manifold.
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    uv=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        poly.use_smooth=key in ['TerrainSnow','Icicles','SnowRoof']
        for li in poly.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co
            if abs(poly.normal.z)<.6:
                tangent=Vector((-poly.normal.y,poly.normal.x,0)).normalized();uv.data[li].uv=(v.dot(tangent)*.5,v.z*.5)
            else:uv.data[li].uv=(v.x*.2,v.y*.2)
    ob=bpy.data.objects.new('SM_OT_'+key,mesh);col.objects.link(ob);mesh.materials.append(M[key]);objects.append(ob)
# Convert labels into geometry and leave them separate for clean type normals.
for ob in list(col.objects):
    if ob.type=='FONT':
        bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
scene['source']='GSI DEM10B + OpenStreetMap contributors (ODbL)';scene['vertical_scale']=1.0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'otaru_master.blend'))
bpy.ops.export_scene.gltf(filepath=str(WEB/'otaru_1to1_draco.glb'),export_format='GLB',export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=14,export_draco_normal_quantization=10,export_draco_texcoord_quantization=12,export_materials='EXPORT',export_normals=True)
report={'objects':len(col.objects),'triangles':sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in col.objects if ob.type=='MESH'),'materials':len(M),'glb_bytes':(WEB/'otaru_1to1_draco.glb').stat().st_size,'buildings':len(data['buildings']),'roads':len(data['roads']),'vertical_scale':1}
(HERE/'build_report.json').write_text(json.dumps(report,indent=2));print('BUILD_REPORT',json.dumps(report),flush=True)
