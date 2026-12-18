"""Yo-yo module + later motor: eccentric-boost controller and rep simulation.

How the motor knows the phase (no extra sensor):
  * the shaft never reverses inside a rep; the strap passes its core anchor at full payout and rewinds
    the other way, so the strap torque on the shaft flips sign while the speed keeps its sign;
  * the controller estimates the user's torque from the motor's own signals:
        tau_user_hat = I_hat * alpha_hat - tau_motor     (alpha from the encoder, tau_motor from current)
    concentric: tau_user pushes the spin (+); eccentric: it brakes the spin (-);
  * the shaft angle where that flip happens is the strap anchor. It is a fixed angle on the shaft
    (the reel is clamped to it), so after the first rep it is also PREDICTED from the encoder count,
    and the two must agree (a mismatch = the slip clutch slipped = fault, no boost).
Boost law (energy target): after the turnaround the motor pushes the shaft along its spin until it has added
  (k - 1) x the user's measured concentric work, limited by motor torque, a power cap and a strap-force cap,
  and never in the last part of the stroke. The added energy is bounded, so a let-go is no worse than a
  passive rep with k x the energy; on a detected let-go the motor brakes the flywheel instead.

Run:  python3 motor_boost.py      -> ../motor_boost_output.txt, ../motor_boost.json, ../plots/motor_boost_*.png
All numbers are a model: the user model is the same uncalibrated force-velocity model as sizing.py section 4.
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("YOYO_OUT", os.path.join(HERE, ".."))
os.makedirs(os.path.join(OUT, "plots"), exist_ok=True)
REPORT = []
def line(s=""): print(s); REPORT.append(s)

# ----------------------------------------------------------------- plant (same values as sizing.py)
t_s, r_core = 1.1e-3, 17e-3
rc0 = r_core + t_s/2
def wound_len(phi): return rc0*phi + t_s*phi**2/(4*math.pi)
def r_at(phi): return rc0 + t_s*phi/(2*math.pi)
def phi_for(L):
    a, b = t_s/(4*math.pi), rc0
    return (-b + math.sqrt(b*b + 4*a*L))/(2*a)

G = 72/22                                   # HTD 8M 22T:72T
TAU_M_MAX = 6.6                             # M8325s peak (80 A x 0.083 N m/A)
KT = 0.083
J_ROTOR = 4e-4                              # ASSUMED rotor inertia (open item Q1)
HUB_I = 0.0030
DISCS = {"A": 0.0090, "B": 0.0312, "C": 0.0986, "D": 0.1973, "E": 0.1973}
P_MAX = 1000.0                              # W mechanical, under the 1.2 kW PSU burst
F_ADD_MAX = 900.0                           # N: cap on the motor's added strap force (motor gives 0.8-1.2 kN anyway)
GATE_N = 120.0                              # N on the strap: boost only starts once the user is braking this hard
ENC_CPR = 16384                             # motor encoder counts/rev (ASSUMED 14-bit absolute)
I_NOISE = 0.5                               # A rms current-measurement noise (ASSUMED)

def inertia(cfg): return HUB_I + sum(DISCS[c] for c in cfg if c in DISCS) + J_ROTOR*G**2

# ----------------------------------------------------------------- controller
class Boost:
    """Runs at 1 kHz on what the ODrive measures: encoder angle and motor current."""
    def __init__(s, I_hat, k=1.3, dt=1e-3, theta_turn=None, rng=None, letgo_brake=True):
        s.I_hat, s.k, s.dt, s.rng = I_hat, k, dt, rng or np.random.default_rng(0)
        s.theta_turn = theta_turn                     # learned anchor angle (absolute shaft rad), None = unknown
        s.letgo_brake = letgo_brake
        s.state = "IDLE"; s.prev_th = None; s.w_f = 0.0; s.w_prev = 0.0; s.a_f = 0.0
        s.tau_cmd = 0.0; s.tau_u_f = 0.0; s.E_con = 0.0; s.E_inj = 0.0; s.t_state = 0.0
        s.d = 0; s.on_cnt = 0; s.th_zero = None; s.fault = None; s.letgo_cnt = 0
        s.log = []; s.buf = []                            # (theta, tau_motor_meas) for zero-phase anchor learning
    def learn_anchor(s):
        """Zero-phase (forward-backward) re-filtering of the last 400 ms of encoder + current samples, so the
        torque zero crossing is found without the real-time filter delay. Not causal - fine, it only LEARNS the anchor."""
        th = np.array([b[0] for b in s.buf]); tm = np.array([b[1] for b in s.buf])
        def ff(x, fc):
            a = 1 - math.exp(-2*math.pi*fc*s.dt); y = np.empty_like(x); y[0] = x[0]
            for j in range(1, len(x)): y[j] = y[j-1] + a*(x[j] - y[j-1])
            z = np.empty_like(y); z[-1] = y[-1]
            for j in range(len(y) - 2, -1, -1): z[j] = z[j+1] + a*(y[j] - z[j+1])
            return z
        w = ff(np.gradient(th, s.dt), 40); al = ff(np.gradient(w, s.dt), 20)
        tu = (s.I_hat*al - ff(tm, 20))*s.d
        # the true torque is a STEP (+F_con r -> -F_hold r): find where the smoothed signal crosses the middle of the
        # step, not zero, or the bigger pre-step level biases the crossing late
        jz = [j for j in range(len(tu) - 1) if tu[j] > 0 >= tu[j+1]]
        if not jz: return s.th_zero
        j0 = jz[-1]; n_post = len(tu) - 1 - j0
        pre = float(np.median(tu[max(0, j0 - 2*n_post - 60):max(1, j0 - n_post)])); post = float(np.median(tu[-max(5, n_post//3):]))
        mid = 0.5*(pre + post)
        idx = [j for j in range(len(tu) - 1) if tu[j] > mid >= tu[j+1]]
        if not idx: return s.th_zero
        j = idx[-1]; f = (tu[j] - mid)/(tu[j] - tu[j+1])
        return th[j] + f*(th[j+1] - th[j])
    def step(s, theta_true, tau_m_applied):
        q = 2*math.pi/(ENC_CPR*G)                      # shaft angle per motor count
        th = math.floor(theta_true/q)*q
        if s.prev_th is None: s.prev_th = th
        w = (th - s.prev_th)/s.dt; s.prev_th = th
        s.w_f += (w - s.w_f)*(1 - math.exp(-2*math.pi*40*s.dt))           # 40 Hz speed filter
        a = (s.w_f - s.w_prev)/s.dt; s.w_prev = s.w_f
        s.a_f += (a - s.a_f)*(1 - math.exp(-2*math.pi*20*s.dt))            # 20 Hz accel filter
        tau_m_meas = tau_m_applied + KT*G*I_NOISE*s.rng.standard_normal()  # shaft torque from measured current
        tau_u = s.I_hat*s.a_f - tau_m_meas
        s.buf.append((th, tau_m_meas)); s.buf = s.buf[-400:]
        s.tau_u_f += (tau_u - s.tau_u_f)*(1 - math.exp(-2*math.pi*20*s.dt))
        d = 1 if s.w_f >= 0 else -1
        tu = s.tau_u_f*(s.d or d)                       # user torque ALONG the spin of this rep
        s.t_state += s.dt
        if s.state == "IDLE":
            s.tau_cmd = 0.0
            s.on_cnt = s.on_cnt + 1 if (abs(s.w_f) > 0.5 and tu > 1.5) else 0
            if s.on_cnt >= 20:
                s.state, s.d, s.E_con, s.t_state = "CONC", d, 0.0, 0.0
                s.fault, s.flip_seen = None, False                          # a re-learned anchor gets a fresh rep
        elif s.state == "CONC":
            s.tau_cmd = 0.0
            s.E_con += max(tu, 0.0)*abs(s.w_f)*s.dt
            if tu > 0: s.th_zero = th
            flip = tu < -1.0                                                # measured: strap torque flipped
            pred = s.theta_turn is not None and (th - s.theta_turn)*s.d >= 0  # predicted: anchor angle passed
            if flip or pred:
                if flip:
                    learned = s.learn_anchor()
                    if s.theta_turn is not None and abs(learned - s.theta_turn)*rc0 > 0.03:
                        s.fault = f"anchor moved {abs(learned - s.theta_turn)*rc0*1e3:.0f} mm of strap: clutch slipped?"
                    s.theta_turn = learned if s.theta_turn is None else s.theta_turn
                s.how = "torque flip" if flip and not pred else "encoder prediction"; s.flip_seen = flip
                s.state, s.t_state, s.E_inj, s.letgo_cnt = "ECC", 0.0, 0.0, 0
        elif s.state in ("ECC", "HOLD"):
            phi = abs(th - s.theta_turn) if s.theta_turn is not None else 0.0
            x_hat = ROM_SET - wound_len(phi)                               # handle distance from the top
            r_hat = r_at(phi)
            # cross-check of a PREDICTED turnaround: the measured torque flip must follow, at the same shaft angle
            if s.how == "encoder prediction" and not getattr(s, "flip_seen", False) and tu < -1.0:
                s.flip_seen = True
                learned = s.learn_anchor()
                if abs(learned - s.theta_turn)*rc0 > 0.03:
                    s.fault = f"torque flip {abs(learned - s.theta_turn)*rc0*1e3:.0f} mm of strap from the predicted anchor: clutch slipped?"
                    s.theta_turn = learned                                      # re-learned; boost stays off this rep
            if s.how == "encoder prediction" and not getattr(s, "flip_seen", False) and s.t_state > 0.3 and s.fault is None:
                s.fault = "no torque flip within 300 ms of the predicted anchor"
            holding = -tu > GATE_N*r_hat                                    # user visibly braking the strap
            want = (s.state == "ECC" and s.fault is None and s.E_inj < (s.k - 1)*s.E_con and x_hat > 0.25*ROM_SET
                    and (holding or s.E_inj > 0))
            if want:
                lim = min(TAU_M_MAX*G, P_MAX/max(abs(s.w_f), 1e-3), F_ADD_MAX*r_hat)
                ramp = min(1.0, s.t_state/0.05)                             # 50 ms ramp-in
                s.tau_cmd = s.d*lim*ramp
                s.E_inj += abs(s.tau_cmd*s.w_f)*s.dt
            else:
                s.tau_cmd = 0.0
                done = s.fault is not None or s.E_inj >= (s.k - 1)*s.E_con or x_hat <= 0.25*ROM_SET
                if s.state == "ECC" and done: s.state = "HOLD"
            # let-go: user torque ~0 for 120 ms once past the turnaround transient
            s.letgo_cnt = s.letgo_cnt + 1 if (s.E_inj > 0 and -tu < 0.5*GATE_N*r_hat) else 0
            if s.letgo_cnt >= 40 and s.letgo_brake:
                s.state = "LETGO"
            if abs(s.w_f) < 0.5 and s.t_state > 0.2:
                s.state, s.on_cnt, s.d = "IDLE", 0, 0
        elif s.state == "LETGO":
            s.tau_cmd = -s.d*min(TAU_M_MAX*G, P_MAX/max(abs(s.w_f), 1e-3)) if abs(s.w_f) > 0.5 else 0.0
            if abs(s.w_f) < 0.5: s.state, s.d = "IDLE", 0
        s.log.append((s.state, s.tau_u_f, s.tau_cmd, s.w_f))
        return s.tau_cmd

# ----------------------------------------------------------------- user + plant simulation of one rep
ROM_SET = 0.5
def rep(cfg, F0, rom=0.5, v0=2.5, brake_frac=2/3, ecc_cap=1.4, k=1.3, motor=True, letgo=False,
        theta0=0.0, d=1, theta_anchor=None, ctl=None, I_err=0.05, seed=0, F_follow=60.0, dt=1e-4):
    """d = spin direction of this rep. theta_anchor = absolute shaft angle where the strap is fully out.
    The user pulls with F0(1 - v/v0), keeps F_follow on the strap after the turnaround, and brakes over the
    last brake_frac of the stroke with the force that would stop the handle at the top (capped at ecc_cap x F0)."""
    global ROM_SET; ROM_SET = rom
    I = inertia(cfg)
    if theta_anchor is None: theta_anchor = theta0 + d*phi_for(rom)
    rng = np.random.default_rng(seed)
    if ctl is None: ctl = Boost(I*(1 + I_err), k=k, rng=rng)
    th, w, t = theta0, 0.0, 0.0
    tau_m = 0.0; nctl = int(round(1e-3/dt)); i = 0
    rec = dict(t=[], x=[], F=[], Fm=[], w=[], state=[], tu_true=[], tu_hat=[], P=[])
    W_user_con = W_user_ecc = W_motor = 0.0; phase = "CONC"; turn_t = None; detect_t = None; v_turn = 0
    Fpk_ecc = 0.0; overrun = 0.0; v_top = None
    while t < 6.0:
        phi_s = (theta_anchor - th)*d                       # >0 before the anchor, <0 after
        phi = abs(phi_s)
        r = r_at(phi); x = rom - wound_len(phi)             # x: handle distance from the top of the stroke
        v = r*abs(w)
        if phi_s > 0:                                       # concentric
            F = F0*max(0.0, 1 - v/v0); sgn = +1
        else:
            if phase == "CONC": phase, turn_t, v_turn = "ECC", t, v
            sgn = -1
            if letgo is True or (letgo and x < letgo): F = 0.0
            else:
                Ek = 0.5*I*w*w
                Fm_now = abs(tau_m)/r
                need = Ek/max(x, 0.01) + Fm_now
                F = max(F_follow, min(ecc_cap*F0, need)) if x <= brake_frac*rom else F_follow
            if x <= 0 and v_top is None: v_top = v
            if x < -0.02: overrun = -x; break
            if abs(w) < 0.05 and t - turn_t > 0.1: break
        tau_user = sgn*F*r*d                                  # along +theta
        if i % nctl == 0 and motor:
            tau_m = ctl.step(th, tau_m)
            if detect_t is None and ctl.state in ("ECC", "HOLD", "LETGO") and turn_t is not None: detect_t = t
        a = (tau_user + tau_m)/I
        w += a*dt; th += w*dt; t += dt; i += 1
        P = tau_m*w
        if sgn > 0: W_user_con += F*v*dt
        else: W_user_ecc += F*v*dt; Fpk_ecc = max(Fpk_ecc, F)
        W_motor += P*dt
        if i % 10 == 0:
            rec["t"].append(t); rec["x"].append(x); rec["F"].append(F); rec["Fm"].append(abs(tau_m)/r*np.sign(tau_m*w))
            rec["w"].append(w); rec["state"].append(ctl.state if motor else "-"); rec["tu_true"].append(tau_user*d)
            rec["tu_hat"].append(ctl.tau_u_f*(ctl.d or 1) if motor else 0.0); rec["P"].append(P)
    res = dict(cfg=cfg, F0=F0, k=k, motor=motor, letgo=letgo, I=I, W_con=W_user_con, W_ecc=W_user_ecc, W_motor=W_motor,
               ratio=W_user_ecc/W_user_con if W_user_con else 0, F_con_mean=W_user_con/rom, F_ecc_peak=Fpk_ecc,
               overrun_m=overrun, v_top=v_top, KE_top=0.5*I*w*w, t_turn=turn_t, detect_delay_ms=(detect_t - turn_t)*1e3 if (detect_t and turn_t) else None,
               P_peak=max(rec["P"]) if rec["P"] else 0, theta_end=th, theta_anchor=theta_anchor,
               how=getattr(ctl, "how", None), fault=ctl.fault, theta_learned=ctl.theta_turn)
    return res, rec, ctl

# ----------------------------------------------------------------- runs
line("=== Motor eccentric boost on the yo-yo: phase detection and boost law (model) ===")
line(f"motor stage 22T:72T (G {G:.2f}), max shaft torque {TAU_M_MAX*G:.1f} N m, power cap {P_MAX:.0f} W, added strap force cap {F_ADD_MAX:.0f} N")
line(f"sensing: {ENC_CPR}-count motor encoder, current noise {I_NOISE} A rms, inertia known to +5 % (spin-up identification)")
line("")

# 1. phase detection: rep 1 (anchor unknown -> learned from the torque flip), rep 2 opposite spin (anchor predicted)
line("1. Turnaround detection (squat-like pull, F0 1800 N, ROM 0.5 m, discs B+D)")
ctl = None; th0 = 0.0; out = {}
r1, rec1, ctl = rep("B+D", 1800, k=1.3, theta0=0.0, d=+1, seed=1)
anchor = r1["theta_anchor"]
err1 = abs(ctl.theta_turn - anchor)*rc0*1e3 if ctl.theta_turn is not None else float("nan")
line(f"  rep 1 (anchor unknown): detected by {r1['how']}, {r1['detect_delay_ms']:.0f} ms after the true turnaround; "
     f"learned anchor off by {err1:.1f} mm of strap")
ctl.state = "IDLE"; ctl.d = 0; ctl.prev_th = None; ctl.w_f = ctl.w_prev = ctl.a_f = ctl.tau_u_f = 0.0
r2, rec2, ctl = rep("B+D", 1800, k=1.3, theta0=r1["theta_end"], d=-1, theta_anchor=anchor, ctl=ctl, seed=2)
line(f"  rep 2 (opposite spin, anchor predicted): detected by {r2['how']}, {r2['detect_delay_ms']:.0f} ms after the true turnaround; fault: {r2['fault']}")
out["detect"] = dict(rep1_delay_ms=r1["detect_delay_ms"], rep1_anchor_err_mm=err1, rep2_delay_ms=r2["detect_delay_ms"], rep2_how=r2["how"])

# Monte Carlo on the flip detector alone (anchor unknown each time)
delays, errs, falses = [], [], 0
for sd in range(40):
    rr, _, cc = rep("B+D", 1800, k=1.3, seed=100 + sd)
    if rr["detect_delay_ms"] is None: falses += 1; continue
    delays.append(rr["detect_delay_ms"]); errs.append(abs(cc.theta_turn - rr["theta_anchor"])*rc0*1e3)
line(f"  torque-flip detector, 40 noisy runs: delay {np.median(delays):.0f} ms median, {max(delays):.0f} ms worst; "
     f"anchor error {np.median(errs):.1f} mm median, {max(errs):.1f} mm worst; missed {falses}")
out["detect_mc"] = dict(delay_med=float(np.median(delays)), delay_max=float(max(delays)), err_med=float(np.median(errs)), err_max=float(max(errs)), missed=falses)

# slip-fault check: anchor moved 50 mm of strap since it was learned
ctl.state = "IDLE"; ctl.d = 0; ctl.prev_th = None; ctl.w_f = ctl.w_prev = ctl.a_f = ctl.tau_u_f = 0.0
fake = anchor + 0.05/rc0
r3, _, c3 = rep("B+D", 1800, k=1.3, theta0=0.0, d=+1, theta_anchor=fake + 0.0, ctl=ctl, seed=3)
line(f"  clutch-slip check (anchor 50 mm away from the learned one): {r3['how']}; fault raised: {bool(r3['fault'])}; "
     f"boost energy added {r3['W_motor']:.0f} J")
line("    (the prediction fires at the OLD anchor, but the boost waits for the user to brake; the measured flip lands 50 mm away, "
     "so the boost is blocked for that rep and the anchor is re-learned)")
line("")

# 2. boost results across exercises
line("2. Energy-target boost, k = ecc/con energy target. User brakes over the last 2/3 of the stroke, eccentric strength cap 1.4 x F0")
line(f"  {'exercise':22s} {'discs':10s} {'k':>4s} {'con mean F':>10s} {'ecc work/con':>12s} {'ecc peak F':>10s} {'motor J':>8s} {'P peak W':>8s} {'v at top':>9s}")
cases = [("row", "C", 800, 0.60), ("RDL/deadlift", "B+D", 1600, 0.55), ("squat", "B+D", 1800, 0.50),
         ("squat heavy", "A+B+C+D+E", 1800, 0.50), ("split squat", "B+C", 1100, 0.45)]
tab = []
for ex, cfg, F0, rom in cases:
    for k, mot in ((1.0, False), (1.2, True), (1.4, True), (1.6, True)):
        rr, _, _ = rep(cfg, F0, rom=rom, k=k, motor=mot, seed=7)
        tab.append(dict(ex=ex, **{kk: rr[kk] for kk in ("cfg", "k", "F_con_mean", "ratio", "F_ecc_peak", "W_motor", "P_peak", "v_top")}))
        line(f"  {ex:22s} {cfg:10s} {k if mot else 1.0:4.1f} {rr['F_con_mean']:10.0f} {rr['ratio']:12.2f} {rr['F_ecc_peak']:10.0f} "
             f"{rr['W_motor']:8.0f} {rr['P_peak']:8.0f} {(rr['v_top'] or 0):7.2f} m/s" + ("   (passive)" if not mot else ""))
out["boost_table"] = tab
line("  notes: passive ratio < 1 is losses-free bookkeeping of the user model (the user keeps 60 N on the strap); "
     "ecc work/con above 1 is true energetic eccentric overload, which a passive flywheel cannot give")
line("")

# 3. let-go
line("3. Let-go (squat, B+D, k 1.4, anchor already learned)")
lg = {}
for name, mot, brake, when in (("at turnaround, passive", False, False, True), ("at turnaround, boost", True, True, True),
                               ("mid-braking (x 0.18 m), passive", False, False, 0.18), ("mid-braking, boost, no let-go brake", True, False, 0.18),
                               ("mid-braking, boost + let-go brake", True, True, 0.18)):
    I = inertia("B+D")
    c = Boost(I*1.05, k=1.4, rng=np.random.default_rng(9), letgo_brake=brake, theta_turn=phi_for(0.5))
    c.E_con_seed = True
    rr, rec_lg, _ = rep("B+D", 1800, k=1.4, motor=mot, letgo=when, ctl=c, seed=9)
    lg[name] = dict(KE_top=rr["KE_top"], v_top=rr["v_top"], W_motor=rr["W_motor"])
    line(f"  {name:36s}: handle reaches the top at {rr['v_top'] or 0:4.1f} m/s, flywheel energy there {rr['KE_top']:4.0f} J, motor work {rr['W_motor']:+5.0f} J")
out["letgo"] = lg
line("  -> no boost starts until the user is braking (gate), so a let-go at the turnaround gets none; the energy added is capped at (k-1) x the")
line("     concentric work; a let-go during the boost is detected (strap force collapses) and the motor brakes the flywheel instead.")
line("     Whatever is left is what the slip clutch and handle bumper see, as in a passive rep.")

# ----------------------------------------------------------------- plots
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def plot(rec, title, fn):
    t = np.array(rec["t"]); fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    ax[0].plot(t, np.array(rec["x"])*1e3, color="#2b6cb0"); ax[0].set_ylabel("handle from top\n(mm)")
    ax[1].plot(t, rec["F"], label="user (strap)", color="#2b6cb0"); ax[1].plot(t, rec["Fm"], label="motor, at the strap", color="#c05621")
    ax[1].set_ylabel("force (N)"); ax[1].legend(loc="upper right", frameon=False)
    ax[2].plot(t, rec["w"], color="#2f855a"); ax[2].set_ylabel("shaft speed\n(rad/s)"); ax[2].axhline(0, color="#999", lw=0.6)
    ax[3].plot(t, rec["tu_true"], label="true", color="#555"); ax[3].plot(t, rec["tu_hat"], label="estimated from motor signals", color="#c05621", lw=0.9)
    ax[3].axhline(0, color="#999", lw=0.6); ax[3].set_ylabel("user torque along spin\n(N m)"); ax[3].legend(loc="upper right", frameon=False)
    st = rec["state"]
    for j in range(1, len(st)):
        if st[j] != st[j-1]:
            for a_ in ax: a_.axvline(t[j], color="#bbb", lw=0.6, ls="--")
            ax[0].text(t[j], ax[0].get_ylim()[1]*0.95, st[j], fontsize=7, rotation=90, va="top")
    ax[3].set_xlabel("time (s)"); fig.suptitle(title, fontsize=10); fig.tight_layout()
    fig.savefig(os.path.join(OUT, "plots", fn), dpi=110); plt.close(fig)
plot(rec1, "Rep 1, squat, discs B+D, k 1.3: anchor learned from the torque flip", "motor_boost_rep1.png")
plot(rec2, "Rep 2, opposite spin: turnaround predicted from the encoder", "motor_boost_rep2.png")
c = Boost(inertia("B+D")*1.05, k=1.4, rng=np.random.default_rng(9), theta_turn=phi_for(0.5))
_, rec_lg, _ = rep("B+D", 1800, k=1.4, letgo=0.18, ctl=c, seed=9)
plot(rec_lg, "Let-go during the boost (x 0.18 m), k 1.4: strap force collapses, motor brakes", "motor_boost_letgo.png")

with open(os.path.join(OUT, "motor_boost_output.txt"), "w") as f: f.write("\n".join(REPORT) + "\n")
with open(os.path.join(OUT, "motor_boost.json"), "w") as f: json.dump(out, f, indent=1, default=float)
