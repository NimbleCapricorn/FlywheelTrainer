"""Renders for the drum-direct comparison.  Run: python3 dd_render.py  -> ../renders/*.png
Needs VTK with off-screen rendering (libosmesa6 in the container)."""
import os, sys, math, subprocess, vtk
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "trainer-drivetrain", "source")
OUT = os.path.join(HERE, "..", "renders"); os.makedirs(OUT, exist_ok=True)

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

def actors_for(parts):
    out = []
    for name, s, c, g in parts:
        pd = poly(s)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m)
        a.GetProperty().SetColor(*c); a.GetProperty().SetSpecular(0.25); a.GetProperty().SetSpecularPower(20)
        a.GetProperty().SetAmbient(0.18); a.GetProperty().SetDiffuse(0.8)
        fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff()
        fe.FeatureEdgesOn(); fe.SetFeatureAngle(40)
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.05, 0.05, 0.05)
        out.append((g, name, a, ea))
    return out

def shot(actors, fname, pos, focal, up=(0, 0, 1), hide=(), title="", zoom=1.0, size=(1600, 1200), parallel=False, scale=None, ghost=()):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); r.SetBackground2(0.86, 0.89, 0.93); r.GradientBackgroundOn()
    for g, n, a, ea in actors:
        if g in hide or any(n.startswith(h) for h in hide): continue
        a.GetProperty().SetOpacity(0.25 if g in ghost else 1.0)
        r.AddActor(a)
        if g not in ghost: r.AddActor(ea)
    cam = r.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up)
    if parallel: cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    r.ResetCameraClippingRange(); cam.Zoom(zoom)
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    if title:
        t = vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(26); t.GetTextProperty().SetColor(0.1, 0.1, 0.1)
        t.SetPosition(20, size[1] - 50); r.AddActor2D(t)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(f"{OUT}/{fname}"); p.SetInputConnection(f.GetOutputPort()); p.Write()
    print("wrote", fname)

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which == "all":      # each variant in its own process (assembly.py builds at import)
        for w in ("levelwind", "drum_direct", "head", "platform"):
            subprocess.run([sys.executable, __file__, w], check=True)
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.image as mpimg
        for view in ("iso", "below"):
            fig, ax = plt.subplots(1, 2, figsize=(16, 6.4))
            for a_, v_ in zip(ax, ("levelwind", "drum_direct")):
                a_.imshow(mpimg.imread(f"{OUT}/cmp_{v_}_{view}.png")[60:1150, 250:1350]); a_.axis("off")
            fig.tight_layout(); fig.savefig(f"{OUT}/00_compare_{view}.png", dpi=100); plt.close(fig)
        sys.exit()
    os.environ["OUT"] = "/tmp/dd_unused"
    sys.path.insert(0, SRC)
    if which in ("levelwind", "drum_direct"):
        os.environ["ROPE_PATH"] = which
        import assembly as A
        for i, (n, s, c, g) in enumerate(A.parts):           # show a short rope stub in both, for a fair look
            pass
        act = actors_for([q for q in A.parts if not q[0].startswith("rack_upright")])
        lab = "TODAY: level-wind + load-cell sheave" if which == "levelwind" else "DRUM-DIRECT: D75 drum, rope straight down"
        C = (-60, -160, -120)
        shot(act, f"cmp_{which}_iso.png", (-1300, -1650, 450), C, hide=("mains_ref",), title=lab, zoom=1.05)
        shot(act, f"cmp_{which}_front.png", (-60, -2600, -120), C, parallel=True, scale=520, hide=("mains_ref",), title=lab + " (front)")
        shot(act, f"cmp_{which}_below.png", (600, -1400, -1100), (-60, -190, -150), hide=("electronics", "printed", "estop", "estop_plugs", "mains_lid", "mains_ref"),
             ghost=("frame",), title=lab + " (from below, frame ghosted)", zoom=1.2)
    elif which == "head":
        sys.path.insert(0, HERE); os.environ["MOUNT_OUT"] = "/tmp/dd_head_unused"
        import dd_head as M
        act = actors_for([q for q in M.parts if not q[0].startswith("DRIVE rack_upright")])
        shot(act, "head_iso.png", (-1700, -1900, 200), (0, -190, -120), hide=("ghost",),
             title="Drum-direct drive with the swivel head (row pose); socket ring bolted under the bottom plate", zoom=1.0)
        shot(act, "head_fly_sweep.png", (-1100, -1300, 300), (0, -190, -380), ghost=("drive",),
             title="Swivel head: fly sweep and face pull (ghosted); rope drops 450 mm from the drum", zoom=1.3)
        shot(act, "head_side.png", (2500, -190, -250), (0, -190, -250), parallel=True, scale=430, hide=("ghost",),
             title="Side view: head sheave 450 mm below the drum axis, horizontal exit 490 mm below")
    elif which == "platform":
        os.environ["DRIVE_EXIT"] = "straight_from_drum"; os.environ["CARRIAGE_OUT"] = "/tmp/dd_plat_unused"
        sys.path.insert(0, os.path.join(HERE, "..", "..", "carriage", "source"))
        import carriage as K
        act = actors_for(K.parts)
        shot(act, "platform_side.png", (2600, -350, 250), (0, -350, 250), parallel=True, scale=520, hide=("ghost",),
             title="Platform carriage, drive at its lowest stop: rope drops 369 mm drum to sheave (2.7 deg worst fleet)")
        shot(act, "platform_iso.png", (-1500, -1900, 900), (0, -300, 200), title="Drum-direct drive over the platform carriage", zoom=1.1)
