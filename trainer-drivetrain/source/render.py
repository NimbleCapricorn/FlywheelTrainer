import os, sys, math, vtk
import assembly as A
OUT = A.OUT + "/renders"
os.makedirs(OUT, exist_ok=True)

def poly(shape, tol=0.25):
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
    ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.05, 0.05, 0.05); ea.GetProperty().SetLineWidth(1.0)
    actors.append((g, name, a, ea))

def shot(fname, pos, focal, up=(0, 0, 1), hide=(), title="", zoom=1.0, size=(1600, 1200), parallel=False, scale=None, ghost=()):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); r.SetBackground2(0.86, 0.89, 0.93); r.GradientBackgroundOn()
    for g, n, a, ea in actors:
        if g in hide: continue
        a.GetProperty().SetOpacity(0.28 if g in ghost else 1.0)
        r.AddActor(a)
        if g not in ghost: r.AddActor(ea)
    cam = r.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up)
    if parallel:
        cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    r.ResetCameraClippingRange(); cam.Zoom(zoom)
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    if title:
        t = vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(26); t.GetTextProperty().SetColor(0.1, 0.1, 0.1)
        t.SetPosition(20, size[1] - 50); r.AddActor2D(t)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8)
    w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(f"{OUT}/{fname}"); p.SetInputConnection(f.GetOutputPort()); p.Write()
    print("wrote", fname)

C = (-60, -150, -20)
shot("01_iso_user_side.png", (-1350, -1500, 700), C, title="Iso view from the user side (rack upright at back)")
shot("02_iso_gear_side.png", (1400, -1300, 650), (40, -140, 40), title="Gear side: M8325s -> HTD 5M 18:44 -> HTD 8M 22:50 -> drum", zoom=1.25)
shot("03_front.png", (-60, -2500, -20), C, parallel=True, scale=560, title="Front view (from the user)")
shot("04_side_gear.png", (2500, -150, -20), (0, -150, 20), parallel=True, scale=470, title="Side view from +X (gear side)", hide=("exit",))
shot("05_electronics.png", (-1500, -500, 250), (-150, -160, 70), title="Electronics tray (-X side): PSU, ODrive Pro + fan, MCU/ADC, regen clamp, mains box with C14 inlet", zoom=1.4)
shot("06_rope_path_from_below.png", (700, -1300, -900), (-110, -210, -200), hide=("rack", "electronics", "printed"), ghost=("frame",),
     title="Rope path: drum -> level-wind traverse sheave -> load-cell sheave (turned) -> straight down to the carriage (frame ghosted)", zoom=1.35)
shot("07_drive_internals.png", (900, -1000, 900), (20, -140, 60), hide=("electronics", "printed", "rack", "exit"), ghost=("frame",),
     title="Drive internals (frame ghosted, electronics hidden)", zoom=1.3)
shot("08_mains_inlet.png", (-700, 250, 300), (-180, -100, 0), hide=("mains_ref",),
     title="Mains entry: Schurter DD11 C14 inlet (fused, 2-pole switch) in earthed Al box, facing the rack", zoom=1.5)
shot("09_mains_inlet_open.png", (-650, -50, 250), (-180, -100, 0), hide=("mains_ref", "mains_lid"), ghost=("frame", "drive"),
     title="Mains box, lid hidden: inlet body, PE stud, M16 gland to the PSU; LV connector bracket below", zoom=1.7)
# ---- e-stop chain (2026-12-13)
shot("10_lv_panel_estop.png", (-520, 420, 80), (-190, -60, -70), hide=("rack",),
     title="LV panel (faces the rack): M12 12-pin link port with yellow solo shorting plug, M12 8-pin pendant, M8 carriage sensor, LED", zoom=3.2)
shot("11_contactor_inner_face.png", (350, -650, 150), (-118, -185, -95),
     hide=("rack", "drive", "levelwind", "loadcell", "rope", "exit", "printed", "estop_plugs"), ghost=("frame",),
     title="Inner face of the tray: KM1 DC contactor (SW80C-class envelope) and K2 + 22 ohm precharge; K1 relay on the DIN rail outside", zoom=2.2)
