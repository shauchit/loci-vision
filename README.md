# Loci Vision

A stovetop camera that warns you *before* the pot boils over.

Loci Vision mounts above a cooktop and watches what you're cooking. Instead of
classifying a single frame as "burning" or "not burning," it reads the last
30–60 seconds of video and predicts whether a boil-over or scorch event is
about to happen — the foam line climbing a pot wall, bubble density
accelerating, the first wisp of smoke. The goal is a warning with enough lead
time to actually do something about it.

> **Status: pre-hardware.** The enclosure and electronics are designed and
> verified in CAD; nothing has been physically built or tested yet. See
> [Roadmap](#roadmap) for what is and isn't done.

---

## Why this framing

Most "smart kitchen" cameras answer *"is something wrong right now?"* That's too
late to be useful — by the time milk is visibly over the rim, it's on your
stove. Framing it as a **time-to-event prediction** over a rolling window
changes the target from classification to forecasting, and it's the only
framing where "warn before it happens" is well defined.

That reframing is the core technical bet of the project.

## Repository layout

```
mechanical/     Parametric enclosure design (Python → STL)
  src/          Source models, fully parametric
  stl/          Printable meshes, v0 and v1
electronics/    KiCad schematic + symbol library (generated, not hand-drawn)
firmware/       (not yet written)
docs/           Bill of materials, wiring reference, images
```

## Hardware

**V0 — bench cradle.** An open, printable stand that holds the board at a slight
downward tilt so the camera can be pointed at a stove for data collection.
Deliberately minimal: the point of V0 is to start collecting footage, not to
look like a product.

![V0 cradle](docs/images/cradle-v0.png)

**V1 — sealed enclosure.** Five printed parts designed for the environment a
cooktop actually presents: aerosolized grease, steam, and sustained heat.

![V1 enclosure](docs/images/enclosure-v1.png)

Design decisions worth calling out:

- **Sealed, no vents.** Vents above a stove act as a chimney and pull grease
  onto the PCB. The board dissipates under 1 W, which the walls shed fine.
- **Sacrificial glass window.** A 20 mm borosilicate disc held by a removable
  retainer, so the optical surface can be wiped or replaced without touching
  the enclosure.
- **Conical apertures, not straight bores.** A cylindrical hole through a 4 mm
  plate acts as a field stop. The apertures open faster than the sensors can
  see, verified by ray casting (see below).
- **Separate IR path with no glass.** Glass is opaque to long-wave IR. The
  thermal aperture is open, with a rebate for a thin polyethylene film that
  passes LWIR while keeping grease out.
- **No pan/tilt gimbal.** Moving parts in a grease environment fail, and a
  panning camera can be aimed the wrong way when the event happens. A wide
  fixed lens covers the whole cooktop with zero mechanism.

## Everything is generated, and everything is checked

Both the enclosure and the schematic are produced by scripts, not drawn by
hand. Neither will export if its checks fail.

**Mechanical** (`mechanical/src/enclosure_v1.py`) runs 20 assertions before
writing any STL — optical clearance, board fit, fastener wall thickness,
aperture-to-sensor concentricity, retainer interference. Every sourced
dimension lives in one `DIMS` dict with its datasheet cited beside it, so a
spec correction is a one-line change.

Field of view is verified by **ray casting** through the assembled model rather
than by trusting the arithmetic:

```
RGB circular cone sweep
   half-angle 60 deg  (full FoV 120 deg):  clear
   half-angle 65 deg  (full FoV 130 deg):  clear
   half-angle 68 deg  (full FoV 136 deg):  48 rays blocked
```

**Electronics** (`electronics/gen_kicad.py`) emits the KiCad symbol library and
a fully wired schematic as text, then validates: S-expression well-formedness,
pin numbering, electrical types, and — most importantly — that every net label
lands *exactly* on a pin connection point and every coordinate sits on the
1.27 mm connection grid. Off-grid geometry is the classic KiCad trap where
wires look connected but aren't.

![V0 schematic](docs/images/schematic-v0.png)

Passes ERC with 0 errors.

## Getting started

```bash
# Regenerate the enclosure STLs
pip install trimesh manifold3d shapely numpy
python mechanical/src/enclosure_v1.py

# Regenerate the KiCad files
python electronics/gen_kicad.py
```

Print settings: ASA or PC preferred (a range hood can exceed 60 °C ambient and
PLA creeps at ~55 °C). PETG at 0.2 mm, 4 walls, 20% gyroid is acceptable. No
supports required on any part.

See [`docs/bom-v0.md`](docs/bom-v0.md) for the parts list and
[`docs/wiring.md`](docs/wiring.md) for pin assignments.

## Roadmap

- [x] V1 enclosure, parametric and verified
- [x] V0 bench cradle
- [x] V0 schematic, ERC clean
- [ ] Order parts, print, breadboard
- [ ] Firmware: camera stream + sensor bring-up
- [ ] **Collect a labeled dataset of real cooking events** ← the actual bottleneck
- [ ] Temporal model: rolling window → time-to-event
- [ ] Thermal sensor fusion (V2)
- [ ] Custom carrier PCB (V2)

The dataset is the hard part and the part nobody can copy. No public dataset of
milk boiling over exists; every training example has to be manufactured and
cleaned up after.

## Not a safety device

Loci Vision is a cooking assistant that reduces mess and ruined food. It is
**not** a fire prevention or fire suppression device and does not replace a
smoke detector.

## License

Copyright © 2026. All rights reserved.

*(No open-source license is granted yet. If you'd like to use any of this,
open an issue.)*
