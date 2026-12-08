---
title: HighK vs SiN passivation
tags: [results]
date: 2026-12-08
---
# HighK vs SiN passivation

`model/rfdevice_SiN.tcl` replaces every HighK region (εr 35) by Nitride (εr 6.3). Static mobility.
- 2e18/0.75 grid (job 44294165): same regimes; trap-free SiN +1.5% at 3 V; only the source side (y −0.4) differs (HighK ~1.3–1.5× more suppression at 3 V, likely T-gate coupling through the high-εr layer).
- **Run F grid (job 44303974): identical** — 35 collapse / 15 off on both, onset identical at every position, depth within ±0.1–0.2 decades.
- **Why** (`archive/static_mobility/fieldPlateTest.tcl`, `archive/static_mobility/figures/fieldPlate.png`): at Vd ≤ 3 V the only hot spot is the gate drain edge (264 kV/cm at 3 V) under ~5 nm of nitride, which the HighK can't reach. HighK does flatten the T-gate-head/field-plate field, but only above ~5 V (at 20 V: 416 → 202 kV/cm). Seeing HighK in the collapse would need 10–20 V sweeps.
- **Rerun with the field-dependent mobility (2026-10-16, job 46241088, `drivers/fieldPlate.tcl`, `results/20261016_fieldPlate/`, `figures/fieldPlateFM_cuts.csv`/`_sweep.csv`, slide figure `figures/fieldSlide_highk.png` from `analysis/plot_strikeSlides.py`):** same picture. Gate-drain-edge peak along the 2DEG: 305 kV/cm at 3 V (static: 264), 484/486 at 10 V and 488/497 at 20 V HighK/SiN (≤2%). T-gate-head/field-plate peak: 183 → 117 kV/cm at 10 V (−36%), 403 → 193 at 20 V (−52%; static −51%). At 20 V the HighK spreads the field toward the drain: 8 → 138 kV/cm at y = 1 µm. At 3 V the curves overlap. Trap-free Id at 20 V: 193.6 (HighK) vs 197.5 mA/mm (SiN). 40/40 points per deck, no retries, ~7 min each.
- Robust (insensitive to εr 6.3–35). The model has no dielectric fixed/interface charge or dynamic surface trapping — the usual way passivation affects real collapse.
- Old `fieldpeak.tcl` set HighK εr before sourcing the model file, which reset it, so its "SiN" run was HighK.
- **With traps at Vg +1 V, Vd 0–10 V (2026-10-21, job 47062225, `archive/sweeps/pulsedIV_deckVg1.slurm`, `results/20261021_deckVg1/`, `analysis/plot_deckVg1.py` → `figures/deckVg1_IdVd.png`):** the onsets are identical on both decks. The trap set is the sensitivity baseline (5e18, 0.30 eV, hotEb 1.0, hotTau 1e-14, local field).
  - **Trap-free Id at 10 V:** 802.2 (HighK) / 813.3 mA/mm (SiN). HighK equals the calibration value at Vg +1, Vd 10 (802.185), which confirms the new positive-Vg gate ramp.
  - **Trap at y 0.3:** −84% / −82% at 1.3 V, then recovers to ~9% of trap-free by 4–10 V (74 / 79 mA/mm at 10 V).
  - **Trap at y 1.0:** −100% at 1.5 V on both (122 / 126 → 0.05 mA/mm), floor ~1e-5. By 10 V HighK recovers to 0.24 mA/mm and SiN to 0.012.
  - **Trap at y 2.4:** −100% at 1.7 V on both, floor ~1e-6. At 10 V: 8e-4 (HighK) vs 1.4e-5 mA/mm (SiN).
  - So the passivation changes only the post-collapse recovery above ~4 V (SiN stays 20–60× lower). It does not change whether or where the collapse happens.
  - **With hand-placed traps (the same trap set on both decks), the trap model cannot make SiN collapse while HighK does not.**
  - The rad model gets its deck difference elsewhere: the off-state stress field puts more damage in SiN under the T-gate head's drain edge, so only SiN collapses ([[rad-model]]; strikes in [[step-search-28v]]). This holds on the fixed FP contact at the refit damage scales ([[fp-contact-fix]]): the Nov 11 model at 1.5e18 gives SiN 376 → 223 mA/mm at 1.5-2.0 V and HighK flat (955 at 10 V; fpFixScaleEB1 52223190), and at 28 V HighK has no drop at any scale from 1e17 to 1.5e18 (fpFixScale28).
  - At Vg +1 the onset (1.3–1.7 V) comes earlier than at Vg −2 (2.3 V for y 1.0, [[trap-sensitivity]]): the current-driven ordering of [[gate-bias]].
  - All 8 tasks completed with no `GAVE UP`, in 28–66 min each.
- **FP contact box:** every run here used the old box, which put the top of the T-gate head's drain half on the FP contact (fixed 2026-11-20, [[fp-contact-fix]]). The head/field-plate field numbers above predate that fix and were not rerun (the field-plate cuts are on the check list in [[fpfix-rerun-list]]). With the fixed contact the 28 V head-edge DC field is 8.8e5 V/cm on SiN and 5.1e5 on HighK, against 7.0e5 and 3.5e5 with the old box ([[see-plan]]).
- **Placed damage and the exponent (2026-12-08):**
  - On the lean mesh at m = 4 the SiN/HighK placed-damage peak ratio is 9.0 for the band and 5.2 for strike B.
  - With converged sweeps HighK stays flat with B, B′ and the 0.40 eV strike ([[p-convergence]]).
  - **Equal damPeak is not equal damage.** The damage is field-scaled (m = 4), so at the same damPeak HighK carries about 9× less peak trap density than SiN: band damPeak 1.5e18 places 1.52e18 cm⁻³ in HighK GaN (stress field 5.0e5 V/cm) against 1.36e19 in SiN (8.7e5 V/cm). This is how the model separates the decks; "HighK flat" compares equal damPeak, not equal damage.
  - **At the target bias, Vg −2 V** (converged protocol, p 0.00625 and 0.0016; convChk 54639674 on T, r3dChkQ 54639706 on R; checked read 2026-12-08):
    - HighK B never drops on T or R at either p: DD 0, every native step rises, no hyst episode on either grid. It does not depend on p (≤ 3e-4 mA/mm).
    - It is within 0.5% of the HighK no-strike line (N0) from 1 V up (0.51 / 0.19 / 0.18% below at 1 / 2 / 4 V, T; R within 0.01 points) and about 4% below it at 0.1-0.25 V. Most of its 10.8-11.0% loss against HighK pre at 1-4 V is the no-strike damage.
    - SiN B collapses at the same bias inside the 0.4-0.5 V target window: onset 0.450 V (T) / 0.4375 V (R), depth 3.97-5.39 dec (T-R, upper bounds), at p 0.0016; at p 0.00078 (D1, convFol 54680029 / r3dFolQ 54680074) the fall is converged (onset 0.4531 / 0.4406 V) and the depth is 3.72-5.25 dec (T-R upper bounds) ([[model-caveats]]).
  - **Band only (damage-scale check, Vg +1 V):** HighK 1.5e18 is flat on R too (r3dChkQ 54639706 task 3, p 0.0016): every native step rises, no hyst hit, loss against HighK pre 11.1 / 10.9 / 11.1% at 1 / 2 / 4 V (the pre is the T curve), R-T within 0.10%. SiN at the same damPeak collapses 4.82-5.76 dec at p 0.00078 (T-R, upper bounds).
  - **HighK band 1.25e18 at Vg +1 V is flat too** (E1a: convFol 54680029 task 1 on T, r3dFolQ 54680074 on R, p 0.0016; read Dec 8): DD 0, none of 640 steps falls, no hyst episode on either grid. Id 338.5 / 554.5 / 799.8 mA/mm at 1 / 2 / 4 V (T), 10.0 / 9.9 / 10.0% below HighK pre; T and R at most 0.49 mA/mm apart. SiN 1.25e18 collapses at Vg +1 V (2.66-3.85 dec at p 0.00078, T-R upper bounds).
  - **Qualifier on the band route (inference):** the 9× is exactly the field⁴ input, (8.681e5 / 5.014e5)⁴ = 8.98, the same as the placed-peak ratio. So "HighK flat on the band route" follows from the damage law at equal damPeak, not from the device solve, and at the collapse scales (1e18-1.5e18) it has been run only at Vg +1 V. The band-only route is closed as a collapse model anyway (Ian, decision G1, Dec 8): at Vg −2 V SiN band 1.25e18 falls 0.20-0.24 V after the window (v50 0.737 / 0.701 V, T / R, p 0.0016) ([[rad-model]]).
  - **Exponent scan** (convExp 54642442, T, p 0.0016; [[damage-model]]): the contrast holds at m = 2, 4 and 6. SiN band + B collapses; HighK band + B never drops.
  - At m = 2 the SiN/HighK peak ratio falls to 3.0 (band) and 2.2 (B). HighK then loses 36.5% at 2 V through a hot, gradual knee (Te 735 K on T). The knee is robust in p and element type (convExpChk 54654341, T, p 0.00078; r3dExpQ 54654646, R, p 0.0016): the curve moves ≤ 0.165% over one halving of p, R/T ≥ 0.989, no drop (DD ≤ 0.0645 mA/mm, ≤ 0.062% of the SiN m = 2 fall), loss 36.5-36.8% at 2 V and 53.5-53.7% at 4 V (T-R). All at Vg +1 V.
  - **So at m = 2 the robust contrast is abrupt SiN collapse against a gradual, hot HighK loss** (inference): HighK loses as much as SiN band 6e17 by 4 V, unlike the nearly flat HighK at m = 4. The SiN m = 2 collapse exists on T at p 0.0016 only.

Related: [[rad-model]], [[step-search-28v]], [[fp-contact-fix]], [[trap-sensitivity]], [[gate-bias]].
