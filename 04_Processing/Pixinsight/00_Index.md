---
title: "PixInsight Processing — Index"
type: processing-workflow
workflow_tier: reference
software: "PixInsight"
tags:
  - processing/pixinsight
---

# PixInsight Processing — Index

Map of content for `04_Processing/Pixinsight/`. Docs are organised into four tiers, mirrored by
subfolder and by the `workflow_tier` frontmatter field:

| Tier | Folder | What it is |
|------|--------|------------|
| **main** | `Workflows/` | End-to-end pipelines for a target class or data type |
| **sub** | `Sub-Workflows/` | Variants or steps that plug into a main workflow |
| **reference** | `References/` | Tool / process / module reference docs |
| **check** | `Checks/` | QA scripts, comparisons, and gap trackers |

> [!info] These lists are live (Dataview). If Dataview is disabled, use the static fallback below.

## Main workflows

```dataview
LIST
FROM "04_Processing/Pixinsight"
WHERE workflow_tier = "main"
SORT file.name ASC 
```

## Sub-workflows

```dataview
LIST
FROM "04_Processing/Pixinsight"
WHERE workflow_tier = "sub"
SORT file.name ASC
```

## References

```dataview
LIST
FROM "04_Processing/Pixinsight"
WHERE workflow_tier = "reference" AND file.name != "00_Index"
SORT file.name ASC
```

## Checks

```dataview
LIST
FROM "04_Processing/Pixinsight"
WHERE workflow_tier = "check"
SORT file.name ASC
```

---

## Static fallback

If Dataview is off, this list is the source of truth for the folder layout.

**Main workflows** (`Workflows/`)
- [[RGB-Workflow]] — broadband OSC (L-Pro): galaxies, reflection nebulae
- [[QuadBand-OSC-Workflow]] — narrowband OSC (Antlia FQuad): emission nebulae
- [[OpenCluster-Workflow]] — open / sparse star clusters
- [[GlobularCluster-Workflow]] — globular clusters (bright core)

**Sub-workflows** (`Sub-Workflows/`)
- [[HDR-Workflow]] — MAS + HDRMT; replaces the stretch phase for bright-core targets
- [[RGB-Narrowband-Combine-Workflow]] — HORGB combine of an L-Pro RGB + FQuad NB stack

**References** (`References/`)
- [[WBPP-Reference]] — WBPP pre-processing settings
- [[DBE-Reference]] — DynamicBackgroundExtraction (gradient fallback)
- [[MGC-Reference]] — MultiscaleGradientCorrection / MARS database
- [[LHE-Reference]] — LocalHistogramEqualization
- [[CurvesTransformation-Reference]] — curves for contrast / saturation / colour
- [[Star-Console-Reference]] — HLP script: FWHM checks + BXT star loop
- [[Modules]] — installed PI core + third-party modules

**Checks** (`Checks/`)
- [[Find-Background]] — `find_background.py` — background ROI finder
- [[Star-Halos]] — `star_halos.py` — BXT Sharpen/Halo starting values
- [[NXT-Advisor]] — `nxt_advisor.py` — NoiseXTerminator settings
- [[Gradient-Check]] — `gradient_check.py` — gradient-correction QA
- [[Gradient-MGC-vs-GraXpert-M42]] — MGC+DR2 vs GraXpert field study
- [[Icon-Review]] — process-icon inventory vs documented workflows
- [[Workflow-Gaps]] — unresolved workflow topics to research
