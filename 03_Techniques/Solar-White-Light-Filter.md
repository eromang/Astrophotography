---
title: "Solar White-Light Filter — Build & Safety"
type: technique
created: 2026-08-06
status: build-pending
tags:
  - technique
  - technique/solar
---

# Solar White-Light Filter — Build & Safety

DIY front-aperture solar filter for the [[RedCat-51]], built from Baader AstroSolar Safety Film
OD 5.0. Covers the film handling rules, the cell geometry, the acceptance test, and the field
protocol.

> [!danger] The filter goes in FRONT of the objective. Always. No exception.
> A filter at the eyepiece or in the imaging train sits behind the full concentrated light cone of
> the objective. It will crack, and whatever is behind it — eye or sensor — is destroyed in the same
> second. The only safe position is over the entrance aperture, before any glass.

---

## Material

| Item | Value |
|---|---|
| Film | Baader AstroSolar Safety Film, **visual OD 5.0** |
| Baader part number | **2459281** |
| Sheet size | 200 × 290 mm (A4) |
| Price / source | 37,90 € + 9,90 € port — Astroshop, ordered 2026-08-06 |
| Transmission | ~1/100 000 visible, UV and IR blocked |
| Ships with | Build instructions (*Bauanleitung*) + cutting template (*Schneidevorlage*) |

> [!warning] Never substitute the photographic film
> Baader also sells **AstroSolar Photo Film OD 3.8** (ND 3.8). It passes ~150× more light and is
> **forbidden for any visual use**. On Amazon and general retailers the two are routinely mixed up
> under near-identical titles. The manufacturer part number is the only reliable discriminator:
> **2459281 = visual OD 5.0**.

---

## Film handling rules

These come before any cutting. The first one is the only mistake that actually costs image quality.

- **Never tension the film.** It must sit loose, slightly bowed. Wrinkles are normal and have no
  effect on the image; tension deforms the wavefront and destroys definition.
- **No front or back** — coated identically on both sides, it cannot be mounted the wrong way round.
- **Never touch the surface.** Handle by the edges, inside its shipping paper.
- **Never clean it.** No cloth, no blower, no liquid.
- **Cut through the shipping paper sandwich** — scissors, all three layers together, film never
  exposed.
- **Adhesives:** thin double-sided tape or white glue. **No cyanoacrylate, no solvent-based glue**
  (vapours attack the coating), **no hot-glue gun in contact with the film** (heat deforms it).

---

## Cell geometry — [[RedCat-51]]

| Dimension | Value | Source |
|---|---|---|
| Dew shield outer diameter | **80 mm** (circumference 255 mm → 81,2 mm) | [[RedCat-51#Specifications]] |
| Objective | 51 mm | — |
| Skirt inner diameter | **82 mm** | OD + clearance, felt-lined to 1 mm |
| Skirt depth | **25–30 mm** | below 25 mm it rocks and works loose |
| Front ring inner diameter | **58 mm** | covers 51 mm with centring margin |
| Front ring outer diameter | 100–110 mm | gluing surface |
| Film piece | **90 × 90 mm** | 58 mm opening + 15 mm bonded margin all round |

> [!important] Measure before cutting
> 80 mm is the catalogue figure. Verify the actual dew shield with a caliper, **extended to the
> 305 mm position**, and build to the measured value.

Never reduce the front opening below 51 mm — that stops the telescope down, costing resolution and
lengthening exposures for no benefit. Larger than 58 mm is harmless.

### Option A — convert the original RedCat front cap

By far the most rigid: the fit is correct by construction and the retention is the one William
Optics designed. Cut a ~58 mm opening in the centre of the cap and bond the film inside, loose,
overlapping 15 mm all round.

⚠️ **Irreversible.** Confirm the cap is available as a spare part before cutting.

The [[TS-Dew-Shield-Cap]] (95–125 mm) and [[TS-Bahtinov-Mask]] (85–120 mm) cannot serve as donors —
both are sized for the [[Celestron-NexStar-90SLT]] and are far too large for 80 mm.

### Option B — card cell

Materials: 3–5 mm foam board (rings), thin card such as a cereal box (skirt), craft knife, compass,
thin double-sided tape, 1 mm self-adhesive felt, black gaffer tape.

1. Measure the dew shield with a caliper, extended.
2. **Skirt:** wrap 3 turns of thin card **around the dew shield itself**, with a sheet of paper
   interleaved as a release layer. Glue between turns. This produces a cylinder at exactly the right
   diameter — more reliable than any calculation.
3. **Rings:** two discs, 105 mm outer, 58 mm inner.
4. **Sandwich:** double-sided tape on ring 1 → lay the film down **without pulling it** (let it
   ripple) → ring 2 on top, finger pressure on the periphery only.
5. Bond the ring assembly to the skirt. Black gaffer over the whole joint.
6. Self-adhesive felt inside the skirt for a firm, smooth fit.

### Second cell — [[Celestron-NexStar-90SLT]] (optional)

The A4 sheet has enough material for a second cell. The NexStar's 90 mm aperture at 1250 mm gives
**0,62 "/px** with the [[ASI2600MCPro]] — a **~3060 px** solar disk against **~613 px** on the
RedCat. Much better for sunspot detail. The [[TS-Dew-Shield-Cap]] (95–125 mm) is a plausible donor
cell for this scope. Not the primary rig for a time-critical event, but worth building once the
RedCat cell is done.

---

## Acceptance test — run before every use

Indoors, filter mounted, look **through** the film toward a halogen lamp or bright sky.

| Observation | Action |
|---|---|
| No point of light visible | ✅ pass |
| One or two isolated pinholes | Black them out with permanent marker, both sides |
| Scratches, cracked creases, more than a few holes | ❌ **discard and rebuild** |

Then the mechanical test: cell mounted on the OTA, turn the telescope face-down and shake firmly.
Any movement means it does not go on sky. A cell that departs in a gust with the camera at prime
focus destroys the sensor.

---

## Field protocol

- Mount the dew shield **extended** (305 mm position) before fitting the cell.
- The RedCat dew shield slides on a friction fit — keep the cell light. Card, yes; glass, no.
- **Cap and tape the [[UniGuide-32mm]].** The [[ASI385MC]] behind an unfiltered objective pointed at
  the Sun is destroyed in seconds. Guiding stays off for solar work.
- **Filter fitted before pointing at the Sun, never after.**
- Never leave a telescope pointed at the Sun unattended.

---

## Related

- [[2026-08-12-Capture]] — the session this was built for
- [[Capture-Planning-Rules]] — operational rules, weather gate, mount safety
- [[RedCat-51]] · [[ASI2600MCPro]] · [[UniGuide-32mm]]
