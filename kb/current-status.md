---
title: Current status
tags: [status]
date: 2026-12-12
---
# Current status (as of 2026-12-12)

What is running, what is open, and the current answer on each topic, with a link to the note that owns it.

**Repo:** reorganised 2026-10-12 into `model/`, `drivers/`, `sweeps/`, `analysis/`, `data/` ([[repo-locations]]); FLOOXS internals in [[flooxs-overview]]. The repo is public, so measured numbers stay in untracked files. Clean-up ([[cleanup-plan]]): stages 1-4 were done on Nov 20-21, except the deck fold (stage 3d), which was held. The CLI convention and the shared plot style (AN-12, AN-14) are on main since Dec 4 (d6fcfbf, [[analysis-scripts]]). The rest of the code clean-up (branch `cleanup-dec03`, c8e83aa) passed its verification on HPG and was merged into main on 2026-12-05 (45b9c31):
- the deck fold: `model/rfdevice.tcl` takes the lever `passMat` (HighK, the default, or Nitride), and `rfdevice_SiN.tcl` is a thin wrapper that sets `passMat Nitride` (any other value is an error) and sources `rfdevice.tcl` from its own folder; `rfdevice3d.tcl` gets the same named literals and the shared contact proc `HEMT_ContactBias`;
- the shared bias-step retry helper `drivers/biasRetry.tcl` (TryBias, Reach, Ramp), which radIV.tcl and seeIV.tcl source from their own folder; `sweeps/radIV.slurm` copies it into each task folder;
- the damList loop no longer overwrites the model's global `k` (Boltzmann constant); the 2D DamageIn `print1d` cut is in a catch like the other cuts; the archived `trapPlot.tcl` writes into its archive folder.

The code is described in [[drivers]], [[retry-bisection]] and [[levers]]. The HPG main checkout was pulled to the merged code on 2026-12-06 (568500a), once the fs2p5 load tasks had started. It was pulled again on Dec 7, after the sweep archive (490b003).

**Geometry: every current result uses the fixed FP contact** (2026-11-20, deck lever `fpBoxOld`, default 0). The old box held the drain half of the T-gate head at the FP's 0 V, so during the stress the head's drain edge sat near 0 V instead of −10 V. With the fixed box the damage scales were refit: 1.5e18 instead of 7e18 at the 17.66 V stress, and 6e17 instead of 1.5e18 at 28 V (`R_28V` 0.4, `analysis/radparams.py`). Every current result after the Nov 11 model (the A1 list of [[fpfix-rerun-list]]) was rerun and its figures remade (`figures/rad/fpfix/`, commit 55bbe89). Pre-irradiation curves moved by at most 1.2% (Vth −2.997 → −2.998 V). Results that were not rerun keep their old-box numbers and say so: placed damage with no stress solve, the pulsedIV era, the Nov 12-18 3D track ([[3d-plan]]; the 3D strike sweep uses the fixed contact), the superseded explorations (radExp1-3, rad28strike, round E's 30 V rows) and the branch-only radEth1 ([[fp-contact-fix]], [[fpfix-rerun-list]]).

## Read first (current work)

The notes for the work in progress; CLAUDE.md points here instead of naming them, so update this list when the study changes.
- **Current study, the 3D strike sweep:** [[3d-strike-sweep]] (plan, gates, results, Ian's decisions; stages 1, 2 and 3 are read, Dec 9, 10 and 12; only the overlapping-tile rerun 55425473_3 is on HPG), [[fangs-port-spec]] (what the HEMTRAD-FANGS session builds and runs), the 3D caveats in [[model-caveats]] and the measured 3D cost in [[run-cost]].
- **The converged protocol and the 2D batch (Dec 7-8):** [[p-convergence]] (the converged-limit tables, triangles vs rectangles, what is and is not converged, how to quote numbers in section 10; the Dec 8 checks are in section 12 (Vg −2 V), section 8 (damage scale) and section 7 (HighK m = 2); decisions D-F, their follow-up runs convFol / r3dFolQ (done and read Dec 8) and Ian's G1 / H1 / I1 in sections 11-12), [[model-caveats]].
- **The model in use** (accepted for 2D on 2026-12-05; since Dec 8 the SiN collapse is carried by band 2e17 + strike B, decision A; the band-only route is closed as a collapse model and serves the paper as support for strikes, decision G1): [[rad-model]], [[damage-model]], [[levers]], [[trap-model]], [[fp-contact-fix]].
- **2D background the 3D work builds on:** [[step-search-28v]] (the strike studies and the mesh check), [[step-mechanism]] (why the curves step), [[run-cost]] (lean mesh and run defaults).
- **Running jobs:** [[sweep-pattern]], [[hpg-workflow]], [[stress-library]].

## Now

**On HPG (2026-12-12): only the S3-tileov rerun is running.** Job 55425473_3 is row 3 of `params/r3dS3a.csv` (HEMTRAD-FANGS), the overlapping tile at Vg −2 V to Vd 1 V, with 8 CPU, 128 GB and a 2-day limit, in `fangs-r3d/runs/20261212_r3dS3b`. It was submitted on Dec 12 at Ian's request and started at 10:59 on c0603a-s5; the estimate is about 24-27 h and about 200-215 CPU-h. Its first try, 55131181_3, was killed OUT_OF_MEMORY at 64 GB (MaxRSS 63.5 GiB) after 6.74 h, at Vd 0.425 V ([[run-cost]]). The rest of r3dS3 (55131181_0-2, 55131182), S1-3x (54968357_4) and S2-7b (55121350_6) is done, checked and read (below).
- **HPG is down for maintenance Tue Dec 15 05:00 to Thu Dec 17 23:59** ([[hpg-workflow]]). A job whose time limit reaches past Dec 15 05:00 will not start, so a 2-day job has to start by Dec 13 05:00. The rerun started in time: its 2-day limit ends Dec 14 10:59.

**3D stage 3 (r3dS3, Vg −2 V), S1-3x and S2-7b: read Dec 12** (55131181 tasks 0-2 = S3-half, S3-c95, S3-tile; 55131182 = the partner's 2D reference at Vg −2 V; S1-3x 54968357_4; S2-7b 55121350_6; checked read wf_b6f2cb36-4f8, progress.md 09:14, `results/fangs_r3d/reads/s3read/final_s3.md`; figure `figures/rad3d/stage3.png`, `analysis/plot_r3dStage3.py`; details in [[3d-strike-sweep]]). Model output on R, p 0.00625, W 1 µm unless stated; the Vg −2 V runs stop at Vd 1 V. Depths are single-p upper bounds, the current after a fall is not converged in p, and no −2 V 3D case has a p bracket ([[model-caveats]]).
- **Half coverage gives no fall at Vg −2 V.** It still lowers Id by 2-9% (Id/N0 0.91 at 0.1 V, 0.98 at 1 V).
- **95% coverage falls at most 0.54 dec,** with onset 0.500 V and v50 0.541 V: at the edge of the 0.4-0.5 V window, 0.075 V after B. The parallel-column bound (1.08 dec) holds and every 3D current is at or above its parallel-column curve, so parallel columns (H1) are rejected at −2 V too. The 50 nm gap is not fully clean: its wall gets 4.8% of B, and its n2DEG at rest is 0.88 of undamaged.
- **The touching tile falls once, inside the window:** onset 0.400 V, v50 0.4705 V, about a decade down by 1 V (≤ 1.11 dec) and still falling. Full-width B falls 5.94 dec at the same p (quoted as 3.72-5.25 dec, T-R at p 0.00078). It leaks next to the seam, at the first node on the partner side (z 0.5155 µm), a single node resolved to about one 15-23 nm cell (inference).
- **The partner falls first at Vg −2 V** (2D, full width: onset 0.300 V, v50 0.337 V, before the window; B's onset 0.425 V). So the −2 V tile is a staggered pair, not a tiling test with equal onsets: B's half pinches 0.1-0.35 V before the partner's half. At the target bias only full-width B is both deep and inside the window (inference).
- **Overlapping damage is not yet tested.** S3-tileov's first try stopped at 0.425 V and is on a 23-plane z mesh against the touching tile's 15; its rerun is 55425473_3 (above).
- **S1-3x (the 0.40 eV strike over half of W 1, Vg +1 V, to 4 V): no fall.** f_eff at matched p levels at 0.484-0.487 from 2.75 V and never reaches 0.5; finer-p references (mixed p, sensitivity only) would push it above 0.5, so sideways spreading (H3) is undecided. The edge stays put, but the whole clean half drops to 0.64-0.65 of its rest n2DEG with 2.3-3.1× the rest trap fill.
- **S2-7b (W 0.25, 17 z planes): no fall.** The W 0.25 no-fall is z-converged to about 0.3% in Id (9 / 13 / 17 planes); node n2DEG inside B's pinch is not (up to 40-55%), and W 1 is untested in z.
- **L2 is supported at Vg −2 V (inference):** half coverage gives no fall, 95% falls at most about half a decade, and two strikes at different y that together cover the width fall once, by about a decade; only full-width B is both deep and inside the window.

**3D stage 2 (r3dS2): read Dec 10** (54968356 = c75, c90, c95, the tile, S2-7; 54968358 = six R references; checked read wf_055b6a20-be9, progress.md 14:17; figure `figures/rad3d/stage2.png`, `analysis/plot_r3dStage2.py`; details in [[3d-strike-sweep]]). Model output on rectangles (R), Vg +1 V, p 0.00625, W 1 µm, to 2 V; depths are single-p upper bounds.
- **Coverage: a fall comes back between 50% and 75% of the width, and deepens.** Strike B over 50 / 75 / 90 / 95% of the width gives DD 0 / 17 / 51 / 78 mA/mm and at most 0 / 0.05 / 0.23 / 0.56 dec, with onset none / 0.550 / 0.475 / 0.425 V. The current left is always more than the clean strip's share of the width (Id/N0 at 1 V 0.826 / 0.570 / 0.246 / 0.088), so parallel columns are rejected at every coverage. 75% is only a dip.
- **Tiling: two strikes at different y on opposite halves (B and y 0.485 at 2.4e18) give one fall of more than a decade** (onset 0.425 V, v50 0.469 V; the solver gave up at 1.3 V), far shallower than a continuous line. The strikes only touch, at half strength each, so whether tiling blocks like a line is open.
- **The struck part does pinch off at y 0.60 in every case;** that the rest of the current runs through the clean strip is inference.
- **A bound that needs no new runs (inference):** even with no spreading, 95% coverage gives at most 1.03 dec at Vg +1 V and 1.08 dec at −2 V (2D references on R, p 0.00625), so 95% cannot reach about three decades at either bias.
- **Checks:** the W 0.25 no-fall holds on 13 z planes (S2-7 within 0.61% of S1-1); W 1 is untested in z, and the tile's seam is one or two planes wide ([[model-caveats]]). The partner falls like B at p 0.00625 and 0.0016.

**3D stage 1: read Dec 9** (54639707 = S1-1 and S1-5, 54639708 = S1-2 to S1-4; checked read wf_d2964947-5d7; figure `figures/rad3d/stage1.png`; details in [[3d-strike-sweep]]). Same conditions, at W 0.25 and 1 µm. Hypotheses H1-H5 are those of [[3d-strike-sweep]], not Ian's decisions of the same letter.
- **Half-width strikes do not fall:** B over half of W 0.25 and of W 1, and the 0.40 eV strike over half of W 1, give DD 0 to 2 V (full-width B on R: onset 0.375-0.381 V, DD 90-91 mA/mm, p 0.00625-0.0016). The W 0.25 result is step-converged (p 0.0016 within 0.194%).
- **Parallel columns (H1) rejected; current spreading (H2) supported:** f_eff = (N0 − 3D) / (N0 − full width) is 0.08-0.10 just after the full-width fall, against 0.5. Sideways spreading (H3) is not seen to 2 V; H5 is untested.
- **B|B′ at W 1 (S1-4): one whole-width fall, not two steps** (onset 0.525 V, v50 0.628 V). Its size is a protocol number and is not quoted.

**What the 2D strike stands for (inference; adopted as the paper wording, decision L2):** damage that blocks the gate width with no clean gap, not a single ion track. Without a sideways mechanism, the measured collapse of about three decades needs collapsing damage over essentially the whole width. The Vg −2 V set (stage 3, above) supports this; the overlapping case waits on 55425473_3.

**Exponent scan, done Dec 8 (convExp 54642442; Ian's SISPAD decision; [[damage-model]], "Exponent scan"):**
- Ran on triangles at p 0.0016. The SiN placed peaks were refitted at each m: the band held exactly, strike B missed by −8% / +14%, and the AlGaN peaks were not held.
- The contrast holds at m = 2, 4 and 6: SiN band + B collapses (onset 0.44 / 0.39 / 0.33 V), and HighK band + B never drops.
- At m = 2, HighK loses 36.5% at 2 V through a hot, gradual knee; it is robust in p and element type (Dec 8 checks, below).
- Figure: `figures/rad/fpfix/convexp.png`.

**Dec 8 checks, read 14:03** (checked read wf_d4a010bb-b7c; figure `figures/rad/fpfix/convchk.png`, `analysis/plot_convChk.py`; T = triangles, FLOOXS; R = rectangles, FANGS init_2d=quad; p = Vd_step / fillIters; at the finest p depths are upper bounds; details in [[p-convergence]]: section 12 for Vg −2 V, section 8 for the scale check, section 7 for HighK m = 2):
- **Vg −2 V, converged protocol** (convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R; all 22 logs clean):
  - SiN B collapses inside the target's 0.4-0.5 V window on T and R at both p. At p 0.0016: onset 0.450 (T) / 0.4375 V (R), 50% point 0.479 / 0.459 V, DD 79.4 / 78.4 mA/mm. From p 0.00625 the onset moved ≤ 0.0125 V and DD ≤ 2.4%.
  - Depth at p 0.0016: B 3.97-5.39 dec (T-R bracket of upper bounds), still falling with p (−1.07 / −0.55 dec from p 0.00625); at p 0.00078 it is 3.72-5.25 dec (D1, below). The 0.40 eV strike also falls in the window but only 1.66-2.45 dec (p 0.0016, T-R, upper bounds).
  - HighK B never drops (T, R, both p). It is 0.2-0.5% below HighK N0 at 1-4 V and about 4% below it at 0.1-0.25 V, and does not depend on p (≤ 3e-4 mA/mm).
  - Against Vg +1 V (same damage, p 0.0016): B's onset is 0.056 V later, its peak about 14% lower (79 against 92 mA/mm) and its fall 0.67-0.71 dec deeper. So onsets and depths found at Vg +1 V do not carry to the target bias (inference).
  - Before the fall, B is 31% below SiN N0 (31.7% at Vg +1 V) and 38% below SiN pre at 0.1 V.
  - After the fall the current sags another 0.4-1.0 dec, then rises 0.8-1.1 dec by 2 V (p 0.0016, T-R, unconverged: Id at 2 V grows ×5 on R and ×27 on T from p 0.00625 to 0.0016). The target instead creeps up only slightly after its drop. The F1 cuts show why (below); Ian made it a stated model limitation (decision I1).
- **Damage-scale check, band only, Vg +1 V** (convChk tasks 0-2, r3dChkQ tasks 0-5; logs clean; r3dChkQ task 2 has three normal RETRY bisections after its collapse):
  - At p 0.0016 the deep-collapse threshold lies between 1e18 and 1.25e18 on both T and R. 1e18 is a partial fall (0.62 dec on T, 1.29 on R; one p only).
  - 1.25e18 collapses fully: at p 0.00078, DD 143.7 (T) / 143.1 (R) mA/mm (≤ 0.6% change per halving), 50% point 0.713 / 0.682 V (0.28-0.29 V after B's), depth 2.66-3.85 dec (T-R, upper bounds). The bracket contains 3 dec only through R, as B's 2.96-4.42 does.
  - 1.5e18 is too deep: 4.82-5.76 dec at p 0.00078. A three-point fit gives a T limit of about 4.4 dec (extrapolation).
  - R is 0.67-1.19 dec deeper and 24-47 mV earlier than T at every SiN scale.
  - HighK 1.5e18 is flat on R too (p 0.0016; T-R within 0.1%, 11-12% below HighK pre). At equal damPeak HighK carries about 9× less peak trap density (field scaling).
- **HighK m = 2 band + B, robustness, Vg +1 V** (convExp 54642442 task 1 at p 0.0016; convExpChk 54654341, T at p 0.00078; r3dExpQ 54654646, R at p 0.0016; logs clean):
  - One p halving on T changes the curve by ≤ 0.165% and the loss by ≤ 0.03 points; the knee stays at 1.4375 V. R/T ≥ 0.989 at p 0.0016.
  - No drop (DD ≤ 0.0645 mA/mm, ≤ 0.062% of the SiN m = 2 fall). Loss against HighK pre: 18.7% at 1 V, 36.5-36.8% at 2 V and 53.5-53.7% at 4 V (T-R).
  - So at m = 2 the contrast is an abrupt SiN collapse against a gradual, hot HighK loss.

**Dec 8 follow-ups D1, E1 and F1: done and read** (convFol 54680029 tasks 0-3 on T, FANGS r3dFolQ 54680074 tasks 0-2 on R; all 7 logs clean; checked reads wf_08f657c3-1f0 (F1, progress.md 15:32) and wf_4a96d3d6-497 (D1 / E1, 15:45); figures `figures/rad/fpfix/vgm2_cuts.png` (`analysis/plot_vgm2Cuts.py`) and `figures/rad/fpfix/convfol.png` (`analysis/plot_convFol.py`); [[p-convergence]] sections 11-12):
- **D1, SiN B at Vg −2 V, p 0.00078 (T / R):** the fall is converged: onset 0.4531 / 0.4406 V, v50 0.4763 / 0.4575 V, DD 79.6 / 78.8 mA/mm (over the last halving the onset moved +3.1 mV, v50 about −2 mV, DD +0.2-0.5%). Depth 3.72-5.25 dec (T-R upper bounds), entirely above 3 dec; it moved −0.24 / −0.14 dec over the last halving and the T-R gap grows (0.91 → 1.43 → 1.53 dec). The T limit is undetermined (labelled extrapolations about 2.7-3.5 dec, straddling 3), so element type is the largest depth uncertainty. Id at 2 V is 0.237 / 3.2e-3 mA/mm (unconverged, ×2.0 / ×1.5 per halving).
- **E1a, HighK band 1.25e18 at Vg +1 V, p 0.0016:** no drop on T or R, 10% below HighK pre at 1-4 V (T and R within 0.5 mA/mm). At equal damPeak HighK gets 9.0× less trap density, exactly the field⁴ input ((8.68/5.01)⁴), so HighK staying flat on the band route follows from the damage law, not from the device solve (inference).
- **E1b, SiN band 1.25e18 at Vg −2 V, p 0.0016:** it collapses (DD 102.6 / 102.1 mA/mm, T / R) but at v50 0.737 / 0.701 V, 0.20-0.24 V after the 0.4-0.5 V window and 0.24-0.26 V after B; the bias moved it only +0.02 V from Vg +1 V. Depth 3.72-4.83 dec (T-R upper bounds, one p).
- **F1, what releases the current after B's fall** (T, p 0.0016, `vdCuts`; its Id equals convChk task 6 at all 321 points): no trap empties (the fill-only ratchet rules it out by construction). The current follows an electrostatic barrier along the channel row, the barrier height (∫|Ey| over the row − Vd)/2: over 0.50-2 V, log Id against it gives r −0.9996 and −15.4 dec/eV, 92% of the 300 K thermionic slope. From the floor to 2 V the barrier falls a net 72.9 meV (57.8 meV/V), predicting +1.23 dec against +1.13 observed: the drain lowers it (about 0.99 V of each extra volt lands across the pocket), and capture at a fill front that steps drainward one 5 nm cell at a time (y 0.625 → 0.650 µm) partly offsets that; each cell opening knocks Id back (−0.36, −0.13, −0.03 dec, then none), which is the post-fall sawtooth (its period probably the mesh spacing, inference). A slight creep (≤ 0.1 dec/V) would need a net barrier fall ≤ 6.5 meV/V (inference).
- **Framing (inference):** at the target bias the onset window separates the routes (strike B falls inside it, a band alone 0.2 V too late); the ~3 dec criterion separates neither, since B's upper bounds are also above 3. The window result is 2D (z-uniform strike); in 3D no half-width strike falls (Vg +1 V; at −2 V, B over half of W 1), and 95% of the width falls at most 0.56 dec at Vg +1 V and 0.54 dec at −2 V (above).

The 2D batch convBatch 54566907 (33 tasks, FLOOXS) and r3dBatchQ 54567288 (11 tasks, FANGS) is done, its logs are clean, and it was read on Dec 8 (below). FANGS batch B 54530403-54530407 (3D gates) completed on Dec 7.

Done on HPG since Dec 3:
- **Mesh check of the field-scaled single-strike two-drop SiN cases** (research option 1 of Nov 25, resumed by Ian on Dec 3; [[step-search-28v]]). All of it ran at p 0.025 (p = Vd_step / fillIters, the drain voltage per fill pass: 0.1 V steps × 4 passes), now called the fixed-pass protocol (see the converged-protocol bullet below). Their strikes (y 0.47-0.65 µm) sit on the 10 nm part of every earlier mesh, so the check needs new 28 V stresses on two new meshes ([[mesh]]): **fs5** is a true 5 nm over y 0.40-2.56 (576 y lines, 95,774 VTK points); **fs2p5** is 2.5 nm over y 0.40-0.70 and 5 nm on to 2.56 (641 y lines, 106,931 VTK points). VTK point counts are not comparable with the 179 × y-line grid counts such as the library's 93,080.
  - **fs5 result (Dec 5, all 8 fs5 tasks read):** the first SiN drop holds on 5 nm, the single-strike second drop does not (the library's 6.8-8.0 V drop is gone; two ~25 mA/mm drops at 10.1-12.0 V instead; the trap 0.40 case keeps only its first drop). 0, 2 and 3 strikes give the same drops as the library mesh (same count and onset; after the 3-strike drop 149 vs 128 mA/mm). HighK (tasks 12-13, 0 and 1 strike) is flat at 961 mA/mm, within 0.1 mA/mm of the library curves, and stops where the library runs stopped (last points 9.0 and 10.5 V, `IDVD GAVE UP` at Vd 9.1 and 10.6 V). So at p 0.025 the field-scaled model gives SiN one mesh-robust drop and HighK flat. `figures/rad/fpfix/fsmesh_check.png` (all fs5 and fs2p5 curves); details in [[step-search-28v]].
  - **fs2p5 result (Dec 6, tasks 6-11, all clean, 4.1-6.0 h; [[step-search-28v]]): the mesh check is done.** No late fall of 8 mA/mm or more on 2.5 nm (late loss of the 1-strike curve 98 → 55 → 14 mA/mm from the library mesh to 5 to 2.5 nm), so the single-strike second drop is not mesh-robust and behaves as a discretisation effect (inference: 14 mA/mm of late loss remains at 2.5 nm and is not yet converged). The first drop keeps its onset on all three meshes; its size converges for near-full collapses (2 strikes, trap 0.40) but the partial 1-strike drop shrinks 131 → 105 → 90 mA/mm. The 28 V field (within 0.03%) and the integrated placed damage (within 0.5%) agree; damage peaks agree within about 1% and local values within a few percent. **Ian (Dec 6): accept the 1-strike drop size as is** (no further refinement); its depth on 5 nm, including the 3D lean mesh, is recorded as at least 14% too deep. **Path check passed (Dec 7):** variant a reached 28 V and its state matches variant b's node by node to Newton tolerance (damage-window Estress within 2.8e-7, `analysis/cmpState.py`), so the stress path does not change the state.
  - **fxFsMeshStress 54018785** (3 tasks, done). HighK fs5 reached 28 V in 19.2 h, SiN fs5 in 31.7 h. SiN fs2p5 stopped at Vd 8.0: every retry failed, and its states are saved to 8 V.
  - **fxFsMeshResume 54243913** (2 tasks, commit 5a7f2ef, Ian approved): solver-side resumes of the SiN fs2p5 stress from its 7 V state, each saving into its own folder. **Variant b (stressStep 0.25, retryDepth 10) reached 28 V on Dec 6 at 02:06** (COMPLETED in 34.9 h, log clean, about 2 h per volt near the end); its 28 V state feeds the fs2p5 loads. Variant a (dampValue 0.02, stressStep 0.5) reached 28 V on Dec 7 (2 d 16.9 h, log clean); its state matches b's (path check, above).
  - **fxFsMeshLoad 54018786** (14 tasks): the fxFieldStrike1 lines on fs5 and fs2p5. Tasks 0-5 (SiN fs5) and 12-13 (HighK fs5, 3.9 and 4.2 h) are done. Tasks 6-11 (the fs2p5 runs) were held until a resume variant reached 28 V. Variant b's Vd028 state was copied (byte-identical) to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz`, and the tasks were released on Dec 6 at 02:15; all six were running by 02:20 and COMPLETED by 08:19 (4.1-6.0 h).
  - States are saved in the HPG home (`/home/ianstafford/blue/ee1/ianstafford/stress/fsmesh/`, `analysis/radparams.HOMELIB`), because the ee1 `/blue` is at quota ([[stress-library]]).
- **The HPG main checkout was held at the pre-merge code (643fcd4) until tasks 54018786_6-11 had all started, then pulled to 568500a on Dec 6.** A queued or held array task runs the batch script saved at submission, but `sweeps/radIV.slurm` copies the `model/` files and builds `radIV_task.tcl` from `$REPO/drivers/radIV.tcl` when the task starts; tasks 6-11 had the Dec 3 `radIV.slurm`, which does not copy `biasRetry.tcl`. General rule ([[sweep-pattern]]): before a `git pull` on HPG, check for queued or held radIV.slurm tasks whose saved batch script predates a change in the files the driver needs.

- **Converged protocol (Dec 7-8; [[p-convergence]], [[model-caveats]]).** The 2D collapse depends on p, and every result before Dec 7 used p 0.025. **Ian (Dec 7):** adopt the converged protocol for quoted numbers (p 0.025 results are relabelled "fixed-pass protocol"), run the full 2D batch, decide the damage scale after its scan, re-target 3D stage 1 after it, and read the 3D sweep against rectangles. Ian took both decisions on Dec 8 and added a converged Vg −2 V check (decisions A-C, below). The series (vdStep 54545785, pConv 54551690 and r3dPquad 54551704 on Dec 7) ends with the batch convBatch 54566907 (T = triangles, FLOOXS) and r3dBatchQ 54567288 (R = rectangles, FANGS `init_2d=quad`, equal to the 3D slice), read on Dec 8 with every number re-checked. Lean mesh unless marked, Vg +1 V, Vd to 2-4 V; DD = drawdown, the largest fall from the running maximum (mA/mm); pairs are T / R:
  - **The stress-only band 6e17 drop is gone:** DD 3.6 / 8.0 at p 0.00078, and the 0.1 V sub-grid rule finds nothing on either. On R the 8.0 sits at the 8 mA/mm threshold and its limit is unconstrained (at most 8.0). The Dec 7 "none at p 0.0016" for N1 (T) and for the band (R) were native-grid artifacts: on the sub-grid they are 12.2 and 8.9 mA/mm.
  - **N1 and N2 (one and two field-scaled strikes) are residual dips:** 10.9 / 24.2 and 13.5 / 31.2 at p 0.00078, still shrinking, so upper bounds. The N2 runaway is gone.
  - **Strike B (y 0.60 µm, 3.2e18): the fall is converged, the depth is not.** Fall 92.6 / 91.1 (≤0.2% change per halving of p), onset 0.397 / 0.378 V; depth 2.96 / 4.42 decades, still falling by about 0.3 decade per halving; the recovery after it still grows (Id at 4 V is 53% / 7% of the peak). The 0.40 eV strike (band 3e17, trap level 0.40 eV, one strike at y 0.55) falls steeply but shallowly (0.61 / 1.17 decades); its floor is not converged.
  - **Element type is now the largest uncertainty:** R dips are about 2.2× the T dips at both of the finest p, and the T-R gap in B's depth is 1.46 decades and growing; away from the falls T and R agree within about 1% (N2 within 5% at 2 V). Depths, floors and dips are quoted as a T-R bracket; at the finest p, depths are upper bounds and floors lower bounds.
  - **Dense-strike map (T, p 0.00625):** y 0.55 at 1.6e18 and y 0.485 at 2.4e18 also collapse near 0.4 V (3.3-3.9 decades); on R the second falls like B at p 0.00625 and 0.0016 (Dec 10), the first has not been run at a finer p. B′ (y 0.485 at 1.6e18) is not converged: DD 173 / 120 / 80 at p 0.025 / 0.00625 / 0.0016.
  - **HighK:** no drop with B, B′ or the 0.40 eV strike at p 0.0016, on T or R (loss against pre at 4 V 14 / 7 / 8%; with B a gradual knee, untested above 4 V).
  - **Damage-scale scan (T only, p 0.0016):** SiN 7e17 gives a gradual 19 mA/mm dip and 1e18 a partial fall of 0.6 decade. 1.5e18 collapses 5.0 decades at 0.57 V, just above the target window. Its Id is already 44-52% below pre before the fall; after it the current sinks a further 0.9 decade, then recovers (not a steady creep). At p 0.00078 its depth is 4.82 (T) / 5.76 (R) decades (upper bounds; Dec 8 scale check, above). HighK at 1e18 and 1.5e18 stays flat and does not depend on p. The deep-collapse threshold rose from between 7e17 and 1e18 (p 0.025) to between 1e18 and 1.5e18; the Dec 8 scale check narrowed it to between 1e18 and 1.25e18 on T and R.
  - **fs5** agrees with the lean mesh within 1.5% (p 0.0016: band DD 5.1, N1 dip 13.0). The converged check at the target bias, Vg −2 V, was read on Dec 8 (above).

**Next:** when 55425473_3 finishes, check its logs (OOM, `GAVE UP`, `RADIV DONE`, cores), rsync it to `results/fangs_r3d/`, read the touching against the overlapping tile at Vg −2 V (the z meshes differ), and update `figures/rad3d/stage3.png`, the KB and the paper plan's F8 ([[3d-strike-sweep]], [[sweep-pattern]]).

**Storage (Dec 4,** [[hpg-workflow]]**):** the ee1 group's `/blue` is at its 1 TB quota (1024 G; Ian's share 13.4 GB), so nothing new can be written there. New run folders and states go to the HPG home, which had 17 of 40 GB used. Ian approved the deletion list on Dec 5; it was carried out the same evening after archiving to `~/hpg-archive/2026-12-05/` on the workstation ([[hpg-workflow]]).

**Done Nov 20 to Dec 12:**
- the FP contact fix and both damage-scale refits;
- the fixed-box library, the mesh stresses and every remake: the Nov 11-based set, the 262 tasks of the 28 V rounds (260 completed, 2 cancelled), fxNoCut28, the strike maps and fields;
- the HfO2 calibration recheck (no refit);
- the contrast analysis and fxFieldStrike1;
- the data pack (Nov 30; revision Dec 1);
- the fixed-contact figure remakes and the step-mechanism re-check (55bbe89);
- the dashboard's repo copy, with day pages to Dec 7 (Dec 6-7 page and Dec 5 re-wrap 7c6b0d2, published as Version 25);
- the field-scaled mesh check (fxFsMeshLoad 54018786: fs5 tasks 0-5 and 12-13 read Dec 5; fs2p5 tasks 6-11 read Dec 6);
- the code clean-up, merged Dec 5 (45b9c31). A pass meant every output file and normalised SLURM log byte-identical (`analysis/cleanupCompare.py`, test sets `sweeps/params_cleanupVerify*.txt`). The Dec 4 baseline on main (54247315 / 54247316 / 54247317: radIV, seeIV, pulsedIV) against the branch (54247318 / 54247319 / 54247320), 2 h limit: seeIV and pulsedIV 32 PASS; radIV tasks 0-2 and 6-9 PASS (task 6 gives up at Vd 2.75 on purpose); tasks 3-5 were cut by the 2 h limit (3 and 5 on both sides, 4 on the branch only; the baseline's task 4 finished in 1 h 54 min), with logs identical up to the cut. Their 6 h rerun on Dec 5 (baseline 54300382 against the branch 54300383) completed in 1.0-1.8 h: 22 PASS 0 FAIL. Task 3's four "UMFPACK ... out of memory" lines each sit inside a failed retry step (caught, restored, bisected), identical on both sides at a peak RSS of 4.0 of 8 GB: the normal 2D retry path, not a RAM limit or a crash;
- FANGS batch B, the 3D gates (Dec 7, [[3d-strike-sweep]]);
- the p-convergence series and the 2D batch convBatch 54566907 / r3dBatchQ 54567288 (Dec 7-8, read Dec 8; [[p-convergence]]);
- Ian's decisions A-C (Dec 8, 10:13) and their runs: convChk 54639674 and r3dChkQ 54639706 (done and read Dec 8), stage 1 54639707 / 54639708 (done Dec 9, read with a checked read the same day);
- the exponent scan convExp 54642442 and the HighK m = 2 check convExpChk 54654341 / r3dExpQ 54654646 (Dec 8, read Dec 8);
- Ian's decisions D1-F1 (Dec 8, 14:06) and their runs convFol 54680029 / r3dFolQ 54680074 (done and read Dec 8), then his decisions G1-I1 (15:48);
- Ian's decisions J-L (Dec 9) and the stage-2 batch r3dS2 54968356 / 54968358 (read Dec 10);
- Ian's decisions M1 and L2 (Dec 10) and the stage-3 runs r3dS3 55131181 tasks 0-2 / 55131182 with S1-3x 54968357_4 and S2-7b 55121350_6 (done Dec 10-11; logs checked and read Dec 12; the S3-tileov rerun 55425473_3 is running).

The results are under Current answers below.

## Decided by Ian on Dec 10: M1 and L2

After the stage-2 read; the options are in [[3d-strike-sweep]] (Decisions).
- **(M1) 3D at Vg −2 V to Vd 1 V, before the Dec 15 shutdown** (r3dS3): B over 50% and 95% of W 1, the touching tile and an overlapping tile (55131181), plus the partner's 2D reference (55131182). Done Dec 10-11 and read on Dec 12, except the overlapping tile (55131181_3), killed OUT_OF_MEMORY at 64 GB at Vd 0.425 V. Ian chose on Dec 12 to rerun it at 128 GB with a 2-day limit (55425473_3, running).
- **(L2) Paper wording:** the 2D strike stands for overlapping or width-spanning damage with no clean gap, not one ion track. The Vg −2 V set supports it (stage 3 read, inference); "overlapping" itself is not yet tested.

## Decided by Ian on Dec 9: J1, all of K, and L1

J1 = coverage and tiling at W 1 (not chosen: the W scan J2, both J3, stop 3D J4). K = all four extras ("Not sure, try all"): strike-centre z profiles, the R references at p 0.0016, S1-3 to 4 V, S2-7. L1 = hold the paper wording until stage 2 is read (now due, above). He also chose the tiling partner y 0.485 at 2.4e18 and S2-7 on S1-1, added S2-c95 and S2-7b, and approved the batch.

## Decided by Ian on Dec 8 (15:48): G1, H1 and I1, no new runs

Asked at 15:46 from the F1 and D1 / E1 reads (in session and by push); Ian chose the recommended option of each at 15:48 (progress.md 2026-12-08).
- **(G1) Band-only route: closed as a collapse model.** At the target bias Vg −2 V, band 1.25e18 falls 0.20-0.24 V after the 0.4-0.5 V window (v50 0.737 / 0.701 V, T / R, p 0.0016), while strike B falls inside it. The paper uses this as support for strikes. It replaces E1's "band-only alternative". Not chosen: G2 (keep it as the alternative) and G3 (a band scan at Vg −2 V).
- **(H1) Depth at Vg −2 V: no further p refinement.** Quote B's depth as 3.72-5.25 dec (T-R upper bounds at p 0.00078), with element type as the main depth uncertainty. Not chosen: H2 (one more halving, p 0.00039).
- **(I1) Recovery after the fall: a stated model limitation, with its mechanism, no runs.** The drain lowers an electrostatic barrier over a fixed-charge pocket (thermionic at 300 K; the model recovers about 1 dec/V over 1-2 V: 0.98 / 1.02 dec/V at p 0.0016 / 0.00078, T, unconverged), partly offset by hot-electron capture at a fill front that steps one 5 nm mesh cell at a time (the sawtooth). The target instead creeps up only slightly. Not chosen: I2 (depth cuts to locate the conduction path) and I3 (a physics change from Ian).

## Decided by Ian on Dec 8 (14:06): D1, E1 and F1, done

Asked at 14:04 from the Dec 8 checked read; Ian chose the recommended option of each at 14:06. Runs (submitted 14:08, study convFol, `sweeps/params_convFol.txt`): convFol 54680029 (FLOOXS T, 4 tasks, `results/20261208_convFol`) and FANGS r3dFolQ 54680074 (R, 3 tasks, convFol rows 0-2 with `init_2d=quad`, `fangs-r3d/runs/20261208_r3dFolQ`). Both done at 15:09 / 15:27, logs clean, read with checked reads (Now, above).
- **(D1)** SiN B at p 0.00078 at Vg −2 V, T and R, to 2 V (row 0). Result: fall converged, depth 3.72-5.25 dec (upper bounds); followed by H1.
- **(E1)** Keep A1 and record band 1.25e18 as the band-only alternative; check it with HighK 1.25e18 at Vg +1 V and SiN 1.25e18 at Vg −2 V, p 0.0016 (rows 1-2). **Superseded by G1:** HighK stays flat, but the SiN band falls 0.2 V after the window at Vg −2 V.
- **(F1)** A diagnostic run with no physics change: B at Vg −2 V, T, p 0.0016, `vdCuts` 1, to 2 V (row 3). Result: barrier lowering, not trap release; followed by I1.

## Decided by Ian on Dec 8 (10:13), done

Put to Ian after the checked batch read and answered at 10:13 (progress.md 2026-12-08). Sbatch for A-C approved; the jobs are under Now, above. A and C were read on Dec 8, B (stage 1) on Dec 9.
- **(A) Dense strikes carry the SiN collapse** (option A1): band 2e17 + strike B (y 0.60 µm, σ 0.03 µm, base 3.2e18 at 5e5 V/cm, field-scaled). The 28 V stress-only band 6e17 becomes a smooth current loss under the converged protocol ([[p-convergence]]).
  - A damage-scale check ran alongside, so a band-only collapse stayed open for the paper. Read on Dec 8 (Now, above): band 1.25e18 collapses at Vg +1 V; Ian kept A1 and first recorded 1.25e18 as the band-only alternative (E1), then closed the band-only route as a collapse model once it fell 0.2 V after the window at Vg −2 V (G1, above).
  - R (r3dChkQ 0-5): SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
  - T (convChk 0-2): SiN 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
- **(B) Stage 1 as planned** ([[3d-strike-sweep]]; W = slice width in µm). All to 2 V at Vg +1, at p 0.00625 except S1-5.
  - S1-1: B half-width, W 0.25. S1-2: B half-width, W 1. S1-3: the 0.40 eV strike half-width, W 1.
  - S1-4: B|B′ (B on one half, B′ on the other) at W 1, a coupling test only. Read it as one step or two against the no-coupling curve ½(B+B′) on R, and do not quote the size of the B′ step. Full-width B+B′ carries twice the damage, so it is not a coupling bound.
  - S1-5: S1-1 at p 0.0016 (the step bracket).
  - Cost: estimated at 200-370 CPU-h (560 or less with the bisection margin); it used 431 CPU-h, the longest task S1-4 14.9 h ([[run-cost]]). Expected bias at p 0.00625: half-width steps read about 10% small, and depths on R 1 decade or more too deep.
  - Result (Dec 9, Now above): no half-width strike falls; S1-4 gives one whole-width fall.
- **(C) A converged check at Vg −2 V:** SiN B, the 0.40 eV strike and HighK B at p 0.00625 and 0.0016, on T (convChk 3-8) and R (r3dChkQ 6-11). References at 0.025 V steps: SiN and HighK pre-irradiation; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17 (convChk 9-13, r3dChkQ 12-16). Read on Dec 8 (Now, above); the depth follow-up is D1 (above).
- **Not chosen:** A2 (refit the band to 1.5e18 now), A3 alone (check first, then decide), B2 (swap the B′ partner), B3 (all of stage 1 at p 0.0016). Of the items left open then, the R references (B′, B+B′, 0.40 eV no-strike at p 0.0016) and y 0.485 at 2.4e18 at a finer p ran in stage 2 (r3dS2q 54968358); y 0.55 at 1.6e18 at a finer p has not been run.

## Decided by Ian on Dec 5 (evening), being carried out

All the open decisions were put to Ian as options on 2026-12-05 and answered (progress.md, 19:45).
- **2D run cost ([[run-cost]]).** The tests C1-C6 ran on Dec 5 (Milan, 54341304-54341309): C1 (`loadIterLimit` 50 + `retryDepth` 3) identical and HighK 3× faster; C3 (lean mesh, 22,080 nodes) keeps every drop, 1.6% high before the drops, SiN load 10-15 min, 28 V stress 0.5-0.9 h; C4 (`stressAdapt`) same fields, 18-36% faster; C2 (4 CPUs), C5 (`fillIters` 3) and C6 (`updateLimit` 2e-3) not taken. **Decided:**
  - C1 and C4 are the defaults of new studies; the template asks for Milan or Turin (`hpg-milan,hpg-turin`);
  - the lean mesh is for screening and the 3D reference; fs5 stays the mesh for quoted numbers;
  - **tested:** the lean mesh with the 7.5 µm buffer (bufStress 54368306 / bufLoad 54368308) keeps the same +1.3-1.5% offset at twice the cost, so the buffer is not its cause; the lean mesh stays;
  - **tested:** the smooth max (`fillSmooth`, smoothMax 54370115) does not remove the HighK stops, so the fill-only max is not their cause and the lever stays off; hpg-turin runs the lean SiN N1 byte-identical in 0.82× Milan's solver time (turinChk 54368310); so `radIV.slurm` now takes either partition (Ian, Dec 5);
  - screening runs stop at 6 V, final runs at 12 V.
- **3D strike sweep ([[3d-strike-sweep]]): under way.** The code (C1-C3) is on main since c7e7486, after S0-1 passed (byte-identical regression, 73/0). S0-2 passed (exact plane counts; erf in 3D `sel` to 5e-6). The M maps (r3dMap 54373873) set B = y 0.60 at 3.2e18 by the plan's rule, and G1 (r3dG1 54379369 plus costLeanLoad) passes. On Dec 7 the HEMTRAD-FANGS session (tmux `fangs`, `~/HEMTRAD-FANGS`) was restarted and given the port spec. S0-3 passes. Its local gates pass (fpFixPre within 1.4e-7, regression 9/9). Batch B was submitted from the HPG home `fangs-r3d` (FANGS 3af77fc): G2a 54530403, G2b 54530404, G3ref 54530405, G3 54530406 (W 0.25) and 54530407 (W 1), results in `fangs-r3d/runs/20261207_r3d*`. **Ian (Dec 7): skip the stripe currents for now**; G2/G3 and stage 1 use the contact current and z profiles. Batch B completed on Dec 7. Gate status: S0-3, G2a (its G1 part through r3dG1 54546990) and G2b pass; the 3D slice equals FANGS 2D on rectangles to the printed digit, so G3's N1 gap against the triangle reference is the element type. Ian (Dec 7): read the 3D sweep against rectangles, and re-target stage 1 after the 2D batch. **Stage 1 (batch C) was re-targeted, approved on Dec 8 (decision B, above) and submitted the same day: 54639707 and 54639708; it finished and was read on Dec 9; stage 2 was read on Dec 10 and stage 3 on Dec 12** (Now, above). Pre-fix sweep files (138 params files and the one-shot templates) were moved to `archive/sweeps/` on 2026-12-07 (490b003), and a KB audit was done the same day. Approved as recommended: FANGS on HPG, port spec to the existing HEMTRAD-FANGS session; strike levers C1-C3 on branch `r3d`; the 2D stress copied onto z; 5 nm in y; Vd 0-4 V; stage 1 as listed (re-targeted and approved on Dec 8: decision B); stage 3 only if stages 1-2 point to it. sbatch batches A, B, C (Dec 8), the stage-2 batch r3dS2 (Dec 9), the Vg −2 V set r3dS3 (M1, Dec 10) and its S3-tileov rerun (Dec 12) are approved; further 3D runs need Ian's approval.
- **HPG storage: done (Dec 5).** Deleted the Dec 4 list (four core files, the old `HEMTRAD-wt` worktrees, `sensitivityAnalysis`; on /blue the old-box library and mesh-check states) after checking each branch is on GitHub and copying everything else to `~/hpg-archive/2026-12-05/` on the workstation.
- **`explore/dam-threshold`: pushed to GitHub (Dec 5)** as an unmerged branch (8e9c84a; radEth1 52000451 run dir archived on the workstation, never analysed).
- **Unbiased device:** Ian confirms the irradiation bias Vg −10 / Vd 0. The control (fxStrikeField28) stays as it is ([[see-plan]]).
- **R35: done.** At Vg −5 (R35 legend) the SiN stress field is 12% lower, the field-scaled damage 0.6×, and SiN N1 does not drop at all (r35Stress 54368307, r35Load 54368309). **Ian: keep Vg −10 for SiN** as fitted; the sensitivity is recorded ([[see-plan]]).

## Waiting on

- **HPG: the S3-tileov rerun 55425473_3** (started Dec 12 10:59, about 24-27 h; above), ahead of the Dec 15 05:00 shutdown. Then its logs are checked and the overlapping tile is read.
- **Ian: reset of the laptop clone** after the Nov 19 history purge (`git fetch origin && git reset --hard origin/main`). It is not logged as done.
- **A comprehensive measured dataset** (same-device pre/post). After it: a final summary of what in the rad model is empirical and what is fitted.
- **The SISPAD 2027 methods paper.** Ian (Dec 8, 10:41): the paper leads with the strikes, and the convergence series becomes the verification section. Its runs: the exponent scan (`damM` 2 / 4 / 6, convExp 54642442, done and read Dec 8, above; [[damage-model]]) and the 3D strike sweep (stages 1-3 read Dec 9-12: a half-width strike does not fall (Vg +1 V; at −2 V, B over half of W 1), 95% of the width falls at most about half a decade, and at −2 V two strikes at different y that together cover the width fall once, by about a decade; so the paper describes the 2D strike as width-spanning damage, not one ion track, decision L2). The abstract's 3D bracket can be rewritten at Vg −2 V now; only its overlap clause waits on 55425473_3 (inference). The paper plan (literature gaps, outline, figure list, abstract draft) is a private file outside the repo, `~/HEMT-paper-draft/sispad2027/plan.md`. Its band-only SiN drop does not survive the converged protocol, so the SiN vs HfO2 contrast rests on dense strikes (decision A, Dec 8). The band-only route serves as support for strikes: at Vg −2 V band 1.25e18 falls 0.20-0.24 V after the window (T-R, p 0.0016; decision G1). B's depth is quoted as 3.72-5.25 dec (T-R upper bounds at p 0.00078; decision H1), and the recovery after the fall is a stated limitation with its mechanism (decision I1). The two-page abstract is due 2027-04-05 and the four-page paper 2027-06-01.

## Current answers

**Rad model (pre/post irradiation, HPD vs SiN):**
- **Protocol caveat (Dec 7-8; [[p-convergence]], [[model-caveats]]):** the rad-era drops below were found at p 0.025, the fixed-pass protocol, unless a line says otherwise. At the converged protocol the moderate drops (the stress-only band, one and two field-scaled strikes) vanish or shrink to residual dips; dense or deep-trap strikes still fall, with their depth and the current after them not converged and dependent on the element type. HighK and the no-strike curves do not depend on p (checked for the no-strike N0, HighK N1, HighK 1e18 / 1.5e18 and HighK B at Vg −2 V).
- **SiN collapse model (Ian, Dec 8, decision A):** band 2e17 + strike B (y 0.60 µm, σ 0.03 µm, base 3.2e18 at 5e5 V/cm, field-scaled), the only collapse with a convergence check (fall converged, depth not; [[p-convergence]]). The 28 V stress-only band 6e17 below is a smooth current loss under the converged protocol.
  - **At the target bias Vg −2 V** (converged protocol, read Dec 8): B collapses inside the 0.4-0.5 V window on T and R with a converged fall (p 0.00078: onset 0.4531 / 0.4406 V, v50 0.4763 / 0.4575 V, T / R), and HighK B stays flat. Its depth is 3.72-5.25 dec at p 0.00078 (T-R upper bounds), quoted as is (decision H1): the target drops about 1000× (about 3 dec), and whether B's limit matches it is undetermined (the T limit straddles 3 dec by labelled extrapolation; element type is the main uncertainty). After the fall the model recovers about 1 dec/V over 1-2 V (T, 0.98 / 1.02 dec/V at p 0.0016 / 0.00078, unconverged), more than the target's slight creep: the drain lowers a barrier over a fixed-charge pocket, and nothing empties (F1). That is a stated model limitation (decision I1; [[model-caveats]]).
  - **Band-only route, closed (decision G1):** the damage-scale check (Dec 8, Vg +1 V) found a full collapse at band 1.25e18 (2.66-3.85 dec at p 0.00078, T-R upper bounds; 0.28-0.29 V after B), and HighK 1.25e18 stays flat at Vg +1 V (p 0.0016). But at Vg −2 V the band falls at v50 0.737 / 0.701 V (T / R, p 0.0016), 0.20-0.24 V after the window, so it is not a collapse model; the paper uses it as support for strikes.
  - **Partial width (3D stages 1-3, read Dec 9-12; Vg +1 V and Vd to 2 V unless stated, R, p 0.00625, W 1 µm unless stated; [[3d-strike-sweep]]):** a strike over half the width does not fall (B at W 0.25 and 1, the 0.40 eV strike at W 1, also to 4 V). B over 75 / 90 / 95% falls by at most 0.05 / 0.23 / 0.56 dec, and two strikes tiling the width by more than a decade, against 2.96-4.42 dec at full width (T-R, p 0.00078). **At Vg −2 V (stage 3, read Dec 12, to Vd 1 V):** half coverage gives no fall, 95% falls at most 0.54 dec (v50 0.541 V), and the touching tile falls once inside the window, about a decade by 1 V (≤ 1.11 dec), against 3.72-5.25 dec for full-width B (T-R, p 0.00078); overlapping damage is not yet tested (55425473_3). So within this model the 2D strike B stands for damage that blocks the gate width with no clean gap, not a single track (inference; the paper wording, decision L2).
- **The model** (fixed contact; [[rad-model]], damage laws in [[damage-model]]).
  - **Setup:**
    - stress: off-state at Vg −10 / Vd 28 V (Ian, Nov 12), loaded from the fixed-box stress library;
    - damage: lateral-field E⁴ acceptor damage beyond the gate edge (y ≥ 0.30 µm, top 50 nm) at damPeak 6e17, trap level 0.30 eV (at the converged protocol this band gives a smooth current loss, not a drop; the collapse is carried by band 2e17 + B since Dec 8, above);
    - capture: hot electrons, fill-only, with hotEb 1.0 eV;
    - Vth shift: surfCharge −4e11 and 5e17 AlGaN acceptors under the gate.
  - **28 V result at p 0.025:** SiN biased drops once, 398 → 266 mA/mm at 1.6-2.0 V, then creeps back to 428 at 11.9 V. The single drop holds on the library, 10 nm, 5 nm and 2.5 nm meshes. HighK biased stays flat (961 mA/mm at 11.0 V). Scale fit: fpFixScale28 52354341 / 52385669 and fpFixScale28b 52585664 (`figures/rad/fpfix/scale28_fit.png`).
  - **At the converged protocol this SiN drop is gone:** drawdown 3.6 mA/mm on triangles and 8.0 on rectangles at p 0.00078, and 5.1 on fs5 at p 0.0016; no drop by the sub-grid rule. The SiN current flattens near 400 mA/mm at 2 V and 415 at 4 V, 35% and 54% below pre (triangles, p 0.0016): a smooth current loss, not a drop.
  - **Passivation contrast at the converged protocol:** with the band alone it is a contrast in size and shape (the smooth SiN loss against HighK about 7% below pre; that HighK figure is from the library mesh at p 0.025, and HighK has not depended on p in any case checked), no longer a drop against a flat curve. With dense damage the contrast in kind holds on both element types: SiN collapses with B at p 0.0016 (drawdown 92.4 and 3.30 decades on triangles, 91.0 and 4.68 on rectangles), while HighK with B, B′ or the 0.40 eV strike shows no drop on triangles or rectangles at p 0.0016. It also holds at Vg −2 V (HighK B no drop, Dec 8). The contrast in kind therefore rests on dense strikes (Ian, Dec 8: decision A). A band of 1.25e18 also gives it at Vg +1 V (SiN collapses; HighK flat at 1e18 on T and at 1.25e18 and 1.5e18 on T and R, p 0.0016), but only because at equal damPeak HighK gets about 9× less trap density through the field⁴ law (inference), and at Vg −2 V the band falls after the window, so that route is closed (decision G1).
  - **The y ≥ 0.30 cut-off no longer matters:** moving it to y 0.0 changes the stress-only curves by 0.1-0.7 mA/mm rms (fxNoCut28 52605290).
  - **The Nov 11 model (17.66 V stress)** needs damPeak 1.5e18 on the fixed contact. At p 0.025, SiN drops 376 → 223 mA/mm at 1.5-2.0 V and reaches 397 at 10 V; HighK is flat, 955 mA/mm at 10 V (fpFixScaleEB1 52223190, `figures/rad/fpfix/nov11_IdVd.png`).
  - **Vth:** the +0.21 V on both decks was found with the old box (round S). No fixed-contact value is recorded.
  - **Not reproduced:** the stress damage alone gives no second SiN step. Onset moving later at higher Vg was not reproduced on the old box and has not been re-checked.
  - **Status:** Ian accepted the qualitative fit (goal closed Oct 27); the model was updated on Nov 11 and Nov 12.
- **The data-pack model** (Ian, Nov 30; the revision with the strike curves was sent Dec 1). It is the model in which, at p 0.025, HighK stays flat and SiN drops:
  - a weak E⁴ band at damPeak 2e17;
  - plus 1-3 field-scaled strikes (`damGaussF`, 8e17 at 5e5 V/cm × (E/5e5)⁴, σ 30 nm, at y 0.55 / 0.50+0.60 / 0.47+0.56+0.65 µm);
  - trap level 0.30 eV, on the library mesh. This is the fxFieldStrike1 study (52761027).

  All 8 pack curves (6 from job 53609574, 2 run locally) equal the study runs to 0.0000 mA/mm: N1-3 the fxFieldStrike1 curves, N0 fpFixScale28's `fpscale28_<deck>_d2e17`. SiN has 0 / 2 / 1 / 1 drops for 0-3 strikes (939 / 323 / 176 / 325 mA/mm at 12 V); HighK is flat (960). These are p 0.025 curves: at the converged protocol (lean mesh, p 0.00078) one and two strikes shrink to residual dips of 10.9 and 13.5 mA/mm on triangles (24.2 and 31.2 on rectangles), upper bounds that are still shrinking ([[p-convergence]]). The earlier plain-strike pack (52800059) is kept outside the repo as `plain_strikes_pack` ([[rad-model]], [[step-search-28v]]).
- **Stepped collapse with strikes at the 28 V stress** ([[step-search-28v]]). Ian set the goal on Nov 17: 1-3 strikes on top of the stress damage, with HighK flat. The 262 round remakes on the fixed contact (19 studies, jobs 52610347-52610365, commit c77b59f) are plotted in `figures/rad/fpfix/series_{A..K}.png`, `series_overview.png`, `mesh_series_fixed.png` and others (55bbe89). They give:
  - **Plain strikes step SiN, robust to the mesh.** Trap 0.40 eV / 7e18 strikes (σ 40 nm at y 0.8 / 1.6 / 2.4 µm) give 1 / 2 / 3 drops for 1 / 2 / 3 strikes on 5 nm (m5fix) and 2.5 nm (m2p5). Trap 0.30 / 8e18 gives 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm. The stress damage alone gives one drop (`figures/rad/fpfix/step_series_fixed.png`).
  - **But HighK drops with the same plain strikes.** No strike density gives SiN extra steps with HighK flat (`figures/rad/fpfix/contrast_density.png`). HighK at 0.40 / 7e18 on m5fix steps 1 / 2 / 3 like SiN (52800059).
  - **Field-scaled strikes keep HighK flat but give SiN one drop** (rounds H-K). On a weak stress band (fxFieldStrike1 52761027, 72 runs, `figures/rad/fpfix/fieldstrike1.png`):
    - HighK is flat in all 36 runs;
    - SiN has one drop in most runs, and two only with a single strike at base 8e17 (band 2e17: 282 → 152 at 1.0-1.3 V and 328 → 231 at 6.8-8.0 V);
    - two or three strikes in y 0.47-0.65 µm act as one pocket.

    The two-drop case ran on the library mesh, which is not refined at its strike (5.5-10 nm over y 0.48-0.63, [[mesh]]). Its second drop does not hold on fs5 (5 nm at the strike) and is under 8 mA/mm on fs2p5 (2.5 nm); the first drop's onset holds on all three meshes (Dec 6).
  - So neither strike law gives both a SiN staircase and a flat HighK ([[model-caveats]]).
  - **Converged protocol:** every round here ran at p 0.025. At converged p the field-scaled one- and two-strike drops shrink to residual dips (the two-drop case's first drop is a 13.0 mA/mm dip on fs5 at p 0.0016), so "one robust SiN drop" holds only at p 0.025. Dense strikes still collapse near 0.4 V (B; at p 0.00625 also y 0.55 at 1.6e18 and y 0.485 at 2.4e18), and HighK shows no drop with B, B′ or the 0.40 eV strike ([[p-convergence]]). The plain strikes have no converged-protocol run.
- **Why the strike curves step** ([[step-mechanism]]).
  - **Pockets in series:** each damaged spot (the stress band at y 0.45-0.72 µm, and each strike) is a partly depleted pocket of the 2DEG. The pockets sit in series and share the drain voltage.
  - **About 0.5 V switches a pocket:** a pocket first switches once about 0.5 V sits across it. ∫|Ey| was 0.46-0.60 V at the 13 first switches with a drop of at least 8 mA/mm on the fixed contact, against 0.46-0.59 V at 14 on the old box; for the stress band alone it was 0.46-0.57 V.
  - **The drop:** the barrier traps over the pocket's drain flank then fill with hot electrons, and Id drops. Switches and drops are not one-to-one.
  - **Fixed-contact reruns:** the vdCuts runs fxRadStepDiag 52610361 and fxRadStepDiag5 52610362 (`figures/rad/fpfix/pocket_threshold_fixed.png`, `pocket_volts_fixed.png`) switch the same pockets in the same order, and the mesh effect on the later steps stays.
  - **Caveat:** FLOOXS `print1d` resamples cuts to 500 points, so spacings read from cuts are unreliable ([[flooxs-gotchas]]).
  - **Converged protocol:** these switches and drops were read at p 0.025. At converged p the onsets of B and N1 move by under 0.1 V (on triangles B 0.400 → 0.397 V, N1 1.000 → 1.088 V), the N2 onset moves from 1.2 V to about 1.56-1.58 V, and the moderate drops become residual dips ([[p-convergence]]).
- **Stress library** ([[stress-library]]).
  - **Fixed-box library:** fpFixStress 52134552, `/blue/ee1/ianstafford/stress/fpfix/`. It holds a state every volt to 28 V at Vg −10 on both decks, on the 93,080-point library mesh; SiN took 47.8 h.
  - **Fixed-box mesh states:** m5fix and m2p5 (fpFixMesh 52135538), m10 (fxMeshStressM10 52357005), and in the HPG home fs5 (both decks, to 28 V) and fs2p5 (SiN, to 28 V via resume variant b, Dec 6).
  - **Old box:** the old-box library (stressLib 51459840, to 84 V) and the old mesh-check states load only with `fpBoxOld=1`; they were deleted from HPG on Dec 5 (copy in `~/hpg-archive/2026-12-05/` on the workstation). radIV refuses a state whose box differs from the run's.
- **Strike count at the 17 V stress** (fxRadStrikeN 52357003: fixed contact, Nov 11 levers at the refit scale, p 0.025).
  - **SiN:** a strike adds no new step. It moves the one drop later and makes it smaller: 414 → 306 mA/mm at 1.6-2.0 V without strikes, 414 → 346 at 1.9-2.3 V with 3. Id at 10 V is 454-459 mA/mm.
  - **HighK:** no drops. The current at 10 V falls with each strike (956 / 812 / 770 / 744 mA/mm), within 1% of the old box.
  - fxRadStrike2 52357002 and fxRadHV 52357001 read as before the fix ([[rad-model]]).
- **Damage by region** (radMap1 49570571, radMesh 49606872, radFine Nov 5 49735196, radMulti 49735488). These runs use placed damage with no stress solve; they ran on the old box and were not rerun ([[damage-region-map]]).
  - **Vth** moves only under the gate (+0.78 V at 1e18, +1.96 V at 4e18).
  - **Series resistance:** each section adds about the same anywhere (0.1 µm at 1.2e19: about +1.1 Ω·mm per site, additive up to 5).
  - **Current saturates** at a level set by density (558, 346, 229 mA/mm at 4e18, 6e18, 8e18), independent of Vg.
  - **Mesh:** the uniform-site steps of the standard mesh did not survive 10/5 nm. A σ 40 nm Gaussian's first drop converges between 5 and 2.5 nm; its later drops move.
- **Ron candidates** (radRon 49606877; old box, not rerun). Dielectric charge, access acceptors and mobility loss all raise Ron without moving Vth; low-exponent field damage reaches only +9% ([[ron-increase]]).
- **Vth routes** (radVth 49570570; old box, not rerun). Barrier, polarization, AlGaN acceptors and surface charge all reach about +0.2 V; Ron and gm tell them apart. Back-gating works but needs about 1e13 cm⁻² for +0.1 V (radVth3 49614033) ([[rad-model]]).
- **HighK vs SiN with the same hand-placed traps** (Vg +1, Vd to 10 V, job 47062225; old box, not rerun).
  - **Same onsets:** both decks collapse at 1.3 / 1.5 / 1.7 V for traps at y 0.3 / 1.0 / 2.4 µm. Only the post-collapse recovery differs (SiN 20-60× lower at 10 V).
  - **So** the deck difference of the rad model comes from where the stress places the damage, not from the trap model.
  - **Field on the fixed contact:** the 28 V head-edge DC field is 8.8e5 V/cm on SiN and 5.1e5 on HighK (7.0e5 and 3.5e5 with the old box) ([[highk-vs-sin]]).
- **Literature:**
  - nothing at our fluence for Vth or Ron ([[rad-literature]]);
  - no published stepped collapse after heavy ions ([[rad-literature-steps]]);
  - [[rad-literature-paper]] (Nov 24): nobody reports a multi-step, Vd-triggered Id drop after irradiation (a search, not proof). Device or circuit instability (El Fatimy 2010) is the strongest rival, and no circuit-artifact check exists.

**Single-event transient** ([[see-plan]]). Generation-pulse strikes (`seeMethod gen`, `tranSign 1`) at Vd 28 V. The quasi-Fermi injection route was dropped, because FLOOXS's TR-BDF2 first step never converges.
- **seeGen1 49135298** (to 1 ns, old box): drain current ~2 mA/µm. The buffer and the gate barrier both collapse, and the peak field moves to the drain edge.
- **seeGen2 49511531** (old box): the current turns over near 0.7 ns. The run was cancelled at 22.9 h after bad steps at 1.39 / 1.47 ns, so the decay is not followed to the end. No lasting step or gate current yet.
- **Strike maps at Vg −10 / Vd 28 V on the fixed contact** (fxSeeMap28 52357004): the strike transient is unchanged from the old-box seeMap28, in which SiN and HighK are nearly identical and the holes leave through the p-type buffer to the substrate, none to the gate. The spurious gate-FP current of the old box is gone (`figures/see/map28_fix_holeJ.png`).
- **Field during the strike** (fixed contact, `figures/see/strike_field_28V.png`).
  - The strike adds 11% (SiN) and 19% (HighK) to the head-edge field for a few ps, then the plasma screens it away within about 30 ps.
  - The high field moves to the drain end and stays there to 1 ns: 6.8-8.2e5 V/cm at 1 ns on both decks, for strikes at y 0.2, 0.53 and 0.8 alike (fxStrikeField28 52605291, `figures/see/strike_field_bias.png`).
  - So the passivation contrast in the field exists only before the strike.

**Curve-tracer collapse (pulsedIV era, Sep 23 to Oct 23; the original goal, [[project-goal]]).** All of it ran with the old FP box (mostly at Vg −2; the gate-bias and Vg-dependence studies also at −1 and 0) and was not rerun; these are check families in [[fpfix-rerun-list]].
- **Model:** calibrated field mobility ([[calibration]]), local-field hot-electron capture ([[hot-electron-capture]]) and the Te-ramp stall rescue ([[te-ramp]]).
  - **Calibration with the fixed contact:** the HfO2 fit's rms goes from 1.8% to 2.6%; Ian decided on no refit (Nov 24).
  - **Standard since 2026-10-16 (Ian): the local-field model** (`eTemp 0`, the model-file default), to save computation time.
  - **The electron energy balance** (`eTemp 1`; standard Oct 13-16) is an option. It collapses at the measured voltage but costs ~1.9 s per Newton iteration ([[energy-balance]]).
- **With the energy balance** the late set collapses at **0.4–0.7 V** (set by τ). At y = 2.4 µm it gives a 60–4000× drop onto a creeping plateau, close to the measured shape (job 45768739, `figures/eTempStd_IdVd.png`, [[energy-balance]]).
- **Local-field model:** the latest deep collapse is at **3.5 V** (late-onset set at y = 2.4 µm), 177 → 0.0018 mA/mm in one step, then creep ([[late-onset-search]]).
- **Trap position** is the strongest onset lever near the charge threshold; deeper levels or more charge collapse early and uniformly ([[position-maps]]).
- **Lever sensitivity** (job 46462234, one lever at a time around the late set at y 1.0 µm, onset 2.3 V; [[trap-sensitivity]]).
  - `trapLevel`, `hotEb` and `hotTau` set onset and depth (1–2 V, orders of magnitude).
  - `hotMu` and `hotVsat` move the onset 1.4–1.7 V; `trapWidth`, `fillIters` and `fillRelax` move it ≤ 0.6 V.
  - Below a capture threshold (level ≤ 0.25 eV, `hotEb` ≤ 0.75, `hotTau` ≤ 7e-15) the collapse disappears. Sets just above it recover strongly after the drop.
- **The model's collapse is current-driven:** raising Vg moves it earlier ([[gate-bias]]).
- **Measured onset is later at higher Vg** (reported Oct 15). This is opposite to the model, also with the energy balance ([[vg-dependence]]):
  - Access-region traps: 0.3–0.4 V at every Vg at τ 1 ps; 0.7 / 0.7 / 0.6 V at Vg −2 / −1 / 0 for τ 0.1 ps. Gate-edge traps: 0.3–0.4 V at every Vg.
  - A field-driven **virtual gate** (surface trap sheet, Fowler–Nordheim lateral-field capture; branch `explore/field-capture`) gives the measured ordering. It collapses at 0.25 / 0.6 V for Vg −1.75 / −1.5, then jumps to ~3.8 V at −1.25 and ~4.1 V at −1 (job 46106674, `figures/vgOnset_virtGate4.png`).
  - Those late drops move with the Vd step and were step artifacts. With the fill iterated to convergence at each Vd (`fillConv`, jobs 46209709 / 46224198), Vg −2 and −1.5 are off from the first step, and Vg −1 never collapses (380 mA/mm at 4.2 V, the same at 0.1 and 0.05 V steps).

## Parked

- **3D slice (parked 2026-11-18; old FP box, not rerun).**
  - On FLOOXS's brick mesh the depth (x) gradient is wrong, so 3D runs with hot-electron capture or field mobility are invalid on stock FLOOXS.
  - The fix is in a local patched copy only (`~/flooxs-brickfix`; Ian: patch, don't modify the main repo). There a full-width rod matches 2D within 0.2% to 2.75 V.
  - HPG's stock FLOOXS is still 2D-only for traps; 3D runs on HPG go through FANGS with the brick fix (the 3D strike sweep, [[3d-strike-sweep]]).
  - Single cascades, 2D vs 3D: strike probability in [[critical-strike]], the 3D route in [[3d-plan]]. Partial-width 3D is now the 3D strike sweep (Dec 5 on, [[3d-strike-sweep]]).
- **SEE decay and later effects (parked 2026-11-05).**
  - A seeGen2 rerun needs a maximum time step and over a day per task.
  - SRH (`srhTau`) is needed for times beyond ~1 ns.
  - The lasting leakage step needs a damage term in seeIV ([[see-plan]]).
- **Electron energy balance (parked 2026-10-16).**
  - **Defaults:** since Oct 16 `eTemp 0` is the default and `eTemp 1` is an option (standard Oct 13-16, without the thermoelectric term). When `eTemp 1` is used, `etStats 0` and `etThermo 0` are the defaults (`model/GaN_modelfile_masterD`).
  - **The thermoelectric term:** without it the model works (but inflates Id); with it, it fails at the first step. Three fixes were tried:
    - `negative damp` on ETemp (Oct 12) made it worse (fails at equilibrium);
    - a smaller ETemp damping (`etDamp` 0.5/1 with `etNeg 1`, job 45696870) reproduces the thermo-free result but does not fix the thermo term;
    - the consistent convective flux (`etConv 1`, job 45711842) makes the thermo case fail already at equilibrium.
  - **The eTempDebug "first Newton update" readings are unverified.** `iterLimit` is read once at solver build, so those dumps followed full solves (Ian, Nov 20; [[flooxs-gotchas]]).
  - **Runs are slow:** 1.9 s per Newton iteration and ~200 iterations per post-collapse Vd point. A lower Newton limit does not help (job 45801978: keep `sweepIterLimit 300`), so ETemp sweeps should stop at 1.5–2 V.
  - **Post-collapse Id depends on the step history** (up to ~10×, [[retry-bisection]]).
  - **On hold with it:** the energy-balance fit of trap position and τ to the measured ~1000× at 0.4–0.5 V. Remaining ideas are in [[energy-balance]] and `progress.md` ("PARKED").
- **Curve-tracer next steps (parked since Oct 17; the work moved to the rad model on Oct 23):**
  - a second one-at-a-time lever pass around a baseline nearer the measured onset (e.g. level 0.45 eV or `hotTau` 3e-14), to get ~1000× at 0.4–0.5 V ([[trap-sensitivity]]);
  - keep, drop or rework `fillConv` (Ian's call), and compare onset vs Vg once the measured onset at each Vg arrives ([[vg-dependence]]);
  - field-driven trapping tests proposed but not chosen: off-state pre-stress, Poole–Frenkel capture, field-filled surface traps ([[field-driven-trapping]]);
  - 6 runs still stall near y = 2.0 µm; try a lower `teRampMin` ([[te-ramp]]);
  - the HfO2 calibration covers saturation only (Vds = 10 V): the low-Vd region is unvalidated and gm above +0.5 V is too low ([[calibration]]);
  - the passivation fill fraction is unknown ([[insulator-traps]]), and the access-region mesh is too coarse for narrow traps ([[mesh]]);
  - is a trap blob ~2 µm into the access region physically plausible? ([[static-era-lessons]])

The history is in `progress.md` (the dated log) and in the work-log dashboard (https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd, [[dashboard]]; repo copy to Dec 7 in 7c6b0d2, Version 25). Update this note when a result changes the picture.
