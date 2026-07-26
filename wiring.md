# Wiring — V0

Generated schematic: [`electronics/loci_vision_v0.kicad_sch`](../electronics/loci_vision_v0.kicad_sch)

![schematic](images/schematic-v0.png)

## Connections

| XIAO pin | GPIO | To | Net |
|---|---|---|---|
| D4 | GPIO5 | SHT40 SDA | `SDA` |
| D5 | GPIO6 | SHT40 SCL | `SCL` |
| D0 | GPIO1 | WS2812B DIN | `LED_DIN` |
| D1 | GPIO2 | Buzzer + | `BUZZ` |
| 3V3 | — | SHT40 VDD | `+3V3` |
| 5V | — | WS2812B VDD | `+5V` |
| GND | — | all grounds | `GND` |

The camera, microphone, and microSD are on the Sense daughterboard and connect
through the board-to-board connector. They are **not** part of this wiring.

## Pin selection rationale

The XIAO ESP32S3 breaks out 11 GPIO across 14 pins at 2.54 mm pitch. Three of
them — **D2, D6, D7** — carry boot-time or system duties and should be avoided
for general peripherals. D0, D1, D3, and D4 are among the safe picks.

Every pin used here is from the safe set. I²C lands on the hardware default
pair (SDA = GPIO5 = D4, SCL = GPIO6 = D5), so no bus remapping is needed.

## Notes

**WS2812B over a plain RGB LED.** One data line instead of three, and it gives
green/amber/red status from a single GPIO.

**Buzzer drive.** A small piezo runs directly off a GPIO. For more volume, add
an NPN transistor (e.g. 2N2222) with a 1 kΩ base resistor. Not required for V0.

**Power.** Everything runs from the USB-C connector on the XIAO. The 3V3 and 5V
pins are typed `power_out` in the schematic because the module genuinely
sources them — this is also what makes ERC see the power nets as driven without
needing `PWR_FLAG` symbols.

**No-connect flags.** The eight ✕ marks are deliberate, marking unused XIAO
GPIO and the LED's DOUT (nothing is chained after a single LED). Delete one to
free that pin.

## Verification

The schematic is generated and machine-checked rather than hand-drawn. Checks
that run before it will export:

- every net label lands exactly on a pin connection point
- every coordinate is an exact multiple of the 1.27 mm connection grid
- pin numbers 1–14 present with no duplicates
- pin electrical types and shapes drawn from KiCad's allowed sets
- every placed `lib_id` resolves to a symbol in `lib_symbols`
- no two pins occupy the same point
- every net has at least two endpoints

KiCad ERC: **0 errors**.

To regenerate after changing a pin assignment, edit the tables at the top of
`electronics/gen_kicad.py` and run it. Do not hand-edit the `.kicad_sch`.
