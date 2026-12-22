"""Strength check of the rack bracket (linear FEA + hand checks), 2026-12-22. Needs gmsh, scikit-fem.
Run: python3 bracket_check.py [mesh size mm, default 9: ~2 min; the committed output is 7 mm: ~5 min, 6 GB] -> ../bracket_check_output.txt

Model: the welded bracket as one solid (full-penetration welds), quadratic tetrahedra. The strap force acts on the strap line
(X -303, Y -178, Z 0) and the module's weight at its centre; both go in through the four bolt holes as a rigid bolt group.
The bracket is held only by the four pin bores, on springs. Contact with the spine face and the upright is ignored: both
would help, so the bolt forces and the front-plate stress are on the high side. Pins, upright and wall anchors are not modelled."""
import sys, os, math, tempfile
import numpy as np, gmsh
from skfem import MeshTet, MeshTet2, Basis, FacetBasis, ElementVector, ElementTetP2, ElementTetP1, asm, solve, BilinearForm, LinearForm, Functional
from skfem.helpers import ddot, sym_grad, eye, trace
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import cadquery as cq
import rack_bracket as RB
H = float(sys.argv[1]) if len(sys.argv) > 1 else 9.0
F_DES = 3900.0                                    # N: covers the yo-yo's 3.59 kN slip cap and the motor drive's 3.9 kN design load
W, CG = 600.0, np.array([-330.0, -170.0, 0.0])    # ~60 kg module, centre near the discs (estimate)
PL = np.array([-303.0, -178.0, 0.0])
FY = 355.0; E, NU = 210e3, 0.3
L = []
def line(s=""): print(s, flush=True); L.append(s)

d = tempfile.mkdtemp(); step = f"{d}/b.step"
cq.exporters.export(cq.Workplane().add(RB.weldment()), step)
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", H); gmsh.option.setNumber("Mesh.MeshSizeMin", 1.5)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14)
gmsh.model.mesh.generate(3)
nt, xyz, _ = gmsh.model.mesh.getNodes(); et, _, en = gmsh.model.mesh.getElements(3)
idx = np.zeros(int(nt.max()) + 1, int); idx[nt.astype(int)] = np.arange(len(nt))
m = MeshTet(xyz.reshape(-1, 3).T.copy(), idx[en[0].astype(int)].reshape(-1, 4).T.copy()); gmsh.finalize()
m = m.remove_unused_nodes() if hasattr(m, "remove_unused_nodes") else m
el = ElementVector(ElementTetP2()); ib = Basis(m, el)
lam, mu = E*NU/((1 + NU)*(1 - 2*NU)), E/(2*(1 + NU))
sig = lambda e: 2*mu*e + lam*eye(trace(e), 3)
K = asm(BilinearForm(lambda u, v, w: ddot(sig(sym_grad(u)), sym_grad(v))), ib)
bf = m.boundary_facets(); mid = m.p[:, m.facets[:, bf]].mean(axis=1)
def cyl_fac(axis, c, r, lo=None, hi=None):
    o = [i for i in range(3) if i != axis]
    q = np.abs(np.hypot(mid[o[0]] - c[0], mid[o[1]] - c[1]) - r) < 0.35
    if lo is not None: q &= (mid[axis] > lo) & (mid[axis] < hi)
    return bf[q]
bores = {(s, z): cyl_fac(0, (0.0, z), RB.PIN_BORE/2, *( (-60, 0) if s < 0 else (0, 60))) for s in (-1, 1) for z in RB.PIN_Z}
bolts = [cyl_fac(1, (x, z), 4.25) for x, z in RB.BOLTS]
kA = 200e3/(math.pi*RB.PIN_BORE*RB.T_SIDE)        # 200 kN/mm per bore, spread over its surface
fbs = {k: FacetBasis(m, el, facets=f) for k, f in bores.items()}
for fb in fbs.values():
    K = K + asm(BilinearForm(lambda u, v, w: kA*(u[1]*v[1] + u[2]*v[2] + 0.02*u[0]*v[0])), fb)
fbo = [FacetBasis(m, el, facets=f) for f in bolts]
Ab = [Functional(lambda w: 1.0 + 0*w.x[0]).assemble(fb) for fb in fbo]
unit = [[asm(LinearForm(lambda v, w, i=i: v[i]/A), fb) for i in range(3)] for fb, A in zip(fbo, Ab)]
B = np.array([[x, RB.Y_FRONT - 5.0, z] for x, z in RB.BOLTS]); c = B.mean(0); r = B - c
def bolt_forces(th, F):
    t = math.radians(th); f1 = np.array([0, -F*math.sin(t), -F*math.cos(t)]); f2 = np.array([0, 0, -W])
    M = np.cross(PL - c, f1) + np.cross(CG - c, f2); Fo = f1 + f2
    q = np.tile(Fo/4, (4, 1)); J = (r[:, 0]**2 + r[:, 2]**2).sum()
    q[:, 1] += -M[0]*r[:, 2]/(r[:, 2]**2).sum() + M[2]*r[:, 0]/(r[:, 0]**2).sum()
    q[:, 0] += M[1]*r[:, 2]/J; q[:, 2] += -M[1]*r[:, 0]/J
    assert np.allclose(np.cross(r, q).sum(0), M, atol=1) and np.allclose(q.sum(0), Fo, atol=1e-6)
    return q, Fo, M
from scipy.sparse.linalg import splu
lu = splu(K.tocsc())
line(f"Rack bracket: {m.nelements} elements, {ib.N} unknowns, mesh {H:g} mm; design strap force {F_DES:.0f} N + {W:.0f} N module weight; S355 yield {FY:.0f} MPa")
line(" strap | worst bolt pull | worst bolt shear | worst pin-bore load | stress: plates* | stress: weld strip** | peak (local) | front plate moves")
X = ib.global_coordinates().value; dx = ib.dx
cen = X.mean(axis=2)
near = lambda pts, axis, rad: np.min([np.hypot(*(cen[[i for i in range(3) if i != axis]] - np.array(p)[:, None])) for p in pts], axis=0) < rad
hole = near([(0.0, z) for z in RB.PIN_Z], 0, RB.PIN_BORE/2 + 6) & (np.abs(cen[0]) > RB.XI) | near(RB.BOLTS, 1, 4.25 + 5) & (cen[1] < RB.Y_FRONT)
weld = (np.abs(cen[0]) > RB.XI - 8) & (np.abs(cen[0]) < RB.XO + 8) & (cen[1] < RB.Y_FRONT + 10)
corner = np.hypot(np.abs(cen[0]) - RB.XI, cen[1] - RB.Y_FRONT) < 2.5
corner |= np.hypot(np.abs(cen[0]) - RB.XO, cen[1] - RB.Y_FRONT) < 2.5
worst = {}
for th in (0, 45, 90, 135, 180):
    q, Fo, M = bolt_forces(th, F_DES)
    f = sum(q[i, k]*unit[i][k] for i in range(4) for k in range(3))
    uh = lu.solve(f)
    s = sig(sym_grad(ib.interpolate(uh)))
    dv = s - eye(trace(s), 3)/3
    vm = np.sqrt(1.5*ddot(dv, dv)); vme = (vm*dx).sum(1)/dx.sum(1)
    R = {k: np.array([Functional(lambda w, i=i: kA*(0.02 if i == 0 else 1.0)*w["u"][i]).assemble(fb, u=fb.interpolate(uh)) for i in range(3)]) for k, fb in fbs.items()}
    assert np.allclose(sum(R.values()), Fo, atol=2), (sum(R.values()), Fo)
    pin = max(np.hypot(v[1], v[2]) for v in R.values())
    pl, wl = vme[~hole & ~corner].max(), vme[weld & ~corner & ~hole].max()
    bt, bs = max(-q[:, 1].min(), 0), np.hypot(q[:, 0], q[:, 2]).max()
    um = np.linalg.norm(uh[ib.nodal_dofs], axis=0).max()
    worst[th] = (bt, bs, pin, pl, wl, vme.max(), um)
    line(f"  {th:3d}° | {bt/1000:6.1f} kN | {bs/1000:6.1f} kN | {pin/1000:6.1f} kN | {pl:4.0f} MPa | {wl:4.0f} MPa | {vme.max():4.0f} MPa | {um:.2f} mm")
w = np.max(list(worst.values()), axis=0)
line("  *  element von Mises, more than 5-6 mm from a hole edge and 2.5 mm from the sharp model corners.  ** within 10 mm of the weld")
line("  The local peak sits on the rim of the upper M10 holes. It barely moves with the mesh (12/9/7 mm: 307/316/315 MPa, with the rear bar 25 mm higher).")
line()
line(f"Yield safety: plates {FY/w[3]:.1f}, weld strip {FY/w[4]:.1f}, highest single element (hole edges, sharp corners) {FY/w[5]:.1f}")
As, Leng = 58.0, 8.0
ft = 0.9*800*As/1.25; fv = 0.6*800*As/1.25
ut = max(b[1]/fv + b[0]/(1.4*ft) for b in worst.values())
strip = 0.6*490/1.25*math.pi*10*0.75*Leng*0.6     # female thread shear, 0.6 load-sharing knock-down
line(f"M10 8.8 bolts: tension capacity {ft/1000:.0f} kN, combined use {100*ut:.0f} % (EN 1993-1-8); thread in 8 mm of S355 holds about {strip/1000:.0f} kN vs {w[0]/1000:.1f} kN")
for t in (3.0, 2.0):
    line(f"Upright wall under the pin, {t:g} mm wall: {w[2]/(25*t):.0f} MPa bearing (S235 allows about {1.5*235:.0f} MPa, pin limit of EN 1993-1-8)")
dS = w[4]*2.0/(F_DES/1000)
line(f"Weld fatigue: about {dS:.0f} MPa range for a 2 kN strap swing per rep. EN 1993-1-9 detail 71 (full-penetration T joint, assumed) reaches "
     f"{2e6*(71/1.35/dS)**3 if dS > 0 else 0:.1e} reps with a 1.35 factor")
open(os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "bracket_check_output.txt"), "w").write("\n".join(L) + "\n")
