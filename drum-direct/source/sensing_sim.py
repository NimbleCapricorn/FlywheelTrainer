"""Does the virtual flywheel need a load cell?  Simulation of four force-sensing options.

Run:  python3 sensing_sim.py   -> ../sensing_results.json, ../plots/sensing_*.png
Builds on ../../virtual-flywheel/source/sim.py (same user model, drive constants and scenarios) but adds what
that model left out: drivetrain friction, torque-constant error, encoder quantisation and interpolation error,
current-sense noise. Rope coordinate x = rope paid out (m), payout positive.

Plant  (m_drive + m_user) a = F_user - F_motor - F_fric
       F_fric = tanh(v/0.02) * (F_c + c_v |v| + k_l |F_motor|)     belts + bearings, always opposing motion
       T (rope tension at the drum) = F_motor + F_fric + m_drive a
Sensing options (all feed the SAME virtual-flywheel model from sim.py):
  cell      S-beam cell on a fixed sheave at the drive (today's design): T + 2 N noise, 100 Hz low-pass
  bearing   cells under the drum bearing blocks: as 'cell' + residual belt cross-talk after calibration (gain, offset)
  observer  NO cell. Disturbance observer: T_hat = LPF(F_motor_est + m_hat a_hat) + friction model, fed forward
            like the cell signal. Kept only to show it oscillates here (acceleration feedback through encoder lag).
  motor     NO cell, simplest: the flywheel model is driven by the motor's own force (current) + friction model,
            with the model mass reduced by m_hat so the felt mass (model + real drivetrain) is right.
For 'observer' and 'motor' the ODrive loop becomes a PI velocity loop (the observer's low-pass supplies the integral).
Analytics (force, power per rep) without a cell are computed AFTER the rep from the logged motor force and encoder,
with zero-phase filtering (analytics_estimate), so they can use the inertia term the real-time loop can't.
"""
import math, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "virtual-flywheel", "source"))
import sim as VF                                   # DRIVE, CTRL, SCENARIOS of the chosen virtual-flywheel spec

OUTD = os.environ.get("OUT", os.path.join(HERE, ".."))
D, C = dict(VF.DRIVE), dict(VF.CTRL)
N_PER_A = D["Kt"]*D["ratio"]/D["r_rope"]           # rope newtons per motor amp (16.5)
LAMBDA = 2*math.pi*D["r_rope"]/D["ratio"]           # rope per motor revolution (31.6 mm)

TRUE = dict(F_c=15.0, c_v=8.0, k_l=0.04, m_drive=D["m_drive"])   # eta 0.96 = 2 synchronous stages at ~0.98 each
ENC = dict(counts=16384, inl_deg=0.3, f_vel=500.0)              # 14-bit magnetic encoder, +-0.3 deg mech INL
CUR = dict(noise_A=0.3)                                         # current-sense noise, rms
CASES = {
    #             Kt error  m_hat     F_c_hat k_l_hat  cell gain/offset  label
    "cell":      dict(e_kt=0.00, m_hat=19.0, Fc=0.0, kl=0.0, g=0.0, off=0.0, txt="load cell on fixed sheave (today)"),
    "bearing":   dict(e_kt=0.00, m_hat=19.0, Fc=0.0, kl=0.0, g=0.015, off=5.0, txt="cells under drum bearing blocks"),
    "obs_cal":   dict(e_kt=0.015, m_hat=20.0, Fc=12.0, kl=0.03, g=0, off=0, txt="no cell, observer feed-forward (rejected)"),
    "motor_cal": dict(e_kt=0.015, m_hat=20.0, Fc=12.0, kl=0.03, g=0, off=0, txt="no cell, motor force only, calibrated"),
    "motor_raw": dict(e_kt=-0.06, m_hat=16.0, Fc=0.0, kl=0.0, g=0, off=0, txt="no cell, motor force only, uncalibrated"),
}
F_OBS = 40.0                                                    # observer bandwidth, Hz

def lp(f, dt): return 1 - math.exp(-2*math.pi*f*dt)

def simulate(case, m_v, L, m_user, F_pull, T_pull, F_user_max, reps=3, x_stop_frac=0.12, seed=1):
    cs = CASES["mc"] if case == "motor_mc" else CASES[case]; mode = case.split("_")[0]
    rng = np.random.default_rng(seed); dt = C["dt"]
    K = D["m_drive"]*2*math.pi*C["f_vel"]
    a_lc, a_ob, a_v = lp(C["f_lc"], dt), lp(F_OBS, dt), lp(ENC["f_vel"], dt)
    g_ob = 2*math.pi*F_OBS
    q = LAMBDA/ENC["counts"]; A_inl = LAMBDA*ENC["inl_deg"]/360
    m_model = m_v - cs["m_hat"] if mode == "motor" else m_v       # felt = model + real drivetrain inertia
    x = v = 0.0; T_f = D["F_min"]; F_hat = D["F_min"]; F_lp = D["F_min"]; obs_lp = D["F_min"]
    x_prev_meas = 0.0; v_hat = 0.0
    p = w = 0.0; r_t = C["r_t_min"]; in_turn = False
    phase, t_ph, rep, sat_prev, t = "pull", 0.0, 0, False, 0.0
    log = {k: [] for k in ("t", "x", "v", "v_ref", "T", "T_hat", "F_u", "phase", "x_meas", "F_hat")}
    while rep < reps and t < 30:
        # ---- user (same behavioural model as sim.py)
        if phase == "pull":
            F_u = F_pull*math.sin(math.pi*min(t_ph/T_pull, 1.0)) + D["F_min"]
            if t_ph >= T_pull or x >= L: phase, t_ph = "ride", 0.0
        elif phase == "ride":
            F_u = D["F_min"] + 20
            if v < 0: phase, t_ph = "brake", 0.0
        else:
            need = m_v*v*v/(2*max(x - x_stop_frac*L, 0.03))
            F_u = min(F_user_max, need + D["F_min"])
            if v > -0.15 and x < 0.5*L: rep += 1; phase, t_ph = "pull", 0.0
        # ---- encoder: quantised position with interpolation error, differentiated, low-passed
        x_meas = q*round((x + A_inl*math.sin(2*math.pi*x/LAMBDA))/q)
        v_hat += a_v*((x_meas - x_prev_meas)/dt - v_hat); x_prev_meas = x_meas
        # ---- force estimate the virtual model sees
        fric_hat = math.tanh(v_hat/0.02)*(cs["Fc"] + cs["kl"]*abs(F_hat))
        if mode in ("cell", "bearing"):
            T_hat = T_f
        elif mode == "observer" or mode == "obs":
            obs_lp += a_ob*(F_hat + g_ob*cs["m_hat"]*v_hat - obs_lp)       # pseudo-derivative DOB
            T_hat = obs_lp - g_ob*cs["m_hat"]*v_hat + fric_hat
        else:  # motor
            F_lp += a_ob*(F_hat - F_lp)
            T_hat = F_lp + fric_hat
        # ---- virtual flywheel (identical to sim.py)
        g = -math.tanh((p - L)/r_t)
        if not in_turn:
            r_t = max(C["r_t_min"], (D["m_drive"] + C["m_user_assumed"])*w*w/(C["turn_margin"]*D["F_cap"]))
            if abs(p - L) < 3*r_t: in_turn = True
        elif abs(p - L) > 3*r_t: in_turn = False
        w += (T_hat - D["F_min"])*g/m_model*dt
        p += (v_hat/g if (sat_prev and abs(g) > 0.2) else w)*dt
        v_ref = g*w
        # ---- motor command (ODrive): feed-forward + velocity loop
        if mode in ("cell", "bearing"):
            F_cmd = T_hat + K*(v_hat - v_ref)
        elif mode == "obs":
            F_cmd = (obs_lp - g_ob*cs["m_hat"]*v_hat) + K*(v_hat - v_ref)   # DOB feed-forward (no friction term)
        else:
            F_cmd = F_lp + K*(v_hat - v_ref)                                # = PI velocity loop, integral from the low-pass
        F_hi = D["F_cap"]
        if v_hat > 1e-3: F_hi = min(F_hi, D["V_bus"]**2/D["R_brake"]/v_hat)
        if v_hat < -1e-3: F_hi = min(F_hi, D["P_draw_cap"]/-v_hat)
        F_new = min(max(F_cmd, D["F_min"]), max(F_hi, D["F_min"]))
        sat = abs(F_new - F_cmd) > 1e-9; sat_prev = sat
        if sat and abs(g) > 0.2 and abs(v_hat/g) < abs(w): w = v_hat/g
        F_hat = F_new
        # ---- plant
        F_true = F_hat*(1 + cs["e_kt"]) + N_PER_A*rng.normal(0, CUR["noise_A"])
        F_fric = math.tanh(v/0.02)*(TRUE["F_c"] + TRUE["c_v"]*abs(v) + TRUE["k_l"]*abs(F_true))
        acc = (F_u - F_true - F_fric)/(TRUE["m_drive"] + m_user)
        v += acc*dt; x += v*dt
        T_true = F_true + F_fric + TRUE["m_drive"]*acc
        T_f += a_lc*(T_true*(1 + cs["g"]) + cs["off"] + rng.normal(0, C["lc_noise"]) - T_f)
        for k_, val in zip(log, (t, x, v, v_ref, T_true, T_hat, F_u, phase, x_meas, F_hat)): log[k_].append(val)
        t += dt; t_ph += dt
    A = {k_: np.array(vv) for k_, vv in log.items()}
    pull = (A["phase"] == "pull") & (A["T"] > 200)
    err = A["T_hat"][pull] - A["T"][pull]
    # felt mass on the first pull: impulse (T - F_min) up to peak rope speed / peak rope speed
    i_pk = int(np.argmax(A["v"][: int(1.5/C["dt"]) + int(T_pull/C["dt"])]))
    m_felt = float(np.sum(A["T"][:i_pk] - D["F_min"])*C["dt"]/A["v"][i_pk])
    an = analytics_estimate(A, cs, pull)
    res = dict(case=case, label=cs["txt"], m_virtual_kg=m_v, reps=rep,
               felt_mass_kg=m_felt, felt_mass_err_pct=100*(m_felt/m_v - 1),
               force_est_bias_pct=float(100*np.mean(err)/np.mean(A["T"][pull])) if pull.any() else None,
               force_est_rms_N=float(np.sqrt(np.mean(err**2))) if pull.any() else None,
               peak_rope_force_N=float(A["T"].max()), peak_speed_ms=float(A["v"].max()), max_rope_out_m=float(A["x"].max()),
               rms_tracking_ms=float(np.sqrt(np.mean((A["v"] - A["v_ref"])**2))),
               **an,
               stable=bool(np.isfinite(A["v"]).all() and np.abs(A["v"]).max() < 4))
    return res, A

def _ff(y, f, dt):
    """forward-backward first-order low-pass (zero phase)"""
    a = lp(f, dt); z = np.empty_like(y); acc = y[0]
    for i, v in enumerate(y): acc += a*(v - acc); z[i] = acc
    acc = z[-1]
    for i in range(len(z) - 1, -1, -1): acc += a*(z[i] - acc); z[i] = acc
    return z

def analytics_estimate(A, cs, pull, f=25.0):
    """Post-rep tension estimate for the app: motor force + m_hat a + friction model, zero-phase filtered.
    For the cell cases the cell signal is used directly."""
    dt = C["dt"]
    if cs is CASES["cell"] or cs is CASES["bearing"]:
        est = A["T_hat"]
    else:
        v = _ff(np.gradient(A["x_meas"], dt), f, dt)
        a = _ff(np.gradient(v, dt), f, dt)
        F = _ff(A["F_hat"], f, dt)
        est = F + cs["m_hat"]*a + np.tanh(v/0.02)*(cs["Fc"] + cs["kl"]*np.abs(F))
    T = A["T"]
    pk_true, pk_est = T[pull].max(), est[pull].max()
    P_true, P_est = np.mean(T[pull]*A["v"][pull]), np.mean(est[pull]*A["v"][pull])
    return dict(app_peak_force_err_pct=float(100*(pk_est/pk_true - 1)),
                app_mean_force_err_pct=float(100*(est[pull].mean()/T[pull].mean() - 1)),
                app_mean_power_err_pct=float(100*(P_est/P_true - 1)),
                app_force_rms_N=float(np.sqrt(np.mean((est[pull] - T[pull])**2))))

# ------------------------------------------------------------------ pure impedance (the "speed tells the load" idea)
def impedance_margin(m_v, m_phys, f_cut, delay=0.0015):
    """Render m_v by measured acceleration: F_motor = (m_v - m_d) * LPF(a). Loop gain
    L(jw) = (m_v - m_d)/m_phys * wc/(jw + wc) * exp(-jw delay). Returns gain at the -180 deg crossing (stable if < 1)."""
    wc = 2*math.pi*f_cut; k = (m_v - D["m_drive"])/m_phys
    ws = np.logspace(0, 5, 20000)
    ph = -np.arctan(ws/wc) - ws*delay
    i = np.argmax(ph < -math.pi)
    return float(k*wc/np.hypot(ws[i], wc))

def encoder_force_ripple(m_v, f_cut, v=1.0):
    """Force ripple from encoder interpolation error alone, for F = m_v * a_hat, first-order filter at f_cut."""
    A = LAMBDA*ENC["inl_deg"]/360; f = v/LAMBDA
    a_amp = (2*math.pi*f)**2*A
    return float(m_v*a_amp/math.hypot(1, f/f_cut))

# ------------------------------------------------------------------ Monte Carlo over calibration uncertainty
UNC = {   # uniform ranges. Kt: part tolerance +-4 % (assumed) plus magnet heating 0..40 K at -0.12 %/K (NdFeB)
    "raw": dict(e_kt=(-0.088, 0.04), m_rel=(-0.2, 0.2), fric_rel=None),
    "cal": dict(e_kt=(-0.015, 0.015), m_rel=(-0.05, 0.05), fric_rel=(-0.25, 0.25)),   # reference-mass test + thermistor
}
def draw(kind, rng):
    u = UNC[kind]
    cs = dict(e_kt=rng.uniform(*u["e_kt"]), m_hat=TRUE["m_drive"]*(1 + rng.uniform(*u["m_rel"])), g=0, off=0)
    if u["fric_rel"]:
        f = 1 + rng.uniform(*u["fric_rel"]); cs.update(Fc=TRUE["F_c"]*f, kl=TRUE["k_l"]*f)
    else:
        cs.update(Fc=0.0, kl=0.0)
    return cs

def steady_force_err(cs, F, v=0.5):
    """Constant-force (weight) mode, steady pull at v: rope tension the user feels vs the set force, fraction."""
    F_true = F*(1 + cs["e_kt"])
    fric = TRUE["F_c"] + TRUE["c_v"]*v + TRUE["k_l"]*F_true - (cs["Fc"] + cs["kl"]*F)     # what the model doesn't cancel
    return (F_true + fric)/F - 1

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    os.makedirs(f"{OUTD}/plots", exist_ok=True)
    out, mc = [], []
    rng = np.random.default_rng(7)
    for si, sc in enumerate(VF.SCENARIOS):
        fig, ax = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
        base = None
        for case in [c_ for c_ in CASES if c_ != "mc"]:
            res, A = simulate(case, *sc[1:])
            if case == "cell": base = res["felt_mass_kg"]
            res["felt_vs_cell_pct"] = 100*(res["felt_mass_kg"]/base - 1)
            res["scenario"] = sc[0]; out.append(res)
            if case in ("cell", "obs_cal", "motor_cal"):
                ax[0].plot(A["t"], A["v"], lw=1, label=CASES[case]["txt"])
                ax[1].plot(A["t"], A["T"], lw=0.8, label=CASES[case]["txt"])
        for kind in ("cal", "raw"):
            rows = []
            for k in range(25):
                CASES["mc"] = dict(draw(kind, rng), txt=f"no cell, motor force only, {kind}")
                r, _ = simulate("motor_mc", *sc[1:], seed=100 + k)
                rows.append((100*(r["felt_mass_kg"]/base - 1), r["app_peak_force_err_pct"], r["app_mean_power_err_pct"], r["stable"]))
            R = np.array(rows, dtype=float)
            mc.append(dict(scenario=sc[0], kind=kind, n=len(rows),
                           felt_vs_cell_pct=(float(R[:, 0].min()), float(R[:, 0].max())),
                           app_peak_force_err_pct=(float(R[:, 1].min()), float(R[:, 1].max())),
                           app_mean_power_err_pct=(float(R[:, 2].min()), float(R[:, 2].max())),
                           all_stable=bool(R[:, 3].all())))
        ax[0].set_ylabel("rope speed (m/s)"); ax[0].legend(frameon=False, fontsize=8)
        ax[1].set_ylabel("rope tension (N)"); ax[1].set_xlabel("time (s)")
        fig.suptitle(f"{sc[0]}: {sc[1]:.0f} kg felt. Observer feed-forward oscillates; motor-force model tracks the cell")
        fig.tight_layout(); fig.savefig(f"{OUTD}/plots/sensing_{si+1:02d}.png", dpi=110); plt.close(fig)
    CASES.pop("mc", None)
    # paired machines in weight mode: two independent machines, PL3 = 2 % or 10 N steady
    pair = []
    for kind in ("cal", "raw"):
        for F in (200.0, 500.0, 1000.0):
            d = []
            for k in range(4000):
                e1, e2 = steady_force_err(draw(kind, rng), F), steady_force_err(draw(kind, rng), F)
                d.append(abs(e1 - e2)*F)
            d = np.array(d); lim = max(0.02*F, 10.0)
            pair.append(dict(kind=kind, F_N=F, PL3_N=lim, mismatch_p50_N=float(np.percentile(d, 50)),
                             mismatch_p95_N=float(np.percentile(d, 95)), pass_rate_pct=float(100*np.mean(d <= lim))))
    imp = []
    for m_v in (150, 500, 1000):
        for m_phys in (21.0, 80.0):                      # handle + hand only, or a body rigidly on the rope
            for fc in (3, 10, 30):
                imp.append(dict(m_v=m_v, m_phys=m_phys, f_cut_Hz=fc, gain_at_180=impedance_margin(m_v, m_phys, fc),
                                encoder_ripple_N_at_1ms=encoder_force_ripple(m_v, fc)))
    json.dump(dict(true_drive=TRUE, encoder=ENC, current=CUR, cases=CASES, uncertainty=UNC, observer_Hz=F_OBS,
                   results=out, monte_carlo=mc, paired_weight_mode=pair, pure_impedance=imp),
              open(f"{OUTD}/sensing_results.json", "w"), indent=1)
    for r in out:
        print(f"{r['scenario'][:12]:12s} {r['case']:10s} felt vs cell {r['felt_vs_cell_pct']:+6.1f}%  pk {r['peak_rope_force_N']:5.0f} N  "
              f"vpk {r['peak_speed_ms']:.2f}  track {r['rms_tracking_ms']:.3f}  app pk {r['app_peak_force_err_pct']:+.1f}% P {r['app_mean_power_err_pct']:+.1f}%")
    for m in mc: print(m)
    for p_ in pair: print(p_)
    for i_ in imp: print(i_)
