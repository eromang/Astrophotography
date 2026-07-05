---
title: "Processing — Master Index"
type: processing-workflow
tags:
  - processing/pixinsight
  - processing/calibration
---

# Processing — Master Index

Top-level map of content for `04_Processing/` — post-processing workflows, tool references, QA
checks, and the calibration library. Start here, then drop into the relevant sub-hub.

| Area | Folder | Entry point |
|------|--------|-------------|
| **PixInsight** | `Pixinsight/` | [[00_Index]] — tiered MOC (main / sub / reference / check) |
| **Calibration** | `Calibration/` | [[Calibration-Strategy]] · [[Master-Library]] |
| **Reprocessing** | `04_Processing/` | [[Reprocessing-Plan]] — targets queued for reprocessing |
| **SIRIL** | — | *not yet documented* |

> [!info] The tables below are live (Dataview). If Dataview is disabled, use the curated links above.

## PixInsight

The PixInsight documentation is organised into four tiers by folder and by the `workflow_tier`
frontmatter field — see [[00_Index]] for the full tiered listing.

- **Workflows** (`main`) — end-to-end pipelines: [[RGB-Workflow]], [[QuadBand-OSC-Workflow]], [[OpenCluster-Workflow]], [[GlobularCluster-Workflow]]
- **Sub-Workflows** (`sub`) — variants / steps: [[HDR-Workflow]], [[RGB-Narrowband-Combine-Workflow]]
- **References** (`reference`) — tool / module docs: [[WBPP-Reference]], [[DBE-Reference]], [[MGC-Reference]], [[LHE-Reference]], [[CurvesTransformation-Reference]], [[Star-Console-Reference]], [[Modules]]
- **Checks** (`check`) — QA scripts, comparisons, trackers: [[Find-Background]], [[Star-Halos]], [[NXT-Advisor]], [[Gradient-Check]], [[Gradient-MGC-vs-GraXpert-M42]], [[Icon-Review]], [[Workflow-Gaps]]

## Calibration

- [[Calibration-Strategy]] — how masters are built and which frames apply where
- [[Master-Library]] — full master-frame inventory with SSD paths and status

## Plans

- [[Reprocessing-Plan]] — targets flagged for reprocessing with updated workflows

---

## Live inventory

Everything under `04_Processing/`, grouped by folder:

```dataview
TABLE WITHOUT ID file.link AS Note, workflow_tier AS Tier
FROM "04_Processing"
WHERE file.name != "00_Processing-Index"
SORT file.folder ASC, file.name ASC
```
