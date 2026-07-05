---
title: "GraXpert-Auto — headless GraXpert background extraction + QA gate"
type: processing-workflow
workflow_tier: check
software: "PixInsight"
tags:
  - processing/pixinsight
---

# GraXpert-Auto

Runs **GraXpert's command-line** background extraction on a linear master, saves the corrected image **and the background model**, then measures the result with [[Gradient-Check]] — turning "did GraXpert eat the nebula?" into a number without opening PixInsight or the GraXpert GUI. Optionally **sweeps** several smoothing values and picks the best objectively.

Run by `scripts/graxpert.py`. It wraps `GraXpert -cli -cmd background-extraction` and pipes the output through `gradient_check.py`. The decisive metric is **`imprint_corr`** (correlation of the extracted background with the object): **> 0.30 = the model traced the nebula** and is subtracting real signal. This is the automation of the [[Gradient-MGC-vs-GraXpert-M42]] methodology.

> Built 2026-07-05 during the [[NGC7000-North-America]] reprocess, once we found GraXpert exposes a full headless CLI. See `scripts/README.md#graxpert.py`.

---

## What it does

1. `GraXpert -cli` background-extraction at a given `--smoothing`, `-correction Subtraction`, `-bg` (saves the background model). AI model runs on CoreML/GPU.
2. `gradient_check.py --model` on the (corrected, background) pair → flatness, wing signal, over-subtraction, `imprint_corr`.
3. A **QA gate** (`verdict`): PASS unless `imprint_corr > 0.30` (model traced the object) or `negatives > 0.5%` (over-subtraction).
4. `--sweep`: run several smoothings, QA each, and **pick the best** — the run with the most wing signal whose flatness is within 2× of the flattest passing run (same rule as `gradient_check --against`; you don't "win" flatness by eating the nebula).

## Usage

```bash
# single run at a chosen smoothing, with QA verdict
python3 scripts/graxpert.py MasterLight.xisf --smoothing 0.9

# objective smoothing sweep → picks the winner
python3 scripts/graxpert.py MasterLight.xisf --sweep 0.5,0.7,0.9

# machine-readable (for /process-object)
python3 scripts/graxpert.py MasterLight.xisf --smoothing 0.9 --json
```

Flags: `--smoothing` (0–1, default 0.9) · `--sweep a,b,c` · `--correction Subtraction|Division` · `--output PATH` · `--gpu true|false` · `--imprint-max 0.30` · `--binary PATH` (or `$GRAXPERT_BIN`; default `/Applications/GraXpert.app/…`).

## How to read it (decision guide)

- **`imprint_corr` is the verdict.** < 0.30 (ideally ~0) = the background model is smooth and structureless → nebula preserved. > 0.30 = it traced the object → lower the aggressiveness (**raise** `--smoothing`) and re-run.
- **Higher smoothing = gentler.** On a **frame-filling, LN-flattened** master there is little gradient to remove, so a high smoothing (0.8–0.9) is safest — an aggressive low value risks eating faint wings for no flatness gain.
- **`negatives > 0` or a growing `dark-tile deficit`** = over-subtraction hole → too aggressive.
- **`--sweep` when unsure:** let it compare and pick. If every value fails the gate, GraXpert is the wrong tool for that field (try MGC, or skip — the background may already be flat).
- ⚠️ Feed it the **linear** master (post-integration, pre-stretch), never a stretched export.
- 🔴 **GraXpert strips the astrometric solution.** Its output XISF drops the `WCS`/`Astrometric` properties (RA/Dec/scale *hints* survive; the plate **solution** does not). **Re-run ImageSolver on the result before SPCC/SPFC/MGC** — see [[RGB-Workflow#2.3 Gradient Removal]] / [[QuadBand-OSC-Workflow#2.2 Gradient Removal]]. For a drizzle-2× master, ImageSolver pixel size = **1.88 µm** (not 3.76).

## Worked example — NGC 7000 (24 h L-Pro, drizzle 2×)

Smoothing **0.9**, Subtraction, on the frame-filling master:

```
rel_spread 0.0667   wing 0.000523   negatives 0.00%
model: contrast 0.037   imprint_corr -0.137   →  PASS
```

`imprint_corr −0.137` (well under 0.30, essentially uncorrelated) with contrast 0.037 (near-flat model) **proves the 0.9 pass removed only a gentle background, not nebula**. WBPP multi-night Local Normalization had already flattened the field, so GraXpert had little to do — exactly the case where a *high* smoothing is correct. The headless CLI result was **bit-for-bit identical** to the manual GUI run at the same settings.

## Related

- [[Gradient-Check]] — the QA engine this pipes into (`gradient_check.py`)
- [[Gradient-MGC-vs-GraXpert-M42]] — the manual A/B study this automates
- [[RGB-Workflow]] · [[QuadBand-OSC-Workflow]] — the gradient-removal step (before SPCC)
- [[process-object]] — can call this as its gradient step (Step 8)
- `scripts/README.md#graxpert.py` — full manual · Tests: `scripts/test_graxpert.py`
