"""Rack bracket shared by the motor drive and the yo-yo module (2026-12-22). One definition: the two assemblies, the cut
files, the drawings and the strength check (yoyo/source/bracket_check.py) all use it.

Rack, as measured by the person 2026-12-22: upright 75 mm over the paint, 200 mm over 4 hole pitches (50 mm pitch).
Holes on all four faces, so the push screw sits midway between two rear holes.
Frame: upright centre X = Y = 0, -Y toward the user, pins along X.

Shape: 10 mm front plate + two 8 mm side plates, welded from OUTSIDE only. An inside fillet would foul the upright's
corner. The front plate overhangs the sides by 10 mm so the weld sits in an open, reachable corner. The spine bolts go into
tapped M10 holes: the front plate lies against the upright, so there is no room for nuts."""
from parts import box, cylX, cylY, fuse

UPRIGHT, PITCH = 75.0, 50.0
CLR = 0.5                                      # per side: 76 inside for a 75 upright
T_FRONT, T_SIDE = 10.0, 8.0
Z0, Z1 = -300.0, 30.0
PIN_Z = (-5*PITCH, -1*PITCH)                   # 4 pitches = 200 mm
PIN_BORE = 26.0                                # 25 or 25.4 mm pins; the push screw takes up the play
BOLTS = [(-28.0, 10.0), (28.0, 10.0), (-28.0, -165.0), (28.0, -165.0)]    # M10 to the spine (drive and yo-yo share it)
FRONT_W = UPRIGHT + 2*CLR + 2*T_SIDE + 20.0    # 112
Y_FRONT, Y_REAR = -UPRIGHT/2, 64.0             # side plates run from the front plate's back face to here
BAR_Y0, BAR_T, BAR_Z, BAR_H = 40.0, 20.0, -3.5*PITCH, 60.0    # rear bar 75 x 20 x 60 between the side plates
BAR_L = UPRIGHT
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
    return s

def rear_bar():
    s = box(-BAR_L/2, BAR_L/2, BAR_Y0, BAR_Y0 + BAR_T, BAR_Z - BAR_H/2, BAR_Z + BAR_H/2)
    for dz in (-BAR_BOLT_DZ, BAR_BOLT_DZ):
        for a, b in ((-BAR_L/2 - 1, -BAR_L/2 + 20), (BAR_L/2 - 20, BAR_L/2 + 1)):
            s = s.cut(cylX(6.8, a, b, BAR_Y0 + BAR_T/2, BAR_Z + dz))
    return s.cut(cylY(10.2, BAR_Y0 - 1, BAR_Y0 + BAR_T + 1, 0, BAR_Z))

def weldment():
    return fuse(front_plate(), side_plate(-1), side_plate(1))

def push_screw():
    return cylY(12, u, u + 30, 0, BAR_Z)
