---
title: "Frame-Culling — light-frame quality culler (SubFrameSelector-equivalent)"
type: processing-workflow
workflow_tier: check
software: "PixInsight"
tags:
  - processing/pixinsight
---

# Frame-Culling

Offline, **directory-level** light-frame culler — the batch tool the single-image scripts lacked. It walks a folder of subs, measures each frame's PSF quality, ranks them by a composite weight, and auto-flags statistical outliers so that **only the frames worth stacking reach WBPP**. It is the objective front-gate for every workflow ([[RGB-Workflow]], [[QuadBand-OSC-Workflow]], [[OpenCluster-Workflow]], [[GlobularCluster-Workflow]]).

Run by `scripts/cull.py` (pure numpy/scipy; reuses `psf_image.py::measure()` for the per-frame metrics and `frame_info.py::iter_files()` for enumeration, parallelised across cores like `moving_object.py`). It is the automation behind [[process-object]] Step 6.

> The measurements mirror PixInsight's **SubFrameSelector** (FWHM, eccentricity, star count) but run offline before WBPP, so a night is culled to its keepers without opening PixInsight.

---

## What it measures (per frame)

| Metric | What it tells you | Better |
|---|---|---|
| **fwhm** (px) | median PSF full-width — focus + seeing + guiding | **low** |
| **fwhmx / fwhmy** | per-axis FWHM — a big split flags trailing / wind / poor guiding | balanced |
| **ecc** | median star eccentricity — elongation from tracking or tilt | **low** |
| **stars** | usable star fits at the detection threshold — a **transparency / depth** proxy | **high** |
| **bg** | sky background median — rises with clouds, moon, light pollution | low (relative) |
| **sigma** | robust background noise (MAD) | low |
| **weight** | composite 0–100: `0.5·FWHM↓ + 0.3·stars↑ + 0.2·ecc↓`, normalised across the night | **high** |

Feed it the **raw calibrated-or-uncalibrated linear subs** (`.fit`/`.xisf`). OSC single-channel frames are measured on the **green channel** (`extract_green`) automatically — no debayer needed.

---

## Reject reasons

Thresholds are **relative to the night** (median + N×MAD), so a good night isn't over-culled and a bad night is:

| Reason | Rule | Flag |
|---|---|---|
| `fwhm` | FWHM > median + `--max-fwhm-sigma`×MAD (default **2.0**) | soft/defocused/bad-seeing frame |
| `ecc` | eccentricity > `--max-ecc` (default **0.70**, tuned for RedCat OSC corners) | trailing / tilt |
| `stars` | usable stars < `--min-stars` (default **50**) | clouds / haze / low transparency |
| `bg` | background > median + `--max-bg-sigma`×MAD (**off** by default) | moon / cloud glow |
| `unmeasurable` | no usable star fit (cloud, trail, gross defocus) | always rejected |
| `unreadable` | header/pixel read failed (e.g. **compressed XISF**) | always rejected |

---

## Usage

```bash
# dry-run: ranked table + CSV, nothing moved (default)
python3 scripts/cull.py /Users/ericromang/Desktop/Astro/<OBJECT>/Lights

# apply: MOVE rejects to <OBJECT>/Rejected/ (never deletes)
python3 scripts/cull.py .../Lights --apply

# looser cull on a soft night (keep more integration)
python3 scripts/cull.py .../Lights --max-ecc 0.75 --max-fwhm-sigma 2.5 --apply

# machine-readable (this is what /process-object parses)
python3 scripts/cull.py .../Lights --json
```

Key flags: `--max-fwhm-sigma`, `--max-ecc`, `--min-stars`, `--max-bg-sigma`, `--recursive`, `--jobs N` (0 = all cores), `--csv PATH`, `--reject-dir` (default `Rejected/` beside `Lights/`), `--top N`.

---

## How to read it (decision guide)

- **`--apply` only moves — it never deletes.** Rejects go to a sibling `Rejected/` folder; review them, and `mv` any back if you disagree. `Lights/` is left holding exactly the WBPP input set.
- **Eccentricity runs high on this rig** — ASI2600MC + RedCat 51 corner stars sit around **ecc ≈ 0.66**, which is why the default is **0.70** (not the 0.60 a well-corrected scope would use). If `ecc` is still the dominant reject reason and the frames look fine, nudge `--max-ecc` up to 0.75; drop to 0.60 only when you want an aggressive cut. It's the one threshold to sanity-check per target.
- **`stars` collapsing on a subset** → passing clouds/haze on those frames; trust the cull.
- **`unmeasurable` cluster** → gross problem (dew, big defocus, satellite-trailed) — the frames genuinely can't be fit; they'd only harm the stack.
- **FWHM sigma-clip is night-relative**: on an excellent night even the "worst" frames are good and few are cut; on a soft night more go. Tighten with `--max-fwhm-sigma 1.5` to be aggressive, loosen to 2.5 to keep more integration.
- Cross-check a borderline keeper with the single-frame tools: `psf_image.py <frame>` (detailed PSF) and `star_halos.py` (halo/BXT). `find_background.py` / `nxt_advisor.py` come later in the workflow.

⚠️ **Compressed XISF caveat:** the reader handles FITS + *uncompressed monolithic* XISF. A compressed-XISF sub is flagged `unreadable` (and thus rejected) rather than crashing the batch — if a whole folder comes back `unreadable`, re-export the subs uncompressed (or run on the ASIAIR `.fit` originals).

---

## Worked example — NGC 7000 (24 h L-Pro reprocess)

Culling the 288-sub `NGC7000_Reprocess/Lights/` set (ASI2600MC + RedCat 51, L-Pro, 300 s):

```
288 measured   FWHM median 2.19px (MAD-hi 3.47)   ecc median 0.66 (p90 0.72)

--max-ecc 0.60 (default):  69 accept / 219 reject   → rejects almost all: ecc 217, stars 4
--max-ecc 0.70 (rig-tuned): 224 accept / 64 reject
--max-ecc 0.75:            279 accept
```

The FWHM is excellent (2.19px median) and the sigma-clip cuts almost nothing — but at the **default
ecc 0.60 the culler rejects 76 %** purely on eccentricity, because ASI2600MC corner stars on the
RedCat sit at ecc ≈ 0.66. Raising to `--max-ecc 0.70` gives a sensible **224 keepers**. This is the
tuning lesson: **on this rig, eccentricity is the threshold to set per target, not FWHM.** (The mixed
−9.9 °C / −19.1 °C sub temperatures visible in the CSV are the separate NGC 7000 calibration gotcha.)

---

## Related

- [[process-object]] — the assistant that runs this as Step 6 before generating the WBPP setup
- [[WBPP-Reference#Lights Tab]] — Subframe Weighting / Frame Selection, the in-WBPP equivalent
- [[RGB-Workflow]] · [[QuadBand-OSC-Workflow]] · [[OpenCluster-Workflow]] · [[GlobularCluster-Workflow]] — where the accepted set is stacked
- `scripts/psf_image.py` — per-frame PSF engine (`measure`) this reuses; `scripts/frame_info.py` — enumeration + metadata
- `scripts/README.md#cull.py` — full script manual · Tests: `scripts/test_cull.py`
