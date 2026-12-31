import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from texlib import *
# ---------------------------------------------------------------- Wallpaper family
def wp_fields():
    t=T(2.0); P=.125; Ly=2/18
    wob=t.n(3,.5,3,1)*.0006
    x=(t.x+wob-.009)
    k=np.floor(x/P); u=(x/P-k)*P; ds=np.minimum(u,P-u)          # distance from stripe centre
    aa=.0006
    # original design: paired pinstripes, between them a five-blade reed fan over a crescent
    stripe=np.exp(-(np.maximum(np.abs(ds-.0050)-.0014,0)/.0005)**2)
    hair=np.exp(-((ds-.0098)/.0007)**2)
    dx=np.abs(u-P/2); y=t.y+np.where(k%2==0,0,Ly/2)+t.n(4,.5,3,1)*.0004
    v=(y/Ly-np.floor(y/Ly))*Ly
    M=t.full(0)
    # nested ogee drops: half width profile w(q) along the drop, outline + inner drop + bead chain
    def drop(y0,L,W):
        q=(v-y0)/L; qq=np.clip(q,0,1); w=W*np.sin(np.pi*qq**.62)**1.35*(1-.25*qq)
        return np.where((q>0)&(q<1),dx-w,.02)
    o=drop(.016,.078,.0245); i_=drop(.029,.043,.0125)
    M=np.maximum(M,1-ss(.0008,.0017,np.abs(o)))
    M=np.maximum(M,(1-ss(-.0005,.0005,i_))*.85)
    M=np.maximum(M,(1-ss(.0004,.0012,np.abs(o+.0045)))*(v<.062)*(o<0)*.55)
    for yb,rb in((.0080,.0022),(.0030,.0014),(.1010,.0016)):
        M=np.maximum(M,1-ss(rb-.0004,rb+.0005,np.sqrt(dx**2+(v-yb)**2)))
    M=np.maximum(M,(1-ss(.0020,.0028,np.sqrt((dx-.034)**2+((v-.055)*.6)**2)))*.7)
    fib=t.n(10,60,420,.3); fine=t.n(11,150,512,0)
    wear=ss(-1.6,.9,t.n(12,3,300,.9)); 
    M=M*(.55+.45*wear)*(1+.10*fine)
    seam_d=np.abs((t.x+.25)%.5-.25)
    return t,stripe,hair,M,fib,fine,seam_d,k
def wallpaper(name,base,stripec,motif,dirt,stained=False,amt=1.0):
    t,stripe,hair,M,fib,fine,sd,k=wp_fields()
    A=t.rgb(base)
    strip=np.floor(t.x/.5).astype(int)%4
    A*=(1+np.array([.010,-.008,.006,-.012],F32)[strip])[...,None]
    A=lerp(A,stripec,stripe*(.80+.2*ss(-1,1,t.n(13,4,200,.8))))
    A=lerp(A,stripec,hair*.42)
    A=lerp(A,motif,M*.80)
    # ageing
    lowf=t.n(20,1.0,6,1.2); mid=t.n(21,6,90,.8); streak=t.n(22,3,90,.7,ax=1,ay=14)
    A*=(1+.010*lowf+.010*mid+.012*streak+.020*fib+.018*fine)[...,None]
    # paper fibres / foxing specks
    F1,_,I,_,_=t.cells(70,70,31,1.0); 
    spot=(1-ss(.35,1.0,F1/(.0035*I**3+.0004)))*(I>.35)
    A=lerp(A,np.array(dirt)*.95,spot*.28*amt)
    # faint tide stains
    s=t.n(23,1.4,40,1.7)
    A=lerp(A,A*np.array([.90,.84,.70],F32),np.clip(tide(s,1.55,.16),0,1)*.42*amt)
    # hand height grubbiness, scuffs
    A=lerp(A,A*np.array([.93,.91,.86],F32),ss(.6,2.6,t.n(24,2,120,1.2))*.38*amt)
    D=t.full(1); r=rng(5)
    for i in range(46):
        p=r.random(2)*2; a=r.normal(0,.5)+r.choice([0,1.57]); L=r.uniform(.02,.12)
        t.seg(D,p,p+L*np.array([np.cos(a),np.sin(a)]),.0003,.0001,pad=.004)
    sc=(1-ss(0,.0012,D)); A=lerp(A,A*.86,sc*.45*ss(-.8,1,fine)*amt)
    # seams
    sl=1-ss(.0003,.0013,sd); halo=np.exp(-(sd/.006)**2)
    brk=.55+.45*ss(-1,1,t.n(25,4,60,1,ax=.2))
    A=lerp(A,np.array(dirt)*.62,sl*.62*brk); A=lerp(A,A*.94,halo*.6)
    h=M*.00012+stripe*.00006+fib*.000030+fine*.000018+t.n(26,2,14,1.4)*.00022-sl*.00045+np.exp(-((sd-.004)/.003)**2)*.00012*brk
    sm=.24+.05*M+.02*mid+.03*stripe
    if stained:
        # damp running from the top (v=1), periodic envelope so it still tiles vertically
        yy=t.y/2; env=.42+.58*ss(0,.16,1-yy)-.62*ss(.16,1.0,1-yy)*(1-ss(.94,1,1-yy)*.0)
        env=env+.04*ss(.70,1,1-yy)
        reach=t.n(41,.7,9,1.1,ay=5)*.30+t.n(42,5,70,.8,ay=30)*.17
        field=env*1.25+reach-.80+t.n(43,3,90,1.3)*.07
        wet=ss(-.12,.35,field); edge=np.exp(-((field-.02)/.045)**2); edge2=np.exp(-((field-.30)/.05)**2)
        A=lerp(A,A*np.array([.74,.64,.46],F32),wet*.85)
        A=lerp(A,A*np.array([.60,.46,.28],F32),edge*.55+edge2*.30)
        runs=ss(.7,2.2,t.n(44,8,110,.6,ay=45)+t.n(45,1,8,1,ay=3)*.6)*ss(-.15,.2,field)
        A=lerp(A,np.array([70,50,24],F32),runs*.50)
        # mould colonies: clustered speckle
        clus=ss(.25,.95,field+t.n(46,2,24,1.2)*.25); 
        sp=t.n(47,25,300,.75); md=ss(.45,2.1,sp+clus*1.9-1.25)*clus
        A=lerp(A,np.array([38,37,25],F32),md*.70); A=lerp(A,np.array([92,96,62],F32),ss(.2,1.2,sp+clus*1.7-1.1)*clus*.30)
        # blistered / peeling paper
        bl=ss(.9,2.0,t.n(48,5,26,1.0,ay=1.6))*wet
        h=h+bl*.0022+md*.00015+wet*t.n(49,8,60,1.2,ay=2)*.00045
        A=lerp(A,A*1.10,bl*.35)
        sm=sm+wet*.20-md*.22
    t.save(name,A,h,0,sm,ns=1.35)
def Wallpaper(): wallpaper("Wallpaper",(198,179,102),(172,150,74),(216,201,132),(104,82,38))
def WallpaperRed(): wallpaper("WallpaperRed",(122,24,26),(88,13,17),(150,46,42),(40,10,8))
def WallpaperStained(): wallpaper("WallpaperStained",(192,173,98),(166,144,72),(208,193,126),(96,74,36),True,1.5)
# ---------------------------------------------------------------- Carpet
def Carpet():
    t=T(1.5)
    wx=t.n(1,2,18,1.2)*.0022; wy=t.n(2,2,18,1.2)*.0022
    mat=ss(-.2,1.5,t.n(3,1.6,30,1.35))                       # matted / trodden
    F1,F2,I,VX,VY=t.cells(330,290,4,.62,wx,wy)
    r=np.clip(F1/.0031,0,1); dome=np.sqrt(np.clip(1-r*r,0,1))
    gap=ss(0,.0016,F2-F1)
    f1=t.n(5,250,700,0,ax=1.0); f2=t.n(6,120,650,.2,ax=3.5,ay=.8); f3=t.n(7,120,650,.2,ax=.8,ay=3.5)
    fibre=np.where(I>.5,f2,f3)
    loop=dome*(.55+.45*gap)*(.70+.6*I)
    soft=t.blur(loop,.0016)
    H=lerp(loop,soft*.9,mat*.6)+fibre*.10+f1*.05
    A=t.rgb((152,130,82))
    # yarn heather: per loop hue
    I2=(I*17.31)%1; I3=(I*7.77)%1
    A*=(1+(I2-.5)*.26*(1-.4*mat))[...,None]
    A=lerp(A,np.array([104,85,48],F32),ss(.80,.9,I3)*.50); A=lerp(A,np.array([186,166,110],F32),ss(.90,.97,I2)*.42)
    A*=(.52+.62*np.clip(H,0,1.1))[...,None]*(1+.09*fibre+.04*f1)[...,None]
    # wear, dirt, damp
    low=t.n(8,.9,7,1.2); mid=t.n(9,5,70,1.1)
    A*=(1+.012*low+.030*mid)[...,None]
    A=lerp(A,A*np.array([.80,.76,.68],F32),mat*.32)
    dirt=ss(.5,2.0,t.n(10,1.8,60,1.35)); A=lerp(A,A*np.array([.68,.62,.54],F32),dirt*.36)
    damp=ss(.5,1.35,t.n(11,1.1,22,1.7)); A=lerp(A,A*np.array([.76,.73,.68],F32),damp*.34)
    # loose long fibres and grit
    D=t.full(1); g=rng(12)
    for i in range(420):
        p=g.random(2)*1.5; a=g.random()*6.28
        for j in range(4):
            a+=g.normal(0,.5); q=p+.006*np.array([np.cos(a),np.sin(a)]); t.seg(D,p,q,.0003,pad=.002); p=q
    lf=1-ss(0,.0009,D); A=lerp(A,np.array([182,160,136],F32),lf*.38)
    G1,_,GI,_,_=t.cells(90,90,13); grit=(1-ss(.6,1,G1/(.0011+.0012*GI)))*(GI>.72)
    A=lerp(A,np.array([58,46,30],F32),grit*.7)
    h=H*.0015*(1-.35*mat)+lf*.0006+low*.0004+mid*.0002
    t.save("Carpet",A,h,0,.07+.24*damp+.05*mat*(1-damp),ns=.85,ao=np.clip(.38+.72*H,0,1)*t.ao(h,(.004,),.5))
# ---------------------------------------------------------------- Ceiling tile
def CeilingTile():
    t=T(1.2)
    gx=np.abs((t.x+.3)%.6-.3); gy=np.abs((t.y+.3)%.6-.3); g=np.minimum(gx,gy)
    e=g+t.n(1,10,160,1)*.00022
    ti=(np.floor(t.x/.6)+2*np.floor(t.y/.6)).astype(int)%4
    inside=ss(.0118,.0126,e)                 # panel
    bev=np.clip((e-.0125)/.0045,0,1)
    # fissures: per panel orientation
    a=t.n(2,45,230,.55,ax=2.6,ay=.75); b=t.n(3,45,230,.55,ax=.75,ay=2.6)
    f=np.where((ti==0)|(ti==3),a,b)
    fis=ss(1.8,2.4,f)*inside
    f2=ss(1.75,2.3,t.n(4,110,420,.3))*inside
    P1,_,PI,_,_=t.cells(150,150,5,.95); pin=(1-ss(.75,1.1,P1/(.0005+.0008*PI**2)))*(PI>.30)*inside
    P2,_,QI,_,_=t.cells(62,62,6,.95); pin2=(1-ss(.8,1.1,P2/(.0008+.0008*QI)))*(QI>.55)*inside
    hole=np.clip(np.maximum.reduce([fis,f2*.7,pin*.9,pin2]),0,1)*ss(.2,.9,bev)
    grain=t.n(7,120,850,.25); mid=t.n(8,6,90,1.1); low=t.n(9,.9,6,1.2)
    A=t.rgb((212,211,196))
    A*=(1+np.array([.006,-.018,-.006,.014],F32)[ti])[...,None]
    A*=(1+.022*grain+.013*mid+.012*low)[...,None]
    A=lerp(A,np.array([122,118,102],F32),hole*.66)
    # yellowing + faint tide marks near grid
    A=lerp(A,A*np.array([.96,.93,.85],F32),ss(-.4,2.0,t.n(10,1.6,30,1.4))*.4)
    A=lerp(A,A*np.array([.90,.85,.74],F32),np.clip(tide(t.n(11,1.7,30,1.8),1.9,.13),0,1)*.25)
    A=lerp(A,A*np.array([.93,.89,.78],F32),np.exp(-((e-.0126)/.010)**2)*.6*inside)
    # T-bar
    bar=1-ss(.0092,.0098,g)
    B=t.rgb((200,200,188))*(1+.010*mid+.012*t.n(12,50,500,.5))[...,None]
    B=lerp(B,np.array([140,108,62],F32),ss(1.7,2.6,t.n(13,25,300,.8))*.55)
    gapm=(1-inside)*(1-bar)
    A=lerp(B,A,inside); A=lerp(A,np.array([60,57,48],F32),gapm*.88)
    # joint where cross tee meets main tee
    j=np.where(gy<.0095,np.abs(gx-.0098),1.); A=lerp(A,np.array([92,80,52],F32),(1-ss(.0003,.0009,j))*.7)
    h=inside*(.0035+.0030*ss(0,1,bev))+bar*.0022+grain*.00010-hole*.0008+low*.0002
    ao=np.clip(1-hole*.55-gapm*.6,0,1)*t.ao(h,(.006,),.5)
    t.save("CeilingTile",A,h,.0+bar*(1-inside)*.0,.12+bar*(1-inside)*.26,ao=ao,ns=.85)
if __name__=="__main__":
    for n in sys.argv[1:]: globals()[n]()
