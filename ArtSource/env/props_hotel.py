"""Props of Level 3 (Electrical Station) and Level 5 (Terror Hotel).  -- [out=DIR] Name Name"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import proplib; from proplib import *; from props import arc,rrect,FRONT,rframe
pi=math.pi; cos=math.cos; sin=math.sin
PLAIN.update({"Brass":((.62,.42,.14),.32,1),"Velvet":((.24,.02,.03),.9,0),"Linen":((.55,.5,.4),.85,0),"Marble":((.6,.57,.5),.2,0),"EmissiveWarm":((1,.62,.25),.4,0),"EmissiveFire":((1,.32,.06),.5,0),"EmissiveBlue":((.35,.65,1),.4,0),"Portrait":((.2,.16,.12),.4,0),"Soot":((.02,.018,.016),.95,0),"Leaf":((.10,.09,.03),.8,0),"Copper":((.5,.2,.08),.4,1),"Porcelain":((.6,.57,.48),.25,0)})
W="DoorWood"; B="Brass"; K="PaintBlack"; M="DarkMetal"
def leg(p,x,y,h,r,mt=W): p.lathe([(0,0),(r*.7,0),(r*.8,h*.08),(r*.5,h*.2),(r*.62,h*.55),(r*1.1,h*.75),(r*.7,h*.82),(r*1.2,h*.9),(r*1.2,h),(0,h)],(x,y,0),mt,seg=12)
def skirts(p,c,ax,R_,n,h,mt="Porcelain"):
    pr=[(0,0),(R_*.55,0)]
    for i in range(n): z=h*(i+.3)/n; pr+=[(R_*.55,z),(R_,z+h/n*.12),(R_*.95,z+h/n*.22),(R_*.55,z+h/n*.5)]
    p.lathe(pr+[(R_*.55,h),(0,h)],c,mt,ax,18)
# ------------------------------------------------ Level 3
def Coil():
    """ceiling mounted discharge coil, origin at the ceiling, hangs down 1 m"""
    p=Part("Coil"); p.box((.9,.9,.04),(0,0,-.02),M,.005)
    for a in range(4): x,y=.36*cos(a*pi/2+pi/4),.36*sin(a*pi/2+pi/4); skirts(p,(x,y,-.30),'Z',.075,3,.27)
    p.cyl(.44,.05,(0,0,-.32),M,'Z',32,.01); p.cyl(.2,.40,(0,0,-.54),"PaintedGreen",'Z',24,.01)
    for i in range(14): p.torus(.215,.012,(0,0,-.37-i*.026),"Copper",'Z',26,6)
    skirts(p,(0,0,-.74),'-Z',.10,2,.12); p.torus(.24,.055,(0,0,-.90),"PipeMetal",'Z',32,12); p.lathe([(0,-.02),(.19,-.02),(.19,.02),(0,.02)],(0,0,-.9),"PipeMetal",seg=24); p.lathe([(.03,0),(.02,-.05),(0,-.09)],(0,0,-.92),"Copper",seg=12)
    for a in(0,2.1,4.2): p.tube([(.3*cos(a),.3*sin(a),-.05),(.42*cos(a),.42*sin(a),-.2),(.34*cos(a+.2),.34*sin(a+.2),-.38),(.21*cos(a+.3),.21*sin(a+.3),-.42)],.016,"BlackRubber",8)
    return p,
def TrapPlate():
    """grounding plate under a coil: 3 x 3 m, flush, with a hazard rim"""
    p=Part("TrapPlate"); s=1.5
    p.box((2.7,2.7,.018),(0,0,.009),"TreadPlate",.004)
    for q in range(4):
        for i in range(12):
            x=-1.375+i*.25; p.box((.25,.12,.02),L(0,0,0)@R(0,0,q*90)@L(x,-1.44,.010),"PaintYellow" if i%2 else K,.001)
    for q in range(4): p.bolt((1.2*cos(q*pi/2+pi/4)*1.414*.75,1.2*sin(q*pi/2+pi/4)*1.414*.75,.02),.03,.012,axis='Z')
    p.torus(.6,.02,(0,0,.02),"Copper",'Z',36,6); p.torus(.95,.014,(0,0,.02),"Copper",'Z',40,6)
    return p,
def TrapLever():
    """wall box with a big knife switch, centre at grip height"""
    p=Part("TrapLever"); p.box((.52,.10,.8),(0,-.05,0),"PaintedGreen",.008); p.box((.44,.012,.72),(0,-.106,0),K,.003)
    for x in(-.11,.11):
        for z in(-.18,.2): skirts(p,(x,-.112,z),'-Y',.042,2,.05); p.box((.03,.05,.05),(x,-.185,z),"Copper",.003)
    p.box((.30,.004,.09),(0,-.1135,.305),"PaintYellow",.001); p.prism([(.006,.030),(-.018,-.008),(-.003,-.006),(-.010,-.034),(.017,.002),(.002,.001)],.002,L(0,-.116,.305)@FRONT,K)
    p.lathe([(.022,0),(.022,.008),(.017,.012)],(0,-.112,-.29),M,'-Y',16); p.lathe([(.017,.006),(.014,.02),(0,.026)],(0,-.112,-.29),"EmissiveBlue",'-Y',16)
    for x in(-.17,.17): p.tube([(x,-.05,.4),(x,-.05,1.0)],.022,"PipeMetal",10)
    l=Part("Lever",(0,-.185,-.18)); H=L(0,-.185,-.18)@R(52,0,0)
    for x in(-.11,.11): l.box((.014,.03,.42),H@L(x,0,.2),"Copper",.002)
    l.box((.27,.03,.04),H@L(0,0,.40),K,.004); l.cyl(.016,.14,H@L(0,0,.48),M,'Z',10); l.cyl(.024,.13,H@L(0,0,.60),"PaintRed",'Z',14,.01)
    return p,l
def Cabinet():
    """row unit of switchgear, 0.9 x 0.5 x 2.1"""
    p=Part("Cabinet"); w,d,h=.9,.5,2.1; g="PaintedGreen"
    p.box((w,d,h-.08),(0,0,.08+(h-.08)/2),g,.008); p.box((w-.04,d-.06,.08),(0,0,.04),K,.002)
    for z,hh in((1.57,.9),(.62,.94)): p.box((w-.06,.016,hh-.03),(0,-d/2-.006,z),g,.006); p.box((.03,.03,.16),(w/2-.09,-d/2-.024,z),M,.004)
    p.box((.42,.01,.26),(-.1,-d/2-.016,1.72),K,.003)
    for i in range(2):
        x=-.2+i*.2; p.lathe([(.075,0),(.075,.014),(.066,.018),(.066,.008)],(x,-d/2-.02,1.73),M,'-Y',20); p.lathe([(.066,.009),(0,.009)],(x,-d/2-.02,1.73),"WhitePlastic",'-Y',20); p.prism([(-.003,-.008),(.003,-.008),(.001,.05),(-.001,.05)],.001,L(x,-d/2-.031,1.72)@FRONT@R(0,0,40-70*i),"PaintRed")
    for i,c in enumerate(("EmissiveRed","EmissiveWarm","EmissiveGreen","EmissiveRed","EmissiveWarm")): x=-.26+i*.08; p.lathe([(.018,0),(.018,.006),(.013,.008)],(x,-d/2-.014,1.48),M,'-Y',12); p.lathe([(.013,.004),(.010,.014),(0,.018)],(x,-d/2-.014,1.48),c,'-Y',12)
    for i in range(4): p.lathe([(.024,0),(.022,.02),(0,.022)],(-.25+i*.12,-d/2-.014,1.34),K,'-Y',14); p.box((.006,.012,.03),(-.25+i*.12,-d/2-.038,1.35),"WhitePlastic",.001)
    for i in range(9): p.box((.5,.012,.012),L(0,-d/2-.016,.30+i*.035)@R(35),K,.001)
    t=[(-.055,-.045),(.055,-.045),(0,.052)]; F=L(.22,-d/2-.0145,.82)@FRONT; p.prism([(x*1.6,y*1.6) for x,y in t],.001,F,K); p.prism([(x*1.36,y*1.36) for x,y in t],.002,F,"PaintYellow"); p.prism([(.009,.042),(-.025,-.010),(-.004,-.008),(-.014,-.045),(.024,.004),(.003,.002)],.003,F,K)
    for x in(-.25,0,.25): p.tube([(x,.05,h),(x,.05,h+.5)],.035,"BlackRubber",10); p.cyl(.05,.03,(x,.05,h+.015),M,'Z',12)
    return p,
def Transformer():
    p=Part("Transformer"); g="PaintedGreen"; p.box((1.5,.9,1.15),(0,0,.72),g,.02); p.box((1.6,1.0,.07),(0,0,1.33),g,.01)
    for s in(-1,1):
        p.box((1.5,.10,.14),(0,s*.32,.07),K,.004)
        for i in range(12): p.box((.035,.17,.95),(-.66+i*.12,s*.53,.72),g,.008)
        p.box((1.4,.03,.05),(0,s*.55,1.1),g,.004); p.box((1.4,.03,.05),(0,s*.55,.34),g,.004)
    for x in(-.45,0,.45): skirts(p,(x,0,1.36),'Z',.10,4,.42); p.cyl(.03,.10,(x,0,1.82),"Copper",'Z',12); p.tube([(x,0,1.85),(x+.02,.03,2.05),(x+.1,.05,2.4)],.02,"BlackRubber",8)
    p.cyl(.13,.7,(.35,-.3,1.62) if 0 else (0,.3,1.60),g,'X',20,.02); p.tube([(.2,.3,1.5),(.2,.3,1.36)],.03,g,8); p.tube([(-.2,.3,1.5),(-.2,.3,1.36)],.03,g,8)
    p.box((.3,.02,.2),(0,-.63,.85),"PaintYellow",.003); p.prism([(.012,.060),(-.036,-.016),(-.006,-.012),(-.020,-.068),(.034,.004),(.004,.002)],.003,L(0,-.642,.85)@FRONT,K)
    return p,
def Siren():
    p=Part("Siren"); p.box((.18,.06,.26),(0,-.03,0),M,.005); p.lathe([(.03,0),(.04,.06),(.07,.12),(.13,.19),(.15,.20),(.145,.19),(.05,.10),(0,.09)],(0,-.05,.05),"PaintRed",'-Y',24); p.cyl(.035,.02,(0,-.07,-.09),"PaintYellow",'-Y',16); p.cyl(.024,.02,(0,-.085,-.09),"PaintRed",'-Y',16)
    return p,
# ------------------------------------------------ Level 5
def HotelKey():
    p=Part("HotelKey"); z=.012
    p.torus(.016,.0035,(0,.05,z),B,'Z',18,8); p.cyl(.0035,.06,(0,.003,z),B,'Y',10,0); p.cyl(.006,.006,(0,.03,z),B,'Y',12)
    for y,l in((-.022,.016),(-.013,.011),(-.004,.014)): p.box((l,.005,.004),(l/2,y,z),B,.0006)
    p.torus(.011,.0015,(.012,.066,z),M,'Z',14,6); p.prism(rrect(.055,.095,.014,4),.007,L(.045,.105,.004)@R(0,0,-35),"PaintRed"); p.text("5",.045,L(.045,.105,.0114)@R(0,0,-35),B)
    p.sharp=50; return p,
def Fireplace():
    p=Part("Fireplace"); m="Marble"; w,h=1.7,1.25
    for s in(-1,1): p.box((.30,.32,h-.1),(s*(w/2-.15),-.16,(h-.1)/2),m,.008); p.box((.34,.36,.12),(s*(w/2-.15),-.17,.06),m,.01); p.box((.20,.02,.7),(s*(w/2-.15),-.33,.62),m,.012); p.lathe([(0,0),(.05,.004),(.055,.02),(.03,.03),(0,.036)],(s*(w/2-.15),-.33,1.03),m,'-Y',16)
    p.box((w-.6,.32,.26),(0,-.16,h-.23),m,.008); p.box((w+.14,.44,.07),(0,-.2,h-.035),m,.012); p.box((w+.04,.38,.05),(0,-.18,h-.095),m,.012); p.prism([(-.16,-.05),(-.10,.05),(0,.075),(.10,.05),(.16,-.05)],.03,L(0,-.32,h-.24)@FRONT,m)
    k="Soot"; p.box((1.1,.02,.9),(0,-.012,.45),k,0); 
    for s in(-1,1): p.box((.02,.3,.9),(s*.54,-.15,.45),k,0)
    p.box((1.12,.62,.05),(0,-.31,.025),m,.006)
    for i in range(7): p.tube([(-.36+i*.12,-.10,.16),(-.36+i*.12,-.30,.16),(-.36+i*.12,-.32,.24)],.010,K,6)
    for s in(-1,1): p.tube([(s*.42,-.1,.16),(s*.42,-.32,.16),(s*.42,-.32,.05)],.014,K,6); p.tube([(s*.42,-.32,.16),(s*.42,-.33,.36)],.013,B,8); p.lathe([(0,0),(.03,.02),(.035,.04),(.02,.065),(0,.075)],(s*.42,-.33,.35),B,seg=14)
    r=random.Random(4)
    for i in range(6): p.cyl(.045,.62-.05*i,L(r.uniform(-.05,.05),-.2+(i%3-1)*.075,.215+(i//3)*.075)@R(0,0,r.uniform(-14,14)),"WoodCrate",'X',9,.006)
    return p,
def Furnace():
    """hotel boiler, 1.7 wide, fire door in front"""
    p=Part("Furnace"); g="RustMetal"; p.cyl(.78,1.5,(0,.1,1.0),g,'-Y',32,.04)
    for y in(-.5,0,.55): p.torus(.785,.028,(0,y+.05,1.0),M,'Y',36,8)
    for i in range(18): a=2*pi*i/18; p.bolt((.70*cos(a),-.655,1.0+.70*sin(a)),.020,.016)
    for s in(-1,1): p.box((.22,1.3,.35),(s*.45,.1,.175),"Brick",.004)
    p.tube([(0,.5,1.7),(0,.5,2.8)],.17,"PipeMetal",18); p.tube([(-.45,-.1,1.6),(-.45,-.1,2.0),(-.45,.2,2.2),(-.45,.2,2.8)],.06,"PipeMetal",12); p.tube([(.45,-.2,1.6),(.45,-.2,2.8)],.05,"Copper",12)
    p.box((.62,.05,.5),(0,-.665,.82),M,.012); p.box((.50,.03,.38),(0,-.68,.82),"Soot",.004)
    p.lathe([(.12,0),(.12,.03),(.105,.034),(.105,.012)],(0,-.65,1.38),B,'-Y',24); p.lathe([(.105,.014),(0,.014)],(0,-.65,1.38),"WhitePlastic",'-Y',24); p.prism([(-.004,-.015),(.004,-.015),(.0015,.08),(-.0015,.08)],.002,L(0,-.67,1.38)@FRONT@R(0,0,-60),"PaintRed")
    d=Part("Door",(-.30,-.70,.82)); d.box((.56,.045,.44),(0,-.72,.82),M,.012)
    for i in range(5): d.box((.34,.02,.022),(0,-.745,.72+i*.05),"EmissiveFire" if 0 else K,.003)
    d.tube([(.2,-.74,.76),(.2,-.80,.78),(.2,-.80,.88),(.2,-.74,.90)],.012,B,8)
    for z in(.68,.96): d.cyl(.02,.07,(-.30,-.71,z),M,'Z',12)
    return p,d
def Bed():
    p=Part("Bed"); w,l=1.15,2.05
    p.box((w,l-.1,.12),(0,0,.28),W,.006); p.cushion((w-.04,l-.12,.22),.05,(0,0,.44),"Linen",6); p.cushion((w+.04,l*.62,.13),.045,(0,-l*.17,.53),"Velvet",6); p.cushion((.62,.38,.15),.06,(0,l/2-.3,.61),"Linen",6,puff=.03)
    for y,h in((l/2,1.15),(-l/2,.68)):
        for s in(-1,1): leg(p,s*(w/2+.02),y,h,.04); p.lathe([(0,0),(.035,.015),(.045,.045),(.025,.08),(0,.09)],(s*(w/2+.02),y,h),B,seg=14)
        p.box((w,.035,h*.52),(0,y,h*.64),W,.006,uv='rot'); p.box((w*.74,.05,h*.32),(0,y,h*.64),W,.016,uv='rot')
    return p,
def Nightstand():
    p=Part("Nightstand"); w,d,h=.46,.38,.6
    p.box((w,d,.03),(0,0,h-.015),W,.006); p.box((w-.05,d-.04,.34),(0,0,h-.2),W,.004)
    for z in(-.12,-.28): p.box((w-.09,.02,.13),(0,-d/2+.012,h+z),W,.005,uv='rot'); p.lathe([(.006,0),(.006,.012),(.014,.02),(0,.028)],(0,-d/2+.004,h+z),B,'-Y',12)
    for x in(-1,1):
        for y in(-1,1): p.cyl(.018,.24,(x*(w/2-.05),y*(d/2-.05),.12),W,'Z',10)
    p.lathe([(0,0),(.075,0),(.075,.012),(.03,.03),(.014,.06),(.022,.12),(.012,.18),(.012,.26)],(0,0,h),B,seg=18); p.lathe([(.075,.42),(.13,.22),(.126,.22),(.072,.415)],(0,0,h),"Linen",seg=20)
    return p,
def Wardrobe():
    p=Part("Wardrobe"); w,d,h=1.2,.56,2.05
    p.box((w,d-.02,h-.2),(0,.01,.1+(h-.2)/2),W,.006); p.box((w+.06,d+.05,.09),(0,0,.05),W,.012); p.box((w+.10,d+.08,.05),(0,0,h-.075),W,.012); p.box((w+.04,d+.03,.06),(0,0,h-.03),W,.014)
    for s in(-1,1):
        p.box((w/2-.05,.022,h-.36),(s*w/4,-d/2-.001,h/2+.01),W,.004)
        for z,hh in((1.42,.62),(.58,.72)): p.box((w/2-.17,.03,hh),(s*w/4,-d/2-.004,z),W,.014)
        p.lathe([(.008,0),(.008,.014),(.018,.024),(0,.034)],(s*.045,-d/2-.01,1.02),B,'-Y',14)
    return p,
def Armchair():
    p=Part("Armchair"); v="Velvet"
    p.cushion((.62,.6,.2),.07,(0,-.04,.40),v,6,puff=.03); p.cushion((.80,.74,.18),.05,(0,0,.24),v,5); p.cushion((.78,.2,.78),.08,(0,.32,.66),v,6,M=R(-10))
    for s in(-1,1): p.cushion((.18,.72,.36),.075,(s*.36,0,.45),v,6); p.lathe([(0,0),(.05,.0),(.055,.012),(0,.016)],(s*.36,-.362,.54),W,'-Y',16)
    for x in(-1,1):
        for y in(-1,1): p.lathe([(0,0),(.016,0),(.03,.08),(.034,.15),(0,.15)],(x*.33,y*.3,0),W,seg=10)
    return p,
def Reception():
    p=Part("Reception"); w,d,h=3.6,.75,1.12
    p.box((w,d-.12,h-.06),(0,.02,(h-.06)/2),W,.006); p.box((w+.12,d+.04,.05),(0,0,h-.025),"Marble",.012); p.box((w+.05,d,.10),(0,0,.05),W,.012); p.box((w+.03,d-.05,.03),(0,0,h-.10),B,.006)
    for i in range(5): x=-1.44+i*.72; p.box((.60,.03,.70),(x,-d/2+.075,.56),W,.012,uv='rot'); p.box((.46,.04,.56),(x,-d/2+.072,.56),W,.018,uv='rot')
    p.lathe([(0,0),(.05,0),(.05,.01),(.045,.014),(.045,.02),(.04,.045),(.02,.06),(0,.064)],(.5,-.12,h),B,seg=20); p.cyl(.006,.02,(.5,-.12,h+.07),B,'Z',8)
    p.box((.42,.30,.04),L(-.4,-.05,h+.02)@R(0,0,8),"PaintRed",.004); p.box((.40,.28,.03),L(-.4,-.05,h+.05)@R(0,0,8),"Linen",.003)
    # pigeonholes for the keys on the wall behind
    p.box((2.4,.04,1.0),(0,1.28,1.55),W,.004)
    for i in range(13): p.box((.025,.18,1.0),(-1.2+i*.2,1.18,1.55),W,.003)
    for i in range(6): p.box((2.42,.18,.025),(0,1.18,1.05+i*.2),W,.003)
    for i,j in((1,2),(4,0),(5,3),(7,1),(8,4),(10,2),(2,4)): p.cyl(.004,.09,(-1.1+i*.2,1.09,1.17+j*.2),B,'Z',8); p.box((.04,.01,.06),(-1.1+i*.2,1.09,1.10+j*.2),"PaintRed",.004)
    return p,
def Chandelier():
    p=Part("Chandelier"); p.cyl(.10,.04,(0,0,-.02),B,'Z',20,.008); p.tube([(0,0,-.03),(0,0,-.55)],.012,B,8); p.lathe([(0,0),(.03,-.02),(.08,-.10),(.05,-.18),(.09,-.26),(.12,-.32),(.05,-.40),(.02,-.46),(0,-.48)],(0,0,-.5),B,seg=20)
    for i in range(8):
        a=2*pi*i/8; c,s=cos(a),sin(a); pts=[(r*c,r*s,z) for r,z in((.08,-.78),(.22,-.90),(.40,-.88),(.52,-.76),(.55,-.66))]; p.tube(pts,.012,B,8); X=(.55*c,.55*s,-.66); p.lathe([(0,0),(.05,.01),(.055,.02),(.016,.024),(.016,.03)],X,B,seg=14); p.cyl(.013,.10,(X[0],X[1],-.58),"Linen",'Z',10); p.lathe([(0,0),(.012,.012),(.010,.03),(0,.055)],(X[0],X[1],-.53),"EmissiveWarm",seg=10)
        q=[(r*cos(a+pi/8),r*sin(a+pi/8),z) for r,z in((.10,-.60),(.26,-.74),(.42,-.74),(.51,-.66))]; p.tube(q,.004,"Glass",5)
        for r,z in((.26,-.78),(.42,-.78),(.51,-.72)): p.lathe([(0,0),(.014,.03),(.006,.05),(0,.055)],(r*cos(a+pi/8),r*sin(a+pi/8),z-.02),"Glass",seg=6)
    return p,
def Sconce():
    p=Part("Sconce"); p.lathe([(0,0),(.055,0),(.06,.012),(.02,.03),(0,.03)],(0,0,0),B,'-Y',18); p.tube([(0,-.02,0),(0,-.10,-.03),(0,-.13,.02),(0,-.13,.05)],.009,B,8); p.lathe([(0,0),(.035,.008),(.04,.02),(.012,.024)],(0,-.13,.05),B,seg=14); p.lathe([(.05,0),(.075,.06),(.05,.15),(.046,.15),(.07,.06),(.046,0)],(0,-.13,.075),"EmissiveWarm",seg=18)
    return p,
def Painting():
    p=Part("Painting"); w,h=.86,1.1
    p.box((w-.1,.02,h-.1),(0,-.015,0),K,0); p.add([(-w/2+.06,-.027,-h/2+.06),(w/2-.06,-.027,-h/2+.06),(w/2-.06,-.027,h/2-.06),(-w/2+.06,-.027,h/2-.06)],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],"Portrait")
    for t,dp,b in((.09,.05,.02),(.045,.066,.012)): 
        for s in(-1,1): p.box((w,dp,t),(0,-dp/2,s*(h/2-t/2)),B if b>.015 else W,b*.5); p.box((t,dp,h-2*t),(s*(w/2-t/2),-dp/2,0),B if b>.015 else W,b*.5)
    return p,
def Plant():
    p=Part("Plant"); p.lathe([(0,0),(.15,0),(.17,.03),(.20,.30),(.22,.32),(.22,.36),(.19,.36),(.18,.32),(0,.31)],(0,0,0),B,seg=22); r=random.Random(3)
    for i in range(15):
        a=r.uniform(0,6.28); l=r.uniform(.5,1.1); o=r.uniform(.25,.55); pts=[(0,0,.3)]+[(cos(a)*o*t,sin(a)*o*t,.3+l*(1.5*t-1.0*t*t*(1+o))) for t in(.2,.4,.6,.8,1.)]
        for k in range(5): q0,q1=V(pts[k]),V(pts[k+1]); n=V((-sin(a),cos(a),0)); w0,w1=[.045*sin(pi*(t*.86+.12)) for t in(k/5,(k+1)/5)]; vs=[q0-n*w0,q0+n*w0,q1+n*w1,q1-n*w1]; p.add(vs+vs,[[0,1,2,3],[7,6,5,4]],[[(0,0),(1,0),(1,1),(0,1)]]*2,"Leaf")
    return p,
def Piano():
    p=Part("Piano"); w=1.5; o=[(-w/2,0),(w/2,0),(w/2,.75),(.62,1.05),(.25,1.25),(.05,1.6),(-.12,1.9),(-.42,2.0),(-.68,1.88),(-w/2,1.55)]
    p.prism([(x,y) for x,y in o],.30,L(0,-.6,.68),K); p.prism([(x*1.02,y*1.01) for x,y in o],.02,L(0,-.6,.98)@R(0,28,0)@L(.0,0,0) if 0 else L(0,-.6,.985),K); p.box((w,.34,.10),(0,-.74,.70),K,.01)
    for i in range(36): p.box((.0365,.15,.02),(-.66+i*.0377,-.80,.762),"Linen",.0015)
    for i in range(36):
        if i%7 in(0,1,3,4,5): p.box((.018,.09,.016),(-.641+i*.0377,-.765,.776),K,.002)
    for s in(-1,1): p.box((.06,.34,.18),(s*(w/2-.03),-.74,.76),K,.012); leg(p,s*.62,-.5,.68,.06,K)
    leg(p,-.35,1.1,.68,.06,K); p.box((.62,.02,.22),L(0,-.50,1.10)@R(-18),K,.004); p.box((.8,.34,.07),(0,-1.25,.48),"Velvet",.02)
    for x in(-.34,.34):
        for y in(-1.38,-1.12): p.cyl(.022,.45,(x,y,.225),K,'Z',10)
    p.tube([(-.1,-.62,.10),(-.1,-.5,.62)],.012,B,8); p.tube([(.1,-.62,.10),(.1,-.5,.62)],.012,B,8); p.box((.3,.05,.06),(0,-.62,.10),K,.01)
    return p,
ALL2="Coil TrapPlate TrapLever Cabinet Transformer Siren HotelKey Fireplace Furnace Bed Nightstand Wardrobe Armchair Reception Chandelier Sconce Painting Plant Piano".split()
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]; o=[x[4:] for x in a if x.startswith("out=")]; a=[x for x in a if not x.startswith("out=")] or ALL2
    if o: proplib.OUTP=o[0]; os.makedirs(o[0],exist_ok=True)
    pv="preview" in a; a=[x for x in a if x!="preview"] or ALL2; roots=[]; X=0
    for n in a:
        if not pv: clear()
        ps=globals()[n](); root=ps[0].build(); [q.build(root) for q in ps[1:]]; export(root,n)
        if pv: roots.append(root)
    if pv:      # contact sheet: everything in a grid
        sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.35,.38,1)
        cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=60; sun=bpy.data.objects.new("s",bpy.data.lights.new("s",'SUN')); sun.data.energy=3; sun.rotation_euler=(.8,-.2,-.5); sc.collection.objects.link(sun); sc.render.resolution_x=sc.render.resolution_y=420
        for r in roots:
            obs=[r]+list(r.children_recursive)
            for q in bpy.data.objects:
                if q.type=='MESH': q.hide_render=q not in obs
            bpy.context.view_layer.update(); c=[q.matrix_world@V(v) for q in obs for v in q.bound_box]; lo=V([min(v[i] for v in c) for i in range(3)]); hi=V([max(v[i] for v in c) for i in range(3)]); m=(lo+hi)/2; s=(hi-lo).length
            cam.location=m+V((.55,-1,.38)).normalized()*s*1.75; cam.data.clip_start=.001; cam.rotation_euler=(m-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),"previews","p_"+r.name+".png"); bpy.ops.render.render(write_still=True)
