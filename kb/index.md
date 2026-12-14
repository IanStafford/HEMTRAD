---
title: HEMTRAD knowledge base
tags: [moc]
date: 2026-12-14
---
# HEMTRAD knowledge base

Second brain for the FLOOXS model of radiation effects in an AlGaN/GaN HEMT (HfO2/HighK or SiN passivation, T-gate + field plate). The work had two phases: the pulsed curve-tracer **current collapse** (Sep 23 – Oct 23), and since 2026-10-23 the **pre/post-irradiation model** of HighK and SiN devices after biased heavy-ion irradiation ([[project-goal]]). Notes are atomic and linked with Obsidian wikilinks (double square brackets); open the vault `~/notes/HEMTRAD-vault` (the `kb` folder there is a symlink to this directory) or read them as plain Markdown.

**Rules for agents** live in `CLAUDE.md` (repo root). This KB holds the *knowledge*: what the model is, how things work, what was found. The dated log of what happened is `progress.md`; the day-by-day dashboard is [[dashboard]].

## Start here
- [[project-goal]] — what we are trying to reproduce, in both phases
- [[current-status]] — where the work stands: what runs on HPG, Ian's decisions and what still waits on him, the current answer on each topic
- [[glossary]] — terms, symbols and run names (Run F, deep/medium/shallow, strike, pocket, stress library, m5fix …)

## Device
- [[device-structure]] — geometry, layers, contacts, coordinates; the FP contact box (fixed 2026-11-20, `fpBoxOld`)
- [[mesh]] — deck spacing, `meshY` refinement and its pitfalls, the library / m10 / m5fix / m2p5 / fs5 / fs2p5 meshes, convergence status on the fixed contact
- [[mobility-models]] — `field` vs `static`, and the mob* calibration levers
- [[calibration]] — the Oct 1 fit to the measured HfO2 transfer curve (rechecked with the fixed FP contact on Nov 24: rms 1.8 → 2.6%, no refit) and the 2026-10-23 rad-device baseline

## Physics model
- [[trap-model]] — `IonizedAcceptor`, trap memory, freeze/capture
- [[hot-electron-capture]] — Te from the local field, capture barrier `hotEb`
- [[insulator-traps]] — static charge in Nitride/HighK; the radIns passivation damage
- [[damage-model]] — rad-era damage laws (E⁴ stress damage, plain and field-scaled strikes), which field each uses, the fixed-contact rescaling, which runs used them
- [[energy-balance]] — ETemp PDE, optional (`eTemp 1`); the local-field model (`eTemp 0`) is standard since 2026-10-16; thermo term parked
- [[levers]] — every model/driver knob and its default
- [[model-caveats]] — what the model leaves out or gets wrong, including what was and was not rerun on the fixed FP contact, the converged-protocol and element-type caveats, and the 3D caveats (Te not converged in p, where the z profiles cut, z mesh checked at W 0.25 only, the tile's unresolved seam and single-node leak path, no Vg −2 V p bracket, touching and overlapping tiles on different z meshes)
- [[3d-plan]] — 3D slice of the gate width: FLOOXS support, phases, the brick-gradient fix, results (Nov 12-18; parked, old FP box)
- [[3d-strike-sweep]] — plan and results of the 3D strike sweep (Dec 5 on): partial-width, location, depth and multiple half-width strikes on FANGS, validation gates, cost, Ian's decisions; stages 1 and 2 read Dec 9 and 10 (Vg +1 V, rectangles, p 0.00625): a half-width strike does not fall; a fall comes back between 50 and 75% coverage (at most 0.56 dec at 95%, W 1 µm); two strikes tiling the width give one fall of more than a decade; parallel columns rejected, current spreading supported; stage 3 read Dec 12 (Vg −2 V to 1 V, decision M1): half coverage gives no fall, 95% falls at most 0.54 dec, two strikes at different y that only touch fall once, about a decade; S1-3x no fall to 4 V; S2-7b: the W 0.25 no-fall is z-converged to about 0.3% in Id (not inside the pinch; W 1 untested in z); the overlapping tile read Dec 14 (rerun 55425473_3): it falls once with v50 inside the window (0.413 V) and is nearly 5 dec down by 1 V, within a decade of full-width B there but far shallower inside the window, on 23 z planes against the touching tile's 15 (mesh confound stated, no separating run); paper wording L3 (Dec 14: damage that crosses the width at near-full strength, width-spanning or overlapping, not one track)
- [[fangs-port-spec]] — what the HEMTRAD-FANGS agent builds so FANGS runs the accepted 2D model in 3D (Dec 5): every lever with its value and source, the c3d mesh and z rule, the C1 strike entry, the FP box, the 2D-to-3D stress copy, the bias protocol, the output file contract (IdVd, z profiles; stripe currents skipped for now, Ian Dec 7), HPG-home runs, gates S0-3 / G2a / G2b / G3 and the lean-mesh FLOOXS references (54341307); its open points settled on Dec 5

## FLOOXS (the simulator, `~/flooxs`)
- [[flooxs-overview]] — what FLOOXS is, source layout
- [[flooxs-commands]] — Tcl commands the decks use
- [[flooxs-expressions]] — expression language (operators, functions, grad/ddt/dot, Fermi integrals)
- [[flooxs-solver]] — Newton loop, convergence, iteration table, damping and positivity
- [[flooxs-pdb]] — parameter database
- [[flooxs-builds]] — binaries and builds

## Numerics
- [[flooxs-gotchas]] — FLOOXS behaviours that bite
- [[munmap-crash]] — root cause of the old crash
- [[retry-bisection]] — catch + store/restore + Vd bisection
- [[run-cost]] — where 2D run time goes (Dec 5): mesh size, Milan vs Rome nodes, FillStep, failed solves at iterLimit 300, Vd range; what each is needed for; tests C1-C6 and their results (iterLimit 50 + retryDepth 3, lean mesh, adaptive stress step pass; threads, fillIters 3, updateLimit 2e-3 do not); the decided defaults; the cost of small p and the measured 3D cost (stage 1 431 CPU-h; stage 2 698 (431.0 + 13.1, plus S1-3x 151.2 and S2-7b 102.9); stage 3 362.1 (202.4 + 1.0 + the 158.7 S3-tileov rerun); 86-119 CPU-h per W 1 task to 2 V; time per iteration about planes², memory below planes^1.5 at 23 planes, and 23 z planes need more than 64 GB)
- [[te-ramp]] — the stall fix at the runaway

## Workflow and tools
- [[hpg-workflow]] — HiPerGator connection, environment, SLURM rules, storage (the ee1 `/blue` at its 1 TB quota since 2026-11-30), maintenance (Dec 15-17)
- [[sweep-pattern]] — params.txt / task dirs / checks / rsync (index of the current params files: `sweeps/README.md`; pre-fix files and one-shot templates: `archive/sweeps/README.md`)
- [[stress-library]] — saved off-state stress states: the fixed-box library and mesh states, the fsmesh states in the HPG home, the old-box library (`fpBoxOld=1` only; deleted from HPG Dec 5, copy on the workstation); save, load, resume, the `fpBox` stamp
- [[local-runs]] — running FLOOXS on the workstation
- [[git-conventions]] — what to commit, CRLF files, archiving
- [[dashboard]] — the work-log artifact and the "wrap up for the day" procedure
- [[cleanup-plan]] — code legibility clean-up plan and KB audit (2026-11-20): decisions for Ian, staged steps with acceptance tests, the list of KB conflicts (stages 1-4 done Nov 21; the deck fold, `drivers/biasRetry.tcl` and the three behaviour items verified on HPG and merged 2026-12-05 as 45b9c31)
- [[drivers]] — `drivers/radIV.tcl` (the rad model, all work since Oct 23), `drivers/seeIV.tcl` (transients); `drivers/pulsedIV.tcl` (the Sep–Oct curve tracer), `drivers/calibIdVg.tcl` …
- [[analysis-scripts]] — Python analysis and plotting: the CLI convention, `analysis/common.py`, the params generators, the fixed-contact figure scripts
- [[notebook]] — `archive/static_mobility/figures.ipynb`, the static-era paper plots
- [[trim]] — SRIM-2013 TRIM under Wine on the workstation, batch wrapper, HEMT template
- [[repo-locations]] — the three repo copies, Obsidian vault, flooxs checkouts

## Results: radiation model (since 2026-10-23, current work)
Rad-era runs submitted after the fix (2026-11-20 afternoon, commit 591715e) use the fixed FP contact ([[fp-contact-fix]]); every current result after the Nov 11 model (the A1 list of [[fpfix-rerun-list]]) was rerun on it. Results that were not rerun keep their old-box numbers: placed damage, the Ron and Vth candidates, the Nov 12-18 3D track ([[3d-plan]]), the superseded explorations and radEth1, the pulsed-IV era. The 3D strike sweep (since Dec 5) uses the fixed contact ([[fangs-port-spec]]).
- [[fp-contact-fix]] — the FP contact covered the drain half of the T-gate head (head drain edge ~0 V instead of Vg during the stress); fixed 2026-11-20; the damage-scale refit (1.5e18 at 17.66 V, 6e17 at 28 V) and the rerun results
- [[fpfix-rerun-list]] — every figure and published page that predates the FP fix, with its status: current results remade (all done), superseded models marked pre-fix, check families (calibration done, the rest not run)
- [[step-search-28v]] — stepped SiN collapse at the 28 V stress with strikes, on the fixed contact: the plain-strike staircase that survives 5 / 2.5 nm but also drops HighK, field-scaled strikes (fxFieldStrike1, the data pack), the fs5 / fs2p5 mesh check; the old-box rounds S, A-K, M (Nov 17-20) as history
- [[step-mechanism]] — why the strike curves step: each damaged pocket switches at ~0.5 V across it (barrier traps fill with hot electrons); pockets in series share the drain voltage (Nov 19; re-checked on the fixed contact Dec 3: 0.46-0.60 V)
- [[p-convergence]] — converged sweep protocol (Dec 7-8): the collapse depends on p = Vd_step/fillIters (every earlier result used p 0.025); limit tables down to p 0.00078 on triangles and rectangles (vdStep, pConv, r3dPquad, convBatch, r3dBatchQ); what converges (onsets, dense fall sizes) and what does not (dips, depths, floors, recovery); the element-type bracket, the dense-strike map, HighK with dense damage, the damage-scale scan, fs5; how to quote numbers; Ian's Dec 8 decisions A-C (dense strikes carry the SiN collapse; 3D stage 1; a converged Vg −2 V check) and their results: the damage-scale check on T and R (band-only threshold between 1e18 and 1.25e18, §8), the converged Vg −2 V check (B collapses in the 0.4-0.5 V window, HighK flat, §12), HighK m = 2 robust (§7); decisions D1 / E1 / F1 and their follow-ups convFol 54680029 / r3dFolQ 54680074, done and read Dec 8 (B's fall converged at Vg −2 V, depth 3.72-5.25 dec, T-R upper bounds at p 0.00078; band 1.25e18 falls 0.2 V after the window at Vg −2 V; HighK 1.25e18 flat; the recovery after the fall is the drain lowering a barrier over a fixed-charge pocket); Ian's G1 / H1 / I1 (band-only route closed as a collapse model, depth quoted as that bracket, recovery a stated limitation) (§11-12)
- [[rad-model]] — pre/post-irradiation model, HPD vs SiN (qualitative): the current model on the fixed contact (28 V stress; since Dec 8 the SiN collapse is carried by band 2e17 + dense strike B, which falls inside the target window at Vg −2 V; the band-only route is closed (G1), the recovery after the fall is a stated limitation (I1), and the damPeak 6e17 stress-only fit is a p 0.025 record; in 3D a half-width strike does not fall and 95% of the width falls at most 0.56 dec, so the 2D strike stands for damage that crosses the width at near-full strength, width-spanning or overlapping, inference; decision L3), the data-pack model, superseded versions and the dated history
- [[damage-region-map]] — what damage in each device region does, one to five sites (Nov 2026; placed damage, old FP box, not rerun)
- [[ron-increase]] — Ron rise after biased irradiation: candidates and simulations (Nov 2026; old FP box, not rerun)
- [[see-plan]] — single-event transient (ion strike): method as run and results (Oct 29 – Nov 25), with the fixed-contact strike maps, the field during a strike and the gate-only control
- [[rad-literature]] — literature on Vth, Ron and steps in irradiated HEMTs; nothing at our fluence (Nov 4)
- [[rad-literature-paper]] — full-text review for a candidate paper claim (Nov 24): novelty part by part, rivals (device/circuit instability first), width, passivation, bias, corrections to the two older notes
- [[rad-literature-steps]] — stepped collapse after heavy ions: what is reported, proposed mechanisms, what the model can test (Nov 17)

## Results: pulsed-IV collapse (Sep 23 – Oct 23)
All of these ran with the old FP contact box (mostly at Vg −2 V; gate-bias, vg-dependence and highk-vs-sin at other Vg) and were not rerun (check families in [[fpfix-rerun-list]]).
- [[collapse-classification]] — deep / medium / shallow / stalled / off at rest
- [[run-F]] — the reference trap set
- [[field-mobility-trap-map]] — Run F map with the calibrated mobility
- [[late-onset-search]] — pushing the onset out (rounds 1–4)
- [[position-maps]] — onset vs trap position, GIF surfaces, level/conc sets
- [[gate-bias]] — Vg −1 / 0 V: current-driven collapse
- [[field-driven-trapping]] — candidate mechanisms, proposed tests
- [[vg-dependence]] — measured onset later at higher Vg; EB vs field-driven / virtual-gate worktrees (Oct 15); the converged fixed-contact model still falls earlier at higher Vg (Dec 8: B at Vg +1 vs −2 V)
- [[trap-sensitivity]] — one-at-a-time sweep of every trap lever (Oct 17)
- [[highk-vs-sin]] — with the same hand-placed traps both decks collapse at the same onset (passivation changes only the recovery); the rad model's deck difference comes from where the stress field places damage, which holds on the fixed FP contact ([[rad-model]], [[fp-contact-fix]])

## Results: earlier and side work
- [[fp-slide]] — field plate slid from source to drain on the unirradiated device at Vg −10 / Vd 28 V, grounded against floating (Dec 14): a grounded plate lowers the peak most at y0 0.9 µm (−35%); a floating plate floats up toward the drain potential and helps only at the head edge; grounded plates at y0 ≥ 1.5 have no solution past Vd ≈ 13 V; in the SiN the drain-side peak stays at the head edge and the plate changes it by at most about 11% (total field)
- [[static-era-lessons]] — what the constant-mobility era (Sep 23 – Oct 1) taught
- [[critical-strike]] — strike probability at 1e7 ions/cm² (Sep 28)
- [[flooxs-pyplot-regression]] — GaN regression baselines run on HPG for the solver work (Oct 8)
