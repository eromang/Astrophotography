---
title: "LocalHistogramEqualization (LHE) Reference"
type: processing-workflow
workflow_tier: reference
software: "PixInsight"
tags:
  - processing/pixinsight
---

# LocalHistogramEqualization (LHE) — Settings Reference

Enhances local contrast to bring out structures in nebulae and galaxies. Apply after stretching, CurvesTransformation, and noise reduction (Phase 4).

> **Warning:** LHE is very easy to overdo. Subtle is better. Less is more.

---

## Settings

| Setting | Default | Range | Description |
|---------|---------|-------|-------------|
| **Kernel Radius** | 64 | 8–512 | Size of structures to enhance. Lower = smaller structures (star-level detail). Higher = larger structures (nebula clouds, spiral arms) |
| **Contrast Limit** | 2.0 | 1.0–64 | How much contrast to add. **Ultra sensitive** — values 1.2–3.0 are the useful range. Higher = more noise |
| **Amount** | 1.000 | 0.0–1.0 | Blend between original (0) and processed (1) image. **Always reduce from 1.0** |
| Histogram Resolution | 8-bit (256) | — | Leave at default (PixInsight recommendation) |
| Circular Kernel | checked | — | Leave at default (PixInsight recommendation) |

---

## Kernel Radius Guidelines

| Radius | Structure size | Use case |
|--------|---------------|----------|
| 20–50 | Small | Fine filaments, small dark lanes, galaxy dust lanes |
| 64–100 | Medium | Medium nebula structures, individual knots |
| 100–180 | Large | Large nebula clouds, spiral arms, major dark regions |
| 200–360 | Very large | Whole nebula structures, galaxy cores |

> **Rule of thumb:** Below 100 = small structures, above 100 = large structures.

---

## Two-Pass Approach (Recommended)

Apply LHE **twice** — once for large structures, once for small structures.

### Pass 1 — Large Structures

| Setting | Value |
|---------|-------|
| Kernel Radius | **100–180** (adjust to match your target's major structures) |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

### Pass 2 — Small Structures

| Setting | Value |
|---------|-------|
| Kernel Radius | **20–80** (adjust to match fine detail) |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

> Use a **preview** on a detail-rich area for Pass 2 — small structure changes are hard to see at full image scale.

---

## Tuning Procedure

1. **Set Amount to 1.0** initially — this exaggerates the effect so you can clearly see what's being enhanced
2. **Adjust Kernel Radius** — find the right structure size. Toggle preview on/off to compare
3. **Set Contrast Limit** — start at 2.0. Go lower (1.3–1.5) for subtle enhancement, higher (2.5–3.0) for more aggressive (more noise risk)
4. **Reduce Amount** — dial back to 0.3–0.5 until the effect is subtle but visible
5. Toggle preview on/off for final check
6. Apply

---

## Verifying in the preview

Judge LHE **by eye on real-time previews** — the metric is "did structure pop without the image looking processed."

1. **Open two previews:** one on a **structure-rich** area (dust lanes, the bright wall/rim) and one on a **faint / background** area. LHE can look great on one and wreck the other — check both.
2. **Enable Real-Time Preview** and **toggle it on/off (A/B)** to compare against the original.
3. **Good** ✅ — local contrast lifts: dust lanes deepen, filaments gain definition, the wall gets 3-D — and it still looks **natural** (you can't obviously tell LHE was applied).
4. **Back off if you see** ❌:
   - **Dark halos / rings** around bright edges (e.g. the Cygnus Wall rim) → Contrast Limit or Amount too high.
   - **Blotchy / mottled / noisier background** → mask the dark regions, or lower Amount (this is the #1 failure).
   - **HDR / "crunchy" over-cooked** look → Amount too high — dial it down.
   - **Desaturation** in the boosted areas → normal; fix with a saturation curve afterwards (see Post-LHE).
5. **Rule:** if you can *obviously see* that LHE was applied, it's too strong. When in doubt, **less Amount**. Confirm the faint wings gained *structure*, not *noise*.

---

## Masking (RangeSelection) — do this even on frame-filling targets

**Mask the background — it is NOT optional**, even on a frame-filler like NGC 7000. An unmasked LHE amplifies the faint-background noise about as much as it enhances structure. Measured on the NGC 7000 starless (2026-07-06):

| | structure (Cygnus Wall) | background noise |
|---|---|---|
| **unmasked** | +7 % | **+12–16 %** ❌ |
| **masked** | +5 % | **+0 %** ✅ |

The mask froze the background completely for near-identical structure gain — always worth the few minutes.

### 1. Work from the pre-LHE image
Undo the LHE (Ctrl/Cmd+Z or roll back ProcessHistory) or reopen the pre-LHE file — the mask goes on the **un-LHE'd** image.

### 2. Build the RangeSelection mask
1. **Process → MaskGeneration → RangeSelection**; enable its **real-time preview** (white = will be affected by LHE, black = protected).
2. **Lower Limit** — the key slider: raise it until the **dark/empty background goes black** while the **nebula + dust stays white**. On a stretched image whose background sits ~0.14, start Lower Limit ≈ **0.15–0.20** and tune.
3. **Upper Limit** 1.0; **Smoothness / Fuzziness** **0.1–0.2** for soft edges (no hard transition line).
4. **Execute** → grayscale mask. Sanity-check: nebula solidly white, background solidly black, a soft transition band between (≈10 % of pixels is healthy).

### 3. Apply + check polarity
5. Make the pre-LHE image active; drag the mask's tab onto its **left edge** (or **Image → Masks → Select Mask**).
6. 🔴 **Red overlay = PROTECTED.** You want **red on the dark background**, nebula clear. If reversed (red on the nebula), **Image → Masks → Invert Mask**.

### 4. Run LHE, then remove the mask
7. Apply **LHE** (Kernel 64, Contrast Limit 1.7–2.0, **Amount ~0.4**) — it now only touches the nebula.
8. **Image → Masks → Remove Mask**, then save.

> **Tip:** a tight mask also protects the dark **dust lanes inside** the nebula (they stay black), so their edges won't sharpen. If you want them enhanced too, lower the Lower Limit until those mid-tone lanes become grey (partially exposed).

> **Simpler alternative:** duplicate the image, apply a gentle STF→HistogramTransformation stretch to the copy, and use that as a **luminance mask** (bright nebula = white). Same effect, no RangeSelection tuning.

---

## Target-Specific Settings

### Emission Nebulae (NGC 7000, M42, Rosette)

**Pass 1 — Large nebula structures:**

| Setting | Value |
|---------|-------|
| Kernel Radius | **120–160** |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

**Pass 2 — Fine filaments and dark lane edges:**

| Setting | Value |
|---------|-------|
| Kernel Radius | **40–80** |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

### Galaxies (M31, M51, NGC 5746)

**Pass 1 — Spiral arms, major structures:**

| Setting | Value |
|---------|-------|
| Kernel Radius | **140–256** |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

**Pass 2 — Dust lanes, fine spiral detail:**

| Setting | Value |
|---------|-------|
| Kernel Radius | **40–80** |
| Contrast Limit | **1.5–2.0** |
| Amount | **0.3–0.5** |

---

## Common Mistakes

| Mistake | Symptom | Fix |
|---------|---------|-----|
| Amount too high (1.0) | Over-processed, crunchy, HDR look | Reduce to 0.3–0.5 |
| Contrast Limit too high | Excessive noise, harsh transitions | Reduce to 1.3–1.5 |
| Kernel Radius too small | Star halos, noise amplification | Increase radius |
| No mask on background | Blotchy, noisy background | Apply RangeSelection mask |
| Too many passes | Cumulative over-processing | Limit to 2 passes max |
| Saturation loss | Desaturated areas after LHE | Apply slight saturation boost with CurvesTransformation after |

---

## Post-LHE

After applying LHE, you may notice slight desaturation. A small saturation bump with [[CurvesTransformation-Reference|CurvesTransformation]] (S channel) can compensate.

---

## Resources

- [LHE Process Tutorial — PixInsight A-Z](https://www.youtube.com/watch?v=UeofpRmsAxc) — Detailed walkthrough with mask creation
- [LHE Subtle to Stunning — Hidden Light Photography](https://www.youtube.com/watch?v=wkmOPOxCEos) — Multi-size approach (20, 80, 256)
- [LHE for Nebulae and Galaxies — Ancient Photons](https://www.youtube.com/watch?v=hTW3KM8hccw) — Two-pass technique with examples
- Clippings: `04_Processing/Clippings/`
