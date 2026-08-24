---
title: "Claude Session Context"
type: reference
tags:
  - technique
---

# Claude Session Context

Quick-reference for Claude to load at the start of a new session. Read this note first to understand the vault state and active work.

---

## Vault Overview

Astrophotography knowledge base. See `CLAUDE.md` at root for full conventions.

**Equipment:** ASI2600MC Pro (OSC color camera) + RedCat 51 (250mm f/4.9) + iOptron CEM26 + ASIAIR. Two filters: Antlia Quad Band (narrowband), Optolong L-Pro (broadband). Location: Tuntange, Luxembourg, Bortle 4.

**Key limitation:** OSC camera — no mono workflows (SHO, LRGB). Narrowband via Quad Band dual/quad-band filter on Bayer sensor.

---

## Processing Workflows

| Workflow | File | Use for |
|---|---|---|
| RGB Broadband | `04_Processing/Pixinsight/Workflows/RGB-Workflow.md` | Galaxies, reflection nebulae (L-Pro) |
| Open Star Cluster | `04_Processing/Pixinsight/Workflows/OpenCluster-Workflow.md` | Star clusters — drizzle, star/starless separation, colour-pop (L-Pro) |
| QuadBand Narrowband | `04_Processing/Pixinsight/Workflows/QuadBand-OSC-Workflow.md` | Emission nebulae (Quad Band) |
| HDR | `04_Processing/Pixinsight/Sub-Workflows/HDR-Workflow.md` | Bright-core targets (M42, M16, M31 nucleus) |
| DBE Reference | `04_Processing/Pixinsight/References/DBE-Reference.md` | Gradient removal fallback |
| Workflow Gaps | `04_Processing/Pixinsight/Checks/Workflow-Gaps.md` | Topics still to clarify |
| Process Icons | `04_Processing/Pixinsight/Checks/Icon-Review.md` | PI icon inventory and updates needed |
| Modules | `04_Processing/Pixinsight/References/Modules.md` | Installed PI modules and scripts |
| Star Console | `04_Processing/Pixinsight/References/Star-Console-Reference.md` | HLP script — auto FWHM→BXT + SXT star removal; SubFrame Star Check |

**Offline processing tools** (run from repo root; full manuals in `scripts/README.md` + the `Checks/` notes):
- **`/process-object <target>`** — guided reprocess: resolve workflow → copy T7 lights+masters → cull → per-object WBPP-Setup doc → analyse outputs. `06_Metadata/Agents/Claude/commands/processing/`.
- **`cull.py`** frame culler → [[Frame-Culling]] · **`graxpert.py`** headless GraXpert + QA → [[GraXpert-Auto]] · **`find_background.py`** sky-mode BG ROI → [[Find-Background]] · **`star_halos.py`** / **`nxt_advisor.py`** / **`gradient_check.py`** / **`psf_image.py`**.

---

## Calibration

| File | Content |
|---|---|
| `04_Processing/Calibration/Master-Library.md` | Full frame inventory with SSD paths and status |
| `04_Processing/Calibration/Calibration-Strategy.md` | Dark frame building plan, filter dependency |

---

## 🔴 Open — read these first (as of 2026-08-24)

| Item | File | State |
|---|---|---|
| **Mount failure, root cause NOT established** | [[2026-08-12-Capture]] § Post-mortem | Session of 12/13 Aug lost every frame. Guide calibration came out non-orthogonal from the first attempt, guiding collapsed, meridian flip failed, then the ASIAIR **retried the same failing slew 140× over 2 h 18**. Every mount command class failed — slew, sync, stop-tracking, goto-home. **Two live hypotheses (H1 ASIAIR v3.0 regression / H2 WiFi bridge or mount).** The discriminating test — `scripts/mount.py status` + `health` with the ASIAIR **off** — **has not been run**. Do not assert a cause before it has. |
| **ASIAIR upgraded to v3.0** | `01_Equipment/Accessories/ASIAIR.md` | Upgrade preceded the failure. The [ZWO thread](https://bbs.zwoastro.com/d/26961-asiair-v30-has-been-released) (124 posts) shows v3.0 is **not** universally broken — many clean nights reported — but real regressions exist (device discovery, UI freezes, guide-calibration glitch, plate-solve failures). **No report there matches a total mount-command failure.** Rollback path to 2.5.2 documented in the post-mortem. |
| **Mount safety — coordinates likely desynced** | [[2026-08-12-Capture]] | Session ended with the flip incomplete, `GoTo Home POS failed`, `Stop Tracking failed`. CEM26 has no encoder memory. **Re-anchor the OTA to home by hand + 8409 → Set Zero Position before any powered slew.** |
| **Selling the CEM26 + iPolar + LiteRoc** | [[CEM26-Sale-2026]] | Listing written in FR/DE/EN, distribution plan done, **pickup-only in Luxembourg — no shipping**. Listed at 950 €. **Not yet published**: the *Condition* sections and the pre-listing checklist are still open. Replacement under consideration: **ZWO AM3N + TC40**, 2 089 € at Astroshop, net ≈ 1 070–1 240 € after sale. |
| **The Veil has never been captured** | [[NGC6960-Western-Veil]] · [[NGC6992-Eastern-Veil]] | `total_integration: TBD` is **accurate**, not an oversight. [[2026-07-27-Capture]], [[2026-08-11-Capture]] and [[2026-08-12-Capture]] were all planned and all produced zero usable frames. The next clear moonless night is **night 1**, not night 4. |
| **Camera rotation is ~71°, not 0°** | [[2026-08-12-Capture]] | 15 plate solves on 12 Aug all report **70,2°–71,8°**. Framing survived (the Cygnus Loop is near-circular), but the FQuad master flats cannot be assumed to match. **Shoot fresh flats at whatever angle the next session uses.** |

---

## Active Work

| Item | File | Status |
|---|---|---|
| Reprocessing Plan | `04_Processing/Reprocessing-Plan.md` | 5 priority targets |
| **NGC 7000 reprocess** | ✅ **DONE 2026-07-06** — `images/NGC7000-2026-07-06.jpg` | Ran via `/process-object`: deduped 173 unique L-Pro lights (−10 °C only; SFS archive had 494 dup files), culled → **143**, WBPP drizzle 2× (143/143; all 4 masters solved). **GraXpert 0.9** (imprint −0.14) → **BXT Correct-Only** (corner ecc 0.71→**0.26**) → **re-solve** (GraXpert strips WCS; 1.88 µm) → **SPCC** (9076 stars) → **BXT Sharpen** 2.82 → **SXT** → **NXT** (colour −95%) → **Bill's Linked stretch** → **masked LHE** → **curves** → **PixelMath colour-neutralise** (BN overshot) → **final NXT** → **SetiAstro star stretch** → **screen recombine** → export. Full log [[2026-07-05-Processing]]. Drove the tool/workflow updates below. Scratch archived to T7 `Nebuleuses/…/NGC_7000…/2026-07-Reprocess/` (production master + final recombine `.xisf`/`.jpg` + logs + WBPP-Setup, byte-verified) + Desktop deleted **2026-07-06** |
| **M13 + GlobularCluster-Workflow validation** | ✅ **DONE 2026-07-06** — `02_Targets/Clusters/images/M13-2026-07-06.jpg` | Ran via `/process-object --globular`: 21×300 s L-Pro (culled from 25), drizzle 2×. GraXpert 0.9 → BXT Correct-Only (ecc 0.50→0.33) → SPCC (G2V, 222 src) → BXT Sharpen (0.10, **Adjust Halos 0**) → SXT Unscreen → **split stretch** (Bill's 0.10/Clip 3.0 on starless + SetiAstro on stars) → screen recombine → gentle NXT. **Validated the [[GlobularCluster-Workflow]] end-to-end** (was unproven) + backfilled realised values. Log [[2026-07-06-Processing]]. Findings: **BXT negative Adjust-Halos rings red giants**; SXT leaves **~88% core glow in starless**; HDRMT not needed for an unclipped core. Scratch archived to T7 `Globular_Clusters/…/M13_Cluster/2026-07-Reprocess/` + Desktop deleted 2026-07-06 |
| NGC 5746 reprocess | Priority 1 | Mid-process: stretched, BN applied, needs NXT final + curves + star reintegration |
| Mel 111 first light | `05_Sessions/2026/Processing/2026-06-01-Processing.md` | **✅ Production master done 2026-06-01** — re-stacked with the genuine L-Pro flat, drizzle 2×, **4/4 astrometric solved offline**; full OpenCluster-Workflow as-executed. FWHM 4.36→**1.85 px**, ecc 0.37→**0.26**, **γ Com halo resolved** (was an uncorrected L-Pro filter reflection). New export is the vault result image. Residual field eccentricity (sensor tilt) still worth chasing at capture |
| Calibration library reorg | `04_Processing/Calibration/Master-Library.md` | **Done 2026-05-31** — T7 `Templates/` reorganized by filter-independence (Bias/Dark/DarkFlat by type, Flat by filter); 17 masters + 881 raws verified; dup + mislabeled-L-Pro masters removed; 0 ms bias & two FQuad flats clarified |
| L-Pro flat | `04_Processing/Calibration/Master-Library.md` | **✅ Done 2026-05-31** — first genuine L-Pro flat shot + built (50 × 10 ms → `Masters/Flat/LPro/`); calibration library complete. **Re-stack of Mel 111 with it: done 2026-06-01** (γ Com halo fixed). Master flat XISF `Instrument:Filter:Name` property set to `LPro` (WBPP reads the property, not the FITS keyword); FQuad masters patched too — `set_filter.py` XISF mode |
| Astrometric solve failure | `05_Sessions/2026/Processing/2026-06-01-Astrometric-Diagnosis.md` | **✅ Resolved 2026-06-01** — WBPP/ImageSolver RANSAC failures root-caused to the catalog: only Gaia DR3/**SP** (SPCC-only) was installed. Installed the **astrometric** Gaia DR3 XPSD (`gdr3-1.0.0-01.xpsd` → T7 `Gaia DR3 (astrometric)/`); WBPP in-pipeline solve now **2 solved** (was 2 failed). Scale/drizzle/force-values were red herrings |

---

## SSD Data

External SSD: `/Volumes/T7/Astrophotography/`

| Path | Content |
|---|---|
| `Objects/` | Imaging data by type → by rig |
| `Templates/Masters/` | Master calibration frames — Bias / Dark / DarkFlat (by type), Flat/{LPro,FQuad,NoFilter} (by filter); see [[Master-Library]] |
| `XMARS/` | MARS databases for MGC |
| `Gaia DR3:SP/` | Gaia **spectrophotometric** catalog — **SPCC/SPFC only** (too sparse to plate-solve) |
| `Gaia DR3 (astrometric)/` | Gaia **astrometric** catalog (`gdr3-*.xpsd`) for **plate-solving** (ImageSolver/WBPP) — added 2026-06-01 |
| `Filters/` | PI filter curve CSVs |

---

## Key Lessons (from processing sessions)

1. **ImageSolver:** Never force values — fails on rotated images. Use sensitivity 0.30, exhaustive matching.
2. **MGC broadband:** MARS **DR1** had no R/G/B data for several fields — GraXpert was the broadband fallback. ⚠️ **Re-evaluate on MARS DR2** (installed 2026-06-23, doubles coverage → may now cover broadband fields). Decide per-field by running MGC; verify with `scripts/gradient_check.py`.
3. **SPCC + DBE conflict:** Disable SPCC Background Neutralization when DBE was used for gradient removal.
4. **NXT 2.3.4 / AI3:** no global "Denoise amount" — the four **Denoise HF/LF Intensity/Color** sliders + **HF/LF Scale (pixels)** + Iterations (both separations ON) are the controls. `nxt_advisor.py` measures them; colour is usually pushed harder than intensity on OSC/drizzle. See [[NXT-Advisor]].
5. **Drizzle 2x:** Pixel size halves to 1.88 µm. ImageSolver and WBPP may need manual plate solving on drizzled output.
6. **GraXpert strips the astrometric solution** — its exported XISF drops the `WCS`/`Astrometric` properties (only RA/Dec/scale hints survive). **Re-run ImageSolver before SPCC/SPFC/MGC** (drizzle-2× re-solve pixel size = **1.88 µm**). MGC (Option B) preserves the solution; GraXpert does not. `graxpert.py` automates GraXpert headless + `gradient_check` QA.
7. **Green cast after a linked stretch → SCNR**, not BN — Average Neutral · Green · **Amount 0.3–0.5 (NOT 1.0**, which desaturates red Hα to muddy brown). Green isn't a real astro colour and SCNR needs no ROI. (RGB 3.2 / QuadBand 4.3.)
8. **Stretch LINKED after SPCC** to preserve the calibrated colour; **unlinked** re-balances each channel and undoes SPCC. Bill's Stretch **(Linked) V6** is the colour-preserving option (Stretch↓ for denoised, Clip↑ to protect faint wings).
9. **`find_background` sky mode** (default) targets *true sky* and rejects **dark nebula, stars, and colour (chroma)** — shrink `--size` until it reports `stars_in_roi 0`; `--darkest` for the legacy lowest-point behaviour. (Chroma mode is the **wrong** ROI picker for BackgroundNeutralization — it finds the *least*-coloured patch; BN needs a *representative* one.)
10. 🔴 **Apply a process to the IMAGE, not a preview.** If a preview tab is the active view when you Execute, the process only affects that preview and the **saved image is unchanged** — the #1 cause of "the operation did nothing". Drag the process's blue ◺ (New Instance) triangle directly onto the main image.
11. **BackgroundNeutralization overshoots/darkens on stretched frame-fillers.** Neutralise a **green** cast with SCNR (0.3–0.5), a **blue/red** cast with a **PixelMath offset subtraction** (`G−(G−R)`, `B−(B−R)` from the measured dark-background medians) — deterministic, no darkening. See [[RGB-Workflow]] 3.2 / [[QuadBand-OSC-Workflow]] 4.3.
12. **BXT Sharpen — keep Adjust Star Halos ≥ 0 on fields with bright red/orange giants.** A *negative* Adjust-Halos value darkens the halo unevenly across channels → **red rings** on genuinely-red stars (M13 2026-07-06). PSF correction + gentle Sharpen Stars (0.10) already cut halos 32% at Adjust 0. `star_halos.py` is **colour-blind** — its negative suggestion is "inspect", not "apply". → [[GlobularCluster-Workflow]] Phase 2, [[Star-Halos]].
13. **ASIAIR Custom Suffix must be `FQuad` or `LPro` — exactly.** The suffix is the only place the
    filter is recorded (no EFW → the FITS `FILTER` keyword is left blank). `set_filter.py` reads the
    token out of the *filename*, and WBPP groups by that string against masters named
    `…FILTER-FQuad_…` / `…FILTER-LPro_…`. A near-miss like `Quad` raises **no error** — WBPP just
    treats it as a different filter and **applies no flats at all**. Silent failure, visible only as
    uncorrected vignetting in the final stack. `ASIAIR.md` said "swap to `Quad`" until 2026-08-12.
14. **On a globular, SXT leaves ~88% of the unresolved core glow in `starless`** — it only removes *resolved* point sources. So starless is noise + core glow (not empty): denoise it, stretch it gently. Split-stretch (Bill's on starless + SetiAstro on stars) beats GHS/HDRMT for a **modest, unclipped** core. → [[GlobularCluster-Workflow]] Phases 4–5.

---

## Clippings Folder

`04_Processing/Clippings/` is a temporary inbox for:
- YouTube video transcripts clipped from Obsidian
- PI screenshots during processing sessions

**Processing rule:** Assess relevance to OSC setup → integrate into workflows if useful → delete. Mono camera content (SHO, LRGB) does not apply.

---

## Target Notes

20 objects documented in `02_Targets/` with capture history, SSD paths, and result images. See each target note for session details and processing status.

---

## Data Views & Atlases

Live, derived views — don't duplicate, route analytics questions here.

| Note | What it shows | Source of truth |
|---|---|---|
| `03_Techniques/Integration-Budget.md` | Hours per target, split by filter, as unicode bars | `integrations:` array in `05_Sessions/**/*.md` |
| `03_Techniques/Campaign-Timeline.md` | Mermaid Gantt per target + Dataview chronological log of every capture session | Same `integrations:` array |
| `03_Techniques/FOV-Atlas.md` | RedCat 51 FOV rectangles overlaid on the full sky (balcony-reachable vs blocked), plus Stellarium Oculars workflow | `scripts/fov_atlas.py` — inline `CATALOG` + `ra_deg`/`dec_deg` from `02_Targets/` |
| `03_Techniques/Seasonal-Calendar.md` | Month-by-month target selection, yearly visibility heatmap, dark-window calendar | Static; charts regenerated via matplotlib |
| `03_Techniques/Perseids-From-Balcony.md` | Why the Perseid radiant is permanently blocked from the balcony, and the instrument arithmetic | Static (2026-08-12) |
| `01_Equipment/Mount/CEM26-Sale-2026.md` | Listing (FR/DE/EN), platform plan, pricing for the CEM26 lot | Static |

> [!warning] Nights columns count only nights that produced data (guard added 2026-08-12)
> Cancelled sessions keep their `integrations:` entries at `minutes: 0` per
> [[Capture-Planning-Rules#8. Post-session bookkeeping|rule 8]]. Before the guard, every cancelled
> session inflated the counts — Mel 111 read **5 nights for 1 real one**, M16 read **4 nights for
> zero hours**. Both [[Integration-Budget]] (Nights column) and [[Campaign-Timeline]] (summary line,
> which now separates "produced data" from "cancelled, listed at 0.0 h") filter on `minutes > 0`.
> **Do not remove those guards.** The *Hours* totals were always correct and did not change.

**Conventions:**
- Adding/updating integration hours → edit `integrations:` in the relevant session file; Dataview views refresh live.
- Adding a new target to the FOV atlas → either inline to `scripts/fov_atlas.py::CATALOG` or add `ra_deg`/`dec_deg`/`size_arcmin` to `02_Targets/{Name}.md` frontmatter, then run `python3 scripts/fov_atlas.py`.
- `/session-plan --stellarium {date}` cross-checks altitudes against Stellarium's API (localhost:8090) and captures per-target finder charts at 5.4° FOV into `05_Sessions/{year}/Finder-Charts/`.
