---
title: Gate-bias dependence of the onset (Oct 15 exploration)
tags: [results, physics, open]
date: 2026-12-07
---
# Onset vs Vg: measured later at more positive Vg

**Measured (reported to Ian 2026-10-15, new data pending):** the collapse comes **later** as Vg becomes more positive. The hot-electron model predicts the opposite ([[gate-bias]]), the discriminating signature listed in [[field-driven-trapping]].

## A. Can the present model explain it?
- **Access-region traps, energy balance (job 46040979):** late set at y 2.4 µm, τ 1 ps collapses at **0.3–0.4 V at Vg −2, −1 and 0** (`figures/vgOnset_EB.png`); τ 0.1 ps: 0.7 V at −2, 0.7 V at −1, 0.6 V at 0 (77.6 → 0.053 mA/mm), i.e. if anything slightly *earlier* at higher Vg. Same as the local-field result: current-driven, no later onset at higher Vg.
- **Why:** trap-free Te at Vd 0.4 V (τ 1 ps) is 304 / 306 / 307 K at y 2.4 µm for Vg −2/−1/0, with no Vg dependence, but **346 / 314 / 309 K at the gate drain edge** (y 0.14 µm). Only traps at the gate edge would see less heating at higher Vg.
- **Gate-edge traps with the energy balance** (y 0.2 / 0.3 µm, 4e18 / 5e18, job 46052606): **all collapse at 0.3–0.4 V at Vg −2, −1 and 0** (4e18 → ~1e-4 mA/mm, 5e18 → ~1e-6; 4e18 at 0.4 V, 5e18 at 0.3 V, identical at every Vg; one task, y 0.2 4e18 Vg −1, hit the 6 h limit at Vd 1.4 V). The lower gate-edge Te at higher Vg is offset by the larger current. So within the present hot-electron model **no trap position gives a later onset at higher Vg**.

## B. Field-driven models (exploratory worktrees, not in main)
Branches `explore/field-capture` and `explore/gate-injection` (on GitHub; workstation worktrees `~/HEMTRAD-wt/field-capture` and `~/HEMTRAD-wt/gate-injection`; the HPG worktrees were deleted on 2026-12-05 and their run dirs copied to `~/hpg-archive/2026-12-05/HEMTRAD-wt/` on the workstation). New levers, default off (`capMode hot`): `capMode field|gate`, `capField lat|tot|qfn`, `capForm pf|fn`, `capBeta`, `capF0`, `capFth`, `injLen`; plus a `fieldProfile` dump in `drivers/pulsedIV.tcl`. The field lowers the capture barrier, entered as an equivalent TeTrap so `IonizedAcceptor`, `FillStep` and the Te ramp are unchanged. pf = capBeta·√F (Poole–Frenkel), fn = kT·capF0·(1/capFth − 1/F) ≥ 0 (tunnelling rate ∝ exp(−F0/F)).
- **Gate-edge field** (peak |∂ψ/∂y| near the AlGaN top at y ≈ 0.14 µm, trap-free): 2.9e5 / 1.2e5 / 4e4 V/cm at rest for Vg −2/−1/0; +~6e3 V/cm per 0.1 V of Vd at −2 and −1. Mid-barrier: 1.35e5 / 5.8e4 / 1.6e4.
- **Poole–Frenkel (√F), local field or gate injection** (jobs 46040980, 46042673): either nothing to 2 V or traps full at rest (Id 1e-8 / 1e-4 / 1 mA/mm at Vg −2/−1/0 from Vd = 0). √F is too soft to make a ~10% field rise switch the traps.
- **Gate injection, FN** (supply set by the gate-edge field, decaying along the surface with injLen; jobs 46046389, 46048098): right Vg ordering, but **no sharp collapse**. Charge at y 1 µm does not raise the gate-edge field, so there is no runaway.
- **Virtual gate = surface trap sheet + FN local lateral-field capture** (σx 5 nm, σy 0.8 µm at y 1.2 µm, 0.15 eV, peak 2e19 ≈ 1.2e13 cm⁻², capF0 2e7, capFth 1.4e5, hotEb 2.0; jobs 46052532, 46054851; `figures/vgOnset_virtGate.png`): **Vg −2: 21 → 5.3 → 0.0019 → 7e-9 mA/mm at Vd 0.2–0.6 V (onset 0.5 V); Vg −1.5: 0.5 V; Vg −1, −0.5, 0: no collapse to 1.8–4 V.** Filled traps extend the depletion and push the field peak outward: the feedback that a sharp collapse needs. capFth 1.6e5: onset 0.8 V at −2, none at −1.5 to 1.9 V. Peak 1e19: no collapse. Level 0.0 eV: onset 0.5 V. **Late drop, unresolved:** Vg −1 (Fth 1.4e5) runs normally to 359 mA/mm at 3.4 V, then 356 → 279 at 3.5–3.6 V; Fth 1.6e5 at Vg −1.5 likewise 271 → 233 at 3.4–3.6 V. Both then end `PULSED GAVE UP` at Vd 3.7 V (46054851 tasks 1 and 3), so whether this is a late collapse is open. Fth 1.6e5 at Vg −1 and −0.5, and Fth 1.4e5 at −0.5, run normally to 4 V (380–430 mA/mm).
- **Misfits:** the onset shift is switch-like (≤ −1.5 V collapses, ≥ −1 V does not) because the gate-edge field drops steeply with Vg; Id before the collapse is already ~40% low at Vg −2; the post-collapse current sits at the 1e-8 noise floor (no creep, far deeper than the measured ~1000×). Softer capF0 (5e6, 1e7, capFth 1.2e5, Vg −2 … 0) was run as job 46057777; results under "Softer capture" below.

- **Onset map with finer steps** (job 46106674, `params_virtGate4.txt`, Vd step 0.05 V, retryDepth 7, teRampMin 5e-4, Fth 1.4e5; `figures/vgOnset_virtGate4.png`): Vg −1.75 collapses at 0.25 V (8 → 2e-9 mA/mm); Vg −1.25 runs to 334 mA/mm at 3.65 V, then 267 → 130 at 3.75–3.8 V and `PULSED GAVE UP` at 3.85 V; Vg −1 runs to 377 at 4.05 V, then 375 → 328 at 4.1–4.15 V and gives up at 4.2 V. Fth 1.6e5 at Vg −1.5: 273 → 258 at 3.75–3.85 V, then `PULSED GAVE UP` at 3.9 V (task 1, 2 h 52 min). **The late drops depend on the step size** (Vg −1: 3.6 V with 0.1 V steps, 4.1 V with 0.05 V), so where the late onset lands depends on the sweep history. Onset vs Vg: 0.5 (−2), 0.25 (−1.75), 0.6 (−1.5), ~3.8 (−1.25), ~4.1 V (−1). This is still a jump between −1.5 and −1.25, then a slow drift.

- **Why the late onset depends on the Vd step** (driver reading, 2026-10-16; no new runs):
  - Each Vd point runs `FillStep` (`fillIters` = 4 rounds of `UpdateTe`, w 0.5 → `device` → `CaptureTraps`). The trapped charge is `max(TrapFrozen, live)` and `CaptureTraps` copies it into `TrapFrozen`. So charge captured in any round is kept (fill-only ratchet). `TeTrap` (here the field-equivalent capture temperature) carries over between points but can go back down.
  - The first `UpdateTe` at a new Vd uses the field solved with the previous point's charge. Near the threshold that field is higher where the sheet will fill than it is once the new charge has settled. The ratchet keeps what was captured on that transient, so a larger Vd jump captures more charge.
  - Data agree. 0.1 V and 0.05 V steps give the same Id to <0.03% up to 3.2–3.4 V, where the feedback is weak; then the coarse step is lower (Vg −1: 356 vs 364 mA/mm at 3.5 V, 279 vs 368 at 3.6 V; Fth 1.6e5 at Vg −1.5: 268 vs 272 at 3.5 V, 233 vs 273 at 3.6 V).
  - The FN capture form is very steep: d(ΔE)/dF = kT·capF0/F² ≈ 2.6e-5 eV per V/cm at F ≈ 1.4e5. With ~6e3 V/cm per 0.1 V of Vd (gate-edge probe, so only a rough guide for the sheet at y 1.2 µm), that is ~0.16 eV ≈ 6 kT per 0.1 V. So near the onset one step changes the capture by ~e⁶, and the late onset is not converged in Vd step. The give-ups right after each drop are the same runaway, which Newton can't follow.
  - **Consequence:** late onsets (Vg ≥ −1.25) are upper-bound-like estimates that move earlier with coarser steps. The early onsets (≤ 0.6 V) are reached within a few steps from rest and agree between runs.
  - Tests proposed to Ian: (1) same fills per volt, different jump (Vd_step 0.05 with fillIters 2 vs 0.1 with 4), plus a 0.025 V step, to see if the onset converges as the step shrinks; (2) a model option to iterate each Vd point to self-consistency (until TeTrap is within a tolerance of its target, as the Te ramp does) instead of a fixed 4 rounds. That changes what a point stands for (4 pulses → steady state), so it is a modelling decision.

## Converged check on the fixed contact (Dec 8)
- At the converged protocol (p 0.0016, [[p-convergence]] §12) the field-scaled strike B collapses at Vg +1 V with onset 0.394 V (T) / 0.381 V (R), and at Vg −2 V with onset 0.450 V (T) / 0.4375 V (R). So the model's collapse still comes **earlier at more positive Vg**, the opposite of the measured trend, as in section A.
- Only two biases were run, and Vg +1 V lies outside the measured bias range. The vgTrend check (next section) fills in the biases between them.

## Onset at six biases (vgTrend 56035633, Dec 19)
- Same state and protocol as convChk task 6 (SiN, band 2e17 + B, T, p 1.6 mV): B at Vg −1.5, −1, −0.5 and 0 V with band-only N0 references, and B at +1 V with `vdCuts`, all to Vd ≤ 1.5 V. All 9 logs are clean (RADIV DONE, no retries or give-ups). Figure `figures/rad/fpfix/vgtrend.png` (`analysis/plot_vgTrend.py`; metrics of `plot_convChk.fall`, v50 = first point at or below half the peak, curves cut at 1.5 V).

| Vg (V) | −2 | −1.5 | −1 | −0.5 | 0 | +1 |
|---|---|---|---|---|---|---|
| onset (V) | 0.450 | 0.425 | 0.419 | 0.4125 | 0.400 | 0.394 |
| v50 (V) | 0.481 | 0.456 | 0.450 | 0.444 | 0.4375 | 0.431 |
| DD (mA/mm) | 79.4 | 84.2 | 87.8 | 90.4 | 91.6 | 92.4 |
| depth to 1.5 V (dec, upper bound) | 3.97 | 3.72 | 3.54 | 3.41 | 3.38 | 3.30 |

- **The onset moves monotonically and gradually earlier as Vg rises:** 0.056 V over 3 V, with the biggest step (0.025 V) between −2 and −1.5 V. It is not switch-like, and every bias falls inside or just below the 0.4-0.5 V window. So the model's ordering is opposite to the measured one at every bias run, not only at the two end points.
- The current at Vd 0.1 V with B is 0.68-0.69 of N0 at every Vg from −1.5 to 0 V.
- The +1 V field cuts (voltage sharing between the gated channel and the damaged spot) are in `results/20261219_vgTrend/task_8/*_vdcuts.txt` and have not been read yet.

## Reading
Only a mechanism that sees **Vd − Vg** (the gate-edge field) gives the measured trend, and it needs positive feedback to collapse sharply; a trap sheet along the surface supplies both. This is the classic "virtual gate" (Vetury et al., IEEE TED 2001). The hot-electron energy balance explains the measured onset voltage only for access-region traps, which are current-driven.

Open: gradual vs switch-like shift in the measured data (the model's shift is gradual, Dec 19); creep and depth of the collapse; whether gate-edge hot-electron traps (A) give the trend without new physics.

## Converged fill (fillConv, Oct 16–17)
- **What it does:** `fillConv 1` (branch `explore/field-capture`) iterates each Vd point until the trapped charge stops changing, instead of a fixed 4 rounds.
  - Jobs 46209709 (first version) and 46224198 (convergence judged on the trapped charge, `fillTol` 1e-3, `fillW` 0.2).
- **Vg −2:** off from the first step (4e-10 mA/mm at 0.1 V), then gave up at 0.2 V.
- **Vg −1.5:** off from the start (≤ 2e-8 mA/mm), erratic, gave up at 3.2 V.
- **Vg −1:** no collapse up to 4.2 V (380 mA/mm), identical at 0.1 and 0.05 V steps. FillConverge still hit its 100-round cap 17–30 times.
- **Reading:**
  - The 0.25–0.6 V onsets at Vg ≤ −1.5 came from the fixed 4-round fill. With the fill converged the sheet fills fully at rest.
  - The late drops at Vg ≥ −1.25 were step artifacts.
  - The Vg shift becomes all-or-nothing. No measured onset-vs-Vg numbers are in the repo yet, so there is no quantitative comparison.

## Softer capture (job 46057777, read 2026-10-21)
- **Setup:** `params_virtGate3.txt`, Fth 1.2e5 with capF0 5e6 or 1e7, Vg −2 … 0, fixed 4 fill rounds. All 10 tasks completed to 4 V in 7–15 min, no give-ups.
- **capF0 5e6:** no collapse at any Vg. At Vg −2 Id is ~10–18% below the other runs (123 vs 150 mA/mm at 1 V, 171 at 4 V). Vg −1.5 reaches 280 mA/mm at 4 V, and Vg ≥ −1 are unaffected.
- **capF0 1e7:**
  - Vg −2: rises normally to 0.3 V, then flattens at 45–59 mA/mm from 0.4 V to 4 V, a soft current limit with a slow creep.
  - Vg −1.5: rises to 73.8 mA/mm at 0.8 V, falls to 52.8 at 1.3 V (−28%), then creeps back to 71.7 by 4 V.
  - Vg ≥ −1: unaffected.
- **Reading:** a softer capture law keeps the right Vg ordering (only Vg ≤ −1.5 are affected). It gives a gradual knee with creep instead of a sharp drop, but far too shallow (≤ 1.4× vs ~1000×). So the capture form trades sharpness against how Vg-switch-like the shift is. No setting tried so far gives a sharp ~1000× drop with a gradual Vg shift.
