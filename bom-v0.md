# Bill of Materials — V0

V0 is the **bench prototype**: the minimum hardware needed to get a camera
pointed at a stove and start collecting labeled footage. It deliberately omits
the thermal sensor, which is a V2 differentiator rather than a V0 necessity.

| Part | Spec | Qty | Est. |
|---|---|---|---|
| Seeed XIAO ESP32S3 **Sense** | camera, mic, microSD on-board; 21 × 17.5 mm | 1 | $16 |
| microSD card | 32 GB, raw data logging | 1 | $8 |
| SHT40 breakout | humidity/temp, steam-onset signal | 1 | $5 |
| Borosilicate disc | 20 mm ⌀ × 1 mm, buy a 10-pack | 10 | $9 |
| Silicone O-ring | 20 mm, seats the glass | 5 | $4 |
| Heat-set inserts | M2 ×4, M2.5 ×4, M3 ×4 | kit | $12 |
| Socket screws | M2×6, M2.5×12, M3×16 | kit | $10 |
| Right-angle USB-C cable | 2 m | 1 | $9 |
| USB power supply | 5 V 3 A | 1 | $10 |
| Piezo buzzer + WS2812 LED | local alert | 1 | $4 |
| Wall anchors + screws | #8 × 1.5 in | 2 | $3 |
| **Total** | | | **~$90** |

Filament for all printed parts is a few dollars on top (~145 g for the full V1
set, ~15 g for the V0 cradle).

## Get the board name right

It is the **XIAO ESP32S3 Sense** from Seeed Studio. Searching variations will
return generic ESP32-CAM boards instead, which have a worse camera and worse
thermal behaviour above a stove.

The camera, microphone, and microSD slot are all on the Sense daughterboard.
There is no separate camera module to wire up.

> **Note:** Seeed has been transitioning the Sense from the OV2640 to the
> OV3660 sensor. Either may ship. Both work with the same example code.

## Deferred to V2

| Part | Spec | Est. | Why deferred |
|---|---|---|---|
| MLX90640 thermal camera | Adafruit 4469, 110° × 70° FoV, 25.8 × 17.8 × 10.5 mm | $75 | 45% of BOM cost; nothing in early data collection depends on it |

The thermal sensor is genuinely valuable — steam and smoke look nearly
identical in RGB but are completely different in heat, and it gives burner
state and pot temperature for free. It is the strongest technical
differentiator on the roadmap. It is just not needed to prove the concept.

**Keep the thermal aperture in the V1 front plate regardless.** It costs
nothing to print and means adding the sensor later doesn't require a new
enclosure. Cover it with tape until then.

If buying it: get the **110° × 70°** version (Adafruit 4469), not the 55° × 35°
(4407). The narrow one will not cover a cooktop from hood height.

## Tools

- Soldering iron with a heat-set insert tip
- Calipers (verify the camera lens offset when the board arrives)
- 3D printer — ASA/PC preferred, PETG acceptable
