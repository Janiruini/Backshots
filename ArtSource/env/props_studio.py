"""Props of Level 4 (The Video Shoot): black leather everywhere, lights, cameras.  -- [out=DIR] [preview] Name Name"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import proplib; from proplib import *; from props import arc,rrect,FRONT,rframe
import props_hotel
pi=math.pi; cos=math.cos; sin=math.sin
Q="Leather"; K="PaintBlack"; M="DarkMetal"; PM="PipeMetal"; W="DoorWood"; RB="BlackRubber"
def couch(name,w,seats):
    """low club couch, seat front to -Y"""
    p=Part(name); d=.92; aw=.22; iw=w-2*aw; s=iw/seats
    p.cushion((w-.06,d-.06,.20),.045,(0,0,.20),Q,5); p.cushion((iw+.06,.24,.52),.09,(0,d/2-.15,.52),Q,6,M=R(-9))
    for i in range(seats):
        x=-iw/2+s*(i+.5); p.cushion((s-.012,d-.30,.17),.055,(x,-.09,.375),Q,8,puff=.035); p.cushion((s-.014,.20,.40),.075,(x,d/2-.27,.60),Q,8,M=R(-14))
        for bx in(-.25,.25):
            for bz in(.53,.68): p.lathe([(0,.006),(.008,.005),(.013,0),(.013,-.01)],L(x+bx*s,d/2-.27-.098-(.605-bz)*.25,bz)@R(-14)@FRONT,Q,seg=10)
    for q in(-1,1):
        p.cushion((aw,d-.02,.46),.075,(q*(w/2-aw/2),0,.36),Q,7); p.cushion((aw+.03,d-.0,.11),.05,(q*(w/2-aw/2),-.005,.585),Q,6)
        for y in(-1,1): p.cyl(.022,.10,(q*(w/2-.12),y*(d/2-.11),.05),"Chrome",'Z',12); p.cyl(.03,.012,(q*(w/2-.12),y*(d/2-.11),.006),"Chrome",'Z',12)
    p.sharp=60; return p,
def LeatherCouch(): return couch("LeatherCouch",2.15,3)
def LeatherSeat(): return couch("LeatherSeat",1.02,1)
def LeatherStool():
    p=Part("LeatherStool"); p.cushion((.72,.52,.24),.06,(0,0,.27),Q,8,puff=.03)
    for x in(-1,1):
        for y in(-1,1): p.cyl(.018,.16,(x*.28,y*.18,.08),"Chrome",'Z',12)
    p.sharp=60; return p,
def tripod(p,h,r,mt=K,t0=.35):
    for i in range(3):
        a=2*pi*i/3+t0; c,s=cos(a),sin(a); p.tube([(c*.04,s*.04,h),(c*r*.62,s*r*.62,h*.42)],.015,mt,8); p.tube([(c*r*.6,s*r*.6,h*.44),(c*r,s*r,.02)],.010,"Chrome",8); p.cyl(.02,.03,(c*r,s*r,.015),RB,'Z',10); p.tube([(0,0,h*.55),(c*r*.5,s*r*.5,h*.54)],.007,mt,6)
    p.cyl(.022,h*.62,(0,0,h*.72),mt,'Z',12); p.cyl(.05,.06,(0,0,h),mt,'Z',16,.008)
def cam(p,o,k=1.):
    """studio camcorder around o, lens to -Y"""
    B=lambda x,y,z:(o[0]+x*k,o[1]+y*k,o[2]+z*k); b=lambda s,c,mt,r=.006,**a: p.box([v*k for v in s],B(*c),mt,r*k,**a)
    b((.115,.30,.165),(0,.02,0),K,.014); b((.125,.14,.13),(0,.08,-.005),M,.01); b((.10,.13,.12),(0,.225,-.005),K,.012); b((.075,.04,.06),(0,.30,-.01),M,.008)
    p.lathe([(z*k if 0 else r*k,z*k) for r,z in((0,0),(.056,0),(.056,.05),(.050,.055),(.050,.10),(.056,.105),(.056,.145),(.050,.15),(.062,.155),(.066,.205),(.060,.205),(.054,.165),(.046,.160),(0,.160))],B(0,-.125,-.005),K,'-Y',24)
    p.lathe([(.049*k,0),(.036*k,.010*k),(.016*k,.015*k),(0,.016*k)],B(0,-.285,-.005),"LensGlass",'-Y',20)
    for i in range(20): a=2*pi*i/20; p.box((.004*k,.03*k,.006*k),L(B(.0565*cos(a),-.252,-.005+.0565*sin(a)))@R(0,-math.degrees(a),0),RB,.001*k)
    p.tube([B(0,-.09,.08),B(0,-.08,.145),B(0,-.05,.155),B(0,.10,.155),B(0,.13,.14),B(0,.13,.08)],.014*k,K,10); b((.03,.12,.034),(0,.03,.155),RB,.01)
    p.cyl(.018*k,.24*k,B(.045,-.07,.125),K,'Y',14); p.cyl(.026*k,.13*k,B(.045,-.17,.125),"Foam",'Y',16,.02*k)
    p.cyl(.02*k,.09*k,B(-.085,-.045,.075),K,'X',12); b((.055,.12,.06),(-.125,-.05,.075),K,.01); p.cyl(.030*k,.05*k,B(-.125,.035,.075),RB,'Y',16,.012*k)
    b((.004,.11,.08),(.0630,.05,.0),"EmissiveBlue",.001); b((.006,.125,.095),(.0585,.05,.0),K,.002)
    for i in range(4): p.cyl(.006*k,.006*k,B(-.060,-.02+i*.024,-.045),"WhitePlastic",'X',8)
def ShoulderCam():
    """rests on the right shoulder: origin on the shoulder, lens to -Y"""
    p=Part("ShoulderCam"); o=(0,-.02,.135); cam(p,o); p.cushion((.12,.20,.05),.02,(0,.02,.035),RB,5); p.tube([(-.03,-.14,.07),(-.03,-.17,.0),(-.03,-.16,-.06)],.016,RB,10); p.tube([(.06,-.10,.05),(.06,-.16,.02)],.012,K,8)
    t=Part("Tally",(.03,-.16,.245)); t.box((.028,.02,.018),(-.022,-.128,.222),"EmissiveRed",.004); return p,t
def TripodCam():
    p=Part("TripodCam"); tripod(p,1.26,.48,K); p.box((.09,.16,.05),(0,0,1.32),M,.01); p.tube([(.04,.08,1.32),(.10,.36,1.20)],.010,K,8); p.cyl(.017,.12,L(.108,.40,1.183)@R(0,0,-9)@R(110),RB,'Z',12); cam(p,(0,0,1.435),1.05); p.box((.03,.02,.02),(.02,-.13,1.53),"EmissiveRed",.004)
    return p,
def Softbox():
    """light to -Y, middle of the box 1.75 up"""
    p=Part("Softbox"); tripod(p,1.45,.46,K); p.cyl(.018,.32,(0,0,1.6),"Chrome",'Z',12); T_=L(0,0,1.80)@R(9)
    p.cyl(.06,.17,T_@L(0,.13,0),K,'Y',16,.01); w,h=.40,.30; f=[(-w,-.22,-h),(w,-.22,-h),(w,-.22,h),(-w,-.22,h)]; b=[(-.07,.07,-.06),(.07,.07,-.06),(.07,.07,.06),(-.07,.07,.06)]; vs=[T_@V(q) for q in f+b]
    F=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]; p.add(vs,[q for q in F],[[(0,0),(1,0),(.6,.4),(.4,.4)]]*4,"Fabric"); p.add(vs,[q[::-1] for q in F],[[(0,0),(1,0),(.6,.4),(.4,.4)]]*4,"Fabric")
    p.box((2*w-.02,.012,2*h-.02),T_@L(0,-.215,0),"EmissiveSoft",.004)
    for s in(-1,1): p.box((2*w+.02,.05,.018),T_@L(0,-.222,s*h),K,.004); p.box((.018,.05,2*h+.02),T_@L(s*w,-.222,0),K,.004)
    p.tube([(0,.2,1.8),(.05,.25,1.4),(.1,.28,.6),(.22,.3,.03),(.5,.34,.012)],.006,RB,6); return p,
def Spotlight():
    """fresnel with barn doors, light to -Y"""
    p=Part("Spotlight"); tripod(p,1.75,.5,K); T_=L(0,0,2.0)@R(24); p.tube([(-.17,0,2.02),(-.17,0,1.84),(.17,0,1.84),(.17,0,2.02)],.010,M,8); p.cyl(.13,.24,T_,M,'Y',24,.02); p.torus(.13,.012,T_@L(0,-.12,0),K,'Y',28,8); p.lathe([(.12,0),(.07,.02),(0,.028)],T_@L(0,-.115,0),"EmissiveWarm",'-Y',22)
    for i in range(4): p.box((.24,.004,.16),T_@R(0,i*90,0)@L(0,-.17,.165)@R(-62),K,.001)
    for i in range(4): p.torus(.131,.006,T_@L(0,.02+i*.022,0),K,'Y',24,6)
    return p,
def DirectorChair():
    p=Part("DirectorChair"); w,d=.54,.42
    for y in(-1,1):
        Y=y*d/2
        for s in(-1,1): p.box((.62,.02,.034),L(0,Y,.24)@R(0,s*40,0),W,.004,uv='plank')
        for s in(-1,1): p.box((.03,.03,.62 if y<0 else 1.0),(s*w/2,Y,.45+(.31 if y<0 else .5)-.10),W,.005)
    for s in(-1,1): p.box((.05,d+.10,.022),(s*w/2,-.01,.70),W,.006); p.box((.034,d+.12,.026),(s*w/2,0,.03),W,.005)
    p.cushion((w,d-.02,.03),.012,(0,0,.46),"Fabric",5); p.cushion((w+.03,.022,.20),.009,(0,d/2,1.12),"Fabric",5); p.text("DIRECTOR",.082,L(0,d/2-.0125,1.12)@FRONT,"WhitePlastic"); p.text("DIRECTOR",.082,L(0,d/2+.0125,1.12)@R(0,0,180)@FRONT,"WhitePlastic"); return p,
def Clapper():
    """lies on its back, origin on the ground"""
    p=Part("Clapper"); p.box((.30,.23,.010),(0,0,.005),K,.002); p.box((.31,.034,.014),(0,.128,.007),K,.002); A=L(-.150,.148,.007)@R(0,0,17); p.box((.31,.034,.014),A@L(.155,.017,0),K,.002)
    for i in range(6):
        q=[(0,0),(.026,0),(.042,.034),(.016,.034)]; p.prism(q,.0008,L(-.15+i*.05,.111,.014),"WhitePlastic"); p.prism([(x+.016-(y/.034)*.032,y) for x,y in q],.0008,A@L(i*.05,0,.007),"WhitePlastic")
    for y in(.055,-.005,-.06): p.box((.28,.0022,.0008),(0,y,.0104),"WhitePlastic",0)
    for x in(-.05,.05): p.box((.0022,.055,.0008),(x,.025,.0104),"WhitePlastic",0)
    p.text("SCENE 4",.030,L(-.0,.078,.0104),"WhitePlastic"); p.text("TAKE",.017,L(-.098,.040,.0104),"WhitePlastic"); p.text("666",.030,L(-.098,.013,.0104),"WhitePlastic"); p.text("ROLL",.017,L(0,.040,.0104),"WhitePlastic"); p.text("B",.030,L(0,.013,.0104),"WhitePlastic"); p.text("CAM",.017,L(.098,.040,.0104),"WhitePlastic"); p.text("ALL",.030,L(.098,.013,.0104),"WhitePlastic"); p.text("NOCLIP PICTURES",.026,L(0,-.033,.0104),"WhitePlastic"); return p,
def FilmReel():
    """a reel of film standing in for the evidence, lying flat"""
    p=Part("FilmReel"); r=.14
    for z in(.004,.036):
        p.torus(r,.004,(0,0,z),"Chrome",'Z',36,8); p.torus(.036,.004,(0,0,z),"Chrome",'Z',20,8)
        for i in range(5): a=2*pi*i/5; p.box((.105,.040,.003),L(.086*cos(a),.086*sin(a),z)@R(0,0,math.degrees(a)),"Chrome",.001)
    p.lathe([(.05,.007),(.122,.007),(.122,.033),(.05,.033)],(0,0,0),"FilmBrown",seg=40,closed=True); p.lathe([(.012,0),(.034,0),(.034,.040),(.012,.040)],(0,0,0),"PaintRed",seg=20,closed=True); p.tube([(.118,0,.02),(.15,-.05,.012),(.17,-.12,.006),(.15,-.18,.004)],.006,"FilmBrown",6); p.sharp=45; return p,
def CastingTable():
    """low glass table with a stack of forms, a mug and a box of tissues for the rejected"""
    p=Part("CastingTable"); w,d,h=1.05,.55,.40; p.box((w,d,.014),(0,0,h),"LensGlass",.004); p.box((w-.16,d-.12,.014),(0,0,.13),K,.004)
    for x in(-1,1):
        for y in(-1,1): p.box((.035,.035,h-.01),(x*(w/2-.05),y*(d/2-.05),(h-.01)/2),"Chrome",.004)
    for i in range(5): p.box((.21,.297,.0025),L(-.26+.003*i,.02,h+.0085+i*.0026)@R(0,0,8+i*5),"WhitePlastic",0)
    p.lathe([(0,0),(.034,0),(.038,.004),(.038,.09),(.033,.09),(.033,.02),(0,.018)],(.12,-.12,h+.007),"PaintRed",seg=20); p.tube(arc((.158,-.12,h+.055),.024,-90,90,8),.0055,"PaintRed",8); p.lathe([(.033,0),(0,0)],(.12,-.12,h+.08),"Soot",seg=18)
    p.box((.22,.115,.075),(.33,.08,h+.045),"PaintBlue",.004); 
    for a in range(3): p.prism([(-.05,0),(.05,0),(.03,.07),(-.01,.09),(-.045,.05)],.0015,L(.33,.08+a*.008-.008,h+.08)@R(80,0,a*40-40),"WhitePlastic")
    return p,
def MonitorCart():
    """video village: two monitors on a rolling stand, screens to -Y"""
    p=Part("MonitorCart"); w,d=.9,.5
    for x in(-1,1):
        for y in(-1,1): p.box((.03,.03,1.0),(x*(w/2-.02),y*(d/2-.02),.56),K,.003); p.cyl(.04,.025,(x*(w/2-.02),y*(d/2-.02),.04),RB,'X',14)
    for z in(.18,.60,1.05): p.box((w,d,.022),(0,0,z),K,.003)
    for x in(-.22,.22): T_=L(x,-.02,1.30)@R(0,0,-10*(x/.22)); p.box((.42,.09,.30),T_,K,.008); p.box((.37,.004,.245),T_@L(0,-.046,.01),"EmissiveBlue",.001); p.box((.16,.14,.05),L(x,0,1.08),K,.006); p.box((.012,.004,.006),T_@L(.17,-.046,-.135),"EmissiveRed",.001)
    for i in range(3): p.box((.6,.40,.085),(0,0,.66+i*.095),M,.004); [p.cyl(.008,.01,(-.22+j*.05,-.203,.66+i*.095),("EmissiveGreen","EmissiveRed","WhitePlastic")[(i+j)%3],'Y',8) for j in range(6)]
    p.box((.34,.28,.20),(-.18,0,.29),"PaintedGreen",.01); p.tube([(.2,.24,1.0),(.3,.30,.6),(.25,.33,.2),(.4,.4,.012),(.8,.45,.012)],.010,RB,8); return p,
def Backdrop():
    """paper roll 2.7 m wide on two stands, hangs down and runs out to -Y"""
    p=Part("Backdrop"); w=2.7; h=2.35
    for s in(-1,1):
        p.cyl(.018,h,(s*(w/2+.10),0,h/2),K,'Z',12); 
        for a in(0,2.1,4.2): p.tube([(s*(w/2+.10),0,.35),(s*(w/2+.10)+.3*cos(a),.3*sin(a),.012)],.010,K,8)
    p.cyl(.02,w+.3,(0,0,h),"Chrome",'X',12); p.cyl(.055,w,(0,0,h),"Backpaper",'X',20,.004); pf=[(-.055,h)]+[(-.055,z) for z in(1.8,1.2,.7,.4)]+[(-.055-.35*(1-cos(t)),.36-.352*sin(t)) for t in(.3,.6,.9,1.2,1.57)]+[(-.9,.008),(-1.5,.008)]; n=len(pf); vs=[(x,y,z) for y,z in pf for x in(-w/2,w/2)]; fs=[[2*i+1,2*i,2*i+2,2*i+3] for i in range(n-1)]; uv=[[(1,0),(0,0),(0,1),(1,1)]]*(n-1); p.add(vs,fs,uv,"Backpaper"); p.add([(x,y+.003 if z>.02 else y,z-.002 if z<.02 else z) for x,y,z in vs],[f[::-1] for f in fs],uv,"Backpaper"); p.sharp=60; return p,
def OnAir():
    p=Part("OnAir"); p.box((.62,.09,.22),(0,-.045,0),K,.012); p.box((.57,.01,.17),(0,-.092,0),"PaintRed" if 0 else M,.004); p.text("ON AIR",.13,L(0,-.0985,-.004)@FRONT,"EmissiveRed"); return p,
def CastingSign():
    p=Part("CastingSign"); p.box((.95,.02,.42),(0,-.012,0),K,.006); p.box((.91,.006,.38),(0,-.023,0),"WhitePlastic",.002); p.text("CASTING",.165,L(0,-.0265,.055)@FRONT,"PaintRed"); p.text("PLEASE TAKE A SEAT",.062,L(0,-.0265,-.085)@FRONT,K); p.text("AND SMILE",.045,L(0,-.0265,-.145)@FRONT,K); return p,
def FlightCase():
    p=Part("FlightCase"); w,d,h=.9,.55,.55; p.box((w-.02,d-.02,h-.02),(0,0,h/2+.08),K,.004)
    for x in(-1,1):
        for y in(-1,1): p.box((.03,.03,h),(x*(w/2-.015),y*(d/2-.015),h/2+.08),"Chrome",.004); p.cyl(.04,.03,(x*(w/2-.12),y*(d/2-.1),.04),RB,'X',14)
        for z in(0,h): p.box((.03,d,.03),(x*(w/2-.015),0,.08+z+(.015 if z==0 else -.015)),"Chrome",.004)
    for y in(-1,1):
        for z in(.015,h-.015,h*.62): p.box((w,.03,.03 if z!=h*.62 else .018),(0,y*(d/2-.015),.08+z),"Chrome",.004)
        for x in(-.25,.25): p.box((.09,.012,.11),(x,y*(d/2+.002),.08+h*.62),"Chrome",.003)
    p.text("PROPS",.12,L(0,-d/2+.0085,.26)@FRONT,"WhitePlastic"); return p,
props_hotel.PLAIN.update({"Chrome":((.72,.73,.75),.18,1),"LensGlass":((.02,.025,.04),.05,.2),"Foam":((.05,.05,.055),.95,0),"Fabric":((.03,.03,.034),.85,0),"EmissiveSoft":((1,.96,.88),.4,0),"FilmBrown":((.06,.035,.02),.35,0),"PaintBlue":((.10,.26,.55),.4,0),"Backpaper":((.72,.66,.55),.8,0)})
ALL="LeatherCouch LeatherSeat LeatherStool ShoulderCam TripodCam Softbox Spotlight DirectorChair Clapper FilmReel CastingTable MonitorCart Backdrop OnAir CastingSign FlightCase".split()
if __name__=="__main__":
    a=[v for v in sys.argv[sys.argv.index("--")+1:]]; pv="preview" in a; a=[x for x in a if x!="preview"] or ALL; roots=[]
    for n in a:
        if not pv: clear()
        ps=globals()[n](); root=ps[0].build(); [q.build(root) for q in ps[1:]]; export(root,n)
        if pv: roots.append(root)
    if pv:
        sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.35,.38,1)
        c_=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(c_); sc.camera=c_; c_.data.lens=60; sun=bpy.data.objects.new("s",bpy.data.lights.new("s",'SUN')); sun.data.energy=3; sun.rotation_euler=(.8,-.2,-.5); sc.collection.objects.link(sun); sc.render.resolution_x=sc.render.resolution_y=420
        for r in roots:
            obs=[r]+list(r.children_recursive)
            for q in bpy.data.objects:
                if q.type=='MESH': q.hide_render=q not in obs
            bpy.context.view_layer.update(); c=[q.matrix_world@V(v) for q in obs for v in q.bound_box]; lo=V([min(v[i] for v in c) for i in range(3)]); hi=V([max(v[i] for v in c) for i in range(3)]); m=(lo+hi)/2; s=(hi-lo).length
            c_.location=m+V((.55,-1,.42 if r.name not in("Clapper","FilmReel") else 1.6)).normalized()*s*1.75; c_.data.clip_start=.001; c_.rotation_euler=(m-c_.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),"previews","p_"+r.name+".png"); bpy.ops.render.render(write_still=True)
