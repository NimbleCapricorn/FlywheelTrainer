"""3D-printable brackets. Each function returns a solid in LOCAL coordinates:
base (mounting face) on z=0, part grows toward +z, centred on the origin in XY.
Print in PETG or ASA (ASA/PC-CF near the brake resistor or PSU exhaust).
Holes are modelled at clearance size; heat-set inserts noted where used."""
import math
import cadquery as cq

def _wp(): return cq.Workplane("XY")

def odrive_fan_shroud():
    """Shroud over the ODrive Pro (on its heat spreader) carrying a 40x40 fan.
    ODrive Pro needs active cooling above 20 A (datasheet: 20 A free air, 80 A with active cooling)."""
    H = 34.0                      # board stack is 5 + 17.5 = 22.5 mm; 11.5 mm air gap to fan
    outer, inner = 78.0, 72.0     # spreader 68 x 68 assumed
    body = (_wp().rect(outer, outer).extrude(H)
            .faces(">Z").workplane().rect(inner, inner).cutBlind(-(H - 3)))
    body = body.faces("<Z").workplane().rect(inner, inner).cutBlind(-(H - 3))
    # fan opening + M3 (32 mm pattern) on top
    body = body.faces(">Z").workplane().circle(19).cutThruAll()
    body = body.faces(">Z").workplane().rect(32, 32, forConstruction=True).vertices().hole(3.2)
    # exhaust slots on two sides
    for sgn in (-1, 1):
        for k in range(5):
            slot = _wp().box(8, 10, 14).translate((-24 + 12*k, sgn*outer/2, 12))
            body = body.cut(slot)
    # mounting feet with M4 clearance on a 90 x 56 pattern (feet only on the +/-X sides so the
    # shroud stays 78 mm wide)
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = _wp().box(14, 14, 4).translate((sx*45, sy*28, 2))
            body = body.union(foot)
            body = body.cut(_wp().circle(2.2).extrude(10).translate((sx*45, sy*28, -1)))
    return body.val()

def regen_clamp_cover():
    """Finger guard / air guide over the Regen Clamp (48 V terminals, hot heat spreader).
    Brake current at 2 ohm, 52 V is ~26 A, above the 20 A free-air rating -> spreader mounted to metal."""
    H, outer, inner = 28.0, 90.0, 84.0
    body = (_wp().rect(outer, outer).extrude(H)
            .faces("<Z").workplane().rect(inner, inner).cutBlind(-(H - 2.5)))
    for k in range(7):  # vent slots in the lid
        body = body.cut(_wp().box(5, 60, 10).translate((-30 + 10*k, 0, H)))
    for sgn in (-1, 1):  # cable entries
        body = body.cut(_wp().box(30, 10, 14).translate((0, sgn*outer/2, 7)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.union(_wp().box(14, 14, 4).translate((sx*50, sy*50, 2)))
            body = body.union(_wp().box(10, 10, 4).translate((sx*45, sy*45, 2)))
            body = body.cut(_wp().circle(2.2).extrude(10).translate((sx*50, sy*50, -1)))
    return body.val()

def mcu_adc_carrier():
    """Carrier for a Teensy 4.1 (61 x 18 mm, no mounting holes -> cradle) and a 24-bit ADC board
    (ADS1256 / ADS131M0x class; 4 x M3 on 40 x 30 ASSUMED, adjust to the module you buy)."""
    L, W, T = 110.0, 64.0, 4.0
    body = _wp().box(L, W, T).translate((0, 0, T/2))
    # Teensy cradle: two rails, slot 18.4 wide, 62 long, end stop
    for sgn in (-1, 1):
        body = body.union(_wp().box(64, 3, 9).translate((-18, sgn*(9.2 + 1.5), T + 4.5)))
    body = body.union(_wp().box(3, 24.4, 9).translate((-18 - 33.5, 0, T + 4.5)))
    # ADC standoffs
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (36 + sx*15, sy*20, T)
            body = body.union(_wp().circle(3.5).extrude(6).translate(p))
            body = body.cut(_wp().circle(1.6).extrude(12).translate((p[0], p[1], 1)))
    # zip-tie slots for the load-cell cable strain relief
    for sy in (-1, 1):
        body = body.cut(_wp().box(4, 8, 10).translate((52, sy*24, 0)))
    # M4 mounting holes
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(_wp().circle(2.2).extrude(10).translate((sx*(L/2 - 6), sy*(W/2 - 6), -1)))
    return body.val()

def psu_l_bracket():
    """L-bracket for the LRS-600N2-48 side M4 holes (8x M4, max screw depth 6 mm per Mean Well).
    Long slots because the side-hole positions were not legible in the datasheet text; check the
    drawing. Alternatively the PSU's 4 bottom M4 holes (max depth 3 mm) bolt straight to the tray."""
    L, T = 110.0, 5.0
    foot = _wp().box(L, 22, T).translate((0, 11, T/2))
    leg = _wp().box(L, T, 32).translate((0, T/2, 16))
    body = foot.union(leg)
    for k in (-1, 1):  # gusset
        g = (_wp().polyline([(0, 0), (16, 0), (0, 22)]).close().extrude(4)
             .rotate((0, 0, 0), (0, 1, 0), -90).rotate((0, 0, 0), (0, 0, 1), 90)
             .translate((k*(L/2 - 4), T, T)))
        body = body.union(g)
    for xs in (-35, 0, 35):   # slotted holes in the leg (to PSU)
        body = body.cut(_wp().slot2D(14, 4.4).extrude(10).rotate((0, 0, 0), (1, 0, 0), 90)
                        .translate((xs, 8, 20)))
    for xs in (-25, 25):      # tray holes in the foot
        body = body.cut(_wp().circle(2.2).extrude(10).translate((xs, 15, -1)))
    return body.val()

def motor_fan_duct():
    """Duct from an 80 mm fan (M4 on 71.5 mm) to the M8325s can. The motor needs forced air
    for 60 A continuous (ODrive docs: 40 A free air, 60 A forced air)."""
    L = 25.0
    outer = (_wp().rect(80, 80).workplane(offset=L).rect(86, 50).loft())
    inner = (_wp().workplane(offset=-0.01).circle(38).workplane(offset=L + 0.02).rect(80, 44).loft())
    body = outer.cut(inner)
    flange = _wp().rect(80, 80).extrude(4).cut(_wp().circle(38).extrude(4))
    body = body.union(flange)
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(_wp().circle(2.2).extrude(10).translate((sx*35.75, sy*35.75, -1)))
    # tab to bolt onto the O-plate (M5)
    tab = _wp().box(4, 30, 40).translate((-41, 0, 20)).union(_wp().box(6, 30, 4).translate((-40, 0, 2)))
    body = body.union(tab)
    body = body.cut(_wp().circle(2.7).extrude(10).rotate((0, 0, 0), (0, 1, 0), 90).translate((-46, 0, 28)))
    return body.val()

def lv_connector_panel():
    """Low-voltage connector bracket (replaces the old iec_panel, 2026-12-12). Mains now has its own earthed
    metal box; keeping SELV connectors out of it keeps mains and SELV segregated.
    L-bracket: base (z=0..4) screws to the tray with 2 x M4; the upright face (normal +Y in the local frame)
    carries GX16 for the paired-mode CAN + fault loop (16.2), e-stop pendant connector (22.5), status LED (8).
    Local frame: x along the tray (world Z), y along world Y, z = out of the tray (world -X)."""
    L, Wb, T, H = 41.0, 40.0, 4.0, 60.0      # length along tray, base width, thickness, height out of tray
    base = _wp().box(L, Wb, T).translate((0, -Wb/2, T/2))
    face = _wp().box(L, T, H).translate((0, -T/2, H/2))
    gus = (cq.Workplane("YZ").polyline([(-T, T), (-22, T), (-T, 30)]).close().extrude(3).translate((-L/2, 0, 0)))
    body = base.union(face).union(gus)
    for (xc, zc, d) in [(-4, 21, 16.2), (0, 44, 22.5), (15, 21, 8.0)]:     # GX16, e-stop, LED
        body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(d/2, 20, cq.Vector(xc, -10, zc), cq.Vector(0, 1, 0))))
    for xc in (-10, 12):
        body = body.cut(_wp().circle(2.2).extrude(10).translate((xc, -Wb + 9, -1)))
    return body.val()

PRINTED = {
    "odrive_fan_shroud": odrive_fan_shroud,
    "regen_clamp_cover": regen_clamp_cover,
    "mcu_adc_carrier": mcu_adc_carrier,
    "motor_fan_duct": motor_fan_duct,
    "lv_connector_panel": lv_connector_panel,
}
