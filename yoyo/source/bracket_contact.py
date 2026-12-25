"""Where the rack bracket presses on the upright (front plate, side faces, push-screw pad), 2026-12-24.
Run: python3 bracket_contact.py  -> ../bracket_contact_output.txt (about 1 s, numpy only)

Model: the bracket is rigid and touches the upright through one-sided springs (no friction). The pins have play, so the
front plate and the pad can carry load before the pins seat. Spring stiffnesses are estimates; the cases below show how much
they matter. bracket_check.py ignores these contacts, so its pin and bolt loads are the cautious ones. Not a stress model."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import rack_bracket as RB
W,CG=600.,np.array([-330.,-170.,0.]); PL=np.array([-303.,-178.,0.]); C=np.array([0,0,-150.])
PZ=RB.PIN_Z; scr=np.array([0.,37.5,RB.BAR_Z]); zs=np.linspace(RB.Z0,RB.Z1,34)
def B(p): # u(p)=J q, q=(u, 100*rot)
    d=p-C; S=np.array([[0,d[2],-d[1]],[-d[2],0,d[0]],[d[1],-d[0],0]])/100; return np.hstack([np.eye(3),S])
def solve(th,F,pre,kp,play,gap,kF=150e3,kS=100e3,kpin=60e3,bx=(RB.XI+RB.XO)/2):
    J=[];K=[];G=[];P=[];T=[]
    xs=np.array([-34,-22,-10,10,22,34.]);w=np.array([3,1,.4,.4,1,3.]);w/=w.sum()
    for z in zs:
        for x,ww in zip(xs,w): p=np.array([x,-37.5,z]);P.append(p);J.append(-B(p)[1]*-1);K.append(kF*ww/34);G.append(0.);T.append(0)
        for s in(-1,1):
            for y in(-34,-20,0,20,34): p=np.array([s*37.5,y,z]);P.append(p);J.append(-s*B(p)[0]);K.append(kS/170);G.append(gap);T.append(1)
    J=np.array(J);K=np.array(K);G=np.array(G);P=np.array(P);T=np.array(T)   # penetration = J q - G (front: bracket moves +Y; side plate at s moves -s)
    pb=[np.array([s*bx,0,z]) for s in(-1,1) for z in PZ]; Jp=[B(p)[1:] for p in pb]; Jx=[B(p)[0] for p in pb]
    js=-B(scr)[1]                                         # pad compression = pre/kp + js q
    t=np.radians(th); f1=np.array([0,-F*np.sin(t),-F*np.cos(t)]); f2=np.array([0,0,-W]); fe=B(PL).T@f1+B(CG).T@f2
    def E(q):
        e=-fe@q; g=-fe.copy(); H=np.eye(6)*1.0
        pen=J@q-G; a=pen>0; f=K*np.maximum(pen,0); e+=.5*(f*pen)[a].sum(); g+=J.T@f; H+=(J[a].T*K[a])@J[a]
        pf=[]
        for A,ax in zip(Jp,Jx):
            d=A@q; m=np.hypot(*d); e+=.5*50*(ax@q)**2; g+=50*(ax@q)*ax; H+=50*np.outer(ax,ax); pf.append(0.)
            if m>play:
                n=d/m; e+=.5*kpin*(m-play)**2; g+=A.T@n*kpin*(m-play); H+=A.T@(kpin*(np.outer(n,n)+(m-play)/m*(np.eye(2)-np.outer(n,n))))@A; pf[-1]=kpin*(m-play)
        cmpr=(pre/kp if kp else 0)+js@q; fs=0.
        if kp and cmpr>0: fs=kp*cmpr; e+=.5*kp*cmpr**2; g+=js*fs; H+=kp*np.outer(js,js)
        return e,g,H,f,pf,fs
    q=np.zeros(6)
    for it in range(400):
        e,g,H,f,pf,fs=E(q); 
        if np.abs(g).max()<1e-3: break
        d=-np.linalg.solve(H,g); st=1.
        while st>1e-9 and E(q+st*d)[0]>e+1e-4*st*(g@d): st/=2
        q=q+st*d
    assert np.abs(g).max()<1,(np.abs(g).max())
    a=T==0; ff=f[a]; pp=P[a]; tot=ff.sum(); z=pp[ff>.02*ff.max(),2] if tot>1 else np.zeros(1); m=max(tot,1e-9)
    return tot,(ff*pp[:,0]).sum()/m,(ff*pp[:,2]).sum()/m,z.min(),z.max(),fs,f[~a].sum(),max(pf),f[a].reshape(34,6).sum(1).max()

L=[]
def line(t=""): print(t); L.append(t)
if __name__=="__main__":
    gap=RB.CLR-RB.LINER_T
    line(f"Contact between the rack bracket and the upright. {W:.0f} N module weight; {RB.XI*2:g} mm inside, {gap:.2f} mm free per side over the liner")
    line("strap angle: 0 = straight down, 90 = toward the user, 180 = up. Forces in kN; x, z = centre of the front-plate contact, bracket z -300..30")
    for lab,pre,kp,play in [("No push screw, 25 mm pins",0,0,.75),("Screw snugged to 0.5 kN, 25 mm pins, soft upright wall",500,5e3,.75),("Screw 0.5 kN, 25 mm pins, stiffer wall",500,10e3,.75),("Screw 0.5 kN, 25.4 mm pins, stiffer wall",500,10e3,.35)]:
        line(); line(f"{lab} (pin play {play:g} mm)")
        line("  strap N | angle | front plate |    x |    z | pad  | side faces | worst pin bore")
        for F in (0,1310,3590):
            for th in ((0,) if F==0 else (0,45,90,135,180)):
                r=solve(th,F,pre,kp,play,gap)
                line(f"  {F:7d} | {th:4d}° | {r[0]/1e3:11.2f} | {r[1]:4.0f} | {r[2]:4.0f} | {r[5]/1e3:4.2f} | {r[6]/1e3:10.2f} | {r[7]/1e3:6.2f}")
    line(); line("GN 631 pad: 3.5 kN static (Halder data sheet for the same part, 22570.0021).")
    open(os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "bracket_contact_output.txt"),"w").write("\n".join(L)+"\n")
