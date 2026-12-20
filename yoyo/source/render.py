"""Renders for the yo-yo module: python3 render.py  (needs vtk + offscreen GL). Writes ../renders/*.png"""
import os, sys, math, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "carriage", "source"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import vtk
import cadquery as cq
from cadquery import Vector as V
import yoyo as Y
if Y.ARC:
    os.environ["HANGER_PATTERN"] = "yoyo_arc"      # hanger holes on the bottom plate's prongs (180-degree exit)
import machine_head as MH
import carriage as CR
from parts import box
OUT = os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "renders"); os.makedirs(OUT, exist_ok=True)

def poly(shape, tol=0.3):
    vs, tris = shape.tessellate(tol, 0.3)
    pts = vtk.vtkPoints()
    for v in vs: pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3); [cells.InsertCellPoint(i) for i in t]
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); n.Update()
    return n.GetOutput()

def actors_for(items):
    out = []
    for name, s, c, g in items:
        pd = poly(s)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*c)
        a.GetProperty().SetSpecular(0.25); a.GetProperty().SetAmbient(0.18); a.GetProperty().SetDiffuse(0.8)
        fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40)
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.05, 0.05, 0.05)
        out.append((g, name, a, ea))
    return out

def shot(fname, acts, pos, focal, title="", zoom=1.0, ghost=(), hide=(), clip=None, size=(1600, 1200), up=(0, 0, 1)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); r.SetBackground2(0.86, 0.89, 0.93); r.GradientBackgroundOn()
    for g, n, a, ea in acts:
        if g in hide: continue
        a.GetProperty().SetOpacity(0.22 if g in ghost else 1.0)
        for act in (a, ea):
            act.GetMapper().RemoveAllClippingPlanes()
            if clip is not None:
                pl = vtk.vtkPlane(); pl.SetOrigin(*clip[0]); pl.SetNormal(*clip[1]); act.GetMapper().AddClippingPlane(pl)
        r.AddActor(a)
        if g not in ghost: r.AddActor(ea)
    cam = r.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up)
    r.ResetCameraClippingRange(); cam.Zoom(zoom)
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    if title:
        t = vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(24); t.GetTextProperty().SetColor(0.1, 0.1, 0.1)
        t.SetPosition(20, size[1] - 46); r.AddActor2D(t)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(f"{OUT}/{fname}"); p.SetInputConnection(f.GetOutputPort()); p.Write(); print("wrote", fname)

XR, YS = Y.XR, Y.YS
mod = [p for p in Y.parts]
A1 = actors_for(mod)
F = (XR - 40, YS + 40, -20)
shot("01_iso_user_side.png", A1, (XR - 1300, YS - 1500, 700), F, zoom=1.25, ghost=("retrofit", "guard", "guard_lid"),
     title="Yo-yo module on the rack bracket: discs outboard, strap reel on the drive's drop line, motor stage ghosted (later)")
shot("02_iso_open.png", A1, (XR - 1200, YS - 1100, 450), (XR - 60, YS, 0), zoom=1.9, hide=("guard", "guard_lid", "rack"), ghost=("retrofit", "guard", "guard_lid"),
     title="Guards off: disc stack on a pinned hub, slip pack around the strap reel, UCF205 flange units")
shot("03_section.png", A1, (XR - 60, YS - 1400, 0), (XR - 60, YS, 0), zoom=1.6, hide=("rack", "retrofit", "guard_lid"), ghost=("guard",),
     clip=((0, YS, 0), (0, 1, 0)),
     title="Section on the shaft axis: fixed flange | facing | REEL | facing | pressure plate | Belleville | KM5 nut")

# ---------- machine head scene (drive frame): swap the head's rope sheave for the strap roller
head_items = [p for p in MH.parts if p[3] in ("hanger", "cartridge", "swivel", "head") and not p[0].startswith("sheave_D80")]
sh = [p for p in MH.parts if p[0].startswith("sheave_D80")][0][1]
bb = sh.BoundingBox(); C = (bb.center.x, bb.center.y, bb.center.z)
head_items.append(("strap_roller (replaces the rope sheave)", Y.strap_roller(C), Y.STRAP if False else (0.55, 0.57, 0.60), "head"))
Rp = 40.0
r_out = Y.GEO["strap_radius_shown"]
th = math.radians(MH.P["wrap_deg"])
pts = [(YS - r_out, 0.0), (C[1] + Rp, C[2])]
pts += [(C[1] + Rp*math.cos(th*i/12), C[2] - Rp*math.sin(th*i/12)) for i in range(1, 13)]
d = (-math.sin(th), -math.cos(th)); e = (pts[-1][0] + d[0]*700, pts[-1][1] + d[1]*700); pts.append(e)
strap_h = Y.strap_path(pts, XR)
items_h = [p for p in mod if p[3] not in ("strap",)] + head_items + [("strap", strap_h, Y.STRAP, "strap"),
           ("handle", cq.Solid.makeTorus(30, 6, V(XR, e[0], e[1]), V(0, 0, 1)), Y.BLACK, "strap")]
A2 = actors_for(items_h)
shot("04_machine_head_row.png", A2, (XR - 1500, YS - 1300, 100), (XR, YS - 250, -380), zoom=1.2, ghost=("retrofit", "guard", "guard_lid"),
     title="Rows / flies / face pulls: the existing swivel head bolts under the yo-yo frame (hanger re-drilled to the prong pattern); strap roller instead of the sheave" if Y.ARC else "(same hanger pattern); strap roller instead of the sheave")

# ---------- platform scene (carriage frame: Z = 0 platform top), module at its lowest stop
dz = -CR.plat_t + CR.P["drive_min_above_floor"] - Y.GEO["guard_lowest_z"]
plat_items = [p for p in CR.parts if p[3] in ("platform", "receiver", "carriage") and not p[0].startswith("sheave_D80")]
Cc = (CR.XD, CR.YS, CR.ZC)
plat_items.append(("strap_roller", Y.strap_roller(Cc), (0.55, 0.57, 0.60), "carriage"))
th = math.radians(CR.P["wrap_deg"])
pts = [(YS - r_out, dz), (Cc[1] + Rp, Cc[2])] + [(Cc[1] + Rp*math.cos(th*i/12), Cc[2] - Rp*math.sin(th*i/12)) for i in range(1, 13)]
d = (-math.sin(th), -math.cos(th)); e = (pts[-1][0] + d[0]*900, pts[-1][1] + d[1]*900); pts.append(e)
items_p = [(n, s.translate(V(0, 0, dz)), c, g) for (n, s, c, g) in mod if g not in ("strap", "rack")] + plat_items
items_p += [("strap", Y.strap_path(pts, XR), Y.STRAP, "strap"),
            ("handle", cq.Solid.makeTorus(30, 6, V(XR, e[0], e[1]), V(0, 0, 1)), Y.BLACK, "strap"),
            ("rack", [p for p in CR.parts if p[3] == "rack"][0][1], (0.15, 0.20, 0.35), "rack")]
A3 = actors_for(items_p)
shot("05_platform_lowest_stop.png", A3, (XR - 1700, YS - 1900, 900), (XR, YS - 300, 250), zoom=1.15, ghost=("retrofit", "guard", "guard_lid"),
     title=f"Squats / deadlifts: module at its lowest stop (guard 200 mm off the floor), strap to the platform carriage")
shot("06_retrofit.png", A1, (XR + 900, YS - 1300, 700), (XR + 80, YS, 80), zoom=1.7, hide=("rack",), ghost=("guard", "guard_lid"),
     title="Motor-ready: plain pulley seat (taper-lock pulley) + 4 x M8 bracket holes now; 22T:72T 8M stage + M8325s bolt on later")

# ---------- 180-degree exit (2026-12-19)
if Y.ARC:
    poses = [(0, +1), (45, -1), (90, -1), (135, +1), (180, +1)]
    fan = [(n, s, c, g) for (n, s, c, g) in mod if g != "strap"]
    for th, sd in poses:
        fan.append((f"strap {th}", Y.strap_leg(th, length=650.0, side=sd), Y.STRAP, "strap"))
    A4 = actors_for(fan)
    shot("07_exit_fan_side.png", A4, (XR + 1800, YS - 150, 0), (XR, YS - 230, 0), zoom=1.3, up=(0, 0, 1),
         hide=("rack", "guard", "guard_lid", "retrofit", "discs", "hub"), clip=((XR + 11, 0, 0), (-1, 0, 0)),
         title="Section on the strap plane: the strap may leave anywhere from straight down to straight up (5 poses shown)")
    shot("08_exit_open_iso.png", A4, (XR + 1000, YS - 1500, 800), (XR, YS - 120, 20), zoom=1.7, hide=("rack",), ghost=("retrofit", "guard", "guard_lid"),
         title="Front and top opened: 26 mm slot (10 mm front strips, top cover, forked bottom plate)")
