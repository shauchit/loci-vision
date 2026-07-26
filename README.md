# Loci Vision

A stovetop camera that warns you *before* the pot boils over.

Loci Vision mounts above a cooktop and watches what you're cooking. Instead of
classifying a single frame as "burning" or "not burning," it reads the last
30-60 seconds of video and predicts whether a boil-over or scorch event is about
to happen: the foam line climbing a pot wall, bubble density accelerating, the
first wisp of smoke. The goal is a warning with enough lead time to act on.

**Status: pre-hardware.** Enclosure and electronics are designed and verified in
CAD. Nothing has been physically built or tested yet.

## Why this framing

Most smart-kitchen cameras answer "is something wrong right now?" That's too
late to be useful. By the time milk is visibly over the rim, it's on your stove.
Framing it as time-to-event prediction over a rolling window changes the target
from classification to forecasting, and it's the only framing where "warn before
it happens" is well defined. That reframing is the core technical bet.

## Layout

    mechanical/    parametric enclosure models and printable STLs
    electronics/   KiCad schematic and symbol library
    docs/          bill of materials, wiring reference

## Hardware

V0 is an open bench cradle for data collection. V1 is a five-part sealed
enclosure designed for the cooktop environment:

- Sealed, no vents. Vents above a stove act as a chimney and pull aerosolized
  grease onto the PCB. The board dissipates under 1 W, which the walls shed.
- Sacrificial glass window, held by a removable retainer so the optical surface
  can be wiped or replaced without touching the enclosure.
- Conical apertures, not straight bores. A cylindrical hole through a 4 mm plate
  acts as a field stop. Verified by ray casting through the assembled model:
  the RGB path is clear to 130 degrees against a 120 degree target.
- Separate glass-free IR path. Glass is opaque to long-wave IR, so the thermal
  aperture is open with a rebate for LWIR-transparent film.
- No pan/tilt gimbal. Moving parts in a grease environment fail, and a panning
  camera can be aimed the wrong way when the event happens.

## Electronics

Built around the Seeed XIAO ESP32S3 Sense. The schematic is generated from a
script rather than hand-drawn, and validated before export: pin numbering,
electrical types, every net label landing exactly
mkdir -p ~/Documents/loci-vision/{electronics,docs/images,docs/src,mechanical/src,mechanical/stl/v0,mechanical/stl/v1,firmware}
cd ~/Documents/loci-vision
D=~/Downloads

mv $D/README.md .
mv $D/LICENSE.txt LICENSE
mv $D/gitignore.txt .gitignore
mv $D/bom-v0.md $D/wiring.md docs/
mv $D/loci_vision_v0.kicad_sch $D/loci_vision.kicad_sym $D/gen_kicad.py electronics/
mv $D/enclosure_v1.py $D/cradle_v0.py mechanical/src/
mv $D/render_previews.py docs/src/
mv $D/v0_cradle.stl mechanical/stl/v0/cradle.stl
mv $D/v1_front_plate.stl mechanical/stl/v1/front_plate.stl
mv $D/v1_rear_shell.stl mechanical/stl/v1/rear_shell.stl
mv $D/v1_wedge_bracket.stl mechanical/stl/v1/wedge_bracket.stl
mv $D/v1_window_retainer.stl mechanical/stl/v1/window_retainer.stl
mv $D/v1_ir_frame.stl mechanical/stl/v1/ir_frame.stl
mv $D/enclosure-v1.png $D/cradle-v0.png $D/schematic-v0.png docs/images/

ls -R
git init -b main
git add .
git commit -m "Initial commit: enclosure, schematic, and project overview"
git remote add origin https://github.com/YOUR_USERNAME/loci-vision.git
git push -u origin main
mkdir -p ~/Documents/loci-vision/{electronics,docs/images,docs/src,mechanical/src,mechanical/stl/v0,mechanical/stl/v1,firmware}
cd ~/Documents/loci-vision
D=~/Downloads
mv $D/README.md .
mv $D/LICENSE.txt LICENSE
mv $D/gitignore.txt .gitignore
mv $D/bom-v0.md $D/wiring.md docs/
mv $D/loci_vision_v0.kicad_sch $D/loci_vision.kicad_sym $D/gen_kicad.py electronics/
mv $D/enclosure_v1.py $D/cradle_v0.py mechanical/src/
mv $D/render_previews.py docs/src/
mv $D/v0_cradle.stl mechanical/stl/v0/cradle.stl
mv $D/v1_front_plate.stl mechanical/stl/v1/front_plate.stl
mv $D/v1_rear_shell.stl mechanical/stl/v1/rear_shell.stl
mv $D/v1_wedge_bracket.stl mechanical/stl/v1/wedge_bracket.stl
mv $D/v1_window_retainer.stl mechanical/stl/v1/window_retainer.stl
mv $D/v1_ir_frame.stl mechanical/stl/v1/ir_frame.stl
mv $D/enclosure-v1.png $D/cradle-v0.png $D/schematic-v0.png docs/images/
