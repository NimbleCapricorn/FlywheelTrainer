"""Rack bracket shared by the motor drive and the yo-yo module (2026-12-22). One definition: the two assemblies, the cut
files, the drawings and the strength check (yoyo/source/bracket_check.py) all use it.

Rack, as measured by the person 2026-12-22: upright 75 mm over the paint, 200 mm over 4 hole pitches (50 mm pitch).
Holes on all four faces, so the push screw sits midway between two rear holes.
Frame: upright centre X = Y = 0, -Y toward the user, pins along X.

Shape: 10 mm front plate + two 8 mm side plates, welded from OUTSIDE only. An inside fillet would foul the upright's
corner. The front plate overhangs the sides by 9.5 mm so the weld sits in an open, reachable corner. The spine bolts go into
tapped M10 holes: the front plate lies against the upright, so there is no room for nuts.

Rev C (2026-12-24), so the bracket does not mark the rack paint: 77 mm inside for a 0.5 mm self-adhesive liner on both inner side
faces, and a swivel plastic pad on the push screw. The pad is 10 mm high, so the rear bar moved 14 mm back. The front plate has no
pad (person's choice) and the pin holes keep their distance to it."""
import cadquery as cq
from parts import box, cylX, cylY, fuse

UPRIGHT, PITCH = 75.0, 50.0
CLR = 1.0                                      # per side: 77 inside for a 75 upright, room for the liner
LINER_T = 0.65                                 # igus tribo-tape 0.5 + adhesive 0.15 (igus also states 0.21): 0.29-0.35 left per side
LINER_Y = (-UPRIGHT/2 + 1.5, 50.0)             # from just off the weld root to just before the rear bar
T_FRONT, T_SIDE = 10.0, 8.0
Z0, Z1 = -300.0, 30.0
PIN_Z = (-5*PITCH, -1*PITCH)                   # 4 pitches = 200 mm
PIN_BORE = 26.0                                # 25 or 25.4 mm pins; the push screw takes up the play
BOLTS = [(-28.0, 10.0), (28.0, 10.0), (-28.0, -165.0), (28.0, -165.0)]    # M10 to the spine (drive and yo-yo share it)
FRONT_W = 112.0                                # same front plate as rev B
Y_FRONT, Y_REAR = -UPRIGHT/2, 78.0             # side plates run from the front plate's back face to here
BAR_Y0, BAR_T, BAR_Z, BAR_H = 54.0, 20.0, -3.5*PITCH, 60.0    # rear bar 77 x 20 x 60 between the side plates
BAR_L = UPRIGHT + 2*CLR                        # fills the U, so its M8 screws do not pull the side plates onto the upright
LEAD_IN = 2.0                                  # chamfer on the inner rear edges: the U slides on with these edges first
PAD_D, PAD_H, PAD_BALL = 21.0, 10.0, 9.4       # GN 631-21-9,4 (POM) on a GN 632.1-M12 ball-point grub screw
SCREW_L = 63.0
BAR_BOLT_DZ = 18.0
# The upright has holes on all four faces (person, 2026-12-22), so the push screw must land midway between two rear holes.
assert abs((BAR_Z/PITCH) % 1 - 0.5) < 1e-9, "push screw would land in a rear hole"

u = UPRIGHT/2
XI = u + CLR                                   # inner face of a side plate
XO = XI + T_SIDE

def front_plate():
    s = box(-FRONT_W/2, FRONT_W/2, Y_FRONT - T_FRONT, Y_FRONT, Z0, Z1)
    for x, z in BOLTS:
        s = s.cut(cylY(8.5, Y_FRONT - T_FRONT - 1, Y_FRONT + 1, x, z))
    return s

def side_plate(sgn):
    s = box(min(sgn*XI, sgn*XO), max(sgn*XI, sgn*XO), Y_FRONT, Y_REAR, Z0, Z1)
    for z in PIN_Z:
        s = s.cut(cylX(PIN_BORE, -60, 60, 0, z))
    for dz in (-BAR_BOLT_DZ, BAR_BOLT_DZ):
        s = s.cut(cylX(9.0, -60, 60, BAR_Y0 + BAR_T/2, BAR_Z + dz))
    # lead-in chamfer on the inner rear edge
    c = cq.Workplane("XY").polyline([(sgn*XI, Y_REAR - LEAD_IN), (sgn*(XI + LEAD_IN), Y_REAR), (sgn*XI, Y_REAR)]).close().extrude(Z1 - Z0)
    return s.cut(c.translate((0, 0, Z0)).val())

def rear_bar():
    s = box(-BAR_L/2, BAR_L/2, BAR_Y0, BAR_Y0 + BAR_T, BAR_Z - BAR_H/2, BAR_Z + BAR_H/2)
    for dz in (-BAR_BOLT_DZ, BAR_BOLT_DZ):
        for a, b in ((-BAR_L/2 - 1, -BAR_L/2 + 20), (BAR_L/2 - 20, BAR_L/2 + 1)):
            s = s.cut(cylX(6.8, a, b, BAR_Y0 + BAR_T/2, BAR_Z + dz))
    return s.cut(cylY(10.2, BAR_Y0 - 1, BAR_Y0 + BAR_T + 1, 0, BAR_Z))

def weldment():
    return fuse(front_plate(), side_plate(-1), side_plate(1))

def push_screw():
    """GN 632.1-M12-63 ball-point grub screw (simplified). Its ball sits in the pad."""
    y = u + PAD_H + 3.4                        # thread end, pad pressed on the upright
    return fuse(cylY(12, y, u + SCREW_L, 0, BAR_Z), cylY(6, u + 5, y, 0, BAR_Z))

def push_pad():
    """GN 631-21-9,4 thrust pad: a disc that swivels on the ball. O21 stays clear of the 25.5 holes above and below."""
    s = fuse(cylY(PAD_D, u, u + 3, 0, BAR_Z), cylY(12.8, u + 3, u + PAD_H, 0, BAR_Z))
    return s.cut(cylY(6, u + 5, u + PAD_H + 1, 0, BAR_Z))

def liner(sgn):
    """0.5 mm self-adhesive liner on one inner side face, with the pin holes cut out"""
    s = box(min(sgn*XI, sgn*(XI - LINER_T)), max(sgn*XI, sgn*(XI - LINER_T)), LINER_Y[0], LINER_Y[1], Z0 + 1, Z1 - 1)
    for z in PIN_Z:
        s = s.cut(cylX(PIN_BORE + 4, -60, 60, 0, z))
    return s

assert PAD_D/2 < PITCH/2 - 25.5/2, "pad overlaps a rear hole"
assert BAR_Y0 - u >= PAD_H + 3.4 + 2.0, "no room for the pad between the rear bar and the upright"
