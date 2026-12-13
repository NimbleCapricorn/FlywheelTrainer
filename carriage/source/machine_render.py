import os, sys, vtk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import machine_head as A
OUT = os.environ.get("MOUNT_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "machine_mount")) + "/renders"
os.makedirs(OUT, exist_ok=True)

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

actors = []
for name, s, c, g in A.parts:
    pd = poly(s)
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
    a = vtk.vtkActor(); a.SetMapper(m)
    a.GetProperty().SetColor(*c); a.GetProperty().SetSpecular(0.25); a.GetProperty().SetSpecularPower(20)
    a.GetProperty().SetAmbient(0.18); a.GetProperty().SetDiffuse(0.8)
    fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40)
    em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
    ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.05, 0.05, 0.05)
    actors.append((g, name, a, ea))

def shot(fname, pos, focal, up=(0, 0, 1), hide=(), show=None, title="", zoom=1.0, size=(1600, 1200), parallel=False, scale=None, ghost=(), clip=None):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); r.SetBackground2(0.86, 0.89, 0.93); r.GradientBackgroundOn()
    for g, n, a, ea in actors:
        if g in hide or (show is not None and g not in show): continue
        a.GetProperty().SetOpacity(0.25 if g in ghost else 1.0)
        if clip is not None:
            pl = vtk.vtkPlane(); pl.SetOrigin(*clip[0]); pl.SetNormal(*clip[1])
            for act in (a, ea):
                mp = act.GetMapper(); mp.RemoveAllClippingPlanes(); mp.AddClippingPlane(pl)
        r.AddActor(a)
        if g not in ghost: r.AddActor(ea)
    cam = r.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up)
    if parallel: cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    r.ResetCameraClippingRange(); cam.Zoom(zoom)
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    if title:
        t = vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(26); t.GetTextProperty().SetColor(0.1, 0.1, 0.1)
        t.SetPosition(20, size[1] - 50); r.AddActor2D(t)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8)
    w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(f"{OUT}/{fname}"); p.SetInputConnection(f.GetOutputPort()); p.Write()
    for g, n, a, ea in actors:
        a.GetMapper().RemoveAllClippingPlanes(); ea.GetMapper().RemoveAllClippingPlanes()
    print("wrote", fname)

XD, YD = A.XD, A.YD
M = ("hanger", "cartridge", "swivel", "head", "rope")
shot("01_mount_iso.png", (XD - 1300, YD - 1500, 300), (XD + 60, YD, -330), hide=("ghost",), zoom=1.3,
     title="Swivel head under the drive: rope drops from the load-cell sheave through the hollow swivel shaft")
shot("02_mount_closeup.png", (XD - 700, YD - 650, -250), (XD, YD, -470), show=M + ("drive",), ghost=("drive",), zoom=1.6,
     title="Hanger, socket ring, clipped-in cartridge and swivel head (drive ghosted)")
shot("03_section.png", (XD, YD - 1500, -430), (XD, YD, -430), parallel=True, scale=210, show=M + ("drive",), ghost=("drive",),
     clip=((XD, YD, 0), (0, 1, 0)), title="Section on the rope line: spigot in the ring, 32010 X pair, hollow shaft, sheave")
shot("04_fly_sweep.png", (XD, YD, 900), (XD, YD - 150, -500), up=(0, 1, 0), parallel=True, scale=520, show=M + ("ghost",), ghost=("ghost",),
     title="From above: the head follows the pull direction (row, fly sweep, face pull)")
