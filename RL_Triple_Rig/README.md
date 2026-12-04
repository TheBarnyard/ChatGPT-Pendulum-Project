# ENGT481 triple pendulum RL: RIG MODE, trained on what the rig logs showed (18 m/s^2 version, 2026-12-04)

MuJoCo + Stable-Baselines3 training for the **triple balance** and **triple swing-up**, from the a18 folder
(`engt481_rl_triple_a18`). **Rig mode** (2026-12-03) is the simulator rebuilt from 41 min of rig logs
(2026-12-02/03); four lanes train in it. **2026-12-04: the limit is the team's 18 m/s^2 rule** (Barney: "the max
acceleration is 18 not 8"), see "Why 18" below. **Copy lanes** (`python lanes4.py --imitate`, runs `rig18i_*`)
are the backup if RL in rig mode stays slow: they copy the rig controllers into the lane networks in about 30 min.

## rig18i (2026-12-04): copy lanes, the backup if rig-mode RL stays slow

```powershell
python lanes4.py --imitate                        # copy lanes rig18i_env + rig18i_accel, balance then swing-up (CPU)
python lanes4.py --imitate --resume               # after Ctrl+C: restarts each lane's unfinished copy phase
python watch.py --run rig18i_accel_swingup --policy best
python report.py --prefix rig18i                  # zip of the 4 runs (upload it to Claude)
```

Each phase **copies** a controller that already works in the rig simulator into the lane's network instead of
learning from reward (`imitate_rig.py`, DAgger, as `imitate.py` did for the swing-up on 2026-11-15): balance = the
balance LQR with one more state, the cart position averaged over 4 s; swing-up = the 5.0 s plan + time-varying LQR,
then that LQR. The copy is tested every round on the eval starts and stops once it passes as many as the teacher
itself, two rounds in a row. No RL after the copy (see the dead ends).

**Why (cloud tests 2026-12-04, 8 envs, [SIM]).** Rig-mode SAC stalls at 0.4-0.7 s holds after 100-120k steps in
every variant tried, while the ideal simulator passes at 100k. Switching rig parts off one at a time: drive, slip,
latency, timer, stalls and model spread together still learn (7 s holds at 120k); the sensing chain is what slows it.
- **Estimator noise:** RigObserver at s=20 leaves about 0.07 rad/s of rate noise on arm 3, and the RL policies use
  2-4x the LQR's gains (arm-3 rate gain 120-320 m/s^2 per rad/s), so the noise alone saturates 17.5 m/s^2. At s=5
  the rate error is 0.011-0.04 rad/s with no bias under model spread. Copy lanes use `--rig-obs-s 5`.
- **Calibration:** +-0.25 deg angle offsets make any fixed-gain balance settle off centre (joint 3: 0.25 deg ->
  0.46 m) and walk into the rail. The LQR with the averaged position as a state (Bryson 0.05 m, tau 4 s, command
  weight 2 m/s^2) passes 19 of 24 instead of 12 of 24. Copy lanes add `--x-lp-obs 4` (that averaged step count / 0.36
  as the last input).
- **Dead ends:** fine-tuning an ideal-sim policy in rig mode (collapsed 1.1 -> 0.45 s holds in 20k steps); 8 gradient
  steps / batch 512; target entropy -2.1; s=5 or the averaged-position input for RL (no speedup by 120k); SAC
  fine-tuning of a copied balance (return 658 -> 38 within 10k steps, as the copied swing-up did in November); a slow
  trim of the joint-3 reading (the walk to the rail takes 1-2 s); in 'hard' rig worlds the controllers themselves fail
  (balance LQR 6 of 24, planned swing-up 2 of 16), so the copy lanes skip `robust` (and `gentle`, whose only
  difference is its reward).

**Results (cloud, strict test: held, commanded accel <= 18 m/s^2, slip <= 10 mm) [SIM]:**

| | Balance: final check / new starts | Swing-up: final check / new starts |
|---|---|---|
| `env` copy (speed command) | 16 of 20 / 19 of 24 | 18 of 20 / 34 of 40 |
| `accel` copy | 16 of 20 / 18 of 24 | 16 of 20 / 30 of 40 |
| The controller it copies | LQR + averaged position: 19 of 24 | plan + time-varying LQR, then that LQR: 34 of 40 |

Final check = the 20 eval starts (`imitate_rig.py`'s last step; best.zip was picked on 12 of them, so it flatters);
new starts = starts never used for copying or picking (seeds 20000+ and 30000+). One cloud run of both lanes on 4 CPU
cores: about 25 min. The balance copies fail on the same starts as the LQR. **Swing-up catch fix:** with `plan_expert.py`'s time-varying LQR (cart weight 0.25 m) the cart drifted
0.1-0.25 m off the plan's path during the catch (4-5 s; the plan itself is within 40 mm of the centre there) and
5 of 16 swing-ups ran into the 0.36 m stop; the copies use a cart weight of 0.10 m (`--plan-cart-m`): 34 of 40 new
starts instead of 26 of 40 for the controller, cart within 0.17-0.20 m instead of 0.25-0.31 m (median of the
largest excursion while up). The first copies with 0.25 m passed 7 and 10 of 16 new starts.

**What a Pi script needs to run a copy-lane policy:** as for the RL lanes below (RigObserver, step count as x,
commanded speed as x-dot, `_obs()`, `timer_speed()`, `envelope_clamp()` 17.5 flat; accel integrates the output),
plus RigObserver `s=5` and the averaged-position input: every control step `x_lp += (x_steps - x_lp) * min(1, dt / 4)`
(dt = 0.01 s, longer after a loop stall), input `x_lp / 0.36` last. The env lane has 25 inputs, accel 26.

**The same two changes help the existing LQR scripts directly:** the balance gain with the averaged position,
`acc = -K [th1 w1 th2 w2 th3 w3 x v x_lp]`, K = [-288.28, -10.24, 821.31, 43.20, -655.61, -77.61, -13.77, -17.35,
-15.31] (`imitate_rig.lqr_with_xlp`, rig-fitted model; joint angles as in `plan_expert.state()`), and an angle
calibration well under 0.25 deg per joint.

## rig18 (2026-12-04): four lanes in rig mode, balance then swing-up, 18 m/s^2

```powershell
python lanes4.py                                  # 4 lanes side by side (runs rig18_*); Ctrl+C pauses all of them
python lanes4.py --resume                         # continue where each lane stopped
python dashboard.py --port 8000 --lane env        # one dashboard per lane: 8001 accel, 8002 gentle, 8003 robust
python report.py --prefix rig18                   # diagnostic zip of all 8 runs (upload it to Claude)
```

**What rig mode adds** (`train.py --rig`; all of it is in `pendulum_env.py`, see its docstring):

| Part | From the rig logs | In the simulator |
|---|---|---|
| Arms | CAD model 0.6 deg off 0.5 s ahead; fitted model 0.2-0.4 deg | `model/` = the fitted model (joint 1 damping x8 + dry friction, arm 3 ratios -9 %, cart lag 4.6 ms); every episode +-4 % masses/inertias, joint friction x0.6-1.6 |
| Cart drive | November 2026: clean reversals at 20-28 m/s^2 through 0.78 m/s (about 25-40 N); 2026-12-02/03 logs: falls behind above about 11 N and never catches up (set screw / belt suspected) | Stepper lag 3-4.5 ms; force cap F0 (1 - (v/V0)^2): `--rig-drive healthy` (default, the November cart) F0 40-48 N, V0 1.5-1.8 m/s = 29-38 N at 0.8 m/s; `weak` (the 12-03 logs) F0 20-26 N, V0 0.85-1.05 m/s. Slips when 0.04-0.07 m/s behind, then only 15-50 % force until the speeds match; lost distance stays lost |
| Cart position | Cart travels 0.982 of the step count | The policy sees the step count and the commanded speed, never the true cart; true cart = 0.97-0.995 of it |
| Angles | 200 Hz radio, sample age p99 13-31 ms, 14-bit encoders | Samples lost 8-35 %, rare 15-70 ms blocks, +-0.25 deg calibration error; the policy gets the RigObserver estimate |
| Timing | Arduino replies in 2.7-4.7 ms; Pi loop stalls up to 169 ms | 2-6 ms command latency, /8 timer rounding, rare 10-60 ms loop stalls |
| Ends | Rig scripts stop at 0.36 m; limit switches at about 0.48 m | Episode ends when the step count passes 0.36 m or the true cart passes 0.48 m |

**The four lanes** differ only in how they live with the 18 m/s^2 rule (seeds differ too):

| Lane | How | Pi script must |
|---|---|---|
| `env` | Speed command; every 10 ms step clamped to abs(a) <= 17.5 m/s^2 (the 18 rule less 0.5 for the /8 timer rounding), speeding up and slowing down | Run `envelope_clamp()` on every command (speed step at most 0.175 m/s per 10 ms) |
| `accel` | The policy commands the acceleration (at most 17.5 m/s^2), integrated to a speed, same clamp | Integrate the output, then `envelope_clamp()` |
| `gentle` | As `env`, and the reward is multiplied by 1/(1+e^2), e = max(0, abs(commanded accel - the plan's accel at that step) - 2)/4: x0.5 at 6 m/s^2 off the plan, the reference is 0 after the plan. Following the plan costs nothing (the planned controller scores 0.98 during the swing); chatter around it does (`--gentle --gentle-plan --gentle-free 2 --gentle-ref 4`) | As `env` |
| `robust` | As `env`, in 'hard' rig worlds (2-10 ms latency, up to 50 % radio loss, +-8 % masses, joint friction x0.4-2.5, +-0.5 deg calibration, more Pi stalls, weaker drive down to about 22 N at 0.8 m/s) | As `env` |

Every lane: `--rig --rig-drive healthy --max-speed 1.0 --rail-limit 0.36 --upright-spread 0.03`. Balance first (from
scratch, `--plan-obs`, each joint starts within +-0.03 rad of straight), then the swing-up warm-started from that
lane's balance `best.zip`, with the v2j recipe (follow-the-plan reward, hold bonus, 60 % plan starts).

**Why 18 and not 8 (first rig run, 2026-12-04).** The first version (prefix `rig`, about 2 h on the RTX 4060) used
the 12-03 motor envelope abs(a) <= 8 (1 - (v/1.0)^2) and the weak 12-03 drive. None of the four balance lanes passed
in 2M steps: every eval episode fell within about 0.45 s (upright about 50 %), with the command pinned at the
8 m/s^2 limit and chattering 20-46 reversals/s; the swing-ups (about 0.36M steps) never got an arm up. The upright
LQR shows why: from those starts (each joint +-0.08 rad, arm 3 up to 14 deg) it caught 2 of 24 at 8 m/s^2 in the
rig simulator, and only 7 of 24 even in the ideal simulator with an 18 m/s^2 clip. With +-0.03 rad starts and an
18 m/s^2 clip it catches 23 of 24 in the ideal simulator [SIM]. So: the team's 18 m/s^2 rule (PUC decision 0005),
a drive that can deliver it (the November cart), and balance starts the size of what a swing-up catch hands over.
The 12-03 envelope and drive are still there for a cart that slips (`--env-a 8 --env-vtop 1.0 --rig-drive weak`).

**Why every lane learns with the clamp on (turbo6, 2026-12-03).** The 4 v2j seeds on the old V2-arms model (ideal sim) all learned the swing-up, first passing evals at 1.6-2.4M steps (`turbo6_s1` solved at 2.4M, 2 h 4 min with 4 lanes on the RTX 4060). But they swing up by banging the cart at whatever limit there is: during the swing the commanded acceleration has a 95th percentile of 15-74 m/s^2 and peaks of 67-195 m/s^2; once up they balance gently (95th percentile 0.1-0.8 m/s^2). Clamped afterwards they fail: with an 18 m/s^2 cap 9 of 16 test episodes held, with 12 m/s^2 7 of 16, with 8 m/s^2 0 of 16 [SIM]. So the limit has to be there while the policy learns.

**Pass test** (balance 3 evals in a row, swing-up 5): all eval episodes held, commanded acceleration at or under
18 m/s^2, and **at most 10 mm of cart travel lost to slip** in every episode (`--slip-pass-mm`). The eval line in
console.log adds `rig drive: slip max .. mm (.. slips, .. force-capped frames, .. Pi stalls)`; the lanes table shows
`slip` (`!` = over 10 mm).

**Swing-up plan** (`model/triple_swingup_plan.json`, made by `python model/make_plan_rig.py`): 5.0 s, track 0.26 m, 0.70 m/s, 6.8 m/s^2, 9.5 N drive force, at most 0.45 m/s for the last 1.5 s (the catch); planned inside the 12-03 envelope, so far inside 18 m/s^2. Needs `pip install casadi` only to re-make it. The planned controller (`python plan_expert.py`, gentle rig feedback) in the rig simulator, healthy drive, 17.5 clamp: 4 of 8 pass, 1 mm median slip; three of the other four catch it, hold 2.5-3.5 s, then the cart walks into the rail end (one misses the catch). That walk is the +-0.25 deg calibration error: an angle reading off by a fraction of a degree makes a fixed-gain balance controller settle with the cart off centre (median about 0.3 m for these gains, 0.7 m at the 90th percentile). With no calibration error (model spread still on) it passes 7 of 8 [SIM]. So on the rig the angle calibration has to be well under a quarter degree per joint, or the balance needs integral action on the cart position.

**What a rig script needs to run one of these policies** (all in `pendulum_env.py`, copy unchanged):
`RigObserver` (angles and rates from the joint readings, their ages and the commanded acceleration), the step
count as x and the commanded speed as x-dot, the 24 inputs in `_obs()`, `timer_speed()` for the Fine timer and
`envelope_clamp()` (17.5 m/s^2, flat) for every lane. Receiver slots 1, 2, 3 = arm 1, joint 2, joint 3.

Single runs: `python train.py --task triple_balance --plan-obs --rig --rig-envelope --max-speed 1.0 --rail-limit 0.36 --upright-spread 0.03`.
Rig options: `--rig-world normal|hard`, `--rig-drive healthy|weak`, `--env-a 17.5`, `--env-vtop 0` (> 0 = speed-derated
envelope), `--upright-spread 0.03`, `--rig-est model|kf|diff`, `--rig-obs-s 20`, `--slip-pass-mm 10`,
`--rig-off sensor,slip,latency,spread,stall,timer` (tests only).

## rig (2026-12-03): the first rig version (8 m/s^2 envelope, weak drive)

Same lanes with `--rig-drive weak --env-a 8 --env-vtop 1.0 --upright-spread 0.08` and `--max-accel 8` in the accel
lane, prefix `rig`. Its result is above ("Why 18"). The 12-03 plan test (plan_expert, rig accel cost 1.0): 5 of 8
pass in the rig simulator, 2 mm median slip; hard worlds 0 of 8 [SIM].

## a18 (2026-12-02): four lanes, balance then swing-up, 18 m/s^2 to pass

```powershell
python lanes4.py                                  # 4 lanes side by side; Ctrl+C pauses all of them
python lanes4.py --resume                         # continue where each lane stopped
python dashboard.py --port 8000 --lane cap        # one dashboard per lane: 8001 accel, 8002 penalty, 8003 gentle
python report.py --prefix a18                     # diagnostic zip of all 8 runs (upload it to Claude)
```
Each lane trains **triple_balance** from scratch first, then **triple_swingup** warm-started from its own balance
`best.zip`. A lane moves on as soon as its own balance is done (3 passing evals in a row, or 2M steps); the lanes
never stop each other. The swing-up uses the v2j recipe that solved it before: follow-the-plan reward (the new
4.0 s plan for these arms) + hold bonus, 60 % of episodes started along the plan. Runs: `runs\a18_<lane>_balance`
and `runs\a18_<lane>_swingup`.

**The 18 m/s^2 rule.** The commanded cart acceleration (change of the cart speed command per 10 ms step, what the
Pi asks the stepper for) must stay at or under 18 m/s^2 in every eval episode, or the eval does not pass, however
well it balanced. The eval line, the lanes table, the dashboard and the HUD show it as `cmd acc` (`!` / `OVER 18`
when over). The measured cart acceleration in the simulator is shown too; it stays within about 0.3 m/s^2 of the
commanded one for the planned swing-up.

The four lanes differ only in how they stay under 18 m/s^2:

| Lane | How | Rig note |
|---|---|---|
| `cap` | The speed command can change at most 18 m/s^2; the env clamps it, the policy cannot go over | The Pi script must clamp the same way (speed step at most 0.18 m/s per 10 ms) |
| `accel` | The policy commands the cart acceleration directly, at most +-18 m/s^2; it is integrated to a speed | The Pi script integrates the policy output into the speed command |
| `penalty` | No limit; every step above 12 m/s^2 loses reward (0.5 at 18, 2 at 24) and a step over 18 loses 2 more, so it earns nothing (never less than 0, so falling never pays) | Policy output used as is |
| `gentle` | No limit; the reward is multiplied by a slower-is-better factor: 1 below 6 m/s^2, 0.5 at 18, 0.2 at 30 | Policy output used as is |

Balance runs also get the 12 plan inputs (all "upright, centred", clock at the end; `train.py --plan-obs`), so the
balance network fits the swing-up network and can warm-start it.

**New swing-up plan** (`model/triple_swingup_plan.json`, `python model/make_plan.py --accel 10`): 4.0 s, track 0.40 m,
1.2 m/s, peak 6.4 m/s^2. The planned controller (`python plan_expert.py`) passes 10 of 10 episodes on the new arms,
score 946, commanded acceleration at most 8.7 m/s^2 (also with the 18 m/s^2 cap) [SIM].

Options: `--layout cuda,64,8,4096` (default with a CUDA GPU), `--lanes cap,accel` (fewer lanes), `--prefix a18b`
(a second set), `--balance-steps`, `--swingup-steps`, `--swingup-eval-every 100000`.
Single runs: `python train.py --task triple_balance --plan-obs --cart-accel-limit 18` (or `--action-mode accel
--max-accel 18`, `--accel-penalty 0.5`, `--gentle`); `--accel-pass 18` is the default pass limit (0 = off).

## v2j (2026-11-16): RL with a follow-the-plan reward and a hold bonus

turbo4 (v2i, 10.5M steps per seed) only learned the final catch: it finished from 3 s into the plan (arms already 20 to 30 deg from upright) and never from 2 s or earlier. v2j changes what RL is paid for (Barney's choice):
```powershell
python turbo.py --prefix turbo5 --variants track,track-quiet --layout cuda,64,8,4096
```
- **Follow-the-plan reward (`--reward track`).** Each step pays 0 to 1 for how close the arms, their speeds, the cart and its speed are to the planned swing-up at that moment (`model/triple_swingup_plan.json`, the same plan `plan_expert.py` follows). After the plan ends the reference is upright, still and centred, so the same reward then pays for balancing. The episode ends as soon as any arm is more than 0.8 rad (46 deg) off the plan (end code `o` = off-plan), so rolling the arms round can no longer earn anything. This is the DeepMimic recipe (Peng et al., 2018): reference reward + starts along the reference + early end.
- **The policy sees the plan.** 12 more inputs: the plan's arm angles (sin, cos), arm speeds, cart position and speed at this moment, and how far through the plan it is (0 to 1). So these runs start from scratch: the balance warm start's network has the old 12 inputs.
- **Hold bonus (`--hold-bonus 1.0`, Barney's idea).** While all three arms count as up (within 12 deg and slower than 2 rad/s), each step earns an extra `1.0 x (1 - exp(-held / 1.5 s))`, growing the longer they stay up without a break and levelling off at 1.0. Holding 3 s straight earns about 170 bonus points; three separate 1 s holds about 81.
- **Starts.** 60 % of training episodes start at a random point of the plan (or just after it), 10 % upright (= after the plan), the rest hanging. The evals still start hanging and use the normal pass test.
- **Seeds.** `track` uses SAC's default exploration target, `track-quiet` about a third of it (`--target-entropy -2.1`).
- **Reading progress.** Because an episode ends when the arms leave the plan, the eval return from hanging is roughly how many 10 ms steps it followed the plan: about 400 = it got through the whole 4 s plan; well above 400 = it is also holding the balance (up to about 1.9 per step with the hold bonus). The "plan from" column works as in v2i.

## v2i (2026-11-15): pure RL with plan starts, with a progress check

Barney's choice after v2h: try plain RL again, with half of the training episodes started at a random point of the planned swing-up (`--variants plan`). Experimental: checked only for start-up, pause and resume, not for learning.
```powershell
python turbo.py --prefix turbo4 --variants plan,plan-quiet --layout cuda,64,8,4096
```
- **Two seeds, two exploration settings.** `plan` keeps SAC's default exploration target (about 0.09 command noise). `plan-quiet` lowers it (`train.py --target-entropy -2.1`, about 0.03), because the imitation policy only survives about 0.03.
- **Progress check ("plan from").** The eval from hanging stays at 0 % until the policy can do the whole swing-up. So each eval now also runs four noise-free episodes started on the plan 3.5, 3, 2 and 1 s into it, and reports the earliest one it finishes (upright for at least half of the episode): the line `plan starts: finishes from 3 s in (...)` in console.log and the `plan from` column in the turbo window. It should move from `-` to 3.5s, 3s, 2s, 1s as training works backwards. For reference: the imitation policy finishes from 1 s; the balance warm start finishes from none (it holds 21 % from 3.5 s, then runs into the rail).

## v2h (2026-11-15): the triple swing-up works: planned controller + imitation

Four RL runs of about 11M steps each (energy, energy-spin, accel18, smooth; 2026-11-14/15, about 8.5 h) did not solve the swing-up. Three settled into rolling the three arms round together about once a second (best score 583, 588, 467 of 1200; 0 % upright); the smooth one sits still from hanging in the noise-free test. v2h takes another route:

1. **Planned controller** (`plan_expert.py`, no learning). `model/triple_swingup_plan.json` is a 4.0 s swing-up found by trajectory optimisation for this model (the team's planning method from PUC Math/Triple; `model/make_plan.py`, which needs `pip install casadi` only to re-make the plan after a model change). A time-varying LQR keeps the arms on the plan, then the balance LQR holds. In this simulator it passes the triple swing-up test in 20 of 20 episodes: score 946, upright at 3.2 s, cart at most 1.2 m/s, 0.40 m of track and 6 to 13 m/s^2.
```powershell
python plan_expert.py                              # 20 test episodes, prints PASS/fail
python watch.py --task triple_swingup --plan       # watch it live
python record.py --task triple_swingup --plan      # mp4: runs\plan_triple_swingup.mp4
```
2. **Imitation** (`imitate.py`, a few minutes, CPU). Teaches the normal 256x256 SAC policy to copy the planned controller (DAgger: the policy shares the driving, the controller labels every visited state). In testing (two runs, seeds 0 and 1, 3 CPU threads): 20 of 20 episodes pass after 4 and 5 rounds (4 to 6 minutes), score 947 and 946, cart at most 8 to 11 m/s^2 in the test episodes. A single round can dip (seed 1: 0 of 10 in round 1); the best round is kept and it stops after three all-pass rounds in a row. With the 18 m/s^2 acceleration cap switched on it still passes (3 of 3 episodes, score 947). Result: `runs\imit_triple_swingup\best.zip`, a normal policy for `watch.py`, `record.py` and `train.py --init-from`.
```powershell
python imitate.py
python watch.py --run imit_triple_swingup --policy best
```

**RL on top of the imitation policy is not ready.** Tested: `train.py --init-from <imitation best.zip> --actor-freeze-steps 30000 --plan-start-prob 0.4`. The score stayed 940 while only the critic learned (to 30k steps) and fell to 27 within 5,000 steps after the policy was allowed to change. `best.zip` keeps the imitation score in that case, but nothing is gained. The policy tolerates little command noise (passes 6 of 6 at noise 0.03, 3 of 6 at 0.05, 0 of 6 at 0.10; SAC's default exploration target is about 0.09) [SIM], which is a likely reason plain SAC never held a catch [HYP].

Also new, experimental and untested beyond a start-up check: `turbo.py --variants plan` (energy reward from the balance warm start, half of the training episodes start at a random point of the plan, no imitation), `train.py --plan-start-prob`, `train.py --actor-freeze-steps`.

Dropped: choosing the plan point from the state instead of the clock in `plan_expert.py` (13 of 20 passes instead of 20 of 20); letting the policy drive alone while collecting imitation data (passes fell from 10/10 to 3/10 as its share went from 70 % to 100 %, because the controller's labels follow the clock).

## v2g (2026-11-15): resume several turbo groups in one window

```powershell
python turbo.py --prefix turbo2,turbo3 --resume   # turbo2_s1, turbo2_s2, turbo3_s1, turbo3_s2 together
```
All listed runs share the PC: CPU threads are split between them (10 usable cores / 4 runs = 2 each) and they share the GPU, so each run is slower than alone; the total st/s is about the same. Ctrl+C pauses all of them; the same command continues. The first run to solve stops the others. Only `--resume` takes a comma list.

## v2f (2026-11-13): exact pause and resume

Ctrl+C (in the turbo window or a train.py window) now saves each run's policy, optimisers and exploration level (`latest.zip`), its replay buffer (`replay_buffer.pkl`, about 110 MB per run) and its counters (`resume.json`: step, best, pass streak, next eval, elapsed time). Continue exactly where it stopped:
```powershell
python turbo.py --prefix turbo3 --resume        # all seeds of that turbo run
python train.py --resume turbo3_s1              # or a single run
```
Runs paused with an older version (no replay buffer) still resume; they refill 20k steps before learning again.

## v2e (2026-11-13): cart acceleration variants (turbo default)

`python turbo.py` now runs one seed of each:
- **accel18:** the cart acceleration is capped at 18 m/s^2 (the commanded speed ramps at most 18 m/s^2 per 1 ms physics step), like the stepper's stall limit. `train.py --cart-accel-limit 18`.
- **smooth:** no cap, but the reward is multiplied by a gentle-acceleration factor: 1 below 5 m/s^2 and below 5 m/s^2 change per 10 ms step, 0.5 at 20 m/s^2 (or 25 m/s^2 per step), falling further above. Because it only scales the positive reward, standing still (reward 0) can never pay more than moving; the factor bites hardest once the arms are up. `train.py --smooth-reward`.
Both use the v2d energy reward. Max cart acceleration (10 ms average) now shows next to max speed in the eval lines, dashboard, report, turbo window and a new HUD line (cart v and a, now and max) in the live view and videos.

## v2d (2026-11-13): energy reward for the triple swing-up (current default)

v2b's `h^2` height reward is flat near hanging, so in testing its evals from hanging still sat still at 100-150k steps. v2d's `triple_swingup` reward is `0.3*h + 0.2*e_term + 0.5*prod(up_i)`: linear height h, plus an energy term that peaks when the arms' energy (cart frame, potential + kinetic) equals exactly the upright energy, so pumping pays at once and spinning does not. In testing it swings hard from the first evals (return 70 to 293 by 125k) but fan-blades (arms up to 50 rad/s), not up yet. Optional anti fan-blading penalty: `--spin-penalty 0.01` (per rad/s above 25 rad/s). `turbo.py` runs one seed of each by default (`--variants energy,energy-spin`). The reward can be chosen with `train.py --reward energy|height|plain`.

## v2b (2026-11-13): triple swing-up fix

The first version's swing-up learned to sit still: the plain reward is about 0 unless all three arms are up, and the warm start from the balance policy left almost no exploration (SAC entropy coef 0.004). v2b changes only `triple_swingup`:
- **Height reward:** `0.5*h^2 + 0.5*prod(up_i)`, with h = the summed heights of the three link ends (0 = hanging, 1 = upright), so every bit of lift earns something. Holding upright still scores highest.
- **Random-state starts:** 30 % of training episodes start in a random pose (all angles, up to 2 rad/s); 10 % upright and 60 % hanging. Evaluations always start hanging.
- **Exploration reset:** with `--init-from`, the swing-up resets the entropy coef to 0.1 (`--ent-coef-init` to change it).

## Turbo (v2c): train the swing-up as fast as the PC allows

```powershell
python turbo.py --dashboard
```
Benchmarks CPU and GPU learner layouts on your PC (about 20 s each), then runs 2 independent swing-up seeds in parallel with the fastest one, warm-started from `runs\tri_1_triple_balance\best.zip`. The first seed to solve stops the other. Trainers run at below-normal priority, 2 cores stay free, and evals, videos and checkpoints happen every 200k steps. Every layout uses the same 512 samples per collected step as the normal run; only the number of updates changes (fewer, bigger ones). Options: `--seeds 3`, `--reserve-cores 4`, `--layout cuda,32,8,2048` (skip the benchmark), `--from <best.zip>`. Runs: `runs\turbo_s1`, `runs\turbo_s2`.

## Install (once, Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Linux/WSL: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`, then `sudo apt install -y libegl1 libgl1` for videos.

## Train

```powershell
python run_all.py --dashboard
```
- `triple_balance` first; stops after **3** passing evals in a row (all 3 eval episodes last 10 s with >= 95 % upright). Budget 3M steps.
- `triple_swingup` warm-starts from that `best.zip`; stops after **5** passing evals in a row (12 s episodes: swing up within 6 s, then hold >= 6 s, >= 45 % upright overall). Budget 60M steps; Ctrl+C any time, `latest.zip` and `best.zip` are kept.
- Best replays: `runs\tri_best_videos\`. Report zip: `runs\tri_report_<time>.zip` (`python report.py --prefix tri`).

Other ways to run:
```powershell
python run_all.py --only triple_balance
python run_all.py --only triple_swingup --swingup-from runs\tri_1_triple_balance\best.zip
python train.py --task triple_balance --dashboard
python run_all.py --dashboard -- --randomize        # +-10 % masses, servo stiffness, 0-10 ms latency, encoder noise
```
Double policies cannot be warm-started here (12 inputs instead of 9). The double tasks still exist (`--task double_balance`) but use the old CAD double model.

## After training

```powershell
python watch.py --run tri_2_triple_swingup --policy best
python record.py --run tri_2_triple_swingup --seconds 12 --episodes 3
python watch.py --task triple_balance --lqr          # LQR reference on this triple model
python watch.py --task triple_swingup --passive      # physics only
```

## The triple model (`model/triple_pendulum.xml`, a18: the 2026-12-02 three-arm model)

From the Claude project folder `ThreeArmModel/` (`assemble_triple.py`): arm 1 machined 6061 (CAD `arm_1.stp`),
arms 2 and 3 ABS prints (20 % infill, 4 walls), each with the full hub kit (PLA mounts, 2 x 608, MT6701, XIAO,
BT2.0 battery, shaft mount, screws, velcro ties); arm 3 has no shaft, collars or magnet. Link n = arm n + the
joint-n shaft assembly clamped in its small hole. Arms 34 mm apart along the hinge. Meshes decimated for training.

| Link | Length | Mass | CoM from own pivot | I about CoM (swing) |
|---|---|---|---|---|
| 1 = arm 1 | 200 mm | 144.6 g | 134.7 mm | 7.19e-4 kg m^2 |
| 2 = arm 2 + joint-2 shaft | 250 mm | 146.8 g | 129.2 mm | 1.72e-3 kg m^2 |
| 3 = arm 3 + joint-3 shaft | 300 mm | 160.0 g | 163.4 mm | 2.70e-3 kg m^2 |

Joint damping as before (b1 1.63e-4, b2 = b3 1.24e-4 N m s), cart 0.969 kg. The printed bodies (34.8 g, 40.7 g)
are calculated, not weighed [SIM]. The old V2-arms model is kept as `model/triple_pendulum_v2arms_old.xml`,
`model/triple_swingup_plan_v2arms_old.json` and `params.json` key `triple_v2arms_old`.

## Rig match and limits

- 100 Hz policy, 1 kHz physics, cart velocity command, 1.4 m/s limit, episode ends at |x| >= 0.50 m (track is about +-0.54 m).
- The cart is an ideal velocity servo: the real motor stalls at about 16-18 m/s^2 reversals (2026-11-05 cart jolt debug); not modelled here.
- Bearing Coulomb friction, belt stretch and radio timing noise are not modelled.
