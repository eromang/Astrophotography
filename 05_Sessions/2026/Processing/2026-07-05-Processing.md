---
title: "2026-07-05 — NGC 7000 Reprocess (L-Pro, RGB-Workflow)"
type: processing-session
date: 2026-07-05
software: "PixInsight"
targets_processed:
  - "[[NGC7000-North-America]]"
tags:
  - session/processing
  - processing/pixinsight
---

# 2026-07-05 — Processing Session

Full reprocess of [[NGC7000-North-America]] (L-Pro broadband) via the new `/process-object`
assistant, following [[RGB-Workflow]]. **Complete** (finished 2026-07-06) — every step verified
end-to-end with the offline tools. Final image: `02_Targets/Nebulae/images/NGC7000-2026-07-06.jpg`.
Working folder `/Users/ericromang/Desktop/Astro/NGC7000/` (scratch — archive to T7, then delete).

![[NGC7000-2026-07-06.jpg]]

## Objects Processed

### NGC 7000 — North America Nebula

- **Lights:** **143** accepted (culled from **173 unique**; the T7 SFS archive held 494 files — reprocessing duplicates deduped by exposure timestamp)
- **Exposure:** 300 s × 143 = 42 900 s (**≈ 11.9 h**)
- **Filter:** Optolong [[Optolong-LPro]]
- **Gain:** 100
- **Temperature:** −10 °C (−9.8/−9.9 °C nights only; the two ≈−20 °C nights were **excluded** — no temp-matched master dark)
- **Workflow:** [[RGB-Workflow]] (broadband L-Pro; no sub-workflow — not HDR, no FQuad data). ⚠️ The emission-nebula auto-rule suggested QuadBand, but the data is L-Pro → RGB-Workflow.

#### Frame culling stats ([[Frame-Culling]] / `cull.py`)

| Metric | Value |
|--------|-------|
| FWHM (median) | 2.35 px (p90 2.72) |
| Eccentricity (median) | 0.65 (p90 0.72) |
| Median stars | 50 |
| Kept / measured | **143 / 173** |
| Rejects | 30 (ecc 28, low-star 4) — all eccentricity-driven (RedCat corners; `--max-ecc 0.70`) |

#### Workflow Applied

1. **`/process-object`** — resolved workflow, deduped lights (494 → 173 unique), culled → **143**, matched + copied 4 masters, generated `WBPP-Setup.md`.
2. **WBPP** drizzle 2× — Calibration/Debayer/Register/Integrate/DrizzleIntegrate all **143/143, 0 failed**; registration matching-error median 0.15–0.22 px; **all 4 masters plate-solved** (drizzle at 1.88 µm).
3. **GraXpert 0.9** (Subtraction) — gradient removal. `gradient_check --model` **imprint_corr −0.14** (well under 0.30) → no nebula in the model, no over-subtraction. Sweep 0.3–0.9 all equivalent (LN had already flattened the field). Automated via [[GraXpert-Auto]] / `graxpert.py`.
4. **BXT Correct-Only** — corner **ecc 0.71 → 0.26**, uniform across all 4 corners (field curvature, **not** tilt). PSF Diameter measured **2.82** on this output.
5. **ImageSolver re-solve** — 🔴 GraXpert strips the astrometric solution; re-solved at **1.88 µm** (drizzle) before SPCC.
6. **FindBackground → SPCC** — chroma-neutral true-sky ROI ([[Find-Background]]); SPCC on **9076 stars**, tight fits (σ R/G 0.14, B/G 0.10), background R=G=B.
7. **BXT Sharpen** (PSF 2.82, Sharpen Stars 0.15, Adjust Halos −0.10) — FWHM ≈ **2.6 px**, round, uniform.
8. **StarXTerminator** (subtraction, Large Overlap) — clean removal (0 % negatives, `starless + stars = original` exactly); non-stellar objects/dust correctly preserved → `stars.xisf` + `starless.xisf`.
9. **NoiseXTerminator** on starless (2.3.4/AI3; HF Int 0.80 · HF Col 0.95 · LF Int 0.55 · LF Col 1.00 · Scale 2.0 · Iter 1, both separations ON) — intensity **−76 %**, colour **−95 %**, dust/filaments preserved (−3 to −6 %). Settings from [[NXT-Advisor]].
10. **Bill's Stretch (Linked) V6** — Stretch 0.15 · Clip 3.0 · Curve 1.00. No shadow/highlight clipping (min 0.022, max 0.74); **red Hα preserved** (nebula R/G 1.35); linked → SPCC colour intact.
11. **SCNR** green removal — Average Neutral · Green · **Amount 0.3** (1.0 desaturated the nebula to brown). Result: neutral sky, nebula R/G **1.30**.

12. **LHE** (masked RangeSelection) — Kernel 64, Contrast Limit ~2, Amount ~0.4. Masking mattered: structure +5%, background noise **+0%** (unmasked was +12–16%).
13. **CurvesTransformation** — soft contrast + saturation (nebula R/G 1.30 → 1.38).
14. **Colour neutralisation** — the linked stretch + saturation left a uniform **blue-teal** background (B/R 1.27). SCNR couldn't fix it (green-only); BN over-subtracted/darkened on stretched data. Neutralised deterministically with a **PixelMath offset subtraction** (`G−0.017, B−0.033`) → corners B/R & R/G = 1.00, no darkening, nebula red intact (R/G 1.54).
15. **Final NXT** (2.3.4/AI3, now intensity-dominant: HF Int 0.85 / HF Col 0.90 / LF Int 0.55 / Scale 2 / Iter 2) — noise −24/−28%, structure preserved.
16. **Star stretch** — **SetiAstro Star Stretch** on the linear `stars.xisf` (colour-preserving; plain ArcsinhStretch needed factor ~800 + BP 0.0003). Median star saturation ~10%, cores clip <0.1%.
17. **Screen-blend recombine** — `~(~starless * ~stars)` → `recombined.xisf`. Stars sit naturally, no dark halos, nebula intact.
18. **Export** — `NGC7000-2026-07-06.jpg` (6390×10487); vault copy in `02_Targets/Nebulae/images/`.

#### Result Notes

- Linear phase **verified at every step** with offline tools (`cull`, `gradient_check`, `graxpert`, `psf_image`/region measurement, `star_halos`, `nxt_advisor`, `find_background`).
- Production input = `masterLight_..._RGB_drizzle_2x_autocrop.xisf`.
- Deeper than the 2026-04 pass in QA rigour; integration 11.9 h (deduped) vs the earlier 16.4 h Results10 — fewer unique frames survived dedup + −10 °C-only selection.

---

## Calibration Frames Used

| Type | Exposure | Master |
|------|----------|--------|
| Bias | 0.0 ms | `masterBias_BIN-1_6248x4176_BIAS-0.0ms.xisf` (gain 100) → lights |
| Dark | 300 s | `masterDark_BIN-1_6248x4176_EXPOSURE-300.00s.xisf` (−10 °C) → lights |
| Dark Flat | 10 ms | `masterDarkFlat_BIN-1_6248x4176_EXPOSURE-0.01s.xisf` → flats |
| Flat | 10 ms | `masterFlat_BIN-1_6248x4176_FILTER-LPro_CFA_FLAT-10ms.xisf` (L-Pro) → lights |

All from T7 `Templates/Masters/` — see [[Master-Library]].

---

## Notes

**Lessons captured (this session → workflows/tools):**
- 🔴 **GraXpert strips the astrometric solution** — re-run ImageSolver before SPCC/SPFC/MGC (drizzle re-solve = 1.88 µm). MGC preserves it. → [[RGB-Workflow]] 2.3/2.6, [[QuadBand-OSC-Workflow]] 2.2/2.4.
- 🔴 **Green cast after a linked stretch → SCNR** (Average Neutral · Green · **0.3–0.5, not 1.0** — full strength browns the Hα), not BackgroundNeutralization. → RGB 3.2 / QuadBand 4.3.
- **Stretch LINKED after SPCC** to preserve colour; unlinked undoes it. Bill's Stretch (Linked) V6 added as a documented option (Stretch↓ when denoised, Clip↑ to protect wings).
- 🔴 **Blue/red cast on stretched data → PixelMath offset subtraction, not BN.** BN over-subtracts/darkens + overshoots on stretched frame-fillers (darkened 0.14→0.07, flipped blue→warm). Subtract measured `G−R`, `B−R` in PixelMath instead. → RGB 3.2 / QuadBand 4.3.
- 🔴 **Apply a process to the IMAGE, not a preview** (drag the ◺ onto it) — cost the most time today (a run of ops that "did nothing"). Session-Context lesson #10.
- 🔴 **Reset the STF before any permanent stretch** — previews combine with the STF, so a leftover STF made the ArcsinhStretch too weak (stars invisible in the recombine). → RGB 3.1/4.2.
- **LHE: mask the background even on frame-fillers** — unmasked amplified background noise +12–16% for +7% structure; masked = +0% noise. → LHE-Reference.
- **Stars → ArcsinhStretch / SetiAstro Star Stretch, not Bill's** (Bill's whitens cores; its background-target unfits a near-black star image). SetiAstro Star Stretch (colour-preserving, auto black point) is the easiest. → RGB 4.2.
- **T7 data hygiene:** the SFS archive had 494 files / **173 unique** (multiple reprocess rounds) — always dedup by exposure timestamp before culling.

**Tool deliverables this session** (all committed): `/process-object` command + `cull.py` ([[Frame-Culling]]); `graxpert.py` headless + QA gate ([[GraXpert-Auto]]); `find_background` hardened three ways (avoid dark nebula, stars, and colour/nebulosity — chroma-neutral sky) + `.png`-extension fix; `nxt_advisor.py` output relabelled to the exact NXT 2.3.4/AI3 UI fields; `WBPP_SETUP_TEMPLATE.md`; workflow updates above.
