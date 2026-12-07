---
title: Device structure
tags: [device]
source: model/rfdevice.tcl, model/rfdevice_SiN.tcl, model/rfdevice3d.tcl; progress.md 2026-11-20 to 2026-12-05
date: 2026-12-07
---
# Device structure (`model/rfdevice.tcl`)

2D cross-section; **x = depth** (µm, 0 = AlGaN top, increasing into the device, negative in the passivation), **y = lateral** (µm, 0 = gate centre, source at −y, drain at +y). FLOOXS lengths are internally cm (so `peak` locations print in cm).

| Feature | Value (from the deck's `line` and `region` commands) |
|---|---|
| Gate length | 0.25 µm, y = −0.125 … 0.125 (drain edge 0.125) |
| Gate stem | Metal, x −0.05 … −0.005, y −0.125 … 0.125; 5 nm of nitride under it (x −0.005 … 0) |
| T-gate head | Metal, x −0.20 … −0.05 (150 nm), y −0.325 … 0.485 (`SourceT` 0.2, `DrainT` 0.36 beyond the foot) |
| Field plate (FP) | Metal, x −0.57 … −0.30 (**0.27 µm thick**), y 0.285 … 0.725 (`FP_Offset` 0.16 from the gate drain edge, length 0.44). It sits 100 nm above the head top. `FP_Thick` 0.42 only places the FP top line (−(SiN_Thick + HPD_Thick + FP_Thick) = −0.57) and the top of the FP contact box; it is not the FP thickness |
| Source / drain | doping edges y = −1.125 (Lgs 1 µm) and 3.285 (Lgd 3.16 µm); the S and D contacts are on the AlGaN at the device ends, y −1.25 and 3.41 (`SD_Ext` 0.125 beyond the doping edges), which are also the mesh edges |
| AlGaN barrier | 15 nm (x 0 … 0.015), Al fraction 0.22, doping 1e12 |
| 2DEG | x ≈ 0.015 (AlGaN/GaN interface; `polCharge` 7e12 cm⁻² by default, 1e13 in the rad baseline, [[calibration]]) |
| GaN buffer | x 0.015 … 7.5 µm, acceptor doping −8e16 |
| Contacts | S, D (ohmic, AlGaN side), B (GaN bottom), G (on the gate stem, Schottky-like, barrier `phiB`), FP |
| Gate width (for per-device numbers) | 200 µm |

**Passivation (HighK deck).** Every layer is full width except where metal cuts it:
- SiN (Nitride, εr 6.3): 50 nm, x −0.05 … 0, on the AlGaN everywhere except the gate stem.
- HighK (εr 35): x −0.30 … −0.20 over the whole width (100 nm, `HPD_Thick`), plus x −0.20 … −0.05 on both sides of the T-gate head. So the HighK is **250 nm thick beside the head** (x −0.30 … −0.05) and **100 nm over the head top**. Between the head's drain edge and the FP's drain edge (y 0.485 … 0.725), the FP sits on 250 nm of HighK over the 50 nm SiN.
- Above x −0.30 only the FP metal is meshed. No region covers the rest of that layer, or anything above x −0.57.
- The calibration device is described as 100 nm HfO2 (`data/RF_100nmHfOx_IdVgs_Example1.xlsx`, [[calibration]]), while the deck has 250 nm of HighK beside the head. Whether that matters is an open modelling question for Ian (survey finding MOD-11, [[cleanup-plan]]).

**SiN deck.** The SiN deck is the same structure with the three HighK regions (the 100 nm layer over the head and the two layers beside it) made of Nitride ([[highk-vs-sin]]); mesh lines and geometry are identical. `rfdevice.tcl` builds those three regions from the deck lever `passMat` (`HighK`, the default, or `Nitride`; [[levers]]), and `model/rfdevice_SiN.tcl` is a thin wrapper that sets `passMat Nitride` and sources `rfdevice.tcl` from its own folder (clean-up stage 3d, merged 45b9c31 on 2026-12-05; until then it was a full copy of `rfdevice.tcl` with those three region lines changed). Select it with `deviceDeck=rfdevice_SiN.tcl`, and keep `rfdevice.tcl` next to it in any copied task folder. The fold changed no output: the mesh and the pre-irradiation curves of both decks are byte-identical, and the HPG verification runs on both decks matched main byte for byte ([[cleanup-plan]]).

**FP contact (fixed 2026-11-20).** Before 2026-11-20 the FP contact box was x −0.571 … −0.150, y 0.284 … 0.886. It reached past the FP metal into the T-gate head, so the head's top surface and the top of its drain wall were FP contact nodes. During the 28 V stress (Vg −10 V, FP 0 V) the head's drain corner sat at about −0.5 to −0.6 V instead of the gate potential. The box now matches the FP metal; the deck lever `fpBoxOld 1` rebuilds the old box, only to reproduce pre-fix runs. Every stress state saved before the fix carries the old box and loads only with `fpBoxOld 1`. Every current 2D result after the Nov 11 model was rerun on the fixed box (the A1 list of [[fpfix-rerun-list]]), the 28 V studies from the fixed-box stress library ([[fp-contact-fix]], [[stress-library]]). Not rerun: the old 3D runs (rad3d*; the 3D strike sweep of Dec 2026 uses the fixed box, [[3d-strike-sweep]]), the superseded explorations (A2), rad28strike, round E's 30 V rows and radEth1. Without a stress the change is small: the rad-device pre-irradiation curves moved by at most 1.2%, and the HfO2 calibration curve (Vd 10 V) is 2-5% lower between Vg −2.5 and −1.75 V (rms 1.8 → 2.6%, no refit) ([[calibration]]).

- Source/drain have Gaussian contact doping (1e19 peak, ~0.03 µm depth) so they are ohmic.
- Barrier height `phiB` sets Vth rigidly ([[calibration]], `model/Metal.tcl`).
- Metal is modelled with RelEps 1e12 (`model/Metal.tcl`), so a metal body held at two fixed potentials carries a smooth potential gradient. That is how the FP contact bug showed up.
- Contact-safe trap positions are ≥0.7 µm from the contact doping edges (y −0.425 … 2.585).
- `model/rfdevice3d.tcl` is the 3D slice version of the same deck, with the same `passMat` lever and values, the same coordinate table and the same contact proc `HEMT_ContactBias` (which radIV calls again after loading a saved state); its header says what to keep in sync with `rfdevice.tcl` ([[3d-plan]]).

Mesh/structure plot (PLplot, y −1.25…1.5 µm, depth to 1 µm): `figures/device_mesh.png`.

Related: [[mesh]], [[levers]].
