---
name: process-object
description: "Set up, cull, and document WBPP processing for a deep-sky object"
shortcut: po
category: processing
version: "1.0"
argument-hint: "<object> [--nights all|<list>] [--filter LPro|FQuad] [--max-ecc 0.70] [--dry-run]"
allowed-tools: Read, Write, Glob, Bash(python3:*), Bash(cp:*), Bash(rsync:*), Bash(mkdir:*), Bash(ls:*), Bash(find:*), Bash(df:*), Bash(cat:*), Bash(date:*)
---

# Process Object

Guided, end-to-end preparation for processing one deep-sky object: resolve its workflow, copy the
correct lights + master calibration frames from the T7 SSD into a Desktop working folder, cull the
lights to the frames worth stacking, and emit a per-object WBPP setup sheet. Then analyse processing
outputs on request.

Reuses `scripts/cull.py` ([[Frame-Culling]]), `scripts/frame_info.py`, `scripts/set_filter.py`, the
[[WBPP-Reference]] settings, the [[Master-Library]] selection rules, and the tiered
[[00_Index|PixInsight workflows]].

---

## Input

`<object>` — a target designation or name (e.g. `NGC7000`, `M42`, `Mel111`). Matched against
`02_Targets/**`.

- `--nights all` (default) | `--nights 2024-07-29,2025-08-11` → which capture nights to include
- `--filter LPro|FQuad` → override the auto-selected filter (rare)
- `--max-ecc <v>` → passed to the culler (default 0.70, tuned for the RedCat OSC rig; lower to 0.60 for an aggressive cut)
- `--dry-run` → do everything except copy/move files (report only)

Examples: `/process-object NGC7000`, `/po M42 --nights all`, `/po Mel111 --max-ecc 0.70`.

---

## Configuration (Fixed)

```yaml
paths:
  work_root:   "/Users/ericromang/Desktop/Astro"          # <OBJECT>/{Lights,Masters,Results,Rejected}
  ssd_root:    "/Volumes/T7/Astrophotography"
  ssd_objects: "/Volumes/T7/Astrophotography/Objects"
  ssd_masters: "/Volumes/T7/Astrophotography/Templates/Masters"   # {Bias,Dark,DarkFlat,Flat/<filter>}
  targets:     "02_Targets"
  wbpp_template: "06_Metadata/Templates/WBPP_SETUP_TEMPLATE.md"
  cull:        "scripts/cull.py"
  frame_info:  "scripts/frame_info.py"
  set_filter:  "scripts/set_filter.py"

rig_folder: "ASI2600MC-REDCAT51"        # current OSC rig on T7 (legacy D5300/ ignored)
standard_temp_c: -10                    # darks must match this; warn on deviation
gain: 100                               # fixed
binning: 1                              # fixed

# object_type (target frontmatter) → T7 category folder
category_map:
  nebula:             Nebuleuses
  planetary:          Nebuleuses
  supernova-remnant:  Nebuleuses
  galaxy:             Galaxies
  cluster:            Open_Star_Clusters      # globulars sometimes under Globular_Clusters — confirm
  globular:           Globular_Clusters

# object_type (+ filter) → main workflow + default filter
workflow_rules:
  nebula:             { workflow: "QuadBand-OSC-Workflow", filter: "FQuad" }   # emission
  planetary:          { workflow: "QuadBand-OSC-Workflow", filter: "FQuad" }
  supernova-remnant:  { workflow: "QuadBand-OSC-Workflow", filter: "FQuad" }
  reflection_nebula:  { workflow: "RGB-Workflow",          filter: "LPro"  }
  galaxy:             { workflow: "RGB-Workflow",          filter: "LPro"  }
  cluster:            { workflow: "OpenCluster-Workflow",  filter: "LPro"  }
  globular:           { workflow: "GlobularCluster-Workflow", filter: "LPro" }

# targets that also get the HDR sub-workflow appended (bright core)
hdr_targets: [M42, M16, M17, M31, M64]

# if both an LPro RGB set AND an FQuad NB set exist for the target → add RGB+NB combine
combine_sub: "RGB-Narrowband-Combine-Workflow"

# master matching (see [[Master-Library]])
master_rules:
  bias:     "match gain"
  dark:     "match exposure + gain + temperature (exact)"
  darkflat: "match flat exposure + gain"
  flat:     "match filter (+ same optical train / rotation)"
```

---

## Workflow

### Step 1 — Resolve target + workflow

1. `Glob` `02_Targets/**/*.md`; match `<object>` against filename / `designation` / `common_name`. If no unique match, list candidates and ask.
2. Read the target note frontmatter: `object_type`, `designation`, `common_name`, `constellation`, RA/Dec (or `magnitude`/`angular_size`), and any `**Data location:**` T7 path + capture-history table.
3. Select workflow from `workflow_rules[object_type]`; set filter (or `--filter` override). Append `" + [[HDR-Workflow]]"` if the designation is in `hdr_targets`. If the target has **both** LPro and FQuad data, note the `combine_sub` as an optional later step.
4. **Confirm** with the user: object, object_type, main workflow (+ sub), filter, before touching the disk.

> Routing note: the finer OpenCluster vs Globular distinction and RGB+NB combine live in the workflow cross-links — if unsure, show the routing and let the user confirm.

### Step 2 — Locate lights on T7

1. Guard: `df` / `ls "$ssd_root"` — if T7 isn't mounted, stop with the mount instruction.
2. Prefer the target note's `**Data location:**` path. Otherwise build `"$ssd_objects/<category>/$rig_folder/<Object folder>/"` (category from `category_map`; the object folder is descriptive — `Glob`/`ls` to find it, don't assume spelling).
3. List candidate night/date subfolders. For each, show exposure / temp / filter / frame count using `python3 scripts/frame_info.py <night_folder>` (metadata table). Parse the ASIAIR name if headers are blank: `Light_<OBJ>_<EXP>s_Bin1_2600MC_gain100_<YYYYMMDD-HHMMSS>_<TEMP>C_<NNNN>`.
4. Apply `--nights`; **confirm** the selected nights + total frame count. Multi-night is expected.

### Step 3 — Set up the working folder

1. `OBJ=<designation>` (plain, no `_Reprocess` suffix). `mkdir -p "$work_root/$OBJ"/{Lights,Masters,Results,Rejected}`.
2. Copy the selected lights → `Lights/` (`cp`/`rsync`; **read-only on T7** — never move or delete source). On `--dry-run`, report the copy plan instead.

### Step 4 — Match + copy masters

1. Derive required masters from the lights' `(exposure, temp, gain, filter)` (from Step 2).
2. **⚠️ Temperature check:** if the lights' temp ≠ `standard_temp_c` (e.g. NGC7000 at −19.6 °C), warn loudly — the exact-temp dark may not exist (−20 °C darks are deprecated). Offer: nearest-temp dark, or proceed bias-only, and record the caveat.
3. Select masters from `"$ssd_masters/{Bias,Dark,DarkFlat,Flat/<filter>}/"`. Verify each master ↔ lights with `python3 scripts/frame_info.py --match <pairing> --against <set>` (uses its exit code).
4. Show the selection + any warnings; **confirm**; then `cp` the 4 masters → `Masters/`.

### Step 5 — Prep the filter keyword

1. If the lights are `.fit` with a blank FITS `FILTER` (manual filter, no EFW), run
   `python3 scripts/set_filter.py "$work_root/$OBJ/Lights" --filter <filter> --apply` so WBPP can group flats.
2. `.xisf` subs already carry the XISF `Instrument:Filter:Name` property — skip.

### Step 6 — Cull the lights

1. Run `python3 scripts/cull.py "$work_root/$OBJ/Lights" --json --max-ecc <max_ecc>` (add `--max-fwhm-sigma`/`--min-stars` if the user asked).
2. Present: measured count, FWHM/ecc/star distributions, proposed rejects **with reasons**, accept count. If `ecc` still dominates (RedCat corners sit ~0.66), consider nudging `--max-ecc` to 0.75. See [[Frame-Culling]] (NGC7000 worked example: ecc 0.60 → 24% kept, 0.70 → 78%).
3. On approval, re-run with `--apply` (moves rejects → `Rejected/`, never deletes). `Lights/` now = the WBPP input set. On `--dry-run`, stop at the proposal.

### Step 7 — Generate the WBPP setup sheet

1. Read `06_Metadata/Templates/WBPP_SETUP_TEMPLATE.md`.
2. Fill placeholders: `{{object}}` (display name) + `{{obj}}` (folder slug, e.g. `NGC7000`), `{{workflow}} {{sub_workflow}} {{filter}} {{exposure}} {{nights}} {{temp}} {{frames_accepted}} {{frames_total}} {{date}}`, the astrometric `{{ra}} {{dec}}` and `{{obs_date}}` (a **date *and* time**, mid-session UTC, e.g. `2024-08-26 00:00 UTC` — read a light's `DATE-OBS`; filename timestamps are local), the four `{{master_*}}` paths, `{{flat_exposure}}` (the flat = dark-flat exposure, e.g. `10 ms`), `{{cull_summary}}`, and set `{{local_norm}}` = **Checked** if >1 night else Unchecked (with `{{local_norm_note}}`). Fill `{{dark_temp_warning}}`/`{{dark_temp_warning_block}}` if Step 4 flagged a temp mismatch; `{{sub_workflow_note}}` for HDR/combine.
3. Write to `"$work_root/$OBJ/WBPP-Setup.md"`. Summarise the accept count + master set + any warnings to the user.

### Step 8 — Ongoing analysis (on request)

As the user drops intermediate outputs into `Results/` (or shares a screenshot) and asks, analyse with the QA script matching the workflow phase:

| Phase | Script | Reads |
|---|---|---|
| Gradient / background removal | `graxpert.py` (run + QA) · `gradient_check.py` (QA only) | [[GraXpert-Auto]] · [[Gradient-Check]] |
| Star sharpening (BXT) | `star_halos.py` + `psf_image.py` | [[Star-Halos]] |
| Denoise (NXT) | `nxt_advisor.py` | [[NXT-Advisor]] |
| SPCC / background ROI | `find_background.py` | [[Find-Background]] |
| Stretch / HDR / combine | — | the selected [[{{workflow}}]] / sub-workflow |

Interpret results against the workflow's targets; suggest the next step. When finished, remind the user of the archive-to-T7-then-delete-scratch lifecycle (see [[Master-Library]]) — but do **not** manage it for them.

---

## Error Handling

| Situation | Response |
|---|---|
| T7 not mounted | Stop: "T7 SSD not mounted at `/Volumes/T7`. Connect it and re-run." No fallback. |
| Object not found in `02_Targets` | List near matches; ask for the exact note or offer to proceed with a manual T7 path. |
| Object folder not found on T7 | Show the searched category path; ask the user for the correct folder (spelling/category varies). |
| No matching dark (temp mismatch) | Warn; offer nearest-temp dark or bias-only; record the caveat in the WBPP sheet. Never silently substitute. |
| Lights are compressed XISF | `cull.py` flags them `unreadable`; advise re-exporting uncompressed or using the `.fit` originals. |
| `cull.py` rejects almost everything | Usually `ecc` — check `--max-ecc` (default 0.70; try 0.75) and that the frames aren't all one bad night; show the distribution before applying. |
| `--dry-run` | Do every read/measure step; report the copy/cull plan; make **no** filesystem changes. |

> **Never** delete or move anything on `/Volumes/T7` — it is the system of record. All destructive
> actions happen only inside `/Users/ericromang/Desktop/Astro/<OBJECT>/`, and even there rejects are
> **moved to `Rejected/`, never deleted**.
