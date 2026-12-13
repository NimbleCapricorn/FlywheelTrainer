"""Minimal offscreen VTK helpers shared by estop.py (render.py keeps its own copy for the drive)."""
import vtk
def actor_for(shape, colour, tol=0.25):
    vs, tris = shape.tessellate(tol, 0.3)
    pts = vtk.vtkPoints()
    for v in vs: pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3); [cells.InsertCellPoint(i) for i in t]
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); n.Update()
    m = vtk.vtkPolyDataMapper(); m.SetInputData(n.GetOutput())
    a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*colour)
    a.GetProperty().SetSpecular(0.25); a.GetProperty().SetAmbient(0.18); a.GetProperty().SetDiffuse(0.8)
    return a
def shoot(path, actors, pos, focal, title="", zoom=1.0, size=(1600, 1200)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); r.SetBackground2(0.86, 0.89, 0.93); r.GradientBackgroundOn()
    for a in actors: r.AddActor(a)
    cam = r.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(0, 0, 1)
    r.ResetCamera(); cam.Zoom(zoom); r.ResetCameraClippingRange()
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    if title:
        t = vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(26); t.GetTextProperty().SetColor(0.1, 0.1, 0.1)
        t.SetPosition(20, size[1] - 50); r.AddActor2D(t)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    p = vtk.vtkPNGWriter(); p.SetFileName(path); p.SetInputConnection(f.GetOutputPort()); p.Write(); print("wrote", path)
