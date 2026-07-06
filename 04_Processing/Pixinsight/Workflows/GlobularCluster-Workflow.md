---
title: "PixInsight Globular Cluster Workflow"
type: processing-workflow
workflow_tier: main
software: "PixInsight"
tags:
  - processing/pixinsight
---

# Globular Cluster Processing (OSC)

Processing workflow for **globular clusters** captured with the [[Optolong-LPro]] broadband filter on the [[ASI2600MCPro]] (OSC camera). Optimised for a **bright, saturated, unresolved core surrounded by thousands of colour-varied member stars** — the opposite tension of an open cluster: here the challenge is holding core detail and star colour against a huge dynamic range, not popping a sparse field.

> Builds on [[OpenCluster-Workflow]] and reorders the pipeline around the **core glow**. The linear phases (frame selection, drizzle stacking, BXT, SPCC) are shared and referenced rather than duplicated; the globular-specific work is Phases 4–6. For open clusters (Mel 111 class) use [[OpenCluster-Workflow]]; for galaxies/reflection nebulae [[RGB-Workflow]]; for emission nebulae [[QuadBand-OSC-Workflow]].

> [!success] Validated end-to-end on M13 (2026-07-06)
> First real run: [[M13-Hercules]] (21×300 s L-Pro, drizzle 2×) via `/process-object` — full log [[2026-07-06-Processing]]. Parameters below marked **✅ realised** are proven on our data; the core-glow HDR machinery (Phase 4.2) was **not needed** for M13's modest unclipped core and remains a cited starting point for brighter/clipped cores. **The realised pipeline was simpler than originally proposed:** GraXpert 0.9 → BXT Correct-Only → SPCC (G2V) → BXT Sharpen → SXT (Unscreen) → **split stretch: Bill's (Linked) on starless + SetiAstro Star Stretch on stars** → screen recombine → gentle NXT — i.e. the split-layer stretch replaced GHS/MAS + HDRMT for a modest set. Still to validate on a **bright/clipped-core** globular ([[M5-Rose]], [[M3]]): the Phase 4.2 HDRMT blend.
>
> 🔴 **Key correction from this run:** on fields with bright red/orange giants, keep BXT **Adjust Star Halos ≥ 0** — the originally-cited −0.10/−0.15 produces **red rings** on the red giants (see Phase 2).

> [!tip] Capture-side note (dynamic range)
> The core-glow problem is partly a *capture* problem. If a globular's core clips even in short subs, consider a **two-exposure set** (e.g. short + long) to HDR-compose later (Ron Brecher's M5 approach). For our standard single-exposure OSC sets, keep individual sub exposure modest so the brightest core stars stay unclipped — the tools below can lift a faint core but cannot recover clipped highlights.

---

## Phase 1: Frame Selection, Stacking & Initial Linear Cleanup

**Inherit [[OpenCluster-Workflow#Phase 1: Frame Selection, Stacking & Initial Linear Cleanup]] in full.** The rationale is identical (stars are the subject → cull bad subs *before* stacking) and only intensifies for a globular:

- **Frame selection** — tighten star metrics as in OpenCluster §1.1; a soft/trailed sub smears the already-crowded core.
- **WBPP — Drizzle 2×** (OpenCluster §1.2) — **strongly recommended here**: a globular is the densest possible point-source field, and drizzle is what separates tight pairs toward the core instead of letting them blur into the glow. ⚠️ Re-verify Image Solver **Pixel size = 3.76 µm** before every WBPP launch (silent reset gotcha — see [[RGB-Workflow#WBPP (Weighted Batch Pre-Processing)|the pixel-size warning]]).
- **DynamicCrop** (OpenCluster §1.3) — trim stacking edges; also crop bright field stars stuck on the frame edge (their halo/diffraction spikes bug the final crop — the [[Processing Omega Centauri in PixInsight and Lighthouse script|Omega Centauri clipping]] spends its last minutes on exactly this).
- **STF unlinked** (§1.4) + **GraXpert background extraction, linear** (§1.5) — a globular usually sits in a fairly clean field; a light gradient pass is normally enough.

---

## Phase 2: Linear Correction & Denoise

**Inherit [[OpenCluster-Workflow#Phase 2: Linear Correction & Denoise]]**, with two globular-specific cautions:

- **BlurXTerminator — Correct Only** (§2.1) then **Sharpen** (§2.2). ✅ realised on M13: Correct-Only took corner **ecc 0.50 → 0.33** (FWHM uniform ~1.9 px); Sharpen with **Sharpen Stars 0.10** (stars already tight → gentle) took FWHM **1.93 → 1.59 px**.
  - 🔴 **Adjust Star Halos = 0, NOT negative.** The earlier cited −0.10/−0.15 produced **red rings** around the bright orange giants — negative halo-adjust darkens the halo unevenly across channels and leaves a red rim on genuinely-red stars. At **0.00**, halos still fell **32%** on their own (PSF correction + Sharpen Stars 0.10 do it without ringing). Verify with `star_halos.py --against` — but note it is **colour-blind**: it scores halo *brightness* and will suggest a negative Adjust value even when the haloed stars are red giants. Cross-check star colour first. See [[Star-Halos]].
  - Still inspect the **core** at 1:1 after the sharpen pass: over-sharpening a dense core produces dark inter-star rings / a "gritty" look. Ease Stars to 0.05 if so (BXT is single-shot). M13 at 0.10 was clean.
- **Optional deconvolution deringing support** — if you ever run classic Deconvolution instead of BXT, build a **StarMask** first as the Local Deringing Support Image (Ron Brecher's M5 method). With BXT this is unnecessary.
- **NoiseXTerminator** — light, and **never before BXT**. A globular field is bright and low-noise; a heavy pass erases the faint background galaxies you can pixel-peep between the members. (Realised: NXT is applied *after* the split, on the starless — see §5.2 — not on the linear stack.)

---

## Phase 3: Colour Calibration

**Inherit [[OpenCluster-Workflow#Phase 3: Colour Calibration]]** — the cluster case is exactly what its SPCC settings were tuned for:

- **SPCC** with **White reference = G2V Star** (subject is the stars, rendered blue → white → orange relative to the Sun), sensor ASI2600MC Pro (Sony IMX571 QE), filter Optolong L-Pro, background reference from FindBackground. See OpenCluster §3.3.
- ⚠️ **Dense-core solve failure** — a globular is even denser than an open cluster, so the [[OpenCluster-Workflow#3.2 ImageSolver (skip if already solved)|astrometric-catalog gotcha]] is critical: a dense field **fails to solve on Gaia DR3/SP** (`RANSAC: Unable to find a valid set of star pair matches`). Use the **astrometric Gaia DR3 XPSD** (`gdr3-*.xpsd`), or **Online → Gaia DR2, limit-mag 16**. Full root cause: [[2026-06-01-Astrometric-Diagnosis]].
- **Manual BN + ColorCalibration fallback** — the [[Processing Omega Centauri in PixInsight and Lighthouse script|Omega Centauri clipping]] deliberately skips SPCC and does BackgroundNeutralization + ColorCalibration by hand (background-ROI preview + whole-cluster-ROI preview). Keep this only as a **fallback** when SPCC fails to converge on a field with too few catalog anchors — our pipeline stays SPCC-first.

---

## Phase 4: Stretch — Core-Glow Management (the crux)

This is where a globular diverges hardest from every other target. Do **not** use the generic linked `Bills_Stretch` from [[OpenCluster-Workflow#4.1 Bills_Stretch (linked)]] blindly on the **whole** image — it whitens bright cores. A globular needs a stretch that (a) preserves member-star colour and (b) protects the core from blowing out.

> [!success] Realised on M13 — split-layer stretch (simplest path for a modest, unclipped core)
> Rather than a single core-managed stretch (GHS/MAS) + HDRMT, M13 was **split first** (Phase 5.1) and each layer stretched with the right tool:
> - **`starless`** → **Bill's Stretch (Linked) V6, Stretch 0.10 · Clip 3.0 · Curve 1.00** — landed background median **0.101** (target 0.08–0.12), lifted the core glow (0.010→0.336, unclipped), and the Linked form kept SPCC colour. Bill's is safe *here* because the bright member stars are already in the other layer.
> - **`stars`** → **SetiAstro Star Stretch** (colour-preserving, auto black point) — held M13's core **below clip** (0.017%) so it stays *resolved stars*, not a white disc, and kept member colour (orange giant R/B 1.24, blue star B/R 1.46).
>
> This split **replaced §4.1's GHS/Arcsinh/MAS and §4.2's HDRMT** for a 21-frame set whose core never clipped (max ~36.6k ADU at 300 s). Keep §4.1/§4.2 below for a **bright or clipped-core** globular where the single-layer core-glow management still earns its keep — validate them on [[M5-Rose]]/[[M3]].

### 4.1 Colour-preserving stretch — pick one

| Option | Tool | Why / when | Starting point |
|---|---|---|---|
| **Primary** | **GeneralizedHyperbolicStretch (GHS)** | Explicitly "a good fit for globular clusters" — the symmetry point + local intensity let you lift the halo while holding the core. | Stretch on **luminance/lightness**, set **Symmetry Point (SP)** just left of the core-star peak, raise **Stretch (D)** in 2–3 gentle passes rather than one hard pull. See [GHS Astro](https://www.ghsastro.co.uk/). |
| Alt (colour) | **ArcsinhStretch** | Best at keeping the colour of *bright* stars (won't wash cores to white) — the classic globular choice. | Black point from a background preview; raise stretch factor until members are visible; if cores go white, **mask the star cores** during the stretch. |
| Alt (OSC) | **MultiscaleAdaptiveStretch (MAS)** | The [[Processing Omega Centauri in PixInsight and Lighthouse script|Neven clipping]] tool — drag a **background-reference** preview onto it; **contrast-recovery / intensity** sliders tame core glow directly. Answers the open [[Workflow-Gaps#MAS on OSC / Color Camera]] question — A/B it here. | Default stretched preview first; lower **contrast-recovery intensity** to kill core shine, then back off ~half so member stars stay visible. |

Whichever you choose, keep it **linked/colour-preserving** so SPCC's colour ratios survive.

### 4.2 HDRMultiscaleTransform — un-blow-out the core

The dedicated globular fix for a bright core, used lightly:

- Build a **core mask** (RangeSelection or GAME script on the brightest central region; feather it).
- **HDRMultiscaleTransform** targeting **Lightness**, **~6 layers**, mask on → apply to a **clone**, then **blend the compressed clone ~1:4 with the original** (Ron Brecher M5) — full-strength HDRMT flattens a globular into mush; the blend keeps it natural.
- Goal: resolve stars *through* the core, not a grey disc. Verify member stars are individually visible at the centre.

---

## Phase 5: Star Colour & Background

A globular **is** its stars, so star/starless separation is **optional** — its only jobs are (a) denoise the background without touching members and (b) colour-pop stars in isolation.

### 5.1 Star separation — optional, verify the core

- **StarXTerminator** with **Generate Star Image ✓**, **Unscreen Stars ✓**, **Large Overlap ✓** — ✅ realised on M13. The Unscreen-ON star image pairs with the **screen** recombine `~(~Starless*~Stars)` (§6.1), verified: `screen(starless, stars) = original` to 2.4e-8, **0 negatives**. Run it on the sharpened image. See [[OpenCluster-Workflow#5.1 Star Separation]].
- ✅ **Globular signature — ~88% of the core glow stays in `starless`.** SXT removes only *resolved* point sources; M13's dense unresolved core is real diffuse light and correctly remains in starless. So **`starless` is NOT empty** — it's a noise-dominated background *plus* the core glow. Consequence: denoise it (it's mostly noise) and stretch it **gently** (Phase 5.2 / 4). The `stars` layer carries the whole resolved cluster.
- ⚠️ **Verify the dense core after the split** — it can be partly hollowed or left as a residual blob. On M13 (OSC drizzle) it split cleanly with no dark holes where bright stars were removed. If a future core *is* damaged, **process star-inclusive** (skip separation) and do colour/saturation with masks instead.

### 5.2 Background & faint galaxies

- **SCNR + inversion trick** (invert → SCNR Green → re-invert) to clear green/magenta background tint. See [[OpenCluster-Workflow#5.2 Starless Background]].
- **NoiseXTerminator on `starless`** — ✅ realised on M13: it's noise-dominated (only the core glow is real), so a **full** pass is safe: HF Int 0.80 / HF Col 0.93 / **LF Int 0.55–0.70** (push LF harder than a nebula — no dust/filaments to protect) / LF Col 1.00 / Scale 2 / Iter 1, both separations ON → sky noise **−80%**, core glow untouched. Use `nxt_advisor.py` on the starless for the measured sliders.
- **Final gentle NXT on the recombine** — ✅ realised: after recombine, one **light, star-safe** pass (HF Int **0.50** / Iter **1**) knocked background grain **−44%** with **zero star loss** (410→411 detected). Preview on a background+faint-star patch; if faint members soften, drop HF Int to 0.3 or star-mask. (Cleaner alternative: NXT the *starless* harder before recombine — no stars to soften.)
- **Faint background galaxies** — globular fields are peppered with them (the [[Processing Omega Centauri in PixInsight and Lighthouse script|clipping]] pixel-peeps several). Protect them with the **galaxy-protected CurvesTransformation** recipe from [[OpenCluster-Workflow#5.2 Starless Background]] — **keep background median ≈ 0.08–0.12, do NOT clip the black point.** ✅ M13 landed bg **0.10** with the faint galaxies intact (a Bill's Clip of 3.0 left only 0.3% black-clip; raise to 3.2 for zero).

### 5.3 Star colour (the payoff)

Work on the **stars** image (or the whole image via a star mask if star-inclusive):

1. **Modified SCNR** (PixelMath variant — keeps more signal than stock SCNR) to remove **magenta / purple** star casts, then a touch of **green removal**. The [[Processing Omega Centauri in PixInsight and Lighthouse script|clipping]] uses *inverse magenta removal* (invert → strip green-that-was-magenta → re-invert) — same idea. Touches [[Workflow-Gaps#CorrectMagentaStars on OSC Narrowband|the magenta-stars gap]].
2. **Staged saturation** — **CurvesTransformation → Saturation (S)** in 2–3 gentle passes rather than one big push, with a **luminosity/star mask** so only the members are affected and the background stays neutral (the clipping's luminosity-mask → vibrance step). **Push saturation harder on the brightest members** to separate the blue (young/blue-straggler) from orange (red-giant) populations — the defining look of a good globular.
3. Keep it honest — colour is already SPCC-calibrated; over-saturating reads as fake.

---

## Phase 6: Recombination & Final Polish

### 6.1 Recombine (if separated)

- **PixelMath screen form** `~(~Starless * ~Stars)` — avoids clipping the bright core (preferred over additive). See [[OpenCluster-Workflow#6.1 Recombine]].

### 6.2 LocalHistogramEqualization — *more* useful here than on open clusters

Unlike open clusters (where [[OpenCluster-Workflow#6.2 LocalHistogramEqualization (LHE)|LHE is used sparingly]]), a globular **benefits** from LHE to bring out core structure and depth:

- **Kernel Radius ~100, Contrast Limit ~1.3, Amount 0.5** (nightskypics M92 values) — mask the background so it only sharpens the cluster body, not empty sky. See [[LHE-Reference]].
- Alternative gentle sharpen: **MultiscaleLinearTransform**, layers 2–3, ~0.05 strength each, core-focused mask (Ron Brecher M5).

### 6.3 Colour-space + Export

- **ICCProfileTransformation → sRGB IEC61966-2.1** (Relative Colorimetric), then final black-point and 16-bit TIFF / high-quality JPEG. See [[OpenCluster-Workflow#6.3 Colour-Space Conversion]].
- Optional final **NoiseXTerminator** at 1:1 to clean residual background colour noise (clipping's last step) — the resolved core needs none.

---

## Notes & awareness

- **Open vs globular divergence** — three deltas vs [[OpenCluster-Workflow]]: (1) **core-glow management** (Phase 4.2 HDRMT + core-protected stretch) — the crux, absent from open clusters; (2) **stretch choice** (GHS/Arcsinh/MAS for colour+DR, not generic linked stretch); (3) **LHE is encouraged, not avoided**.
- **Star separation is optional** — the cluster is stars; only separate to isolate background denoise / star colour. Always verify the core survived.
- **Core clipping is unrecoverable** — a capture problem, not a processing one (see the capture-side callout). Modest sub exposures beat any core-recovery tool.
- **Manual BN+CC and the Lighthouse script** (from the source clipping) are noted as *reference/fallback*, not adopted — we stay SPCC-first with our validated icon set, and Lighthouse is Patreon-gated.
- **Validate + backfill** — ✅ **done for the modest-core path on [[M13-Hercules]]** (2026-07-06): realised values filled in, success banner added. **Still open:** the **bright/clipped-core path** (Phase 4.1 GHS/MAS + Phase 4.2 HDRMT) — validate on [[M5-Rose]] / [[M3]], ideally with a short+long HDR set. Gap entry [[Workflow-Gaps#Globular Cluster Core / Glow Processing — Missing Workflow]] can be narrowed to the HDR-core case.

## Sources

- [[Processing Omega Centauri in PixInsight and Lighthouse script]] — Neven Krčmarek (OSC RGB globular, MAS + star colour + magenta removal) — the seed resource.
- [Messier 92 — ASIAir to PixInsight (nightskypics)](https://nightskypics.com/messier-92-processing-a-globular-cluster-from-asiair-to-pixinsight/) — GHS, StarXTerminator unscreen, Modified SCNR, LHE values.
- [Ron Brecher — M5 (Astrodoc)](https://astrodoc.ca/m5-2019/) — HDRComposition + HDRMultiscaleTransform core blend, star-mask deconvolution support.
- [GHS Astro](https://www.ghsastro.co.uk/) — Generalized Hyperbolic Stretch reference (also in [[Resources#🛠️ Logiciels & plugins]]).

## Voir aussi

- [[OpenCluster-Workflow]] — parent workflow (open clusters, validated on Mel 111)
- [[HDR-Workflow]] — MAS + HDRMultiscaleTransform detail
- [[RGB-Workflow]] — broadband base pipeline
- [[Workflow-Gaps]] — open questions (MAS-on-OSC, magenta stars)
