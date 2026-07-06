---
title: "2026-07-06 — M13 Reprocess + GlobularCluster-Workflow Validation (L-Pro)"
type: processing-session
date: 2026-07-06
software: "PixInsight"
targets_processed:
  - "[[M13-Hercules]]"
tags:
  - session/processing
  - processing/pixinsight
---

# 2026-07-06 — Processing Session

Full reprocess of [[M13-Hercules]] (L-Pro broadband) via `/process-object`, and the **first
end-to-end validation** of the previously-unproven [[GlobularCluster-Workflow]]. **Complete** — every
step verified with the offline QA tools. Final image: `02_Targets/Clusters/images/M13-2026-07-06.jpg`.
Working folder `/Users/ericromang/Desktop/Astro/M13/` (scratch — archive to T7, then delete).

![[M13-2026-07-06.jpg]]

## Objects Processed

### M13 — Hercules Globular Cluster

- **Lights:** **21** accepted (culled from 25; single night **2024-06-25**)
- **Exposure:** 300 s × 21 = 6300 s (**1 h 45 m**)
- **Filter:** Optolong [[Optolong-LPro]] · **Gain** 100 · **Temp** −10 °C (−9.8/−9.9/−10.0, exact-match dark)
- **Workflow:** [[GlobularCluster-Workflow]] — `object_type: cluster` was **overridden to globular** (`--globular`)
- **Purpose:** validate the GlobularCluster-Workflow (its parameters were cited starting points, not proven)

#### Frame culling ([[Frame-Culling]] / `cull.py`)

| Metric | Value |
|--------|-------|
| FWHM (median) | 2.54 px |
| Eccentricity (median) | ~0.67 (RedCat corners) |
| Kept / measured | **21 / 25** |
| Rejects | 3 auto (`--max-ecc 0.75`: 2 FWHM+ecc, 1 ecc) + 1 manual (dawn frame `_0015`, bg 18437 ADU / 10× median) |

> 0.70 default cut 12/25 (all ecc); relaxed to **0.75** to preserve depth on a small single-night set.

#### Workflow applied (as executed, all verified)

1. **`/process-object`** — resolved workflow, copied 21 lights + 4 masters (same set as NGC7000: 300 s dark −10 °C, L-Pro flat, bias, 10 ms dark-flat), generated `WBPP-Setup.md`. Filter already stamped `LPro` (T7 audit).
2. **WBPP** drizzle 2× — **21/21 registered** (WCS inherited from pre-solved subs); **19 integrated** (PSF weighting auto-dropped the 2 highest-background frames — the safety we kept them in for). Local Normalization ran despite the sheet saying off (harmless single-night). Master `12134×7938`, 1.55″/px, solved.
3. **GraXpert `--sweep` 0.5/0.7/0.9 → winner 0.9** (Subtraction). rel_spread **0.051 → 0.0027** (20× flatter), `imprint_corr` **+0.003** — took nothing real (nebulosity-free globular = GraXpert's safe case). ⚠️ Stripped the WCS. Automated via [[GraXpert-Auto]].
4. **BXT Correct-Only** (PSF auto) — corner **ecc 0.50 → 0.33**, FWHM uniform ~1.9 px. Center ecc 0.50 is a crowded-core fit artifact (7 blended stars), not real.
5. **ImageSolver re-solve** at **1.88 µm** (drizzle) — GraXpert had stripped the solution; re-centered on M13 core (16:41:42 +36:27:48).
6. **FindBackground → SPCC** — chroma-neutral corner ROI (excluded cluster+halo; TL corner `175,79,200×200`, chroma 2.6e-5). SPCC: **G2V** white ref, Gaia DR3/SP, Sony IMX571 QE, L-Pro filters, **222 sources**. Fits R/G slope 1.406 σ0.275, B/G 1.077 σ0.314 (higher σ than NGC7000 — crowded-field photometry noise, expected). Background verified **R=G=B** (chroma 5.4e-6).
7. **BXT Sharpen** (PSF 1.93, **Sharpen Stars 0.10, Adjust Star Halos 0.00**) — FWHM **1.93 → 1.59 px**, halos −32%. 🔴 **Adjust Halos −0.10 first produced red rings on the orange giants** — see finding below.
8. **StarXTerminator** (Generate Star Image ✓, **Unscreen ✓**, Large Overlap ✓) — screen split verified: `~(~starless*~stars) = original` (residual 2.4e-8), 0 negatives, resolved stars fully removed from starless. **~88% of the core glow stayed in `starless`** (unresolved cluster light — the globular signature). → `stars.xisf` + `starless.xisf`.
9. **NXT on `starless`** (2.3.4/AI3; HF Int 0.80 / HF Col 0.93 / LF Int 0.55 / LF Col 1.00 / Scale 2 / Iter 1, both separations ON) — sky noise **−80%**, core glow preserved (−0.5%).
10. **Bill's Stretch (Linked) V6 on `starless`** — **Stretch 0.10 · Clip 3.0 · Curve 1.00**. Background median landed **0.101** (target 0.08–0.12), core glow 0.010→0.336 (not clipped, max 0.74). Faint background galaxies preserved.
11. **SetiAstro Star Stretch on `stars`** — colour-preserving, auto black point. Only **0.007%** clipped (brightest cores), M13 core stayed **resolved** (median 0.425), star colours held (orange giant R/B 1.24, blue star B/R 1.46).
12. **Screen recombine** — `~(~starless * ~stars)` → neutral background (R=G=B=0.1015, **zero green excess** → no SCNR), core resolved (0.017% clip).
13. **Final gentle NXT** on the recombine (HF Int 0.50 / HF Col 0.60 / LF Int 0.50 / LF Col 0.80 / Scale 4 / **Iter 1**) — background grain **−44%**, **zero star loss** (410→411 detected, faint-star fraction unchanged).
14. **Export** — `M13-2026-07-06.jpg`; vault copy in `02_Targets/Clusters/images/`.

#### Result notes

- Deep-QA validation run — every linear step measured offline (`cull`, `gradient_check`, `graxpert`, `psf_image` + region ecc, `star_halos`, `find_background`, `nxt_advisor`).
- Only 21 frames / 1.75 h, single night — this was a **workflow-validation** run, not a definitive M13 master. A future 4–6 h L-Pro reshoot (see target note) would go far deeper.

---

## Calibration Frames Used

| Type | Exposure | Master |
|------|----------|--------|
| Bias | 0.0 ms | `masterBias_BIN-1_6248x4176_BIAS-0.0ms.xisf` (gain 100) |
| Dark | 300 s | `masterDark_BIN-1_6248x4176_EXPOSURE-300.00s.xisf` (−10 °C, **exact match**) |
| Dark Flat | 10 ms | `masterDarkFlat_BIN-1_6248x4176_EXPOSURE-0.01s.xisf` |
| Flat | 10 ms | `masterFlat_BIN-1_6248x4176_FILTER-LPro_CFA_FLAT-10ms.xisf` (L-Pro) |

All from T7 `Templates/Masters/` — see [[Master-Library]].

---

## Notes

**GlobularCluster-Workflow findings (this run → workflow backfilled):**
- 🔴 **BXT Adjust Star Halos must be ≥ 0 on fields with bright red/orange giants** — the workflow's cited −0.10/−0.15 produced **red rings** around the orange giants (negative halo-adjust darkens the halo unevenly across channels, leaving a red rim on genuinely-red stars). At **0.00**, halos still dropped 32% on their own (PSF correction + Sharpen Stars 0.10). → GlobularCluster-Workflow Phase 2.
- **`star_halos.py` is colour-blind** — it scores halo *brightness* and suggested −0.10; it can't see that the haloed stars are red giants. Cross-check star colour before accepting a negative Adjust-Halos suggestion. → [[Star-Halos]] caveat.
- **SXT (Unscreen) leaves ~88% of the core glow in `starless`** on a globular — it only removes *resolved* point sources; the unresolved dense core is real diffuse light and belongs in starless. So `starless` is **not** empty — denoise it (it's noise-dominated) and stretch it gently. → Phase 5.1.
- **Split-stretch beat the proposed GHS/HDRMT core-glow machinery for a modest set** — with 21 frames and an **unclipped** core (max ~36.6k ADU at 300 s), SetiAstro Star Stretch held the core below clip (0.017%) with **no HDRMultiscaleTransform needed**. Bill's Stretch (Linked) 0.10/Clip 3.0 on starless landed bg at 0.10 without black-clipping the faint galaxies. HDRMT (Phase 4.2) stays reserved for clipped/very-bright cores. → Phase 4.
- **SPCC scatter is higher on a globular** (σ 0.27–0.31 vs NGC7000's 0.10–0.14) — crowded-core photometry adds flux noise; the fit is still valid (222 sources, clear linear trend). Not a concern.

**Tool fix (this session):** `graxpert.py --sweep` was truncating the output filename at the first `.` (`EXPOSURE-300.00s` → `EXPOSURE-300`) and collapsing every smoothing value onto one path (winner survived only because it ran last). Root cause: `os.path.splitext()` on a name with no real extension chopped inside the dotted stem. **Fixed** — extracted a pure `output_base()` helper that strips only recognised image extensions (`_strip_img_ext`), so sweep names are distinct (`_GraXpert_s05/s07/s09`) and dotted stems survive. Regression tests added (`test_strip_img_ext_preserves_dotted_stem`, `test_sweep_output_names_unique`); **12/12 pass**.
