# Flywheel mode: virtual (motor-emulated) yo-yo flywheel

This is the flywheel training mode for one machine. It has no discs. The motor makes the rope behave like a kBox or YoYo-style flywheel: inertia during the pull, a smooth turnaround at the end of the range of motion, and an eccentric pull back that the user has to brake. The control law and a plant simulation are in `source/sim.py`. **It's a design spec and a model, not tested firmware.**

As of 2026-12-13. SI units throughout. The rope coordinate x is rope paid out, in metres, with payout positive.

## Why virtual and not physical discs (decision 2026-12-13)

1. **Discs on this drum would give no eccentric.** A flywheel trainer works like a yo-yo. At the end of the pull, the strap passes over the shaft and winds back on the other side. The flywheel keeps spinning the same way, so its stored energy pulls the user back in. Our drum winds the rope one way only, through the level-wind. After the pull, discs would keep paying rope out, and the motor would have to stop them and drive them backwards every rep. The only mechanical fix is a centre-anchored drum twice as long, with a level-wind that accepts the rope from both drum tangents. That's a drivetrain redesign.
2. **The discs would be heavy.** Felt mass is m = I / r². Our rope acts at r = 28 mm. The YoYo Squat's shaft is r = 10 mm ([Muñoz-López et al. 2022](https://jhk.termedia.pl/The-Flywheel-Device-Shaft-Shape-Determines-Force-and-Velocity-Profiles-in-the-Half,158667,0,2.html)). So the same feel needs about 7.8× the inertia: 0.2–0.4 kg·m², or 18–35 kg of steel, on a drive that moves on the rack.
3. **Gearing the discs up overloads the belts.** On the motor or intermediate shaft, the belts would carry the user's force with no motor torque limit. At a 2 kN pull, stage 1 sees 10 Nm against its 9.8 Nm rating.
4. **The motor already covers the useful range.** It can emulate any inertia up to 1,310 N per machine, or 2.6 kN paired. That's the drive's rated working force; 3.9 kN is the 3× design load.

What physical discs would still do better: forces above 1.3 kN, and working without electronics. The "strong user" scenario below shows what happens when someone out-pulls the motor.

## Control law: admittance control on the load cell

The load cell measures rope tension T. A virtual flywheel model turns T into a rope-speed reference. The ODrive's velocity loop tracks that reference, with a torque limit. This is admittance control. Its known weakness is rendering *low* inertia ([Keemink, van der Kooij & Stienen 2018, IJRR 37(11):1421–1444](https://research.utwente.nl/en/publications/admittance-control-for-physical-human-robot-interaction/)). A flywheel needs *high* inertia: 100–1,000 kg felt, against the drive's own ~19 kg. That's the easy, stable side.

Virtual model, run at 1 kHz on the Teensy. w is the flywheel's signed surface speed and p is its arc length:

```
g(p)   = -tanh((p - L) / r_t)          # +1 while paying out, -1 while rewinding, smooth turnaround at x = L
m_v · dw/dt = (T_meas - F_min) · g(p)  # pulling out speeds the flywheel up; braking on the rewind slows it
v_ref  = g(p) · w
F_cmd  = T_meas + K (v - v_ref)        # K = m_drive · 2π · 30 Hz; ODrive velocity loop + feed-forward
F_motor = clamp(F_cmd, F_min, F_hi)
F_hi   = min(F_cap, V²/R_brake / v  if paying out,  P_draw_cap / |v|  if reeling in)
if saturated: p follows the real rope (turnaround stays at x = L); w may only DROP to the rope speed (never add energy)
```

- **Next rep:** when the user stops the rewind and pulls again, w passes through zero and changes sign. p then runs back towards L and the yo-yo repeats in the other direction. This mirrors the real device, whose flywheel alternates direction every rep.
- **Turnaround radius r_t** sets how sharp the reversal at the end of the range of motion feels. It's sized before each turnaround as `r_t = max(0.05 m, (m_drive + 80 kg)·w² / (0.7·F_cap))`, so that decelerating the user's body never needs more than 70% of the motor cap. A real kBox reverses over its shaft radius, which feels sharper. The 0.05 m floor and the 80 kg body allowance are tuning parameters to bench-test.
- **Settings the user sees:** felt mass m_v in kg, and the range of motion L from a calibration rep. To copy a commercial setting, m_v = I_device / r_device². For example, YoYo Squat 0.11 kg·m² at 10 mm → 1,100 kg. The kBox's effective radius isn't published, so kBox settings can only be matched by feel.
- **Option physical discs can't offer:** a separate eccentric gain, i.e. a larger m_v on the rewind, for eccentric overload beyond what the flywheel physics would give.

## Simulation results (`source/sim.py`, plots in `plots/`)

Plant: the user's mass rides the taut rope; drive inertia 19 kg felt (estimate, see Q1); load cell at 1 kHz with a 100 Hz low-pass and 2 N noise; velocity loop at 30 Hz. The user is a simple behavioural model: a half-sine pull that stops at the end of their range of motion, a relax through the turnaround, then braking to stop near the start.

| Scenario | Felt mass | Peak rope force | Peak motor current | Peak speed | Peak regen | Peak draw | Resistor avg | PSU avg | Rope past range |
|---|---|---|---|---|---|---|---|---|---|
| Heavy, squat-like ([01](plots/01_heavy.png)) | 1,000 kg | 1,164 N | 69 A | 0.72 m/s | 415 W | 456 W | 59 W | 108 W | none |
| Medium pull ([02](plots/02_medium.png)) | 500 kg | 1,113 N | 65 A | 1.09 m/s | 653 W | 566 W | 95 W | 136 W | none |
| Light, fast pull ([03](plots/03_light.png)) | 150 kg | 708 N | 38 A | 1.43 m/s | 534 W | 327 W | 75 W | 87 W | none |
| User pulls 1,900 N, above the cap ([04](plots/04_strong.png)) | 800 kg | 1,459 N | 80 A (cap) | **2.91 m/s** | **2.6 kW** | 440 W | **335 W** | 142 W | **0.30 m** |

What this shows:

- **Within the motor's force, the mode fits the existing electronics.** Peak regen stays under the Regen Clamp + 2 Ω limit (52²/2 = 1.35 kW) and peak draw under the PSU's 1.2 kW burst. The rope tracks the virtual model to 0.01 m/s RMS. Time above the 992 N continuous force is 0.2–0.33 s per rep, well inside L2's 3 s peak.
- **The weak spot is a user stronger than the motor.** The motor holds 1,310 N while the user accelerates the rope to 2.9 m/s. That's above the motor's ~2.5 m/s no-load speed at 48 V, so in reality the drive would lose torque before that point. The rope overruns the range of motion by about 0.3 m before the motor stops it. Regen peaks at 2.6 kW.
  - With the current 2 Ω resistor, the clamp can only dump 1.35 kW. Above about 1.03 m/s at full force, the controller has to *fade* the force (F ≤ P/v), or the bus overvolts and the ODrive trips. A trip means zero resistance mid-rep, which is worse than a fade.
  - **Recommendation:** change the brake resistor to 1 Ω. That's 52 A at 52 V, inside the clamp's 80 A for 3 s peak rating (40 A continuous with the heat spreader), and lets it dump 2.7 kW. Also keep the fade logic for anything beyond that. This applies to every mode, not just this one: a user who out-pulls the digital weight mode creates the same regen.
- **Resistor heat:** 60–100 W average in normal sets and 335 W in the strong-user case. The HS300 on plate L was assessed at about 140 W average, so the fan or finned heatsink already recommended in the drivetrain README is needed.

## Safety rules for this mode

| Rule | Why |
|---|---|
| On any fault, ramp to F_min over about 200 ms if the ODrive is still alive; hard e-stop cuts to zero | Virtual energy disappears on a fault, which is a safety plus: only the drive's own ~60 J at 2.5 m/s is stored. But a user braking the rewind at 600 N would be thrown backwards by an instant drop |
| Soft end of range at L + 0.3 m: full F_cap, ignore the power fade | Stops the overrun shown in scenario 4 |
| Hard rope-out limit 2.3 m (0.3 m before the last working wrap): full F_cap, fault after the set | Never reach the anchor wraps at speed |
| Top of rewind (handle near the fairlead): if w is still above 0.3 m/s at x < 0.05 m, brake the virtual flywheel at F_cap | The flywheel must never drive the handle into the fairlead or the user |
| Rope speed ceiling 2.2 m/s | Stays below the motor's no-load speed, where back-EMF would pump the bus |
| Tracking watchdog: abs(v − v_ref) > 0.5 m/s for > 150 ms while not saturated → fault | Catches encoder, load-cell or model faults |
| Load cell vs motor-current cross-check (more than 15% apart) → fault | The admittance loop trusts the load cell; a drifting cell would silently change the feel |
| Paired mode: one shared virtual flywheel; both tensions summed into one model; both machines track one v_ref | Gives 2.6 kN; the force-matching rules from the requirements doc still apply |

## Open items (bench tests, in order)

1. **Q1: measure the drive's felt inertia** (rotor, belts, drum). The 19 kg used here is an estimate. It sets K, the turnaround sizing and the feed-forward.
2. **Load-cell latency and noise at 1 kHz** with the real ADC. Admittance stability depends on the force signal's filtering and phase lag (Keemink et al. 2018).
3. **Turnaround feel:** compare r_t settings against a real flywheel device if you can borrow one.
4. **Fairlead friction:** the fairlead is downstream of the load cell, so its friction adds to what the user feels and the model doesn't see (LC4/Q7).
5. **The 1 Ω resistor** and its cooling.

## Update 2026-12-13: sensorless control (no load cell)

**You chose the drum-direct drive with no load cell** for the prototype (decision 2026-12-13). Cells can be added later under the bolt-on drum bearing blocks if paired force matching needs them. The evidence is in `../drum-direct/README.md` section 4, and the model in `../drum-direct/source/sensing_sim.py`.

**What changes in the control law above.** The virtual flywheel is now driven by the motor's own force instead of T_meas, and the ODrive runs a PI velocity loop:

```
F_hat  = I_q · Kt_cal · N / r                     # motor force at the rope, from the commanded current
T_hat  = LPF_40Hz(F_hat) + tanh(v/0.02)·(F_c,cal + k_l,cal·|F_hat|)    # + calibrated drivetrain friction
m_model = m_v - m_drive,cal                         # the real drivetrain supplies its own ~19 kg
m_model · dw/dt = (T_hat - F_min) · g(p)            # rest of the virtual model unchanged
F_cmd  = LPF_40Hz(F_hat) + K (v - v_ref)           # PI velocity loop; the low-pass supplies the integral
```

- **Simulated result:** felt mass within −3.2…+2.1% of the load-cell version once calibrated (−3…+12% uncalibrated). Stable in every draw, and rope tracking is better than with the cell.
- **Don't** compute force as m_v × encoder acceleration (pure impedance): it goes unstable above about 150–500 kg felt unless the acceleration filter is so slow the flywheel lags.
- **The app's force and power** are computed after each rep from the logged motor force + m_drive × zero-phase-filtered acceleration + the friction model. Calibrated, that's within ±3% for peak force and ±4% for mean power.

**Calibration routine** (needed, cheap):

1. Hang a known mass (for example 20 kg, then 50 kg) on the handle.
2. Lift and lower it at a steady 0.3 m/s. Lifting gives (Kt·η, F_c) one way, lowering the other.
3. Measure m_drive with a step in commanded current and the encoder (Q1).
4. Compensate Kt with the motor thermistor: sintered NdFeB loses about 0.12% of flux per K.
5. Redo the calibration after any belt or bearing change.

**Rules that change in the safety table:**

- "Load cell vs motor-current cross-check" goes away, because there is no cell.
- Keep the tracking watchdog.
- Handle-release detection now relies on a speed spike together with a collapse in motor force (F_hat, the force estimated from the motor current).
- Rope force can't exceed what the motor's current limit allows.

**Paired mode:** sensorless matching is about ±3.5% (p95) after calibration, against PL3's 2%. Test it on the bench (Q8) before deciding on cells.

## Files

| File | What it is |
|---|---|
| `source/sim.py` | Virtual-flywheel control law and plant model. Edit `DRIVE`, `CTRL` and `SCENARIOS`, then run `python3 sim.py` (numpy, matplotlib) |
| `results.json` | Parameters and results of the last run |
| `plots/*.png` | Rope position, speed, force and bus power for each scenario |

No CAD in this module: the mode needs no new parts. The hardware change it recommends (a 1 Ω brake resistor) is a one-part swap on plate L.

## Sources

- Muñoz-López A, Galiano C, Núñez FJ, Floría P (2022). [The flywheel device shaft shape determines force and velocity profiles in the half squat exercise](https://jhk.termedia.pl/The-Flywheel-Device-Shaft-Shape-Determines-Force-and-Velocity-Profiles-in-the-Half,158667,0,2.html). J Hum Kinet 81:15–25. YoYo Squat shaft r = 0.01 m; inertias 0.11–0.33 kg·m²; peak speeds 0.3–0.8 m/s.
- Beato M et al. (2024). [Current guidelines for the implementation of flywheel resistance training technology in sports: a consensus statement](https://link.springer.com/article/10.1007/s40279-023-01979-x). Sports Med 54:541–556. Inertias used in studies: 0.025–0.145 kg·m²; resistance depends on shaft radius, not only on disc inertia.
- [Exxentric inertia page](https://exxentric.com/inertia/): kBox flywheels 0.005, 0.010, 0.025, 0.050 and 0.070 kg·m².
- Keemink AQL, van der Kooij H, Stienen AHA (2018). [Admittance control for physical human–robot interaction](https://research.utwente.nl/en/publications/admittance-control-for-physical-human-robot-interaction/). IJRR 37(11):1421–1444.
- [ODrive Regen Clamp datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html): brake turns on at 2.35 V (typ) above input; brake current 40 A with heat spreader, 80 A peak for 3 s; R_brake ≥ V/80.
- [ODrive Pro datasheet](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html): DC bus 15–58 V.
- [Mean Well LRS-600N2 spec](https://www.meanwell.com/Upload/PDF/LRS-600N2/LRS-600N2-SPEC.PDF): 48 V model adjustable 45.6–52.8 V; 200% peak for ≤ 5 s at ≤ 35% duty.
