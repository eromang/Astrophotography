---
title: "Process-Object Command — Usage Guide"
type: documentation
version: "1.0"
related:
  - "[[process-object]]"
tags:
  - documentation
  - processing/pixinsight
---

# `/process-object` — Usage Guide

User-facing quick reference for the processing assistant (aliased `/po`). Full spec in
[`process-object.md`](process-object.md).

It takes one object from **raw subs on the T7 SSD** to a **culled, WBPP-ready Desktop folder + a
per-object WBPP setup sheet**, then helps you analyse the outputs as you process.

---

## Quick Reference

```
/process-object <object> [--nights all|<list>] [--filter LPro|FQuad] [--max-ecc 0.70] [--dry-run]
/po <object>
```

| Argument | Required? | Description |
|----------|-----------|-------------|
| `<object>` | Yes | Designation or name — matched against `02_Targets/**` (e.g. `NGC7000`, `M42`, `Mel111`) |
| `--nights` | No | `all` (default) or a comma list of capture dates to include |
| `--filter` | No | Override the auto-selected filter (`LPro` broadband / `FQuad` narrowband) |
| `--max-ecc` | No | Culling eccentricity ceiling (default 0.70, tuned for RedCat OSC corners; lower to 0.60 for an aggressive cut) |
| `--dry-run` | No | Report the plan; make no filesystem changes |

---

## What it does (8 steps)

1. **Resolve** the target note → picks the workflow (RGB / QuadBand / OpenCluster / Globular, + HDR/combine sub-workflow) and filter.
2. **Locate** the lights on T7 (`Objects/<Category>/ASI2600MC-REDCAT51/<Object>/…`); you pick the nights.
3. **Set up** `Desktop/Astro/<OBJECT>/{Lights,Masters,Results,Rejected}` and copy the lights.
4. **Match + copy** the master calibration frames (Bias/Dark/DarkFlat/Flat) — warns on the −10 °C temp-match gotcha.
5. **Prep** the filter keyword (`set_filter.py`) if needed.
6. **Cull** the lights ([[Frame-Culling]]): auto-flags outliers, you review, rejects move to `Rejected/` (never deleted).
7. **Generate** `WBPP-Setup.md` — the full per-object WBPP settings sheet.
8. **Analyse** intermediate outputs on request (gradient, stars, denoise, background) as you process.

## Output

```
/Users/ericromang/Desktop/Astro/<OBJECT>/
  Lights/        accepted subs → feed to WBPP
  Masters/       matched Bias/Dark/DarkFlat/Flat
  Rejected/      culled subs (moved, not deleted)
  Results/       WBPP output directory
  WBPP-Setup.md  per-object settings sheet
```

## Safety

- **T7 is read-only.** Nothing is ever moved or deleted on `/Volumes/T7`.
- Culling **moves** rejects to `Rejected/`; it never deletes. Review and `mv` any back if you disagree.
- The Desktop folder is scratch — archive the finished master to T7 and delete the working copy yourself when done.

## When to use

- Starting a fresh processing run for any object. For the settings rationale, read [[WBPP-Reference]];
  for culling detail, [[Frame-Culling]]; for the processing steps, the selected workflow in [[00_Index]].
