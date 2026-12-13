import os, sys, vtk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carriage as A
OUT = os.environ.get("CARRIAGE_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")) + "/renders"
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
CAR = ("receiver", "carriage", "rope", "platform")
shot("01_layout_iso.png", (-1900, -2100, 1300), (-200, -350, 250), hide=("ghost",),
     title="Layout: drive at its lowest stop, rope drops vertically onto the fixed carriage sheave")
shot("02_side_view.png", (2600, -350, 250), (-150, -350, 250), parallel=True, scale=520, hide=("ghost",),
     title="Side view (from +X): pulls stay in this plane, horizontal to vertical")
shot("03_carriage_iso.png", (XD - 650, YD - 700, 520), (XD, YD - 60, 20), show=CAR, title="Carriage: fixed sheave block in the receiver slot (locked)", zoom=1.5)
shot("04_section.png", (XD + 1500, YD - 60, 20), (XD, YD - 60, 20), parallel=True, scale=190, show=CAR,
     clip=((XD, YD, 0), (-1, 0, 0)), title="Section on the sheave plane: tabs under the lips, front tab against the closed end")
shot("05_pull_range.png", (XD + 1800, YD - 500, 400), (XD, YD - 300, 250), parallel=True, scale=520, show=CAR + ("ghost",),
     title="Pull range in the sheave plane: horizontal (wrap 95) to vertical (wrap 180)")
shot("06_receiver_empty.png", (XD - 450, YD - 600, 520), (XD, YD - 0, -10), show=("receiver", "platform"), zoom=1.9,
     title="Empty receiver: drop the tabs in at the windows, slide 60 mm toward the user, pin clicks into the hole")
shot("07_drive_clearance.png", (XD + 900, YD - 700, 250), (XD, YD, 120), show=("drive", "drive_change") + CAR, ghost=("drive",),
     title="Drive at its lowest stop, 19 mm above the cheeks; load-cell sheave turned 90 deg (in the drive model)", zoom=1.8)
