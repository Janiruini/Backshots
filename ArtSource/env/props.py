import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proplib import *
pi=math.pi; cos=math.cos; sin=math.sin
def arc(c,r,a0,a1,n,pl='XZ'):
    o=[]
    for i in range(n+1):
        a=math.radians(a0+(a1-a0)*i/n); u,v=r*cos(a),r*sin(a); o.append({'XZ':(c[0]+u,c[1],c[2]+v),'YZ':(c[0],c[1]+u,c[2]+v),'XY':(c[0]+u,c[1]+v,c[2])}[pl])
    return o
def rrect(w,h,r,n=3):
    o=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); o.append((cx+r*cos(t),cy+r*sin(t)))
    return o
FRONT=R(90,0,0)           # local xy plane -> wall plane, +z -> -Y
def rframe(p,w,h,r,t,d,M,mt):  # rounded frame ring built from 4 boxes
    for s in(-1,1): p.box((w,d,t),V(M)+V((0,0,s*(h-t)/2)),mt,.002); p.box((t,d,h-2*t),V(M)+V((s*(w-t)/2,0,0)),mt,.002)
# ---------- items
def AlmondWater():
    p=Part("AlmondWater"); g="Glass"
    p.lathe([(0,.004),(.022,.001),(.031,.0),(.0345,.004),(.0350,.012),(.0335,.020),(.0350,.028),(.0350,.044),(.0340,.048),(.0340,.128),(.0350,.132),(.0350,.142),(.0325,.152),(.024,.168),(.0150,.178),(.0128,.184),(.0128,.196)],(0,0,0),g,seg=24)
    p.lathe([(0,.0060),(.0305,.0060),(.0322,.014),(.0310,.020),(.0322,.028),(.0322,.142),(.0302,.150),(0,.150)],(0,0,0),"WhitePlastic",seg=20)
    p.lathe([(.0346,.050),(.0346,.126)],(0,0,0),"Label",seg=24,uvfit=True,ph=pi)
    p.lathe([(.0165,.186),(.0170,.188),(.0170,.1905),(.0140,.1905)],(0,0,0),g,seg=20)
    pr=[(.0140,.192),(.0155,.1925)]; 
    p.lathe([(.0135,.1915),(.0152,.1915),(.0155,.193),(.0155,.2165),(.0143,.2195),(0,.2200)],(0,0,0),"PaintBlack",seg=24)
    for i in range(12): a=2*pi*i/12; p.box((.0016,.0016,.020),L(.0155*cos(a),.0155*sin(a),.2045)@R(0,0,math.degrees(a)),"PaintBlack",0)
    return p,
def Battery():
    p=Part("Battery")
    for x in(-.0172,.0172):
        p.lathe([(0,.0004),(.011,.0004),(.0118,.0014),(.0150,.0014),(.0164,.0022)],(x,0,0),"DarkMetal",seg=20)
        p.lathe([(.0164,.0018),(.0170,.0026),(.0170,.0400)],(x,0,0),"PaintBlack",seg=20)
        p.lathe([(.0170,.0400),(.0170,.0560),(.0162,.0575),(.0145,.0575)],(x,0,0),"PaintYellow",seg=20)
        p.lathe([(.0145,.0573),(.0060,.0575),(.0056,.0580),(.0052,.0608),(.0046,.0613),(0,.0613)],(x,0,0),"DarkMetal",seg=20)
    # printed card sleeve around both
    o=[]; r=.0176
    for cx,a0 in((.0172,-90),(-.0172,90)):
        for i in range(9): a=math.radians(a0+180*i/8); o.append((cx+r*cos(a),r*sin(a)))
    n=len(o); vs=[(x,y,z) for z in(.012,.034) for x,y in o]; fs=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]; p.add(vs,fs,[[(vs[k][0],vs[k][2]) for k in f] for f in fs],"WhitePlastic")
    for s in(-1,1): p.prism([(-.0012,-.005),(.0012,-.005),(.0012,.005),(-.0012,.005)],.0004,L(s*.0172,-.0176,.023)@FRONT,"PaintRed")
    p.prism([(-.005,-.0012),(.005,-.0012),(.005,.0012),(-.005,.0012)],.0005,L(.0172,-.0176,.023)@FRONT,"PaintRed")
    return p,
def Medkit():
    p=Part("Medkit"); w,h,d=.32,.22,.11
    for s in(-1,1):
        p.prism(rrect(w,h,.028,4),d/2-.006,L(0,s*.002 if s>0 else -.002-(d/2-.006)+0,h/2)@R(90,0,0)@L(0,0,-(d/2-.006) if s>0 else 0) if 0 else L(0,(s*.002 if s<0 else .002+d/2-.006),h/2)@FRONT,"WhitePlastic")
        p.prism(rrect(w-.016,h-.016,.022,4),.005,L(0,(-.002-(d/2-.006) if s<0 else d/2+.001),h/2)@FRONT,"WhitePlastic")
    p.prism(rrect(w-.004,h-.004,.026,4),.006,L(0,.003,h/2)@FRONT,"PaintBlack")
    p.prism(rrect(.13,.13,.012,3),.0015,L(0,-d/2-.001,h/2)@FRONT,"PaintedGreen")
    a,b=.017,.05; cr=[(a,-b),(a,-a),(b,-a),(b,a),(a,a),(a,b),(-a,b),(-a,a),(-b,a),(-b,-a),(-a,-a),(-a,-b)]
    p.prism(cr,.0015,L(0,-d/2-.0025,h/2)@FRONT,"WhitePlastic")
    p.tube([(-.055,0,h-.002),(-.055,0,h+.018),(-.044,0,h+.029),(.044,0,h+.029),(.055,0,h+.018),(.055,0,h-.002)],.0075,"PaintBlack",8)
    for s in(-1,1):
        p.box((.032,.020,.026),(s*.105,0,h-.002),"DarkMetal",.002); p.box((.026,.006,.030),(s*.105,-.011,h-.012),"DarkMetal",.0015)
        p.box((.05,.018,.012),(s*.1,0,.004),"PaintBlack",.002)
    return p,
def Glowstick():
    p=Part("Glowstick")
    p.lathe([(0,.012),(.0058,.0125),(.0062,.016),(.0062,.136),(.0045,.1405),(0,.142)],(0,0,0),"EmissiveGreen",seg=14)
    p.lathe([(.0076,.010),(.0078,.014),(.0078,.137),(.0060,.144),(.0025,.1475),(0,.148)],(0,0,0),"Glass",seg=14)
    p.lathe([(0,0),(.0080,0),(.0088,.001),(.0088,.015),(.0082,.0165),(.0074,.0165)],(0,0,0),"WhitePlastic",seg=14)
    p.torus(.0052,.0014,(0,0,.1520),"WhitePlastic",'Y',14,6)
    return p,
def Fuse():
    p=Part("Fuse")
    p.lathe([(.0175,.034),(.0185,.035),(.0185,.115),(.0175,.116)],(0,0,0),"WhitePlastic",seg=20)
    p.lathe([(.0188,.062),(.0188,.088)],(0,0,0),"PaintRed",seg=20); p.lathe([(.0188,.091),(.0188,.093)],(0,0,0),"PaintBlack",seg=20)
    for M in(L(0,0,0),L(0,0,.15)@R(180,0,0)):
        p.lathe([(0,.018),(.0180,.018),(.0202,.020),(.0202,.028),(.0194,.0285),(.0194,.0300),(.0202,.0305),(.0202,.0375),(.0186,.0385)],M,"DarkMetal",seg=20,M=Mx.Identity(4))
        p.box((.017,.004,.021),M@L(0,0,.0105),"DarkMetal",.001)
        p.cyl(.0032,.0046,M@L(0,0,.007),"PaintBlack",'Y',10,0)
    return p,
def Flashlight():
    p=Part("Flashlight"); r=.0215; z=.0290; k="BlackRubber"
    body=[(0,.138),(.017,.138),(.0195,.134),(.0195,.118),(.0170,.116),(.0170,.110)]
    y=.108
    while y>-.030: body+=[(.0186,y),(.0186,y-.0045),(.0172,y-.0055),(.0172,y-.0085)]; y-=.0135
    body+=[(.0190,-.036),(.0190,-.066),(.0205,-.070),(.0270,-.092),(.0290,-.096),(.0290,-.104)]
    M=L(0,0,z)@R(-90,0,0)      # local z -> +Y
    p.lathe(body[::-1],M,k,seg=18,M=Mx.Identity(4))
    p.lathe([(.0252,-.133),(.0265,-.142),(.0280,-.142),(.0290,-.140),(.0290,-.104),(.0275,-.104)],M,"DarkMetal",seg=22,M=Mx.Identity(4))
    p.lathe([(0,-.112),(.006,-.1125),(.0060,-.1150),(.0250,-.1330)],M,"EmissiveWhite",seg=22,M=Mx.Identity(4))
    p.lathe([(0,-.1385),(.0262,-.1375)],M,"Glass",seg=22,M=Mx.Identity(4))
    p.box((.012,.026,.005),(0,-.050,z+.0195),"PaintBlack",.0015); p.box((.007,.012,.004),(0,-.052,z+.0225),"PaintRed",.001)
    p.box((.004,.05,.0045),(0,.02,z+.0195),"DarkMetal",.001)
    p.torus(.010,.0018,(0,.142,z),"DarkMetal",'X',12,6)
    return p,
# ---------- lamps
def LampPanel():
    p=Part("LampPanel"); w,l=.6,1.2; f=.028; e="WhitePlastic"
    for s in(-1,1):
        p.box((f,l,.014),(s*(w-f)/2,0,-.003),e,.0025); p.box((w-2*f,f,.014),(0,s*(l-f)/2,-.003),e,.0025)
    p.box((w-2*f+.004,.016,.008),(0,0,-.003),e,.002)
    n=26; W=w-2*f
    for (y0,y1) in((-(l/2-f),-.007),(.007,l/2-f)):
        vs=[];
        for i in range(2*n+1): x=-W/2+W*i/(2*n); z=-.0005-(.0042 if i%2 else 0); vs+=[(x,y0,z),(x,y1,z)]
        fs=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(2*n)]; p.add(vs,fs,[[(vs[k][0],vs[k][1]) for k in q] for q in fs],"EmissiveWhite")
    vs=[(-w/2+.01,-l/2+.01,.0),(w/2-.01,-l/2+.01,.0),(w/2-.01,l/2-.01,.0),(-w/2+.01,l/2-.01,.0)]; vs+=[(x*.86,y*.93,.085) for x,y,z in vs]
    fs=[[4,5,6,7]]+[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]; p.add(vs,fs,[[(vs[k][0]+vs[k][2],vs[k][1]+vs[k][2]) for k in f_] for f_ in fs],"DarkMetal")
    p.sharp=25; return p,
def LampTube():
    p=Part("LampTube"); l=1.3; h=-.42
    for s in(-1,1):
        p.cyl(.03,.012,(s*.45,0,-.006),"DarkMetal",seg=14)
        n=9
        for i in range(n):
            zc=-.022-i*(.33/(n-1)); q=[(.0085*cos(a),.0,.022*sin(a)) for a in[2*pi*k/6 for k in range(6)]]; T_=L(s*.45,0,zc)@R(0,0,90*(i%2)); p.tube([T_@V(c) for c in q],.0024,"DarkMetal",5,closed=True)
        p.tube([(s*.45,0,-.372),(s*.45,0,h+.03)],.004,"DarkMetal",6)
    prof=[(-.105,-.035),(-.103,-.038),(-.045,-.006),(.045,-.006),(.103,-.038),(.105,-.035),(.05,.0),(.045,.045),(-.045,.045),(-.05,.0)]
    p.prism(prof,l,L(-l/2,0,h)@R(90,0,90),"PaintedGreen")
    for s in(-1,1):
        p.prism([(-.107,-.042),(-.040,-.012),(.040,-.012),(.107,-.042),(.107,-.034),(.053,.002),(.048,.048),(-.048,.048),(-.053,.002),(-.107,-.034)],.012,L(s*(l/2)-.006,0,h)@R(90,0,90),"DarkMetal")
        for y in(-.043,.043): p.box((.026,.026,.052),(s*(l/2-.05),y,h-.030),"WhitePlastic",.003); p.lathe([(.0133,-.018),(.0133,.018)],(s*(l/2-.072),y,h-.040),"DarkMetal",'X',10)
    for y in(-.043,.043): p.lathe([(.0128,-(l/2-.062)),(.0128,l/2-.062)],(0,y,h-.040),"EmissiveWhite",'X',12)
    p.box((.12,.05,.004),(0,0,h-.008),"DarkMetal",.001)
    return p,
def CageLamp():
    p=Part("CageLamp"); M=FRONT
    p.lathe([(.088,0),(.092,.004),(.092,.020),(.086,.026),(.074,.028),(.074,.050),(.070,.054),(.058,.054)],(0,0,0),"PaintedGreen",seg=24,M=M)
    p.lathe([(.060,.050),(.060,.115),(.055,.140),(.040,.160),(.018,.170),(0,.172)],(0,0,0),"Glass",seg=20,M=M)
    p.lathe([(.058,.052),(0,.052)],(0,0,0),"DarkMetal",seg=20,M=M)
    p.lathe([(.016,.053),(.017,.070),(.018,.075),(.030,.096),(.033,.112),(.029,.128),(.016,.139),(0,.142)],(0,0,0),"EmissiveWhite",seg=16,M=M)
    p.torus(.068,.0040,(0,-.060,0),"DarkMetal",'-Y',24,6); p.torus(.0665,.0032,(0,-.112,0),"DarkMetal",'-Y',24,6)
    for i in range(3):
        a=pi*i/3+pi/6; q=[(.068,.056),(.0675,.115),(.0625,.146),(.045,.170),(.018,.181),(-.018,.181),(-.045,.170),(-.0625,.146),(-.0675,.115),(-.068,.056)]
        p.tube([(r*cos(a),-y,r*sin(a)) for r,y in q],.0034,"DarkMetal",6)
    for i in range(4): a=pi/4+i*pi/2; p.bolt((.080*cos(a),-.028,.080*sin(a)),.006,.006)
    p.cyl(.019,.03,(0,-.020,.098),"DarkMetal",'Z',12); p.tube([(0,-.020,.11),(0,-.020,.26)],.0125,"DarkMetal",10); p.box((.05,.016,.012),(0,-.008,.235),"DarkMetal",.002)
    return p,
# ---------- wall electrics
def FuseBox():
    p=Part("FuseBox"); w,h,d=.6,.9,.18; g="PaintedGreen"
    p.box((w,.006,h),(0,-.003,0),g,.001)
    for s in(-1,1): p.box((.012,d-.006,h),(s*(w-.012)/2,-(d+.006)/2,0),g,.002); p.box((w-.024,d-.006,.012),(0,-(d+.006)/2,s*(h-.012)/2),g,.002)
    for s in(-1,1): p.box((.022,.004,h-.03),(s*(w/2-.02),-d+.008,0),g,.001); p.box((w-.06,.004,.022),(0,-d+.008,s*(h/2-.02)),g,.001)
    p.box((w-.07,.006,h-.07),(0,-.050,0),"DarkMetal",.002)
    # three fuse slots
    for i,x in enumerate((-.15,0,.15)):
        zc=.17; p.box((.085,.022,.25),(x,-.064,zc),"PaintBlack",.004)
        for s in(-1,1):
            z=zc+s*.073
            p.box((.050,.012,.022),(x,-.080,z),"DarkMetal",.002)
            for q in(-1,1): p.box((.0035,.030,.020),L(x+q*.0205,-.096,z)@R(0,0,q*8),"DarkMetal",.001)
            p.bolt((x,-.077,zc+s*.108),.007,.005)
        p.box((.05,.002,.012),(x,-.0758,zc),"WhitePlastic",.0004)
        p.lathe([(.013,.0),(.013,.006),(.0095,.008),(.0095,.006)],(x,-.053,.345),"DarkMetal",'-Y',14)
        p.lathe([(.0095,.004),(.0088,.012),(.005,.016),(0,.017)],(x,-.053,.345),"EmissiveRed" if i<2 else "EmissiveGreen",'-Y',14)
    # breaker row
    p.box((.46,.022,.105),(0,-.064,-.09),"PaintBlack",.003)
    for i in range(8):
        x=-.189+i*.054; p.box((.048,.022,.086),(x,-.084,-.09),"WhitePlastic",.0025); p.box((.014,.018,.020),L(x,-.099,-.09+(.010 if i not in(2,5) else -.010))@R(20 if i not in(2,5) else -20),"PaintBlack",.002)
    # terminal block, cables
    p.box((.40,.03,.035),(0,-.068,-.245),"WhitePlastic",.003)
    for i in range(8):
        x=-.168+i*.048; p.bolt((x,-.085,-.245),.007,.004); m=("PaintRed","PaintBlack","PaintYellow","PaintBlack")[i%4]
        p.tube([(x,-.075,-.262),(x,-.080,-.29),(x*.8,-.078,-.33),(x*.55,-.075,-.375),(x*.5,-.075,-.425)],.0052,m,6)
        p.tube([(x*1.12,-.075,-.142),(x*1.1,-.082,-.18),(x,-.078,-.228)],.0045,m,6)
    for x,r in((-.15,.024),(.05,.018),(.16,.018)):
        p.cyl(r+.010,.022,(x,-.09,h/2+.011),"DarkMetal",'Z',8,.002); p.tube([(x,-.09,h/2+.02),(x,-.09,h/2+.26)],r,"PipeMetal",12); p.box((r*2+.05,.02,.02),(x,-.01,h/2+.19),"DarkMetal",.002); p.box((r*2+.012,.08,.02),(x,-.055,h/2+.19),"DarkMetal",.002)
    for s in(-1,1): p.cyl(.007,.09,(-w/2-.002,-d+.002,s*.30),"DarkMetal",'Z',10)
    # lever housing right side
    p.box((.026,.09,.15),(w/2+.011,-.09,-.05),"DarkMetal",.004); p.box((.004,.03,.03),(w/2+.026,-.09,.035),"PaintYellow",.001)
    lv=Part("Lever",(w/2+.026,-.09,-.05)); x=w/2
    lv.cyl(.026,.024,(x+.036,-.09,-.05),"DarkMetal",'X',16); lv.box((.012,.024,.15),(x+.050,-.09,.02),"DarkMetal",.003); lv.cyl(.0165,.085,(x+.050,-.09,.128),"PaintRed",'Z',14,.006); lv.bolt((x+.050,-.09,-.05),.010,.02,axis='X')
    # door, authored open: 115 deg around the left hinge
    dr=Part("Door",(-w/2,-d,0)); H=L(-w/2,-d,0)@R(0,0,-115)
    B=lambda s,c,m,b=.002,rr=None: dr.box(s,H@L(*c)@(rr or Mx.Identity(4)),m,b)
    B((w-.004,.004,h-.004),(w/2,-.012,0),g)
    for s in(-1,1): B((.004,.016,h-.004),(w/2+s*(w/2-.004),-.006,0),g,.001); B((w-.012,.016,.004),(w/2,-.006,s*(h/2-.004)),g,.001)
    for z in(-.2,.2): B((w-.08,.006,.03),(w/2,-.007,z),g,.002)
    B((.026,.022,.10),(w-.035,-.022,0),"DarkMetal",.003); B((.014,.018,.07),(w-.035,-.036,0),"PaintBlack",.003)
    t=[(-.055,-.045),(.055,-.045),(0,.052)]; F=H@L(w/2,-.0141,.20)@FRONT
    dr.prism([(x*1.12,y*1.12) for x,y in t],.0008,F,"PaintBlack"); dr.prism([(x*.94,y*.94) for x,y in t],.0014,F,"PaintYellow")
    dr.prism([(.006,.030),(-.018,-.008),(-.003,-.006),(-.010,-.034),(.017,.002),(.002,.001)],.0020,F,"PaintBlack")
    B((.18,.002,.24),(w/2,-.0085,-.02),"WhitePlastic",.0004)
    return p,dr,lv
def Outlet():
    p=Part("Outlet"); e="WhitePlastic"
    def plate(o,y0,y1,rc):
        n=len(o); I=[(rc*cos(math.atan2(y,x)),rc*sin(math.atan2(y,x))) for x,y in o]
        vs=[(x,-y0,z) for x,z in o]+[(x,-y1,z) for x,z in o]+[(x,-y1,z) for x,z in I]; fs=[]
        for i in range(n): k=(i+1)%n; fs+=[[i,k,n+k,n+i],[n+i,n+k,2*n+k,2*n+i]]
        p.add(vs,fs,[[(vs[q][0],vs[q][2]) for q in f] for f in fs],e)
    sq=lambda w,r_:[q for q in rrect(w,w,r_,4)]
    def dense(o):
        out=[]
        for i,q in enumerate(o):
            k=o[(i+1)%len(o)]; d=math.hypot(q[0]-k[0],q[1]-k[1]); m=max(1,int(d/.012)); out+=[(q[0]+(k[0]-q[0])*j/m,q[1]+(k[1]-q[1])*j/m) for j in range(m)]
        return out
    plate(dense(sq(.082,.008)),0,.008,.030); plate(dense(sq(.076,.007)),.008,.0105,.0255)
    p.lathe([(.0262,.0104),(.0245,.0125),(.0218,.0125),(.0205,.0110),(.0200,.0030),(0,.0030)],(0,0,0),e,'-Y',26)
    for s in(-1,1): p.cyl(.0027,.0015,(s*.0095,-.0032,0),"PaintBlack",'-Y',10,0); p.box((.006,.006,.0032),(0,-.0075,s*.0188),"DarkMetal",.0005)
    p.lathe([(.0045,.003),(.0042,.0045),(0,.0045)],(0,0,0),"DarkMetal",'-Y',12); p.sharp=30
    return p,
def Keypad():
    p=Part("Keypad"); w,h=.105,.175
    p.prism(rrect(w,h,.010,3),.004,FRONT.copy(),"DarkMetal"); p.prism(rrect(w-.008,h-.008,.009,3),.026,L(0,-.004,0)@FRONT,"PaintBlack"); p.prism(rrect(w-.014,h-.014,.007,3),.002,L(0,-.030,0)@FRONT,"DarkMetal")
    p.box((.076,.003,.030),(0,-.0325,.058),"PaintBlack",.001); p.box((.056,.002,.018),(-.006,-.0340,.058),"EmissiveGreen",.0006)
    p.lathe([(.003,0),(.003,.0015),(0,.003)],(.031,-.0338,.058),"EmissiveRed",'-Y',10)
    keys="123456789*0#"
    for i,c in enumerate(keys):
        x=(i%3-1)*.026; z=.020-(i//3)*.0245
        p.box((.0205,.007,.0185),(x,-.0345,z),"WhitePlastic",.0018); p.text(c,.0135,L(x,-.03815,z-(.002 if c=='*' else 0))@FRONT,"PaintBlack")
    for sx in(-1,1):
        for sz in(-1,1): p.bolt((sx*.042,-.0325,sz*.077),.003,.002)
    p.tube([(0,-.014,h/2-.004),(0,-.014,h/2+.10)],.007,"DarkMetal",8)
    return p,
def Gauge():
    p=Part("Gauge"); 
    p.lathe([(0,.0),(.022,.0),(.022,.010),(.0125,.012),(.0125,.040)],(0,0,0),"DarkMetal",'-Y',14)
    p.lathe([(.0,.034),(.066,.034),(.074,.038),(.074,.066),(.078,.068),(.078,.076),(.074,.080),(.068,.080),(.0665,.066),(.0665,.052)],(0,0,0),"DarkMetal",'-Y',30)
    p.lathe([(.067,.052),(0,.052)],(0,0,0),"WhitePlastic",'-Y',30); p.lathe([(.068,.0735),(0,.0745)],(0,0,0),"Glass",'-Y',24)
    for i in range(28):
        a=math.radians(225-270*i/27); mj=i%3==0; r0=.050 if mj else .054; T_=L(0,-.0522,0)@FRONT@R(0,0,math.degrees(a)); w=.0011 if mj else .0006
        p.prism([(r0,-w),(.060,-w),(.060,w),(r0,w)],.0004,T_,"PaintBlack")
    n=8; a0,a1=-45,15
    P_=[(.0635*cos(math.radians(a0+(a1-a0)*i/n)),.0635*sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]+[(.0605*cos(math.radians(a1-(a1-a0)*i/n)),.0605*sin(math.radians(a1-(a1-a0)*i/n))) for i in range(n+1)]
    p.prism(P_,.0004,L(0,-.0522,0)@FRONT,"PaintRed")
    q=Part("Needle",(0,-.0585,0)); T_=L(0,-.0575,0)@FRONT
    q.prism([(-.0026,-.018),(.0026,-.018),(.0013,.046),(0,.052),(-.0013,.046)],.0012,T_,"PaintRed"); q.lathe([(.0055,0),(.0055,.004),(.004,.0052),(0,.0052)],(0,-.0565,0),"PaintBlack",'-Y',14)
    return p,q
# ---------- crates, storage
def Crate():
    p=Part("Crate"); S=.9; t=.022; W="WoodCrate"; H=S-t-.0
    n=4; pw=(H-.03)/n
    for s in(-1,1):
        for i in range(n):
            z=.03+pw*(i+.5)
            p.box((S-2*t,t,pw-.006),(0,s*(S/2-t*1.5),z),W,.0025,uv='plank'); p.box((t,S-4*t,pw-.006),(s*(S/2-t*1.5),0,z),W,.0025,uv='plank')
        for x in(-1,1): p.box((.085,t,H),(x*(S/2-.0425),s*(S/2-t/2),H/2),W,.003,uv='plank'); p.box((t,.085-t,H),(s*(S/2-t/2),x*(S/2-.0425-t/2),H/2),W,.003,uv='plank')
        for z in(.0425,H-.0425):
            p.box((S-.172,t,.085),(0,s*(S/2-t/2),z),W,.003,uv='plank'); p.box((t,S-.172,.085),(s*(S/2-t/2),0,z),W,.003,uv='plank')
        ln=math.hypot(S-.17,H-.17)-.045; an=math.degrees(math.atan2(H-.17,S-.17))
        p.box((ln,t*.9,.075),L(0,s*(S/2-t*.55),H/2)@R(0,-an*s,0),W,.003,uv='plank'); p.box((ln,t*.9,.075),L(s*(S/2-t*.55),0,H/2)@R(0,0,90)@R(0,-an*s,0),W,.003,uv='plank')
    for i in range(4): p.box((S-3*t,(S-3*t)/4-.004,.018),(0,-(S-3*t)/2+(S-3*t)/4*(i+.5),.022),W,0,uv='plank')
    q=Part("Lid",(0,S/2,H))
    for i in range(5): q.box((S,S/5-.005,t),(0,-S/2+S/5*(i+.5),H+t/2),W,.0025,uv='plank')
    for x in(-.32,.32): q.box((.075,S-.10,.02),(x,0,H-.010),W,.002,uv='plank')
    return p,q
def Pallet():
    p=Part("Pallet"); W="WoodCrate"
    for i in range(7): p.box((.8,.12 if i in(0,3,6) else .098,.022),(0,-.54+i*.18,.133),W,.002,uv='plank')
    for x in(-.35,0,.35):
        for y in(-.53,0,.53): p.box((.10,.14,.078),(x,y,.061),W,.003,uv='plank')
        p.box((.10,1.2,.022),(x,0,.111),W,.002,uv='plank'); p.box((.10,1.2,.022),(x,0,.011),W,.002,uv='plank')
    return p,
def MetalShelf():
    p=Part("MetalShelf"); w,d,h=1.2,.5,2.0; a=.04; t=.003
    for sx in(-1,1):
        for sy in(-1,1):
            M=L(sx*w/2,sy*d/2,0)@Mx.Diagonal((-sx,-sy,1,1)); p.prism([(0,0),(a,0),(a,t),(t,t),(t,a),(0,a)] ,h,M,"PaintedGreen"); p.box((.055,.055,.006),(sx*(w/2-.02),sy*(d/2-.02),.003),"PaintBlack",.001)
            for z in[.1+.1*k for k in range(19)]: p.prism([(-.004,-.012),(.004,-.012),(.004,.012),(-.004,.012)],None,L(sx*(w/2-.022),sy*(d/2+.0008),z)@(FRONT if sy<0 else R(-90,0,0)),"PaintBlack")
    for z in(.14,.74,1.34,1.94):
        p.box((w-.01,d-.01,.004),(0,0,z),"DarkMetal",.001)
        for s in(-1,1): p.box((w-.01,.004,.045),(0,s*(d/2-.006),z-.0205),"DarkMetal",.001); p.box((.004,d-.02,.045),(s*(w/2-.006),0,z-.0205),"DarkMetal",.001)
        p.box((w-.03,.05,.012),(0,0,z-.008),"DarkMetal",.001)
        for sx in(-1,1):
            for q in(-.012,.012): p.bolt((sx*(w/2-.022),-d/2-.002,z-.02+q),.006,.005)
    ln=math.hypot(w-.04,1.1); an=math.degrees(math.atan2(1.1,w-.04))
    for s in(-1,1): p.box((ln,.003,.025),L(0,d/2-.002+s*.002+.003,1.02)@R(0,s*an,0),"DarkMetal",.0005)
    for sx in(-1,1):
        l2=math.hypot(d-.04,.55); a2=math.degrees(math.atan2(.55,d-.04)); p.box((.003,l2,.022),L(sx*(w/2+.002),0,.44)@R(a2,0,0),"DarkMetal",.0005); p.box((.003,l2,.022),L(sx*(w/2+.002),0,1.62)@R(-a2,0,0),"DarkMetal",.0005)
    return p,
def Barrel():
    p=Part("Barrel"); r=.286; h=.88; pr=[(0,.018),(r-.012,.018),(r-.010,.004),(r-.004,0),(r+.004,.003),(r+.004,.014),(r-.001,.022)]
    for z in(.29,.59): pr+=[(r-.001,z-.028),(r+.004,z-.018),(r+.011,z-.006),(r+.011,z+.006),(r+.004,z+.018),(r-.001,z+.028)]
    for z in(.10,.15,.73,.78): pass
    pr+=[(r-.001,h-.022),(r+.004,h-.014),(r+.004,h-.003),(r-.004,h),(r-.010,h-.004),(r-.012,h-.020),(r-.05,h-.020),(r-.06,h-.015),(0,h-.015)]
    p.lathe(pr,(0,0,0),"PaintedGreen",seg=28)
    for x,y,q in((.17,.05,.032),(-.16,-.09,.020)): p.cyl(q+.008,.008,(x,y,h-.012),"DarkMetal",seg=16); p.cyl(q,.014,(x,y,h-.007),"DarkMetal",seg=8,b=.002); p.box((q*1.1,.006,.008),(x,y,h+.002),"DarkMetal",.001)
    return p,
def CardboardBox():
    p=Part("CardboardBox"); w,d,h=.5,.38,.34; c="Cardboard"
    p.box((w,d,h),(0,0,h/2),c,.0035,uv=None)
    for s in(-1,1): p.box((w-.002,d/2-.0015,.004),L(0,s*(d/4+.0005),h+.0025)@R(s*-.9,0,0),c,.001)
    p.box((w+.002,.05,.0012),(0,0,h+.0055),"PaintYellow",.0003)
    for s in(-1,1): p.box((.0012,.05,.075),(s*(w/2+.0004),0,h-.032),"PaintYellow",.0003)
    for s in(-1,1): p.prism([(.044*x,.013*y) for x,y in[(cos(2*pi*i/14),sin(2*pi*i/14)) for i in range(14)]],.0008,L(s*(w/2),0,h*.62)@R(90,0,90*s),"PaintBlack")
    p.prism(rrect(.11,.075,.003,1),.0006,L(-.13,-d/2,.20)@FRONT,"WhitePlastic")
    for i,l in enumerate((.085,.07,.08,.04)): p.prism([(0,0),(l,0),(l,.004),(0,.004)],.0009,L(-.177,-d/2,.222-i*.012)@FRONT,"PaintBlack")
    T=lambda x:L(x,-d/2,.225)@FRONT; 
    for x in(.13,.17): p.prism([(-.004,-.03),(.004,-.03),(.004,.008),(.013,.008),(0,.028),(-.013,.008),(-.004,.008)],.0006,T(x),"PaintBlack")
    p.prism([(-.036,-.036),(.036,-.036),(.036,-.032),(-.036,-.032)],.0006,T(.15),"PaintBlack")
    return p,
def Toolbox():
    p=Part("Toolbox"); w,d,h=.44,.20,.13
    p.box((w,d,h),(0,0,h/2+.004),"PaintRed",.006)
    p.prism([(-d/2-.003,0),(d/2+.003,0),(d/2+.003,.026),(.055,.068),(-.055,.068),(-d/2-.003,.026)],w+.006,L(-w/2-.003,0,h+.006)@R(90,0,90),"PaintRed")
    p.box((w+.002,d+.002,.005),(0,0,h+.0045),"PaintBlack",.001)
    z=h+.074
    for s in(-1,1): p.box((.016,.03,.03),(s*.085,0,z+.008),"DarkMetal",.002)
    p.tube([(-.085,0,z+.012),(-.085,0,z+.028),(-.070,0,z+.040),(.070,0,z+.040),(.085,0,z+.028),(.085,0,z+.012)],.006,"DarkMetal",8); p.cyl(.0125,.11,(0,0,z+.040),"BlackRubber",'X',12,.003)
    for s in(-1,1):
        p.box((.042,.006,.03),(s*.13,-d/2-.004,h+.022),"DarkMetal",.0015); p.box((.034,.009,.042),(s*.13,-d/2-.005,h-.012),"DarkMetal",.002); p.cyl(.004,.044,(s*.13,-d/2-.010,h+.007),"DarkMetal",'X',8)
        for q in(-1,1): p.box((.04,.03,.008),(s*(w/2-.04),q*(d/2-.03),.003),"BlackRubber",.001); p.box((.03,.006,.10),(s*(w/2-.012),q*(d/2+.001),h/2+.004),"DarkMetal",.001)
        for x in(-1,1): p.cyl(.004,.05,(x*.13,d/2+.005,h+.006),"DarkMetal",'X',8) if s>0 else None
    p.box((.12,.003,.035),(0,-d/2-.001,.065),"DarkMetal",.001)
    return p,
def Trolley():
    p=Part("Trolley"); w,l,z=.6,.9,.20
    p.box((w,l,.022),(0,0,z),"WoodCrate",.004,uv='rot')
    for s in(-1,1): p.box((.024,l+.024,.036),(s*(w/2+.010),0,z),"DarkMetal",.003); p.box((w,.024,.036),(0,s*(l/2+.006),z),"DarkMetal",.003); p.box((.04,l-.1,.03),(s*.2,0,z-.026),"DarkMetal",.002)
    y=l/2-.02
    pts=[(-.25,y,z),(-.25,y+.03,.80)]+arc((-.19,y+.034,.86),.06,180,90,4)+arc((.19,y+.034,.86),.06,90,0,4)+[(.25,y+.03,.80),(.25,y,z)]
    p.tube(pts,.0145,"PaintBlack",10); p.tube([(-.25,y+.018,.52),(.25,y+.018,.52)],.010,"PaintBlack",8); p.cyl(.0185,.26,(0,y+.034,.92),"BlackRubber",'X',12,.003)
    for sx in(-1,1):
        for sy in(-1,1):
            x,yy=sx*.2,sy*.34; p.box((.085,.10,.006),(x,yy,z-.044),"DarkMetal",.001); p.cyl(.022,.016,(x,yy,z-.054),"DarkMetal",seg=12); o=-sy*.02 if sy>0 else .0
            for q in(-1,1): p.prism([(-.028,.0),(.028,.0),(.014+o,-.092),(-.014+o,-.092)],.003,L(x+q*.022-.0015,yy,z-.058)@R(90,0,90),"DarkMetal")
            p.lathe([(0,-.016),(.030,-.016),(.036,-.012),(.056,-.016),(.0625,-.010),(.0625,.010),(.056,.016),(.036,.012),(.030,.016),(0,.016)],(x,yy+o,.0625),"BlackRubber",'X',14); p.cyl(.007,.056,(x,yy+o,.0625),"DarkMetal",'X',8)
    return p,
# ---------- furniture
def OfficeChair():
    p=Part("OfficeChair"); k="PaintBlack"
    for i in range(5):
        a=2*pi*i/5+pi/2; c,s=cos(a),sin(a)
        p.tube([(.03*c,.03*s,.105),(.16*c,.16*s,.098),(.29*c,.29*s,.072)],.02,k,8,rf=[.025,.020,.014])
        ex=L(.295*c,.295*s,0)@R(0,0,math.degrees(a)+35)
        p.cyl(.006,.05,ex@L(0,0,.066),"DarkMetal",seg=6)
        for q in(-1,1): p.cyl(.026,.017,ex@L(-.012,q*.013,.026),"BlackRubber",'Y',12,.004)
        p.box((.05,.012,.024),ex@L(-.004,0,.044),k,.004)
    p.lathe([(0,.07),(.034,.07),(.038,.075),(.038,.118),(.030,.125),(.027,.13),(.027,.26),(.021,.262),(.021,.27),(.0145,.272),(.0145,.40)],(0,0,0),"DarkMetal",seg=14)
    p.box((.20,.24,.028),(0,.01,.405),"DarkMetal",.006); p.tube([(.09,-.02,.405),(.25,-.03,.402)],.005,"DarkMetal",6); p.box((.05,.022,.008),(.262,-.03,.402),k,.003)
    p.box((.44,.42,.018),(0,-.01,.43),k,.007); p.cushion((.49,.47,.085),.036,(0,-.01,.477),"BlackRubber",7,puff=.012)
    p.box((.07,.012,.36),L(0,.262,.555)@R(-6,0,0),"DarkMetal",.003); p.box((.07,.13,.012),(0,.19,.398),"DarkMetal",.003)
    M=R(-9,0,0); p.cushion((.43,.07,.46),.032,(0,.262,.82),"BlackRubber",7,M=M); p.box((.38,.014,.40),L(0,.298,.815)@M,k,.006)
    for s in(-1,1):
        p.tube([(s*.18,.02,.418),(s*.275,.02,.425),(s*.285,.025,.46),(s*.285,.03,.66)],.0125,k,8); p.cushion((.062,.26,.032),.014,(s*.285,.0,.672),"BlackRubber",5)
    p.sharp=45; return p,
def OfficeDesk():
    p=Part("OfficeDesk"); w,d,h=1.4,.7,.74; W="DoorWood"
    p.box((w,d,.028),(0,0,h-.014),W,.003,uv='rot'); 
    p.box((w-.04,.018,.40),(0,d/2-.06,h-.23),W,.002,uv='rot')
    for y in(-1,1): p.box((.045,.045,h-.028),(-w/2+.045,y*(d/2-.05),(h-.028)/2),"DarkMetal",.003)
    p.box((.03,d-.14,.045),(-w/2+.045,0,.10),"DarkMetal",.003); p.box((w-.5,.04,.03),(-.2,-d/2+.06,h-.043),"DarkMetal",.002)
    x=w/2-.235; W2=.43; H=h-.03
    for s in(-1,1): p.box((.018,d-.06,H-.03),(x+s*(W2/2-.009),0,H/2+.015),W,.002)
    p.box((W2-.036,.018,H-.03),(x,d/2-.04,H/2+.015),W,.002); p.box((W2-.036,d-.07,.018),(x,0,.04),W,.002); p.box((W2-.04,d-.12,.03),(x,0,.015),"PaintBlack",.002)
    p.box((W2-.04,.004,H-.06),(x,-d/2+.052,H/2+.012),"PaintBlack",0)
    zs=[(.055,.29),(.35,.165),(.52,.18)]
    for z,hh in zs:
        p.box((W2-.004,.020,hh),(x,-d/2+.032,z+hh/2),W,.003,uv='rot'); zc=z+hh-.05
        p.tube([(x-.06,-d/2+.024,zc),(x-.06,-d/2-.002,zc),(x-.052,-d/2-.008,zc),(x+.052,-d/2-.008,zc),(x+.06,-d/2-.002,zc),(x+.06,-d/2+.024,zc)],.005,"DarkMetal",8)
    p.lathe([(.010,0),(.010,.003),(.0085,.004),(0,.004)],(x+.15,-d/2+.022,.66),"DarkMetal",'-Y',12)
    p.lathe([(.032,0),(.032,.003),(.026,.004),(.024,.001),(0,.001)],(-.35,.24,h),"PaintBlack",'Z',16)
    return p,
def FoldingChair():
    p=Part("FoldingChair"); k="DarkMetal"; r=.0105; b="PaintBlack"
    # rear-top/front-bottom U frame and rear leg frame
    for s in(-1,1): p.box((.026,.034,.018),(s*.205,-.225,.009),"BlackRubber",.003); p.box((.026,.034,.018),(s*.185,.245,.009),"BlackRubber",.003)
    top=[(-.205,-.225,.010),(-.205,.115,.52),(-.205,.185,.76)]+[(-.190,.192,.800),(-.160,.195,.815),(.160,.195,.815),(.190,.192,.800)]+[(.205,.185,.76),(.205,.115,.52),(.205,-.225,.010)]
    p.tube(top,r,b,8); p.tube([(-.185,.245,.010),(-.185,-.10,.415),(.185,-.10,.415),(.185,.245,.010)],r,b,8)
    p.tube([(-.205,-.165,.10),(.205,-.165,.10)],.007,b,6); p.tube([(-.185,.17,.098),(.185,.17,.098)],.007,b,6)
    p.cushion((.37,.36,.030),.013,(0,-.045,.442),"PaintBlack",6)
    # curved back rest
    n=8; prof=[]; 
    for i in range(n+1): x=-.2+.4*i/n; prof.append((x,.030*(1-(x/.2)**2)))
    poly=[(x,y) for x,y in prof]+[(x,y+.012) for x,y in prof[::-1]]
    p.prism(poly,.19,L(0,.150,.585)@R(-15,0,0),"PaintBlack")
    for s in(-1,1): p.box((.004,.22,.022),(s*.196,-.05,.428),k,.001); p.cyl(.008,.012,(s*.205,.045,.428),k,'X',8); p.cyl(.008,.012,(s*.205,-.13,.428),k,'X',8)
    p.sharp=40; return p,
# ---------- machines
def Generator():
    p=Part("Generator"); k="PaintBlack"; g="PaintYellow"; m="DarkMetal"
    for y in(-.33,.33):
        p.box((1.6,.07,.09),(0,y,.045),k,.006)
        p.tube([(-.76,y,.09),(-.76,y,.80),(-.71,y,.88),(.71,y,.88),(.76,y,.80),(.76,y,.09)],.020,g,8)
    for x in(-.68,0,.68): p.box((.09,.62,.05),(x,0,.075),k,.004)
    for x in(-.71,.71): p.tube([(x,-.33,.88),(x,.33,.88)],.018,g,8)
    for x in(-.76,.76): p.tube([(x,-.33,.45),(x,.33,.45)],.016,g,8)
    # engine block
    p.box((.46,.36,.30),(-.30,0,.27),m,.012); p.box((.40,.28,.20),(-.30,0,.50),"PaintedGreen",.014)
    for i in range(6): p.box((.42,.34,.008),(-.30,0,.420+i*.034),m,.0015)
    p.box((.34,.20,.05),(-.30,0,.635),m,.012)
    for x in(-.40,-.30,-.20): p.bolt((x,0,.664),.012,.014,axis='Z')
    p.cyl(.165,.07,(-.565,0,.31),k,'-X',28,.012); p.lathe([(.150,.036),(.140,.040),(.03,.044),(0,.044)],(-.565,0,.31),m,'-X',24)
    for i in range(8): a=2*pi*i/8; p.box((.004,.075,.012),L(-.609,.085*cos(a),.31+.085*sin(a))@R(math.degrees(a),0,0),k,0)
    # alternator
    p.lathe([(0,-.24),(.13,-.24),(.155,-.215),(.155,-.11),(.165,-.10),(.165,.10),(.155,.11),(.155,.215),(.13,.24),(0,.24)],(.22,0,.31),"PaintedGreen",'X',26)
    for i in range(8): a=2*pi*i/8; p.box((.18,.012,.010),L(.22,.168*cos(a),.31+.168*sin(a))@R(math.degrees(a)-90,0,0),"PaintedGreen",.002)
    for x in(.08,.36): p.box((.07,.30,.09),(x,0,.135),k,.006)
    p.box((.10,.16,.09),(.22,0,.50),m,.006)
    # tank
    p.cushion((.92,.40,.17),.045,(-.16,0,.775),"PaintRed",5); p.lathe([(.035,0),(.035,.012),(.043,.014),(.043,.032),(.036,.036),(0,.036)],(-.40,0,.855),k,'Z',16)
    # exhaust + muffler
    p.tube([(-.30,.14,.58),(-.30,.24,.58),(-.22,.265,.58),(-.05,.265,.58)],.018,"RustMetal",10); p.cyl(.062,.32,(.10,.265,.58),"RustMetal",'X',16,.016); p.tube([(.24,.265,.58),(.34,.265,.58),(.37,.27,.61),(.37,.27,.96)],.018,"RustMetal",10)
    # air filter
    p.cyl(.075,.10,(-.42,-.225,.50),k,'-Y',18,.012); p.lathe([(.016,.05),(.016,.06),(0,.062)],(-.42,-.225,.50),m,'-Y',8)
    # control panel, facing -Y
    px=.47; p.box((.44,.16,.42),(px,-.23,.61),m,.008); Y=-.311
    p.box((.40,.006,.38),(px,Y-.002,.61),k,.003)
    for i,x in enumerate((px-.12,px,)):
        p.lathe([(.046,0),(.046,.014),(.041,.016),(.040,.006)],(x,Y-.005,.725),m,'-Y',20); p.lathe([(.041,.007),(0,.007)],(x,Y-.005,.725),"WhitePlastic",'-Y',20)
        for q in range(7): a=math.radians(210-40*q); p.prism([(.028,-.0012),(.036,-.0012),(.036,.0012),(.028,.0012)],.0006,L(x,Y-.012,.725)@FRONT@R(0,0,math.degrees(a)),k)
        p.prism([(-.0016,-.006),(.0016,-.006),(.0006,.032),(-.0006,.032)],.001,L(x,Y-.0128,.725)@FRONT@R(0,0,50-30*i),"PaintRed")
    for x,c in((px+.09,"EmissiveRed"),(px+.14,"EmissiveGreen")): p.lathe([(.013,0),(.013,.006),(.010,.008)],(x,Y-.004,.745),m,'-Y',12); p.lathe([(.010,.004),(.009,.013),(.005,.016),(0,.017)],(x,Y-.004,.745),c,'-Y',12)
    p.lathe([(.024,0),(.024,.012),(.018,.014),(.018,.020),(.030,.024),(.030,.032),(.026,.036),(0,.038)],(px+.115,Y-.004,.675),"PaintRed",'-Y',18)
    for x in(-.12,-.02): p.lathe([(.040,0),(.040,.010),(.034,.014),(.030,.013),(.029,.004),(0,.004)],(px+x,Y-.004,.54),"PaintedGreen" if x<-.1 else k,'-Y',18); [p.cyl(.0035,.003,(px+x+.014*cos(a),Y-.0095,.54+.014*sin(a)),m,'-Y',8,0) for a in(pi/2,pi*7/6,pi*11/6)]
    for i in range(3): p.box((.024,.016,.040),(px+.075+i*.032,Y-.010,.55),"WhitePlastic",.002); p.box((.012,.012,.014),(px+.075+i*.032,Y-.021,.556),k,.002)
    p.box((.36,.002,.016),(px,Y-.006,.455),"PaintYellow",.0005)
    # recoil starter housing + handle, on the engine front
    p.cyl(.105,.05,(-.24,-.205,.27),k,'-Y',24,.012); p.lathe([(.085,.026),(.02,.030),(0,.030)],(-.24,-.205,.27),"PaintRed",'-Y',24); p.cyl(.014,.03,(-.24,-.232,.355),m,'-Y',10)
    h=Part("PullHandle",(-.24,-.25,.355)); h.cyl(.0035,.03,(-.24,-.245,.355),"WhitePlastic",'-Y',6,0); h.cushion((.115,.024,.028),.011,(-.24,-.268,.355),"PaintRed",5)
    return p,h
# ---------- doors
def hazard(p,x0,x1,z0,z1,y,s=1,n=None):
    """yellow/black diagonal strip on plane y (front -Y)"""
    w=x1-x0; n=n or max(1,round((z1-z0)/(w*1.5))); st=(z1-z0)/n
    p.prism([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],.001,L(0,y,0)@FRONT,"PaintBlack")
    for i in range(n):
        z=z0+i*st; k=min(w*.9,st*.5); a,b=(0,k) if s>0 else(k,0); h=st*.5
        P_=[(x0,z+a*.99),(x1,z+b*.99),(x1,min(z+b+h,z1)),(x0,min(z+a+h,z1))]; p.prism(P_,.0016,L(0,y,0)@FRONT,"PaintYellow")
def ElevatorDoor():
    p=Part("ElevatorDoor"); W,H,D=2.6,2.6,.30; j=.20; oh=2.25; m="DarkMetal"; ow=W-2*j
    for s in(-1,1):
        p.box((j,D,H),(s*(W-j)/2,0,H/2),"PaintedGreen",.006); p.box((.05,D+.02,oh),(s*(ow/2+.022),0,oh/2),m,.004)
        hazard(p,s*(W/2-.075)-.055,s*(W/2-.075)+.055,.0,1.2,-D/2-.0005,s)
        for z in(.12,1.35,2.1,2.5):
            for q in(-1,1): p.bolt((s*(W/2-.08)+q*.065,-D/2-.004,z),.010,.010)
    p.box((ow,D,H-oh),(0,0,(H+oh)/2),"PaintedGreen",.006); p.box((ow,D+.02,.05),(0,0,oh+.022),m,.004)
    p.box((ow,D,.02),(0,0,.010),m,.002)
    for y in(-.05,.05): p.box((ow,.012,.004),(0,y,.021),"PaintBlack",.0005)
    p.box((.46,.03,.15),(0,-D/2-.015,oh+.185),m,.005); p.box((.40,.006,.10),(0,-D/2-.031,oh+.185),"PaintBlack",.002)
    for i,x in enumerate((-.12,0,.12)): p.prism([(-.028,-.022),(.028,-.022),(0,.028)] if i!=1 else rrect(.044,.044,.006,2),.002,L(x,-D/2-.034,oh+.185)@FRONT@(R(0,0,180) if i==2 else Mx.Identity(4)),"EmissiveRed" if i==1 else "EmissiveGreen")
    # call station on the right jamb
    x=W/2-.10; p.box((.09,.03,.20),(x,-D/2-.015,1.38+.12),m,.004)
    for z,c in((1.54,"EmissiveGreen"),(1.46,"PaintRed")): p.lathe([(.019,0),(.019,.006),(.015,.007),(.015,.011),(.012,.013),(0,.013)],(x,-D/2-.029,z),c,'-Y',14)
    out=[p]
    for s,n in((-1,"DoorL"),(1,"DoorR")):
        q=Part(n,(s*ow/4,0,.022)); w=ow/2-.003; h=oh-.026; cx=s*(ow/4+.0008); z0=.022
        q.box((w,.040,h),(cx,0,z0+h/2),"PipeMetal",.004)
        for f in(-1,1):
            for z in(.10,.62,1.14,1.66,2.14): q.box((w-.10,.016,.05),(cx-s*-.02,f*.027,z0+z),"PipeMetal",.005)
            for x_ in(-1,0,1): q.box((.045,.014,h-.14),(cx+s*.02+x_*(w/2-.10),f*.026,z0+h/2),"PipeMetal",.005)
        e=s*.0025; a,b=(e-.075,e-.004) if s<0 else(e+.004,e+.075); hazard(q,a,b,.03,oh-.012,-.0205,-s)
        q.box((.012,.05,h),(s*.007,0,z0+h/2),"BlackRubber",.003)
        q.box((.03,.02,.26),(s*.17,-.045,1.05),m,.004); q.box((.05,.028,.03),(s*.17,-.034,1.17),m,.003); q.box((.05,.028,.03),(s*.17,-.034,.93),m,.003)
        out.append(q)
    return tuple(out)
def SteelDoor():
    p=Part("SteelDoor"); W,H,D=1.1,2.2,.14; f=.055; m="DarkMetal"
    for s in(-1,1): p.box((f,D,H),(s*(W-f)/2,0,H/2),m,.004); p.box((.018,.05,H-f),(s*(W/2-f-.009),.035,(H-f)/2),m,.002)
    p.box((W-2*f,D,f),(0,0,H-f/2),m,.004); p.box((W-2*f,.05,.018),(0,.035,H-f-.009),m,.002); p.box((W-2*f,D,.012),(0,0,.006),m,.003)
    hx=-(W/2-f)-.002; y0=-.045
    q=Part("Leaf",(hx,y0,0)); lw=W-2*f-.008; lh=H-f-.020; cy=-.018; z0=.015
    q.box((lw,.045,lh),(0,cy,z0+lh/2),"PaintedGreen",.004)
    for s in(-1,1):
        fy=cy+s*.0225
        # raised stiffener panels, kick plate
        for z,h_ in((.62,.50),): q.box((lw-.20,.008,h_),(0,fy+s*.002,z),"PaintedGreen",.0035)
        q.box((lw-.06,.003,.20),(0,fy+s*.0015,.135),m,.001)
        rf=[(-.09,0),(.09,0)]
        for a in(-1,1): q.box((.024,.014,.60),(.19+a*.108,fy+s*.004,1.62),m,.003); q.box((.24,.014,.024),(.19,fy+s*.004,1.62+a*.288),m,.003)
        q.box((.194,.002,.554),(.19,fy+s*.0015,1.62),"Glass",0)
        q.box((.194,.001,.554),(.19,fy+s*.0004,1.62),"PaintBlack",0)
        for i in range(1,4): q.box((.0016,.0012,.554),(.19-.097+i*.0485,fy+s*.0010,1.62),m,0)
        for i in range(1,11): q.box((.194,.0012,.0016),(.19,fy+s*.0010,1.62-.277+i*.0504),m,0)
        # lever handle
        hx2=lw/2-.075; q.box((.045,.008,.22),(hx2,fy+s*.004,1.02),m,.003); q.cyl(.011,.05,(hx2,fy+s*.030,1.06),m,'Y',12); q.tube([(hx2,fy+s*.052,1.06),(hx2-.02,fy+s*.056,1.06),(hx2-.125,fy+s*.054,1.058)],.0095,m,8)
        q.lathe([(.012,0),(.012,.005),(.009,.006),(0,.006)],(hx2,fy+s*.008,.96),m,'-Y' if s<0 else 'Y',12)
    for z in(.25,1.10,1.95): q.cyl(.011,.12,(hx,y0,z),m,'Z',12); q.box((.04,.004,.10),(hx+.024,y0+.003,z),m,.001)
    for sx in(-1,1):
        for sz in range(6): q.bolt((sx*(lw/2-.028),cy-.024,.36+sz*.30),.006,.006) if sx<0 else None
    return p,q
def HotelDoor():
    p=Part("HotelDoor"); W,H,D=1.04,2.16,.16; f=.055; w="DoorWood"
    for s in(-1,1):
        p.box((f,D-.03,H-f),(s*(W-f)/2,0,(H-f)/2),w,.003); p.box((.016,.04,H-f),(s*(W/2-f-.008),.04,(H-f)/2),w,.002)
        for fy in(-1,1): p.box((.082,.018,H+.012),(s*(W/2-.030),fy*(D/2-.010),(H+.012)/2),w,.005); p.box((.030,.012,H-.02),(s*(W/2-.014),fy*(D/2+.003),(H-.02)/2),w,.004)
    p.box((W,D-.03,f),(0,0,H-f/2),w,.003,uv='rot')
    for fy in(-1,1): p.box((W+.022-.17,.018,.082),(0,fy*(D/2-.010),H-.029),w,.005,uv='rot'); p.box((W+.05,.030,.022),(0,fy*(D/2-.002),H+.020),w,.005,uv='rot')
    p.box((W-2*f,.10,.012),(0,-.01,.006),"DarkMetal",.003)
    hx=-(W/2-f)-.001; y0=-.052; q=Part("Leaf",(hx,y0,0)); lw=W-2*f-.008; lh=H-f-.020; cy=-.022; z0=.015
    st=.115; mid=.095; t=.044
    for s in(-1,1): q.box((st,t,lh),(s*(lw-st)/2,cy,z0+lh/2),w,.003)
    q.box((mid,t,lh),(0,cy,z0+lh/2),w,.003)
    rails=[(z0+.10,.20),(z0+.86,.16),(z0+1.52,.10),(z0+lh-.06,.12)]
    pw=(lw-2*st-mid)/2
    for z,h_ in rails:
        for s in(-1,1): q.box((pw+.004,t,h_),(s*(mid/2+pw/2),cy,z),w,.003,uv='rot')
    for (z1,h1),(z2,h2) in zip(rails[:-1],rails[1:]):
        a=z1+h1/2;b=z2-h2/2
        for s in(-1,1):
            x=s*(mid/2+pw/2); q.box((pw+.01,.018,b-a+.01),(x,cy,(a+b)/2),w,0); q.box((pw-.055,.036,b-a-.055),(x,cy,(a+b)/2),w,.012)
            for g in(-1,1):
                for e in(-1,1): q.box((.012,.036,b-a),(x+e*(pw/2-.006),cy,(a+b)/2),w,.005) if g<0 else q.box((pw-.024,.036,.012),(x,cy,(a+b)/2+e*((b-a)/2-.006)),w,.005,uv='rot')
    kx=lw/2-.06
    for s in(-1,1):
        fy=cy+s*t/2; ax='-Y' if s<0 else 'Y'
        q.prism(rrect(.052,.20,.012,3),.004,L(kx,fy if s<0 else fy+.004,.98)@FRONT,"DarkMetal")
        q.lathe([(.017,.004),(.012,.010),(.0105,.026),(.014,.032),(.026,.040),(.0295,.050),(.027,.060),(.017,.067),(0,.069)],(kx,fy,1.02),"PaintYellow" if 0 else "DarkMetal",ax,18)
        q.prism([(-.003,-.012),(.003,-.012),(.0025,0),(-.0025,0)],.0006,L(kx,fy-.004 if s<0 else fy+.0046,.935)@FRONT,"PaintBlack"); q.cyl(.0048,.0012,(kx,fy+s*.0042,.938),"PaintBlack",'Y',10,0)
    for z in(.25,1.08,1.90): q.cyl(.0085,.10,(hx,y0,z),"DarkMetal",'Z',10)
    q.lathe([(.012,0),(.012,.003),(.007,.005),(0,.005)],(0,cy-t/2,1.62),"DarkMetal",'-Y',14)
    return p,q
def ExitSign():
    p=Part("ExitSign"); w,h,d=.40,.20,.05
    p.box((w,d,h),(0,-d/2-.004,0),"WhitePlastic",.005); p.box((w*.6,.006,h*.6),(0,-.003,0),"DarkMetal",.001)
    p.prism(rrect(w-.022,h-.022,.006,2),.002,L(0,-d-.0036,0)@FRONT,"EmissiveGreen"); F=L(0,-d-.0054,0)@FRONT; e="EmissiveWhite"
    # own pictogram: doorway, a striding figure leaning out of it, long arrow
    dr=[(.030,-.072),(.030,.072),(.110,.072),(.110,-.072),(.099,-.072),(.099,.061),(.041,.061),(.041,-.072)]; p.prism(dr,.0012,F,e)
    def limb(a,b,r0,r1):
        d_=V((b[0]-a[0],b[1]-a[1])); an=math.atan2(d_.y,d_.x); P_=[(b[0]+r1*cos(an+t),b[1]+r1*sin(an+t)) for t in(-pi/2,-pi/4,0,pi/4,pi/2)]+[(a[0]+r0*cos(an+t),a[1]+r0*sin(an+t)) for t in(pi/2,3*pi/4,pi,5*pi/4,3*pi/2)]; p.prism(P_,.0014,F,e)
    p.prism([(.058+.0105*cos(2*pi*i/16),.045+.0105*sin(2*pi*i/16)) for i in range(16)],.0014,F,e)
    limb((.064,.024),(.076,-.014),.0095,.0085); limb((.076,-.014),(.054,-.032),.0070,.0058); limb((.054,-.032),(.052,-.060),.0056,.0045)
    limb((.077,-.014),(.090,-.038),.0070,.0056); limb((.062,.026),(.044,.012),.0052,.0044); limb((.066,.026),(.086,.010),.0052,.0042)
    p.prism([(-.165,0),(-.105,.050),(-.105,.018),(-.010,.018),(-.010,-.018),(-.105,-.018),(-.105,-.050)],.0014,F,e)
    for x in(-.12,.12): p.cyl(.004,.006,(x,-d/2,-h/2-.001),"DarkMetal",'Z',8,0)
    p.lathe([(.004,0),(.004,.002),(0,.003)],(.16,-d/2,-h/2-.0),"EmissiveRed",'-Z',8)
    return p,
def Vent():
    p=Part("Vent"); w,h=.50,.30; m="DarkMetal"
    p.box((w-.05,.002,h-.05),(0,-.002,0),"PaintBlack",0); rframe(p,w,h,0,.034,.014,(0,-.007,0),m); rframe(p,w-.060,h-.060,0,.008,.020,(0,-.011,0),m)
    n=11
    for i in range(n): p.box((w-.070,.0022,.022),L(0,-.012,-(h-.09)/2+(h-.09)*i/(n-1))@R(-38,0,0),m,.0005)
    for x in(-.075,.075): p.box((.004,.012,h-.07),(x,-.009,0),m,.0005)
    for sx in(-1,0,1):
        for sz in(-1,1): p.lathe([(.0065,0),(.0055,.0025),(0,.003)],(sx*(w/2-.017),-.014,sz*(h/2-.017)),m,'-Y',10)
    return p,
# ---------- pipes
PR=.12
def flg(p,y,r=PR,ax='Y',M=None,n=8,mt="PipeMetal"):
    for o in(-.012,.012): p.cyl(r+.062,.020,(M or Mx.Identity(4))@L(0,y+o,0),mt,'Y',24,.003)
    for i in range(n):
        a=2*pi*(i+.5)/n; c=(M or Mx.Identity(4))@L((r+.038)*cos(a),y,(r+.038)*sin(a)); p.cyl(.012,.066,c,"DarkMetal",'Y',6,0)
def Pipe_Straight():
    p=Part("Pipe_Straight"); p.lathe([(PR-.010,0),(PR,0)]+[(PR,5*i/4) for i in range(1,4)]+[(PR,5),(PR-.010,5)],(0,0,0),"PipeMetal",'Y',24)
    p.lathe([(PR-.010,.0),(PR-.010,.25)][::-1],(0,0,0),"RustMetal",'Y',24); p.lathe([(PR-.010,4.75),(PR-.010,5)][::-1],(0,0,0),"RustMetal",'Y',24)
    for y in(.0,5.): 
        s=1 if y==0 else -1; pr=[(PR+.0005,0),(PR+.013,0),(PR+.016,.004),(PR+.016,.062),(PR+.012,.068),(PR+.0005,.072)]; p.lathe([(r,y+s*z) for r,z in pr][::s],(0,0,0),"PipeMetal",'Y',24)
    p.lathe([(0,.25),(PR-.010,.25)],(0,0,0),"PaintBlack",'Y',24); p.lathe([(PR-.010,4.75),(0,4.75)],(0,0,0),"PaintBlack",'Y',24)
    p.lathe([(PR,2.494),(PR+.004,2.4965),(PR+.004,2.5035),(PR,2.506)],(0,0,0),"RustMetal",'Y',24)
    return p,
def Pipe_Elbow():
    p=Part("Pipe_Elbow"); rb=.26; n=10; pts=[(0,0,0),(0,.05,0)]+[(rb-rb*cos(pi/2*i/n),.05+rb*sin(pi/2*i/n),0) for i in range(1,n)]+[(rb,.05+rb,0),(rb+.05,.05+rb,0)]
    p.tube(pts,PR,"PipeMetal",24,cap=False)
    pr=[(PR+.0005,0),(PR+.013,0),(PR+.016,.004),(PR+.016,.062),(PR+.012,.068),(PR+.0005,.072)]; E_=L(rb+.05,.05+rb,0)@R(0,0,90)
    p.lathe(pr,(0,0,0),"PipeMetal",'Y',24); p.lathe(pr,E_@AX['Y'],"PipeMetal",seg=24,M=Mx.Identity(4))
    p.lathe([(PR-.012,.10),(PR-.012,0),(PR,0)],(0,0,0),"RustMetal",'Y',24); p.lathe([(PR-.012,.10),(PR-.012,0),(PR,0)],E_@AX['Y'],"RustMetal",seg=24,M=Mx.Identity(4))
    p.lathe([(0,.10),(PR-.012,.10)],(0,0,0),"PaintBlack",'Y',24); p.lathe([(0,.10),(PR-.012,.10)],E_@AX['Y'],"PaintBlack",seg=24,M=Mx.Identity(4))
    p.sharp=50; return p,
def Pipe_Flange():
    p=Part("Pipe_Flange"); flg(p,0); p.lathe([(PR+.0008,-.055),(PR+.010,-.050),(PR+.014,-.022),(PR+.014,.022),(PR+.010,.050),(PR+.0008,.055)],(0,0,0),"PipeMetal",'Y',24); p.cyl(PR+.050,.0045,(0,0,0),"BlackRubber",'Y',24,0)
    return p,
def Valve():
    p=Part("Valve"); m="PipeMetal"
    p.lathe([(0,0),(.105,0),(.108,.003),(.108,.018),(.105,.021),(.062,.021),(.056,.026),(.056,.110),(.066,.118),(.078,.140),(.080,.160),(.074,.182),(.058,.196),(.050,.200),(.050,.206),(.070,.206),(.072,.208),(.072,.222),(.070,.224),(.036,.224),(.030,.232),(.026,.262),(.030,.264),(.030,.282),(.022,.284),(.012,.284)],(0,0,0),m,'-Y',24)
    p.lathe([(.0095,.280),(.0095,.372),(.0085,.374),(0,.374)],(0,0,0),"DarkMetal",'-Y',12)
    for i in range(8): a=2*pi*(i+.5)/8; p.bolt((.085*cos(a),-.026,.085*sin(a)),.011,.012)
    for i in range(6): a=2*pi*(i+.5)/6; p.bolt((.060*cos(a),-.229,.060*sin(a)),.0075,.010)
    q=Part("Wheel",(0,-.345,0)); Rw=.18
    q.torus(Rw,.0145,(0,-.345,0),"PaintRed",'-Y',36,10)
    q.lathe([(.0098,-.022),(.026,-.022),(.030,-.018),(.030,.014),(.026,.018),(.0098,.018)],(0,-.345,0),"PaintRed",'-Y',20); q.bolt((0,-.370,0),.016,.012)
    for i in range(5):
        a=2*pi*i/5+pi/2; c,s=cos(a),sin(a); q.tube([(.024*c,-.342,.024*s),(.07*c,-.334,.07*s),(.13*c,-.336,.13*s),(.174*c,-.345,.174*s)],.010,"PaintRed",8,rf=[.013,.0105,.0095,.0095])
    for i in range(10): a=2*pi*(i+.5)/10; q.cushion((.022,.034,.034),.010,L(Rw*cos(a),-.345,Rw*sin(a))@R(0,-math.degrees(a),0) if 0 else (0,0,0),"PaintRed",3) if 0 else None
    q.sharp=50; return p,q
ALL="AlmondWater Battery Medkit Glowstick Fuse Flashlight LampPanel LampTube CageLamp FuseBox Outlet Crate MetalShelf Barrel CardboardBox OfficeChair OfficeDesk FoldingChair Pallet Toolbox Generator ElevatorDoor Keypad Valve Gauge SteelDoor HotelDoor ExitSign Vent Pipe_Straight Pipe_Elbow Pipe_Flange Trolley".split()
def make(n):
    ps=globals()[n](); root=ps[0].build(); [q.build(root) for q in ps[1:]]; return root
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ALL
    for n in a or ALL: clear(); export(make(n),n)
