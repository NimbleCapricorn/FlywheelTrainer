"""Virtual (motor-emulated) yo-yo flywheel for one trainer machine: control law + plant simulation.

Run:  python3 sim.py            -> results.json, plots in ../plots/
Model, rope coordinate x (m), payout positive:
  plant      (m_drive + m_user) dv/dt = F_user - F_motor          rope rigidly taut, user mass rides on it
  load cell  T = F_motor + m_drive dv/dt (+ noise, 1 kHz, 100 Hz low-pass)
  virtual    flywheel surface speed w (signed), virtual arc p:  v_ref = g(p) w,  m_v dw/dt = T_used g(p)
             g(p) = -tanh((p - L)/r_t)  -> +1 on the pull-out, -1 on the rewind, smooth yo-yo turnaround at x = L
  motor      F_motor = T_meas + K (v - v_ref), clamped to [F_min, F_cap], F_motor*v <= V^2/R_brake (regen) and <= P_draw_cap (motoring)
             When the clamp is active the model is re-synced to the measured rope speed (anti-windup).
This is admittance control: the load cell drives the virtual dynamics and the ODrive velocity loop tracks them.
"""
import math, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.environ.get("OUT", os.path.join(HERE, ".."))

# ------------------------------------------------------------------ drive constants (from trainer-drivetrain/)
DRIVE = dict(
    r_rope=0.028,          # m, rope centreline radius on the drum
    ratio=50/22*44/18,     # 5.56
    Kt=0.083,              # Nm/A, M8325s
    R_phase_eq=0.036,      # ohm-equivalent so that P_cu = R*I^2 gives ~130 W at 60 A (earlier estimate, measure)
    m_drive=19.0,          # kg felt at the rope (rotor + belts + drum, ESTIMATE until Q1 is measured)
    F_cap=1310.0,          # N, motor peak (6.6 Nm), <= 3 s
    F_cont=992.0,          # N, motor continuous with forced air
    F_min=30.0,            # N, minimum rope tension so the rope never goes slack
    P_draw_cap=1100.0,     # W mechanical while motoring (eccentric): PSU 1.2 kW burst minus copper loss
    R_brake=1.0,           # ohm. RECOMMENDED change from 2 ohm: 52 A at 52 V, inside the clamp's 80 A / 3 s peak
    V_bus=52.0,
    rope_out_max=2.64,     # m, 15 working wraps on the drum
)
CTRL = dict(dt=0.001, f_vel=30.0, f_lc=100.0, lc_noise=2.0, r_t_min=0.05, m_user_assumed=80.0, turn_margin=0.7)

def _longest(mask):
    best = run = 0
    for m in mask:
        run = run + 1 if m else 0; best = max(best, run)
    return best

def amps(F): return F*DRIVE["r_rope"]/DRIVE["ratio"]/DRIVE["Kt"]

def simulate(name, m_v, L, m_user, F_pull, T_pull, F_user_max, reps=3, x_stop_frac=0.12, seed=1):
    d, c = DRIVE, CTRL
    rng = np.random.default_rng(seed)
    dt = c["dt"]; K = d["m_drive"]*2*math.pi*c["f_vel"]
    a_lc = 1 - math.exp(-2*math.pi*c["f_lc"]*dt)
    x = v = 0.0; T_f = d["F_min"]; F_m = d["F_min"]
    p, w = 0.0, 0.0; r_t = c["r_t_min"]; in_turn = False
    phase, t_ph, rep = "pull", 0.0, 0
    sat_prev = False
    log = {k: [] for k in ("t", "x", "v", "v_ref", "T", "F_m", "P_bus", "F_user", "sat")}
    t = 0.0
    while rep < reps and t < 30:
        # ---------------- user (behavioural model)
        if phase == "pull":
            F_u = F_pull*math.sin(math.pi*min(t_ph/T_pull, 1.0)) + d["F_min"]
            if t_ph >= T_pull or x >= L: phase, t_ph = "ride", 0.0   # a person stops pulling at the end of their ROM
        elif phase == "ride":                       # relax, let the virtual flywheel carry the rope through the turnaround
            F_u = d["F_min"] + 20
            if v < 0: phase, t_ph = "brake", 0.0
        else:                                        # eccentric: brake to stop at x_stop
            x_stop = x_stop_frac*L
            need = m_v*v*v/(2*max(x - x_stop, 0.03))   # tension that stops the virtual flywheel at x_stop
            F_u = min(F_user_max, need + d["F_min"])
            if v > -0.15 and x < 0.5*L:                # nearly stopped: start the next pull at once
                rep += 1; phase, t_ph = "pull", 0.0
        # ---------------- load cell
        T_meas = T_f
        # ---------------- virtual flywheel (admittance model)
        g = -math.tanh((p - L)/r_t)
        if not in_turn:                               # size the turnaround radius from the current speed, frozen inside it
            r_t = max(c["r_t_min"], (d["m_drive"] + c["m_user_assumed"])*w*w/(c["turn_margin"]*d["F_cap"]))
            if abs(p - L) < 3*r_t: in_turn = True
        elif abs(p - L) > 3*r_t: in_turn = False
        T_used = T_meas - d["F_min"]                  # the bias tension is not felt as flywheel load
        w += T_used*g/m_v*dt
        # the virtual arc follows the REAL rope while the motor is saturated, so the turnaround stays at x = L
        p += (v/g if (sat_prev and abs(g) > 0.2) else w)*dt
        v_ref = g*w
        # ---------------- motor (ODrive velocity loop with torque + power limits)
        F_cmd = T_meas + K*(v - v_ref)
        F_hi = d["F_cap"]
        P_regen_cap = d["V_bus"]**2/d["R_brake"]            # what the clamp + resistor can dump
        if v > 1e-3:  F_hi = min(F_hi, P_regen_cap/v)        # rope paying out: motor regenerates
        if v < -1e-3: F_hi = min(F_hi, d["P_draw_cap"]/-v)   # rope reeling in: motor draws from the PSU
        F_m = min(max(F_cmd, d["F_min"]), max(F_hi, d["F_min"]))
        sat = F_m != F_cmd
        sat_prev = sat
        if sat and abs(g) > 0.2 and abs(v/g) < abs(w):   # anti-windup: re-sync, but never ADD virtual energy
            w = v/g
        # ---------------- plant
        acc = (F_u - F_m)/(d["m_drive"] + m_user)
        v += acc*dt; x += v*dt
        T_true = F_m + d["m_drive"]*acc
        T_f += a_lc*(T_true + rng.normal(0, c["lc_noise"]) - T_f)
        I = amps(F_m)
        P_cu = d["R_phase_eq"]*I*I
        P_bus = -F_m*v + P_cu                         # + = drawn from the bus (motoring), - = regenerated into it
        for k, val in zip(log, (t, x, v, v_ref, T_true, F_m, P_bus, F_u, sat)): log[k].append(val)
        t += dt; t_ph += dt
    A = {k: np.array(vv) for k, vv in log.items()}
    regen = -np.clip(A["P_bus"], None, 0); draw = np.clip(A["P_bus"], 0, None)
    Tdur = A["t"][-1]
    res = dict(name=name, m_virtual_kg=m_v, ROM_m=L, m_user_kg=m_user, reps=rep,
               peak_rope_force_N=float(A["T"].max()), peak_motor_force_N=float(A["F_m"].max()),
               peak_motor_current_A=float(amps(A["F_m"].max())),
               peak_speed_ms=float(np.abs(A["v"]).max()), max_rope_out_m=float(A["x"].max()),
               peak_regen_W=float(regen.max()), peak_draw_W=float(draw.max()),
               regen_J_per_rep=float(regen.sum()*CTRL["dt"]/max(rep, 1)),
               draw_J_per_rep=float(draw.sum()*CTRL["dt"]/max(rep, 1)),
               avg_resistor_W=float(regen.sum()*CTRL["dt"]/Tdur), avg_psu_W=float(draw.sum()*CTRL["dt"]/Tdur),
               time_saturated_pct=float(100*A["sat"].mean()),
               longest_above_F_cont_s=float(_longest(A["F_m"] > DRIVE["F_cont"])*CTRL["dt"]),
               rms_speed_error_ms=float(np.sqrt(np.mean((A["v"] - A["v_ref"])**2))))
    return res, A

SCENARIOS = [
    # name, virtual felt mass, ROM, user mass riding the rope, pull peak force, pull time, user max brake force
    ("heavy squat-like (YoYo 0.11 kg m2 equiv.)", 1000.0, 0.55, 60.0, 1200.0, 1.0, 1500.0),
    ("medium pull (kBox-medium-ish)",               500.0, 0.80, 8.0, 1100.0, 0.8, 1500.0),
    ("light fast pull",                             150.0, 1.00, 5.0,  700.0, 0.5, 1500.0),
    ("strong user above the cap",                   800.0, 0.60, 60.0, 1900.0, 0.9, 2000.0),
]

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    os.makedirs(f"{OUTD}/plots", exist_ok=True)
    out = []
    for i, sc in enumerate(SCENARIOS):
        res, A = simulate(*sc)
        out.append(res)
        fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
        ax[0].plot(A["t"], A["x"], color="#1f4e79"); ax[0].set_ylabel("rope out (m)")
        ax[1].plot(A["t"], A["v"], color="#1f4e79", label="rope"); ax[1].plot(A["t"], A["v_ref"], "--", color="#c55a11", label="virtual model")
        ax[1].set_ylabel("speed (m/s)"); ax[1].legend(loc="upper right", frameon=False)
        ax[2].plot(A["t"], A["T"], color="#1f4e79", label="rope tension"); ax[2].plot(A["t"], A["F_user"], color="#7f7f7f", lw=0.8, label="user force")
        ax[2].axhline(DRIVE["F_cap"], color="#c00000", lw=0.8, ls=":"); ax[2].text(A["t"][0], DRIVE["F_cap"]*1.02, "motor cap 1310 N", color="#c00000", fontsize=8)
        ax[2].set_ylabel("force (N)"); ax[2].legend(loc="upper right", frameon=False)
        ax[3].plot(A["t"], A["P_bus"], color="#1f4e79"); ax[3].axhline(0, color="k", lw=0.5)
        ax[3].axhline(1200, color="#c00000", lw=0.8, ls=":"); ax[3].axhline(-1352, color="#c00000", lw=0.8, ls=":")
        ax[3].set_ylabel("bus power (W)\n+ draw / - regen"); ax[3].set_xlabel("time (s)")
        fig.suptitle(f"{res['name']}: virtual {res['m_virtual_kg']:.0f} kg felt, ROM {res['ROM_m']} m")
        fig.tight_layout(); fig.savefig(f"{OUTD}/plots/{i+1:02d}_{res['name'].split()[0]}.png", dpi=110); plt.close(fig)
    json.dump(dict(drive=DRIVE, control=CTRL, results=out), open(f"{OUTD}/results.json", "w"), indent=1)
    for r in out:
        print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}))
