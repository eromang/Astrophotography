---
title: "Perseids from the Tuntange Balcony"
type: technique
tags:
  - technique
  - technique/planning
---

# Perseids from the Tuntange Balcony

Geometry and expected yield for the Perseid maximum seen from the balcony's constrained horizon.
Computed for the night of **12–13 August 2026** (new Moon), but the conclusions are structural and
hold for any year — the radiant sits in the same place relative to the building every August.

Companion to [[Capture-Planning-Rules]] and [[Dark-Sky-Sites]].

---

## The radiant is blocked all night — and it doesn't matter much

Perseid radiant at maximum: **RA 03h 13m, Dec +58,1°**. At latitude 49,7° that declination is
**circumpolar** (the limit is 40,3°), so the radiant never sets. But the balcony only sees
**az 120°–302°**, and the radiant spends the entire night in the north-east:

| Time | Radiant alt | Radiant az | Balcony | sin(h) rate factor |
|------|------------|-----------|---------|--------------------|
| 22:00 | 22,5° | 21° | ❌ blocked | 0,38 |
| 00:00 | 31,7° | 35° | ❌ blocked | 0,53 |
| 02:00 | 44,6° | 47° | ❌ blocked | 0,70 |
| 04:00 | 59,8° | 54° | ❌ blocked | 0,86 |
| 05:00 | 67,7° | 54° | ❌ blocked | 0,93 |

It never enters the window. Not once, at any hour, in any year.

> [!info] A blocked radiant does not mean no meteors
> Meteors do not appear *at* the radiant — they appear all over the sky and **radiate away from it**.
> The radiant only has to be above the true horizon for the shower to be active, and being
> circumpolar it always is. What the building costs you is **sky area**, not the shower.
>
> Meteors close to the radiant are foreshortened into short stubs. The long, dramatic trails appear
> **60°–100° away** from it — and that is exactly where the balcony looks.

## What the balcony can see

**43% of the sky hemisphere** (8 884 of 20 626 sq deg), all of it in the ESE → S → WNW arc.

Angular distance from the radiant to the accessible sky, and the resulting trail-length factor
(`sin` of that distance — 1,00 means a meteor crosses the field at full length):

| Direction / field | Distance from radiant | Trail-length factor |
|---|---|---|
| Due S, alt 45° | 73°–89° | **0,96–1,00** |
| SW, alt 40° | 88°–102° | **0,98–1,00** |
| Veil / Cygnus Loop | 68° | 0,92 |
| NGC 7000 | 55° | 0,82 |

The balcony's open southern sector sits in the **optimal trail-length zone**. Geometrically this is a
good place to photograph Perseids. The limitation is purely how much sky you lose to the building.

## Expected yield — the instrument is what decides

This is the part that matters, and it is not intuitive. At the peak, with the radiant around 45°,
the whole-sky rate is roughly **60 meteors/hour**. What lands inside a given frame scales with the
frame's share of the sky:

| Setup | FOV | sq deg | % of sky | In frame /h | Recorded /h * | Per 5 h night |
|---|---|---|---|---|---|---|
| **[[RedCat-51]] 250 mm** + [[ASI2600MCPro]] | 5,4° × 3,6° | 19 | 0,1% | 0,06 | 0,01 | **0,1** |
| 55 mm on APS-C | 24° × 16° | 389 | 1,9% | 1,1 | 0,23 | 1,1 |
| **18 mm on APS-C** | 66° × 47° | 3 105 | 15,1% | 9,0 | 1,8 | **9** |
| 15 mm on APS-C | 76° × 55° | 4 184 | 20,3% | 12,2 | 2,4 | 12 |
| 11 mm ultra-wide | 94° × 71° | 6 628 | 32,1% | 19,3 | 3,9 | 19 |

\* Only the brightest ~20% of the visual population registers on a short wide-field sub (fast lens,
ISO 1600–3200, 15–20 s). Order-of-magnitude estimate, not a promise.

> [!important] The RedCat 51 is not a meteor instrument
> It covers **0,1% of the sky**. Expected catch is **~0,3 meteors across a whole peak night** — one
> good night in three. This cuts both ways, and the second way is the useful one:
> **narrow-field deep-sky imaging is essentially immune to Perseid contamination.** There is no
> reason to avoid imaging on peak night, and no reason to inspect subs for trails.
>
> The corollary: a wide lens is not a marginal improvement, it is a **~100× difference**. 18 mm
> versus 250 mm is the entire question.

## Practical setup — run both at once

The balcony's advantage is that the [[RedCat-51]] rig runs unattended on the [[iOptron-CEM26]] once
guiding is stable. A second camera on a static tripod costs nothing but the setup time.

| | |
|---|---|
| **Camera** | [[Fuji-X-T20]] or [[Nikon-D5300]] — whichever has the widest lens |
| **Lens** | widest available, at or near maximum aperture (f/2,8 if possible) |
| **Mount** | static tripod — **no tracking**; trailed stars are fine and expected |
| **Aim** | az ~200°, alt ~50° — the open SSW sector, ~75–90° from the radiant |
| **Exposure** | 15–20 s, ISO 1600–3200, manual focus on a bright star |
| **Interval** | continuous, intervalometer or in-camera interval timer |
| **Frames** | shoot all night; one frame in ~30 will hold a meteor at 18 mm |

Point **away** from the radiant, not toward it. The instinct is to aim NE — which the balcony forbids
anyway — but trails there are short stubs. The southern sector gives full-length trails, and it is
the only sector available.

Composite the results by stacking with **maximum** blending on the meteor frames only, over a single
tracked or averaged background. Do not sigma-clip: that is the one operation guaranteed to delete
every meteor you caught.

## Verdict

| Question | Answer |
|---|---|
| Is the radiant visible from the balcony? | **No** — az 21°–55° all night, permanently outside the 120°–302° window |
| Are Perseids observable anyway? | **Yes** — meteors appear far from the radiant, and the open S/SW sector is in the optimal trail zone |
| With the RedCat 51? | **No** — ~0,3 per night. Not worth planning around |
| With a wide lens on a tripod? | **Yes** — ~9 recorded over 5 h at 18 mm, more at 11–15 mm |
| Does it interfere with a deep-sky session? | **No** — and the two run in parallel at zero cost |

## Related

- [[Capture-Planning-Rules]] — weather gate, balcony horizon caveats
- [[Dark-Sky-Sites]] — the verified balcony horizon profile
- [[Fuji-X-T20]] · [[Nikon-D5300]] — wide-field bodies
- [[2026-08-11-Capture]] — where the original over-estimate of meteor contamination was corrected
