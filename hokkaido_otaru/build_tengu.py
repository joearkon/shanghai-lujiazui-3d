"""Local metre coordinates keep millimetre trim independent of city Draco quantisation.
+X downhill, +Z up. Stations face +X; viewer mirrors base X.
"""
import bpy,bmesh,math,random
from collections import defaultdict
from pathlib import Path
from mathutils import Vector,noise
H=Path(__file__).resolve().parent
W=H.parent/'web_viewer'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
M={}
def material(name,hexcol,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    rgb=[(int(hexcol[j:j+2],16)/255)**2.2 for j in (0,2,4)]
    p.inputs['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    M[name]=m
for props in [('Enamel','bc2138',.28,.34),('Porcelain','ecebdc',.38,.16),('Gasket','202730',.76),('Zinc','adb6c3',.4,.73),('Chrome','dadee0',.23,.82),('Iron','38404b',.42,.65),('Pane','7695ae',.12,.22),('Powder','e6eff9',.9),('Amber','ffcf83',.3),('Tile','eee7d7',.81),('Joint','b3b1ad',.8),('Fascia','8e362e',.44,.25),('Basalt','626977',.91),('Glaze','344c5a',.19,.35),('Oak','89593f',.65)]:
    material(*props)
material('Deck','635e58',.88)
material('Aggregate','858278',.92)
material('Warning','d99e23',.63)
G=defaultdict(lambda:[[],[]])
def solid(k,rings):
    vs,fs=G[group,k];s=len(vs);n=len(rings[0])
    for ring in rings:vs.extend(ring)
    fs.append(tuple(reversed(range(s,s+n))))
    for j in range(len(rings)-1):
        start=s+j*n
        for i in range(n):
            a=start+i;b=start+(i+1)%n
            fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(len(vs)-n,len(vs))))
def box(k,x,y,z,l,w,h):
    solid(k,[[(x+i*l/2,y+j*w/2,z+d*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for d in [-1,1]])
def rod(k,a,b,r,n=10):
    a,b=Vector(a),Vector(b);rot=(b-a).to_track_quat('Z','Y')
    solid(k,[[tuple(c+rot@Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),0))) for i in range(n)] for c in [a,b]])
def profile(k,sections):
    rings=[]
    for z,d in sections:
        pts=[]
        for j,(i,h) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for step in range(10):
                a=(j+step/9)*math.pi/2
                pts.append((i*2.14+(.36+d)*math.cos(a),h*.85+(.36+d)*math.sin(a),z))
        rings.append(pts)
    solid(k,rings)
def drift(x,z):
    """Rough shovel face and a softer lee. Perimeter buried in the snow terrace."""
    vs,fs=G[group,'Snowbank']
    # The summit cafe occupies the western terrace behind the bench.
    narrow=group=='Summit' and x<-13
    nx,ny=(11,21) if narrow else (30,43)
    cx=(-17.135 if narrow else -19.57) if x<-13 else -6.43
    cy=-13.17 if narrow else -11.18
    start=len(vs)
    seed=int(30*x+7*z)
    rng=random.Random(seed)
    lobes=[(rng.uniform(-.78,.86),rng.uniform(-.81,.84),
            rng.uniform(.08,.25),rng.uniform(.05,.24)) for _ in range(38)]
    for j in range(ny):
        v=2*j/(ny-1)-1
        for i in range(nx):
            u=2*i/(nx-1)-1
            def n(scale):
                return noise.noise(Vector((u*scale,v*scale,seed*.35)))
            q=max(0,1-(abs(u)**3+abs(v)**3)+.17*n(2))
            rim=min(1,8*(1-max(abs(u),abs(v))))
            h=q**1.25*(.78+.29*v+.37*n(1.7)+.16*n(5)+.078*n(11))
            h+=sum(k*math.exp(-((a-u)**2+(b-v)**2*2)/w**2) for a,b,w,k in lobes)
            vs.append((cx+(.275 if narrow else 2.1 if x<-13 else -2.1)*u,
                       cy+(.81 if narrow else 2.85)*v,
                       z-.034+rim*h*(.28 if narrow else 1.03 if group=='Summit' else .89)))
            a=len(vs)-1
            if i*j:fs.append((a-nx-1,a-nx,a,a-1))
    rim=[*range(nx),*range(nx*2-1,nx*ny,nx),*range(nx*ny-2,nx*(ny-1)-1,-1),*range(nx*(ny-2),0,-nx)]
    c=len(vs);vs.append((cx,cy,z-.17))
    for a,b in zip(rim,rim[1:]+rim[:1]):
        fs.append((start+b,start+a,c))

material('Snowbank','e6eff9',.96)
def powder(x,y,z,rx,ry,height,seed):
    rng=random.Random(seed);points=[]
    for i in range(22):
        a=i*2*math.pi/22;f=rng.uniform(.81,1)
        points.append((rx*f*math.cos(a),ry*f*math.sin(a)))
    solid('Powder',[[(x+dx*s,y+dy*s,z+h*height) for dx,dy in points] for s,h in [(1,0),(.91,.57),(.56,.93),(.21,1)]])
group='Car'
profile('Iron',[(-.08,-.18),(0,-.08)])
profile('Chrome',[(0,-.05),(.04,.02),(.095,.03),(.11,0)])
# Hollow end shells. Each cross-section wraps both corners and stops at
# the central sliding door. There is no solid volume across the passenger aisle.
sections=[('Porcelain',.105,.57,0),('Enamel',.57,1.055,0),
          ('Gasket',1.055,1.10,-.007),('Pane',1.10,2.28,-.028)]
for k,low,high,d in sections:
    for s in [-1,1]:
        contour=[]
        for radius,reverse in [(.36+d,False),(.36+d-(.015 if k=='Pane' else .052),True)]:
            pts=[(.54,-.85-radius)]
            for j in [-1,1]:
                for t in range(10):
                    a=(min(0,j)+t/9)*math.pi/2
                    pts.append((2.14+radius*math.cos(a),j*.85+radius*math.sin(a)))
            pts.append((.54,.85+radius))
            contour.extend(pts[::-1] if reverse else pts)
        solid(k,[[(s*x,y,h) for x,y in contour] for h in [low,high]])
for side in [-1,1]:
    group='DoorPlus' if side==-1 else 'DoorMinus'
    for k,low,high,d in sections:
        box(k,0,side*(1.184+d),(low+high)/2,1.074,.052,high-low)
    for x in [-.488,.488]:
        box('Enamel',x,side*1.196,1.694,.096,.079,1.178)
        box('Chrome',x*.884,side*1.22,1.69,.023,.021,1.16)
        box('Gasket',x*1.092,side*1.216,1.2,.014,.023,2.14)
    for z in [1.112,1.665,2.266]:box('Chrome',0,side*1.22,z,.88,.02,.027)
group='Car'
profile('Gasket',[(2.28,0),(2.32,0)])
profile('Enamel',[(2.32,0),(2.43,.012),(2.50,.065),(2.59,.04),(2.67,-.05),(2.70,-.16)])
profile('Iron',[(2.432,.04),(2.456,.046)])
for s in [-1,1]:
    for x in [-1.46,1.46]:
        box('Enamel',x,1.194*s,1.69,.138,.068,1.3)
    for x in [-.975,.975]:
        for edge in [-1,1]:
            box('Gasket',x+edge*.42,1.215*s,1.68,.036,.035,1.21)
            box('Chrome',x+edge*.402,1.23*s,1.68,.021,.024,1.19)
        for z in [1.095,1.64,2.268]:
            box('Chrome',x,1.231*s,z,.815,.025,.035)
    for z in [1.34,1.58]:
        for end in [-1,1]:rod('Chrome',(.58*end,s*1.07,z),(2.18*end,s*1.07,z),.016)
    for y in [-.59,.59]:
        box('Enamel',2.48*s,y,1.69,.08,.108,1.28)
        box('Iron',2.527*s,y,1.24,.016,.021,2.28)
        rod('Chrome',(2.55*s,y,1.25),(2.55*s,y,1.62),.019)
    for z in [1.1,1.61,2.27]:
        box('Chrome',2.503*s,0,z,.027,1.1,.03)
    for y in [-.79,.79]:
        rod('Iron',(2.49*s,y,.24),(2.57*s,y,.24),.095,20)
        rod('Amber',(2.57*s,y,.24),(2.589*s,y,.24),.067,20)
    for x in [-1.5,1.5]:
        rod('Iron',(x,s*.96,2.59),(x,s*.96,3.06),.049)
        rod('Zinc',(x,s*.96,2.8),(x,s*.96,3.02),.068)
    box('Zinc',0,s*.96,3,3.13,.086,.10)
    box('Powder',0,s*.96,3.064,3.11,.10,.032)
    box('Zinc',1.48*s,0,3,.135,1.88,.11)
    # Tapered fabricated hanger with gussets, pin joints and ladder.
    solid('Zinc',[[(x*s+i*w,j*.105,h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for x,w,h in [(1.43,.17,2.99),(1.25,.09,3.43),(.12,.095,6.16),(.09,.075,6.53)]])
    for x,z in [(1.39,3.13),(.21,5.95),(.1,6.18)]:
        rod('Iron',(s*x,-.129,z),(s*x,.129,z),.038,8)
    box('Enamel',s*1.92,0,2.75,.45,.46,.11)
    powder(s*1.92,0,2.803,.23,.24,.046,3+s)
for z in [3.88,4.92,5.8]:
    x=1.43-(z-3)*.417
    rod('Zinc',(-x,0,z),(x,0,z),.036)
    rod('Powder',(-x,0,z+.03),(x,0,z+.03),.026)
for x in [-.27,.27]:
    rod('Zinc',(x,.21,3.02),(x,.21,5.75),.014)
for j in range(10):rod('Zinc',(-.27,.21,3.1+j*.272),(.27,.21,3.1+j*.272),.013)
rod('Chrome',(0,-.22,6.48),(0,.22,6.48),.105,24)
for j in range(20):
    r=random.Random(j)
    powder(r.uniform(-1.86,1.86),r.uniform(-.79,.79),2.692,.51,.28,r.uniform(.034,.09),j)
# Interior rails, pendant grips and long seats visible through glazing.
for y in [-.7,.7]:
    for end in [-1,1]:box('Oak',end*1.54,y*1.37,.61,1.54,.31,.11)
    rod('Chrome',(-2,y,2.12),(2,y,2.12),.023)
    for x in [-1.45,-.6,.6,1.45]:
        rod('Gasket',(x,y,2.1),(x,y,1.89),.012)
        for i in range(12):
            def q(a):return(x+.07*math.sin(a*math.pi/6),y,1.83+.07*math.cos(a*math.pi/6))
            rod('Porcelain',q(i),q(i+1),.009,6)
group='Truck' 
for side in [-1,1]:
    box('Zinc',0,side*.108,0,3.73,.045,.165)
    box('Zinc',0,side*.135,.012,1.92,.035,.245)
    for x in [-.84,-.48,-.22,.22,.48,.84]:
        rod('Iron',(x,side*.145,0),(x,side*.158,0),.052,16)
for x in [-1.87,-1.49,-1.11,-.73,.73,1.11,1.49,1.87]:
    for k,r,w in [('Gasket',.158,.063),('Iron',.144,.083),('Zinc',.114,.095),('Iron',.059,.17),('Chrome',.029,.18)]:
        rod(k,(x,-w,0),(x,w,0),r,20)
def rail(a,b,z):
    n=math.ceil(math.dist(a,b)/1.65)
    for i in range(n+1):
        x,y=[m+(v-m)*i/n for m,v in zip(a,b)]
        rod('Iron',(x,y,z),(x,y,z+1.08),.039)
    for dz in [.31,.62,1.06]:
        rod('Zinc',(*a,z+dz),(*b,z+dz),.027)
    rod('Powder',(*a,z+1.09),(*b,z+1.09),.036)
def windows(x,y,z,w,h,n):
    box('Iron',x,y,z,w+.2,.12,h+.18)
    box('Glaze',x,y-.086,z,w,.06,h)
    for i in range(n+1):box('Chrome',x+w*(i/n-.5),y-.135,z,.063,.062,h+.05)
    box('Chrome',x,y-.14,z+h*.27,w,.07,.054)
    box('Tile',x,y-.18,z-h/2-.11,w+.26,.4,.17)
    box('Powder',x,y-.27,z-h/2,w+.22,.24,.064)
for group in ['Summit','Base']:
    summit=group=='Summit'
    depth=32 if summit else 22
    # Open approach bays. Central platform remains clear of both cabins.
    box('Basalt',-13,0,-depth/2,18,16,depth)
    box('Tile',-16,0,4.28,12,16,8.56)
    for side in [-1,1]:box('Tile',-7,side*4.79,4.28,6,6.42,8.56)
    box('Tile',-7,0,5.73,6,3.16,5.66)
    box('Iron',-9.98,0,1.47,.045,3.13,2.92)
    for side in [-1,1]:
        box('Iron',-3.97,side*1.59,1.47,.175,.104,2.93)
        box('Amber',-5,side*1.07,2.854,1.53,.106,.06)
    box('Iron',-3.96,0,2.94,.25,3.46,.14)
    box('Iron',-3.88,0,3.49,.18,3.32,.62)
    # Island deck. Keep its finished level at +0.033 and the full door
    # swept area clear. Projecting edge courses go DOWN from that datum.
    box('Basalt',-.37,0,-(depth+.91)/2,7.16,3.70,depth-.91)
    box('Iron',-.27,0,-.93,7.49,3.85,.24)
    box('Aggregate',-.26,0,-.48,7.51,3.99,.75)
    box('Iron',-.215,0,-.083,7.59,4.028,.115)
    box('Deck',-.23,0,.003,7.56,4.015,.06)
    box('Zinc',3.588,0,-.105,.048,4.04,.154)
    for side in [-1,1]:
        box('Zinc',-.23,side*2.012,-.104,7.56,.037,.156)
        box('Gasket',-.23,side*2.037,-.31,7.5,.07,.21)
        for x in [-3.51,-1.17,1.0,3.03]:
            box('Aggregate',x,side*1.89,-5.65,.46,.18,9.3)
            box('Iron',x,side*1.96,-1.33,.5,.098,.55)
        for j in range(12):
            x=-3.62+j*.59
            box('Warning',x,side*1.658,.036,.582,.294,.012)
            box('Porcelain',x,side*1.899,.037,.578,.049,.01)
    # Substantial snow-capped balustrade, bolted to the end beam.
    for y in [-1.8,-.61,.61,1.8]:
        box('Iron',3.34,y,.069,.265,.23,.07)
        box('Iron',3.34,y,.58,.101,.093,1.02)
        for dx in [-.093,.093]:
            rod('Chrome',(3.34+dx,y,.096),(3.34+dx,y,.119),.017,6)
    for h,w in [(.21,.09),(.86,.065)]:
        box('Iron',3.34,0,h,.068,3.65,w)
    for j in range(21):box('Zinc',3.34,(j-10)*.17,.541,.034,.028,.606)
    box('Oak',3.34,0,1.102,.133,3.77,.103)
    for y in [-1.43,-.49,.61,1.52]:
        powder(3.34,y,1.155,.077,.44,.042,round(55+y*17))
    box('Iron',3.41,0,.549,.073,1.2,.46)
    # Recessed vestibule with cedar reveals, ribbed crash guards and warm
    # downlights. Sliding leaves are animated separately in the viewer.
    box('Deck',-6.99,0,.009,5.89,3.13,.044)
    for side in [-1,1]:
        for j in range(31):box('Oak',-4.17-.167*j,side*1.535,1.56,.102,.096,2.6)
        box('Iron',-6.68,side*1.465,.19,5.32,.062,.31)
        rod('Zinc',(-4.59,side*1.396,.96),(-7.2,side*1.396,.96),.038)
        box('Zinc',-3.872,side*1.64,3.51,.148,.075,.73)
        for j in range(5):box('Zinc',-3.778,side*(3.35+.316*j),4.07,.09,.048,7.64)
        for j in range(2):
            x=-4.27-j*2.4
            box('Iron',x,side*.9,2.806,.56,.31,.12)
            box('Amber',x,side*.9,2.732,.46,.24,.04)
    box('Oak',-3.69,0,3.962,.73,3.67,.155)
    box('Zinc',-3.69,0,4.071,.76,3.78,.054)
    box('Amber',-3.41,0,3.872,.061,3.01,.031)
    box('Zinc',-3.73,0,3.011,.28,6.35,.23)
    box('Tile',-.5,6.7,-4,7,2,25)
    for y in [-3.32,3.32]:
        box('Iron',-3.9,y,4,.12,3.2,7.9)
        for i in range(8):box('Zinc',-3.8,y,.5+i,.12,3,.07)
    # Overhang at peak stops behind trolley, leaving the outer side open.
    box('Fascia',-12,0,8.67,21.2,16.9,.34)
    box('Powder',-12,0,8.96,21.1,16.85,.31)
    for i in range(12):
        x=-21.8+1.53*i
        box('Joint',x,-8.013,4.25,.021,.03,8.48)
        box('Joint',x,8.013,4.25,.021,.03,8.48)
    for x in [-21.5,-4.5]:
        rod('Zinc',(x,-8.15,-10),(x,-8.15,8.5),.067)
    windows(-13,-8.04,5.88,15,2.42,10)
    # Keep the two bands below the wing parapet on the exposed wall only.
    if summit:windows(-11.45,-8.04,1.72,11.9,2.2,8)
    else:windows(-13,-8.04,1.72,15,2.2,10)
    # Side-facing lounge / rental wing with timber fins and a rooftop terrace.
    box('Basalt',-9,13,-depth/2,26,10,depth)
    box('Tile',-9,13,3,26,10,6)
    box('Glaze',4.038,13,3.45,.10,9,3.2)
    for i in range(11):box('Oak',4.16,8.5+.90*i,3.45,.31,.105,3.55)
    box('Fascia',-9,13,6.1,26.9,11,.27)
    box('Powder',-9,13,6.36,26.8,10.9,.29)
    if summit:
        for y in [-7.9,7.9]:rail((-22,y),(-2,y),9.12)
        for x in [-22,-2]:rail((x,-7.9),(x,7.9),9.12)
        box('Tile',-19,3,10.37,4.7,5,2.5)
        windows(-19,.49,10.42,2,2.05,2)
        box('Powder',-19,3,11.74,5,5.3,.26)
        for y in [-4,4]:
            rod('Iron',(-3,y,9.11),(-3,y,10.45),.09)
            for d in [-.1,.1]:rod('Zinc',(-3.32,y+d,10.47),(-2.82,y+d,10.51),.081)
    # Cantilevered docking canopy and lattice soffit. Open on both sides.
    box('Tile',1,0,8.64,4.84,11.22,.4)
    box('Fascia',1,0,8.88,4.88,11.28,.14)
    box('Powder',1,0,9.07,4.89,11.29,.25)
    for y in [-5.47,5.47]:
        box('Iron',-.33,y,8.16,7.33,.13,.5)
        rod('Zinc',(-3.95,y,6.17),(1.64,y,8.09),.093)
        rod('Zinc',(-1.56,y,6.98),(-1.55,y,8.1),.062)
    for x in [-.4,1.4,3.22]:
        box('Iron',x,0,8.298,.113,10.76,.227)
        for y in [-1.4,1.4]:box('Amber',x,y,8.16,.087,1.32,.047)
    # Daylit concourse above the terraced forecourt.
    if summit:windows(-11.45,-8.06,-2.31,11.75,1.98,8)
    else:windows(-13,-8.06,-2.31,14.85,1.98,10)
    for u in [-20.8,-17.9,-8.1,-5.2]:
        box('Joint',u,-8.035,-5.25,.21,.14,9.9)
    for y in [-3.32,3.32]:
        for h in [6.48,6.21]:rod('Iron',(-3.88,y,h),(.01,y,h),.039)
    for z in [-2.8,-6.13]:
        box('Joint',3.385,0,z,.11,3.96,.08)
        for v in [-1.13,0,1.13]:box('Iron',3.36,v,z+.94,.09,.92,1.24)
    for u in [-2.4,0,2.4]:
        box('Joint',u,-2.04,-6.15,.18,.12,12)
    # Entrance set into a stepped retaining terrace below the boarding level.
    z=-10 if summit else -8
    box('Tile',-13,-9.9,z+2.35,8.6,4.1,4.7)
    box('Tile',-13,-12.18,z+3.95,8.7,.73,.68)
    box('Powder',-13,-12.16,z+4.36,8.74,.8,.14)
    box('Fascia',-13,-10,z+4.75,8.85,4.4,.16)
    box('Powder',-13,-10,z+4.95,8.9,4.45,.25)
    windows(-13,-12,z+1.58,7.48,3,6)
    for x in [-13.12,-12.88]:rod('Zinc',(x,-12.24,z+.87),(x,-12.24,z+1.55),.025)
    box('Basalt',-13,-11,z-9,18,6.4,18)
    box('Powder',-13,-11,z-.03,18,6.42,.12)
    for i in range(22):
        box('Basalt',-13,-14.37-.34*i,z-7-.17*i,4.8,.35,14)
        box('Powder',-13,-14.37-.34*i,z+.01-.17*i,4.82,.34,.04)
    # Notice boards, bench and racks with individual skis.
    for x in [-15.61,-10.46]:
        box('Oak',x,-12.205,z+1.47,1.05,.102,1.5)
        box('Porcelain',x,-12.267,z+1.46,.96,.03,1.37)
        box('Glaze',x,-12.29,z+1.85,.83,.023,.43)
        for t in range(5):box('Iron',x,-12.29,z+1.43-.095*t,.63,.02,.013)
    for x in [-16.42,-15.52]:box('Iron',x,-13,z+.235,.06,.34,.44)
    for t in range(4):box('Oak',-16,-12.84-t*.112,z+.46,1.54,.104,.06)
    for t in range(9):
        x=-10.15+.115*t
        box(['Fascia','Iron','Oak'][t%3],x,-12.62,z+.92,.082,.045,1.82)
        box('Porcelain',x,-12.66,z+.69,.063,.082,.23)
    for x in [-15.25,-10.75]:
        for i in range(0,17,4):
            rod('Iron',(x,-14.37-i*.34,z-i*.17),(x,-14.37-i*.34,z+.92-i*.17),.036)
        rod('Chrome',(x,-14.37,z+.92),(x,-19.81,z-1.80),.04)
    for x in [-19,-7]:
        drift(x,z)
        if summit and x==-19:continue
        vent=-4.26 if summit else -2
        box('Tile',x,-8.46,vent,1.45,.87,.87)
        for j in range(8):box('Iron',x,-8.91,vent-.33+.092*j,1.22,.06,.043)
        box('Powder',x,-8.48,vent+.52,1.48,.94,.17)
# Base forecourt on the graded bench. Compact snowy car park and bus stop.
box('Basalt',-13,-24,-12.25,27,8,5)
box('Powder',-13,-24,-9.74,27.2,8.15,.16)
for i in range(5):
    x=-25.4+i*2.3
    box('Joint',x,-23,-9.645,.09,5.2,.018)
for x in [-7,-5.6]:box('Iron',x,-22,-9.42,.064,.4,.46)
box('Oak',-6.3,-22,-9.18,2,.4,.065)
# Separate from the station surfaces so tread and boot masks never
# project onto roofs. Interior station floors and cars use separate origins.
import sys
sys.path.insert(0,str(H))
import tengu_vehicles as vehicles
group='Motor'
vehicles.cars(solid,box,rod,powder)
group='Coach'
vehicles.bus(solid,box,rod,powder)
group='Hub'
vehicles.wheel(rod)
group='Summit'
# Linked wings, following OSM way 260292980. Leave the egress and the
# ski approach clear. Estimated heights and fenestration.
# Recessed, lower enclosed links. Leave both eaves and the door canopy clear.
for cx,span,a,b,top in [(-20.32,1.89,-10.15,-8.,-1.5),(-19.,3.8,18.,19.9,2.1)]:
    cy=(a+b)*.5
    box('Joint',cx,cy,(top-10)*.5,span,b-a,top+10)
    box('Iron',cx,cy,top+.055,span+.18,b-a,.11)
    box('Powder',cx,cy,top+.195,span+.19,b-a,.17)
    for dy in (a+.082,b-.082):
        box('Zinc',cx+span*.5+.018,dy,(top-9)*.5,.048,.075,top+9)
    for h in (top-1.62,top-5.08):
        box('Iron',cx+span*.5+.034,cy,h,.07,b-a-.45,1.93)
        box('Glaze',cx+span*.5+.087,cy,h,.044,b-a-.55,1.83)
        box('Zinc',cx+span*.5+.117,cy,h,.062,.059,1.9)
for x0,x1,y0,y1,height in [(-31.5,-15.5,19.9,31.6,5.2),(-24.7,-18.95,-22.9,-10.15,1.14)]:
    x=(x0+x1)*.5;y=(y0+y1)*.5
    box('Basalt',x,y,-11.2,x1-x0,y1-y0,5.8)
    box('Tile',x,y,(height-8.3)*.5,x1-x0,y1-y0,height+8.3)
    box('Fascia',x,y,height,x1-x0+.77,y1-y0+.79,.29)
    box('Powder',x,y,height+.264,x1-x0+.84,y1-y0+.86,.26)
    for dy in (y0+.5,y1-.4):
        rod('Iron',(x1+.095,dy,height),(x1+.095,dy,-9.7),.061)
    for z in (height-2.1,height-5.55):
        box('Iron',x1+.045,y,z,.09,y1-y0-1.4,2.32)
        box('Glaze',x1+.105,y,z,.048,y1-y0-1.54,2.13)
        for i in range(11):box('Zinc',x1+.14,y0+.73+(y1-y0-1.46)*i/10,z,.083,.073,2.16)
        box('Powder',x1+.16,y,z-1.085,.27,y1-y0-1.36,.091)
        end=min(x1,-22.55) if y0>0 else x1
        windows((x0+end)*.5,y0-.035,z,end-x0-1,2.11,max(3,int((end-x0)/1.52)))
    for dy in (y0+.15,y1-.15):rail((x0+.14,dy),(x1-.14,dy),height+.39)
    rail((x1-.14,y0+.15),(x1-.14,y1-.15),height+.39)
    box('Iron',x,y+3,height+.841,2.44,1.38,.87)
    box('Powder',x,y+3,height+1.312,2.55,1.44,.11)
for (group,key),(vs,fs) in G.items():
    name=group+'_'+key
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges),name
    uv=bm.loops.layers.uv.new('Metre tiles')
    for f in bm.faces:
        ax=max(range(3),key=lambda i:abs(f.normal[i]))
        for loop in f.loops:
            v=loop.vert.co
            loop[uv].uv=(v[(ax+1)%3]*.48,v[(ax+2)%3]*.48)
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    me.materials.append(M[key])
    for face in me.polygons:face.use_smooth=True
    if key=='Snowbank':
        ob.location.x=40 if group=='Summit' else 85
        continue
    me.set_sharp_from_angle(angle=.74)
    bevel=ob.modifiers.new('Edge highlights','BEVEL');bevel.width=.002 if group in ['Car','Truck','DoorPlus','DoorMinus'] else .003;bevel.angle_limit=.78;bevel.segments=1 if group=='Motor' else 2
    if group in ('Motor','Coach','Hub'):ob.modifiers.remove(bevel)
    normal=ob.modifiers.new('Panel normals','WEIGHTED_NORMAL');normal.keep_sharp=True
    # Separate objects in the editable master; remove layout translations for export.
    ob.location.x={'Car':0,'Truck':0,'DoorPlus':0,'DoorMinus':0,'Summit':40,'Base':85,'Motor':85,'Coach':109,'Hub':116}[group]
    if group=='Truck':ob.location.z=6.48
bpy.ops.wm.save_as_mainfile(filepath=str(H/'tengu_master.blend'))
for ob in bpy.context.scene.objects:ob.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(W/'otaru_tengu.glb'),export_apply=True,export_texcoords=False,export_draco_mesh_compression_enable=True,export_draco_position_quantization=14,export_draco_normal_quantization=12)

