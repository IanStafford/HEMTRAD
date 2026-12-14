---
title: Field-plate slide, grounded against floating
tags: [results, field-plate, side-study]
date: 2026-12-14
source: job 55675568 (results/20261214_fpSlide, not tracked), figures/fpslide/ (2DEG and SiN cuts), analysis/plot_fpSlide.py, drivers/fpSlide.tcl, progress.md 2026-12-14
---
# Field-plate slide, grounded against floating

**Question (Ian, 2026-12-14):** how the off-state field cross-section of the unirradiated device changes as the field plate (FP) slides from the source to the drain, grounded and floating. The deliverables are GIFs plus a floating-against-grounded difference figure. This is a side study, model output only, with no measured data.

## Run

- **Driver:** `drivers/fpSlide.tcl` ([[drivers]]), run through `sweeps/radIV.slurm` with `DRV=fpSlide` and `PARAMS=params_fpSlide.txt` ([[sweep-pattern]]).
- **Job:** 55675568, 42 tasks, 2 CPU and 4 GB each, all COMPLETED. There were no cores, no OOM, no time-outs and no Tcl errors; wall time per task was 26-90 min.
- **Device and bias:** the HighK deck, trap-free, field mobility, no energy balance, at Vg −10 V and Vd 28 V (the stress bias).
- **Positions:** the FP keeps the device's length (0.44 µm). Its left edge `fpY0` runs from −1.10 to 2.70 µm in 0.2 µm steps, so 20 positions; the device's own FP is at 0.285-0.725 µm.
- **Solver and mesh:** `fpSpac` 0.02 (no fine FP-edge mesh, since no damage is placed), `yCoarse` 2, `iterLimit` 100, and an adaptive Vd step starting at 0.5 V.
- **Grounded** means the FP contact is at 0 V, as in the device.
- **Floating** means there is no FP contact. The metal is then an equipotential with zero net charge, because Metal.tcl solves it as an insulator with εr 1e12 (lever `fpFloat`, [[levers]]).
- **Same mesh:** each position's grounded and floating runs use the identical mesh (the plot script asserts it).
- **Lever regression:** the `dev_default` task (FP levers unset) and the `dev_lever` task (fpY0 0.285, fpLen 0.44) have the identical mesh, and DevPsi and Qfn agree to 1e-4 V, the Newton tolerance. The off-state Id (about 1e-7 mA/mm) is not resolved: 9.0e-8 against 2.7e-8 mA/mm, with different last step sizes.

## Figures

All made by `analysis/plot_fpSlide.py` ([[analysis-scripts]]), in `figures/fpslide/`:
- `fpslide_grounded.gif`, `fpslide_floating.gif` and `fpslide_side_by_side.gif`: the |E| cross-section, on a log colour scale from 1e4 to 6e6 V/cm, with the lateral |E_y| along the 2DEG below it. The plate moves 0.2 µm per frame.
- `fpslide_diff.gif`: |E| floating / |E| grounded, per triangle.
- `fpslide_diff.png`: the ratio at y0 0.3, 0.7 and 1.1 µm; the peak channel field against plate position; and the floating plate's potential against plate position.
- `fpslide_frames.csv`: the numbers per position.

## Results

The peak is the lateral |E_y| at the 2DEG (x 0.016 µm), searched between y 0.075 and 3.2 µm.

- **Plate over the source side (y0 ≤ −0.3 µm): no effect.** The peak is 0.415 MV/cm at y 0.575 µm, just past the T-gate head's drain edge (0.485 µm). In this device the head is the field plate that sets the peak.
- **Grounded plate:**
  - Over the gate (y0 0.1) it raises the peak to 0.447 MV/cm.
  - At the device's own position (y0 0.3) the peak is 0.406.
  - Moved into the drift region, it splits the potential drop into two peaks, one at the head edge and one at the plate's drain edge (about 0.22 MV/cm). The highest peak is lowest at y0 0.9: 0.268 MV/cm, 35% below the source-side value. It is 0.272 at y0 1.1 and 0.289 at y0 1.3.
- **Floating plate: it settles near the potential of what it sits over.**
  - Its potential is −2.7 V near the source and −9.9 V over the gate (the gate is at −10 V). It crosses 0 V near y0 0.5, then reaches +9.1 V at 0.7, +21.1 V at 1.1 and +27.6 V near the drain (Vd 28 V).
  - **It lowers the peak only while it sits at the head edge at nearly the gate potential:** 0.319 MV/cm at y0 0.3 (−23%, below the grounded plate's 0.406 at the same place) and 0.335 at y0 0.5.
  - **Further into the drift region it floats up toward the drain potential, and the peak returns to 0.43-0.44 MV/cm (y0 0.7-1.1).** That is slightly above the source-side value, so there it does nothing useful.
- **Grounded plates with y0 ≥ 1.5 µm have no converged solution past Vds 13.1-13.3 V.** These are 7 tasks (26, 28, …, 38), all ending in `FPSLIDE GAVE UP` after bisecting to 0.008 V steps.
  - **Mechanism (checked at y0 1.5 and 2.7):** at the last converged point (y0 1.5, Vd 13.13 V) the 2DEG under the plate is pinching off. There (ψ − Qfn)/kT is 129-142, against about 117 in the open 2DEG. The 2DEG between the gate's depletion edge (about 1.0 µm) and the plate is still full.
  - **Inference:** one step further it has no path to either contact. The Newton updates then run away in Qfn and Qfp (100 iterations with 200-400 V updates, alternating between AlGaN and GaN).
  - **Why only y0 ≥ 1.5 (inference):** with y0 ≤ 1.3 the ramps passed 13 V, probably because the gate's depletion reaches the plate before the plate pinches off, so no cut-off 2DEG forms.
  - **Floating plates never fail this way,** because they follow the channel and do not pinch it off.
  - The GIFs show these 7 frames as grey placeholders with this explanation, and they are left out of the difference figure. Ian (2026-12-14): keep the grey frames, no more runs. The gap is a finding: a grounded plate far from the gate cuts the 2DEG between gate and plate off from both contacts.
- **Sign convention:** DevPsi is the negative of the potential in this deck (the gate at −10 V sits 10 above the grounded plate), so E = +∇DevPsi. The first version of the plot script had the floating potential's sign wrong; it was fixed before these figures were made.

## Field in the SiN (Dec 14, evening)

A collaborator asked for the same slide with the field sampled on a cut through the SiN rather than at the 2DEG, to sample the peak field. Made from the same maps (no new runs) with `analysis/plot_fpSlide.py --cut sin`: `figures/fpslide/fpslide_sin_{grounded,floating,side_by_side,diff}.gif`, `fpslide_sin_diff.png`, `fpslide_sin_depths.png`, and the numbers in `fpslide_sin_frames.csv` / `fpslide_sin_depths.csv`.
- **The SiN is the 50 nm gate nitride** on the AlGaN (x −0.05 to 0 µm), under the T-gate head and the HfO₂ ([[device-structure]]). The GIF cut runs at mid-thickness (x −0.025 µm), clear of the metal corners. The quantity is total \|E\|, node-averaged over the SiN triangles; at the peak it is about 98% vertical.
- **Where the field is highest:** the gate-foot corner (y 0.125) and the 5 nm SiN under the gate stem carry 10-14 MV/cm at every plate position, grounded or floating. The plate does not change them, and the corner value is singular, so it depends on the mesh. The peak search therefore starts at y 0.2 µm.
- **Drain-side SiN peak: always at the T-gate head's drain edge (y 0.485 µm).** The head acts as the first field plate; the sliding plate, 250 nm higher, only modulates this peak.
  - **No plate** (plate far on the source side): total \|E\| 1.96 MV/cm at mid-thickness, 2.38 MV/cm 5 nm under the head.
  - **Grounded, mid-thickness:** 2.00 / 1.96 / 1.89 MV/cm at y0 0.1 / 0.3 / 0.5, the same order as at the 2DEG. The lowest is 1.81 at y0 0.9 (−7.7%).
  - **Grounded, 5 nm under the head:** 2.47 / 2.39 / 2.24 at y0 0.1 / 0.3 / 0.5, lowest 2.13 at y0 0.9 (−10.8%). This depth lies inside the first 10 nm SiN cell under the head, so its values are mesh-limited.
  - **Floating at y0 0.3:** 1.86 (mid) and 2.20 (5 nm) MV/cm, 5-8% below grounded, as at the 2DEG. From y0 0.7 on, the floating plate gives a higher peak than no plate.
  - **Lateral \|E_y\| in the SiN** drops more: at mid-thickness 0.60 → 0.43 MV/cm (−29%) for grounded y0 0.9, close to the −35% at the 2DEG. So "the plate moves the SiN field less" holds for the total field only.
- **Under the plate** a grounded plate raises the vertical SiN field to about 1.06 MV/cm (at y0 0.9, 1.5-2× the no-plate value at the same place), still below the head-edge peak.
- **Not in the SiN figures:** a grounded plate over the head puts about 2.0-2.2 MV/cm into the 0.1 µm HfO₂ gap between the head top and the plate (from the maps, in the check below).
- **Checked** (workflow wf_8579aaa8-27e: an independent recomputation from the maps, a figure review and a physics skeptic). The recomputation reproduced all 99 depth values to the CSV rounding. The review changed the peak window (the near-AlGaN "peak" had been the falling edge of the gate-foot corner), the sampling grid (now hitting the node at y 0.485), the wording (total against lateral field) and some labels.

## Caveats

- **What the model leaves out:** traps, impact ionisation and the energy balance.
- **The 2D cross-section** treats the plate as infinitely long along the gate width.
- **"Floating" here means zero net charge.** A real floating plate can hold charge, for example after a stress or from leakage, which would shift its potential.
- **The FP contact geometry** is the fixed box of [[fp-contact-fix]] (the box follows the moved plate). The older HighK-against-SiN field check is [[highk-vs-sin]]; the device geometry is in [[device-structure]].
