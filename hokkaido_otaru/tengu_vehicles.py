"""Metre-scale forecourt vehicles. +s forward, +u transverse."""
from math import sin,cos,pi
def rings(solid,point,k,profile):
    rows=[]
    for h,w,lo,hi,r in profile:
        row=[]
        for i,(x,y) in enumerate([(w-r,hi-r),(-w+r,hi-r),(-w+r,lo+r),(w-r,lo+r)]):
            for j in range(5):
                a=(i+j/4)*pi/2
                row.append(point(x+r*cos(a),y+r*sin(a),h))
        rows.append(row)
    solid(k,rows)

def cars(solid,box,rod,powder):
    for j,(x,k) in enumerate(zip([-24.25,-21.95,-17.35],['Porcelain','Iron','Enamel'])):
        front=(-1,1,1)[j];length=(1.04,1.075,.908)[j];H=(1.49,1.73,1.42)[j]
        def point(u,s,h):return (x+u,-23+front*s*length,-9.656+h)
        def block(k,u,s,h,w,l,d):box(k,*point(u,s,h),w,l*length,d)
        def beam(k,a,b,r,n=8):rod(k,point(*a),point(*b),r,n)
        def profile(k,rows):rings(solid,point,k,rows)
        back=(-1.21,-1.73,-1.45)[j]
        profile(k,[(.28,.812,-2.01,2.02,.17),(.44,.875,-2.07,2.09,.19),
                   (.726,.872,-2.07,2.03,.18),(.812,.852,-2.,1.897,.21),
                   (.921,.806,-1.91,1.09,.143),(.948,.794,-1.87,1.05,.14)])
        profile('Glaze',[(.934,.795,-1.85,1.06,.138),(H-.093,.687,back,.362,.144)])
        profile(k,[(H-.11,.699,back-.014,.377,.147),(H-.033,.663,back+.052,.301,.156),
                   (H,.588,back+.129,.212,.166)])
        powder(*point(.03,(back+.32)*.5,H-.009),.61,(.31-back)*.51,.08,j+13)
        block('Gasket',0,2.067,.55,.79,.093,.218)
        for q in range(4):block('Zinc',0,2.118,.476+q*.047,.76,.016,.012)
        for side in (-1,1):
            block('Porcelain',0,2.119*side,.492,.36,.037,.16)
            for i in range(4):block('Iron',-.102+.07*i,2.14*side,.478,.034,.008,.054)
            block('Gasket',0,2.048*side,.36,1.3,.072,.057)
            beam(k,(side*.746,1.009,.929),(side*.641,.309,H-.066),.046)
            beam(k,(side*.757,-1.816,.943),(side*.648,back+.036,H-.103),.074)
            beam('Gasket',(side*.789,-.301,.942),(side*.692,-.38,H-.09),.052)
            beam('Zinc',(side*.796,-1.683,.94),(side*.796,.936,.94),.013)
            beam('Gasket',(side*.61,1.063,.955),(side*.087,.952,1.026),.013)
            for d in (-1.278,-.131):block('Chrome',side*.856,d,.83,.045,.169,.038)
            beam('Iron',(side*.81,.69,.976),(side*.926,.66,1.021),.032)
            block(k,side*.93,.655,1.047,.145,.18,.101)
            block('Chrome',side*.93,.565,1.047,.133,.018,.089)
            for dy in (-1.301,1.289):
                for mat,lo,hi,r in [('Gasket',.742,.90,.321),('Zinc',.9,.921,.212),('Iron',.922,.925,.184)]:
                    beam(mat,(side*lo,dy,.322),(side*hi,dy,.322),r,20)
                for i in range(5):
                    a=i*2*pi/5
                    beam('Chrome',(side*.935,dy,.322),(side*.936,dy+.148*cos(a),.322+.162*sin(a)),.025,5)
            block('Iron',side*.554,2.008,.70,.402,.10,.128)
            block('Porcelain',side*.551,2.067,.706,.332,.027,.083)
            block('Amber',side*.741,2.06,.70,.049,.043,.091)
            block('Enamel',side*.606,-2.055,.675,.378,.076,.121)
            block('Porcelain',side*.629,-2.10,.651,.206,.02,.033)
            if j==1:beam('Iron',(side*.59,-1.454,H+.036),(side*.59,.17,H+.036),.027)
        if j==1:
            for s in [-1.164,.04]:block('Zinc',0,s,H+.072,1.38,.09,.051)
            profile('Iron',[(H+.08,.368,-1.58,.55,.25),(H+.213,.405,-1.57,.56,.28),(H+.35,.312,-1.415,.17,.24)])
            powder(*point(0,-.62,H+.342),.287,.63,.042,99)

def bus(solid,box,rod,powder):
    # Head along +X. Local +Y is the Japanese passenger side.
    def p(u,s,h):return s,u,h
    def block(k,u,s,h,w,l,d):box(k,*p(u,s,h),l,w,d)
    def pole(k,a,b,r,n=10):rod(k,p(*a),p(*b),r,n)
    def band(k,h,h1,w=1.227,l=5.235):
        # A hollow body with two walk-through apertures below the header.
        mid=(h+h1)/2
        for d in [-1,1]:block(k,0,d*(l-.046),mid,2*w-.056,.092,h1-h)
        block(k,-w+.045,0,mid,.09,2*l-.086,h1-h)
        spans=[(-l+.041,-.401),(.841,3.708),(4.946,l-.04)]
        for a,b in spans if h<2.64 else [(-l+.04,l-.04)]:
            block(k,w-.045,(a+b)/2,mid,.09,b-a,h1-h)
    band('Porcelain',.29,2.953)
    band('Iron',.28,.39,1.238,5.256)
    band('Zinc',.84,.969,1.235,5.243)
    band('Enamel',1.022,1.205,1.236,5.244)
    band('Gasket',1.39,2.634,1.233,5.246)
    block('Gasket',0,0,.305,2.41,10.41,.07)
    block('Gasket',1.188,0,2.763,.087,10.33,.263)
    for dy in [.22,4.327]:
        for k in (-1,1):
            pole('Amber',(.97,dy+k*.563,.392),(.97,dy+k*.563,2.57),.016)
        block('Zinc',1.24,dy,.322,.162,1.182,.03)
        block('Warning',1.212,dy,.341,.069,1.17,.012)
    band('Enamel',2.763,2.811,1.232,5.238)
    rings(solid,p,'Porcelain',[(2.933,1.23,-5.24,5.24,.19),(3.046,1.154,-5.159,5.169,.216)])
    rings(solid,p,'Porcelain',[(3.04,.862,-.96,1.854,.176),(3.31,.782,-.85,1.73,.165)])
    powder(*p(0,.45,3.31),1.25,.738,.032,30)
    powder(*p(0,-3.24,3.048),1.72,1.02,.083,14)
    for side in (-1,1):
        # Alternating openings and narrow polished sliding sashes.
        for i in range(9):
            s=-4.52+i*1.12
            if side>0 and (abs(s-.22)<1.15 or abs(s-4.327)<1.15):continue
            block('Glaze',side*1.238,s,2.021,.026,1.054,1.093)
            block('Iron',side*1.255,s,2.31,.025,1.068,.039)
        for key,s0,w in [('Porcelain',-.91,1.54),('Zinc',-1.41,.35),('Enamel',-.691,.82)]:
            if side>0:s0-=1.38
            u=side*(1.239 if key=='Porcelain' else 1.252)
            solid(key,[[p(u+i*.006,s+j*w*.5,h) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]] for s,h in [(s0+.96,.34),(s0,1.248)]])
        block('Gasket',side*.979,5.216,.701,.374,.147,.338)
        for z in [.624,.782]:block('Porcelain',side*.934,5.30,z,.177,.034,.095)
        block('Amber',side*1.085,5.294,.709,.082,.046,.196)
        block('Enamel',side*1.068,-5.238,.661,.131,.064,.471)
        pole('Iron',(side*1.163,4.93,2.67),(side*1.415,5.48,2.62),.029)
        pole('Chrome',(side*1.415,5.48,2.62),(side*1.431,5.54,2.18),.021)
        block('Iron',side*1.43,5.54,2.12,.173,.125,.331)
        pole('Gasket',(side*.686,5.276,1.389),(side*.047,5.282,1.961),.021)
        pole('Gasket',(side*.041,5.282,1.54),(side*.041,5.282,2.47),.013)
        block('Glaze',0,side*5.24,2.015,2.193,.057,1.128)
        block('Iron',0,side*5.24,2.778,2.086,.058,.286)
        block('Iron',0,side*5.262,.444,2.24,.052,.129)
        block('Gasket',0,side*5.296,.51,.442,.033,.21)
    for j in range(7):block('Iron',-1.242,-4.31,.52+j*.043,.039,1.18,.021)

    for s,length in [(1.123,.485),(3.182,.924)]:
        block('Glaze',1.24,s,2.025,.027,length,1.085)
    for y in [-.69,.67]:
        for s in [-4.59,-3.62,-2.72,-1.86,1.67,2.59]:
            block('Iron',y,s,.77,.49,.424,.12)
            block('Glaze',y,s-.231,1.031,.472,.102,.578)
def wheel(rod):
    # Unit model points out of the +Z side after Y-up glTF conversion.
    for mat,lo,hi,r in [('Gasket',-.105,.12,.505),('Chrome',.119,.137,.315),('Zinc',.137,.153,.268),('Iron',.152,.168,.081)]:
        rod(mat,(0,-lo,0),(0,-hi,0),r,28)
    for j in range(8):
        a=pi*j/4;s=.203*cos(a);h=.203*sin(a)
        rod('Iron',(s,-.152,h),(s,-.165,h),.022,8)
