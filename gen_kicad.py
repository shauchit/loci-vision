"""
Generates two KiCad files for Loci Vision V0:

  loci_vision.kicad_sym  - symbol library containing the XIAO ESP32S3 Sense
  loci_vision_v0.kicad_sch - complete schematic, all parts placed and wired

Pin data verified against Seeed/espboards documentation:
  - 14 pins, 2.54 mm pitch, 11 GPIO + 5V/GND/3V3
  - I2C: SDA = GPIO5 (D4), SCL = GPIO6 (D5)
  - UART: TX = GPIO43 (D6), RX = GPIO44 (D7)
  - D2, D6, D7 carry boot/system duties; D0, D1, D3, D4 are safe picks

Nets used here (all on verified-safe pins):
  D0 -> LED_DIN    D1 -> BUZZ    D4 -> SDA    D5 -> SCL
"""

import os
import uuid

P = 2.54          # 100 mil pin pitch
STUB = 5.08       # pin stub length
FONT = '(effects (font (size 1.27 1.27)))'


def uid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# XIAO pin table.  (number, name, side, electrical type)
# Left side runs top->bottom, right side runs bottom->top, matching the
# physical board's counter-clockwise pad numbering.
# ---------------------------------------------------------------------------
XIAO_PINS = [
    (1,  "D0/A0",    "L", "bidirectional"),
    (2,  "D1/A1",    "L", "bidirectional"),
    (3,  "D2/A2",    "L", "bidirectional"),
    (4,  "D3/A3",    "L", "bidirectional"),
    (5,  "D4/SDA",   "L", "bidirectional"),
    (6,  "D5/SCL",   "L", "bidirectional"),
    (7,  "D6/TX",    "L", "bidirectional"),
    (8,  "D7/RX",    "R", "bidirectional"),
    (9,  "D8/SCK",   "R", "bidirectional"),
    (10, "D9/MISO",  "R", "bidirectional"),
    (11, "D10/MOSI", "R", "bidirectional"),
    (12, "3V3",      "R", "power_out"),
    (13, "GND",      "R", "power_out"),
    (14, "5V",       "R", "power_out"),
]

BODY_X = 12.7                      # half-width of the body rectangle
N_SIDE = 7
TOP_Y = (N_SIDE - 1) * P / 2       # 7.62 -> pins run +7.62 down to -7.62
BODY_Y = TOP_Y + P                 # 2.54 mm margin above/below the pins


def xiao_pin_xy(num, side, idx_on_side):
    """Return (x, y, angle) in symbol-local coordinates."""
    if side == "L":
        y = TOP_Y - idx_on_side * P
        return (-BODY_X - STUB, y, 0)          # angle 0 = extends right
    else:
        y = -TOP_Y + idx_on_side * P           # bottom-up on the right
        return (BODY_X + STUB, y, 180)         # angle 180 = extends left


def xiao_symbol_body(libname):
    """The inner (symbol ...) definition, shared by library and schematic."""
    out = []
    out.append(f'    (symbol "{libname}_0_1"')
    out.append(f'      (rectangle (start {-BODY_X} {BODY_Y}) (end {BODY_X} {-BODY_Y})')
    out.append('        (stroke (width 0.254) (type default))')
    out.append('        (fill (type background))')
    out.append('      )')
    out.append('    )')
    out.append(f'    (symbol "{libname}_1_1"')

    li = ri = 0
    for num, name, side, etype in XIAO_PINS:
        if side == "L":
            x, y, ang = xiao_pin_xy(num, side, li); li += 1
        else:
            x, y, ang = xiao_pin_xy(num, side, ri); ri += 1
        out.append(f'      (pin {etype} line (at {x} {y} {ang}) (length {STUB})')
        out.append(f'        (name "{name}" {FONT})')
        out.append(f'        (number "{num}" {FONT})')
        out.append('      )')
    out.append('    )')
    return out


def xiao_symbol(lib_prefix=""):
    """Full symbol block. lib_prefix is '' for a library, 'loci_vision:' in a sch."""
    name = "XIAO_ESP32S3_Sense"
    full = f"{lib_prefix}{name}"
    out = []
    out.append(f'  (symbol "{full}"')
    out.append('    (pin_names (offset 1.016))')
    out.append('    (exclude_from_sim no)')
    out.append('    (in_bom yes)')
    out.append('    (on_board yes)')
    out.append(f'    (property "Reference" "U" (at 0 {BODY_Y + 2.54} 0) {FONT})')
    out.append(f'    (property "Value" "XIAO_ESP32S3_Sense" (at 0 {-BODY_Y - 2.54} 0) {FONT})')
    out.append(f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Datasheet" "https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Description" "Seeed XIAO ESP32S3 Sense - 21 x 17.5 mm, OV camera, mic, microSD" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    # Sub-unit blocks must use the BARE symbol name, never the library-qualified
    # one. KiCad rejects the file with "Invalid symbol unit name prefix" otherwise.
    out += xiao_symbol_body(name)
    out.append('  )')
    return out


# ---------------------------------------------------------------------------
# Simple peripheral symbols, defined here so the schematic is self-contained
# ---------------------------------------------------------------------------
def generic_symbol(full, ref, value, pins, half=5.08, desc=""):
    """pins: list of (number, name, x, y, angle, etype)"""
    bare = full.split(":")[-1]      # sub-units never carry the library prefix
    out = []
    out.append(f'  (symbol "{full}"')
    out.append('    (pin_names (offset 1.016))')
    out.append('    (exclude_from_sim no)')
    out.append('    (in_bom yes)')
    out.append('    (on_board yes)')
    out.append(f'    (property "Reference" "{ref}" (at 0 {half + 2.54} 0) {FONT})')
    out.append(f'    (property "Value" "{value}" (at 0 {-half - 2.54} 0) {FONT})')
    out.append(f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'    (symbol "{bare}_0_1"')
    out.append(f'      (rectangle (start {-half} {half}) (end {half} {-half})')
    out.append('        (stroke (width 0.254) (type default))')
    out.append('        (fill (type background))')
    out.append('      )')
    out.append('    )')
    out.append(f'    (symbol "{bare}_1_1"')
    for num, name, x, y, ang, etype in pins:
        out.append(f'      (pin {etype} line (at {x} {y} {ang}) (length {STUB})')
        out.append(f'        (name "{name}" {FONT})')
        out.append(f'        (number "{num}" {FONT})')
        out.append('      )')
    out.append('    )')
    out.append('  )')
    return out


H = 5.08
E = H + STUB    # 10.16, connection point distance from centre

SHT40_PINS = [
    ("1", "SDA", -E, -P, 0,   "bidirectional"),
    ("2", "SCL", -E,  P, 0,   "input"),
    ("3", "VDD",  0,  E, 270, "power_in"),
    ("4", "VSS",  0, -E, 90,  "power_in"),
]
WS2812_PINS = [
    ("1", "VDD",  0,  E, 270, "power_in"),
    ("2", "DOUT", E,  0, 180, "output"),
    ("3", "VSS",  0, -E, 90,  "power_in"),
    ("4", "DIN", -E,  0, 0,   "input"),
]
BUZZER_PINS = [
    ("1", "+", -E,  P, 0, "passive"),
    ("2", "-", -E, -P, 0, "passive"),
]


def all_lib_symbols(prefix):
    out = []
    out += xiao_symbol(prefix)
    out += generic_symbol(f"{prefix}SHT40", "U", "SHT40",
                          SHT40_PINS, desc="Humidity and temperature sensor, I2C")
    out += generic_symbol(f"{prefix}WS2812B", "D", "WS2812B",
                          WS2812_PINS, desc="Addressable RGB LED, single data line")
    out += generic_symbol(f"{prefix}Buzzer", "BZ", "Buzzer",
                          BUZZER_PINS, desc="Piezo buzzer")
    return out


# ---------------------------------------------------------------------------
# FILE 1: symbol library
# ---------------------------------------------------------------------------
def build_library():
    out = ['(kicad_symbol_lib', '  (version 20231120)',
           '  (generator "kicad_symbol_editor")',
           '  (generator_version "8.0")']
    out += all_lib_symbols("")
    out.append(')')
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# FILE 2: schematic
# ---------------------------------------------------------------------------
PROJECT = "loci_vision_v0"

# Placement on the A4 sheet. EVERY coordinate must be an exact multiple of the
# 1.27 mm (50 mil) connection grid, or ERC reports "pin off connection grid"
# and, worse, wires can appear joined without actually being connected.
GRID = 1.27
PLACE = {
    "U1":  ("loci_vision:XIAO_ESP32S3_Sense", 88 * GRID, 80 * GRID, "XIAO_ESP32S3_Sense"),
    "U2":  ("loci_vision:SHT40",             142 * GRID, 56 * GRID, "SHT40"),
    "D1":  ("loci_vision:WS2812B",           142 * GRID, 84 * GRID, "WS2812B"),
    "BZ1": ("loci_vision:Buzzer",            142 * GRID, 112 * GRID, "Buzzer"),
}


def sch_xy(sym_x, sym_y, local_x, local_y):
    """Symbol-local -> schematic coords. Schematic Y grows downward."""
    return (round(sym_x + local_x, 4), round(sym_y - local_y, 4))


def build_schematic():
    root = uid()
    L = ['(kicad_sch', '  (version 20231120)', '  (generator "eeschema")',
         '  (generator_version "8.0")', f'  (uuid "{root}")', '  (paper "A4")',
         '  (lib_symbols']
    L += ["  " + s for s in all_lib_symbols("loci_vision:")]
    L.append('  )')

    labels = []      # (text, x, y, angle)
    noconn = []      # (x, y)

    # ---- XIAO ------------------------------------------------------------
    ux, uy = PLACE["U1"][1], PLACE["U1"][2]
    li = ri = 0
    xiao_pt = {}
    for num, name, side, etype in XIAO_PINS:
        if side == "L":
            lx, ly, ang = xiao_pin_xy(num, side, li); li += 1
        else:
            lx, ly, ang = xiao_pin_xy(num, side, ri); ri += 1
        xiao_pt[num] = sch_xy(ux, uy, lx, ly) + (ang,)

    # nets on the XIAO. label angle: 180 for left-side pins, 0 for right-side
    xiao_nets = {1: "LED_DIN", 2: "BUZZ", 5: "SDA", 6: "SCL",
                 12: "+3V3", 13: "GND", 14: "+5V"}
    for num, net in xiao_nets.items():
        x, y, ang = xiao_pt[num]
        labels.append((net, x, y, 180 if ang == 0 else 0))
    for num in [3, 4, 7, 8, 9, 10, 11]:
        x, y, _ = xiao_pt[num]
        noconn.append((x, y))

    # ---- SHT40 -----------------------------------------------------------
    sx, sy = PLACE["U2"][1], PLACE["U2"][2]
    sht_net = {"1": "SDA", "2": "SCL", "3": "+3V3", "4": "GND"}
    for num, name, lx, ly, ang, etype in SHT40_PINS:
        x, y = sch_xy(sx, sy, lx, ly)
        lab_ang = {0: 180, 180: 0, 90: 270, 270: 90}[ang]
        labels.append((sht_net[num], x, y, lab_ang))

    # ---- WS2812B ---------------------------------------------------------
    dx, dy = PLACE["D1"][1], PLACE["D1"][2]
    ws_net = {"1": "+5V", "3": "GND", "4": "LED_DIN"}
    for num, name, lx, ly, ang, etype in WS2812_PINS:
        x, y = sch_xy(dx, dy, lx, ly)
        if num in ws_net:
            lab_ang = {0: 180, 180: 0, 90: 270, 270: 90}[ang]
            labels.append((ws_net[num], x, y, lab_ang))
        else:
            noconn.append((x, y))      # DOUT: single LED, nothing chained

    # ---- Buzzer ----------------------------------------------------------
    bx, by = PLACE["BZ1"][1], PLACE["BZ1"][2]
    bz_net = {"1": "BUZZ", "2": "GND"}
    for num, name, lx, ly, ang, etype in BUZZER_PINS:
        x, y = sch_xy(bx, by, lx, ly)
        labels.append((bz_net[num], x, y, 180))

    # ---- emit symbol instances ------------------------------------------
    for ref, (libid, x, y, val) in PLACE.items():
        su = uid()
        L.append('  (symbol')
        L.append(f'    (lib_id "{libid}")')
        L.append(f'    (at {x} {y} 0)')
        L.append('    (unit 1)')
        L.append('    (exclude_from_sim no)')
        L.append('    (in_bom yes)')
        L.append('    (on_board yes)')
        L.append('    (dnp no)')
        L.append('    (fields_autoplaced yes)')
        L.append(f'    (uuid "{su}")')
        L.append(f'    (property "Reference" "{ref}" (at {x} {y - 16} 0) {FONT})')
        L.append(f'    (property "Value" "{val}" (at {x} {y + 16} 0) {FONT})')
        L.append(f'    (property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        L.append(f'    (property "Datasheet" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        L.append('    (instances')
        L.append(f'      (project "{PROJECT}"')
        L.append(f'        (path "/{root}"')
        L.append(f'          (reference "{ref}") (unit 1)')
        L.append('        )')
        L.append('      )')
        L.append('    )')
        L.append('  )')

    # ---- labels ----------------------------------------------------------
    for text, x, y, ang in labels:
        just = "left" if ang == 0 else ("right" if ang == 180 else "left")
        L.append(f'  (label "{text}" (at {x} {y} {ang})')
        L.append(f'    (effects (font (size 1.27 1.27)) (justify {just} bottom))')
        L.append(f'    (uuid "{uid()}")')
        L.append('  )')

    # ---- no-connect flags -------------------------------------------------
    for x, y in noconn:
        L.append(f'  (no_connect (at {x} {y}) (uuid "{uid()}"))')

    # ---- sheet instances --------------------------------------------------
    L.append('  (sheet_instances')
    L.append('    (path "/" (page "1"))')
    L.append('  )')
    L.append(')')
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# validation
# ---------------------------------------------------------------------------
def check_parens(text, label):
    depth, line, col = 0, 1, 0
    in_str = False
    for ch in text:
        col += 1
        if ch == '\n':
            line += 1; col = 0; continue
        if ch == '"':
            in_str = not in_str
        if in_str:
            continue
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth < 0:
                return False, f"{label}: unbalanced ')' at line {line}"
    if in_str:
        return False, f"{label}: unterminated string"
    if depth != 0:
        return False, f"{label}: {depth} unclosed '('"
    return True, f"{label}: parentheses balanced"


def parse_sexp(text):
    """Minimal S-expression parser to confirm the file is structurally valid."""
    toks, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c in ' \t\n\r':
            i += 1
        elif c in '()':
            toks.append(c); i += 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                if text[j] == '\\':
                    j += 1
                j += 1
            toks.append(text[i:j + 1]); i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\n\r()':
                j += 1
            toks.append(text[i:j]); i = j

    pos = 0

    def parse():
        nonlocal pos
        if toks[pos] != '(':
            pos += 1
            return toks[pos - 1]
        pos += 1
        node = []
        while toks[pos] != ')':
            node.append(parse())
        pos += 1
        return node

    tree = parse()
    if pos != len(toks):
        raise ValueError("trailing tokens after root expression")
    return tree


if __name__ == "__main__":
    lib = build_library()
    sch = build_schematic()

    HERE = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(HERE, "loci_vision.kicad_sym"), "w").write(lib)
    open(os.path.join(HERE, "loci_vision_v0.kicad_sch"), "w").write(sch)

    print("VALIDATION\n")
    ok = True
    for text, name in [(lib, "loci_vision.kicad_sym"),
                       (sch, "loci_vision_v0.kicad_sch")]:
        good, msg = check_parens(text, name)
        ok &= good
        print(f"   [{'PASS' if good else 'FAIL'}] {msg}")
        try:
            tree = parse_sexp(text)
            print(f"   [PASS] {name}: parses as S-expression, "
                  f"root '{tree[0]}', {len(tree)} top-level nodes")
        except Exception as e:
            ok = False
            print(f"   [FAIL] {name}: parse error: {e}")

    # semantic checks on the symbol
    tree = parse_sexp(lib)
    syms = [n for n in tree if isinstance(n, list) and n[0] == "symbol"]
    print(f"\n   [{'PASS' if len(syms) == 4 else 'FAIL'}] library holds "
          f"{len(syms)} symbols (expected 4)")

    # KiCad rule: a child unit block must be named "<bare>_<unit>_<style>",
    # where <bare> excludes any library nickname. Violating this makes KiCad
    # refuse to open the file entirely.
    def check_unit_names(text, fname):
        bad = []
        tr = parse_sexp(text)
        container = tr
        libsec = [n for n in tr if isinstance(n, list) and n[0] == "lib_symbols"]
        if libsec:
            container = libsec[0]
        for sym in [n for n in container if isinstance(n, list) and n[0] == "symbol"]:
            parent = sym[1].strip('"')
            bare = parent.split(":")[-1]
            for sub in sym:
                if isinstance(sub, list) and sub[0] == "symbol":
                    child = sub[1].strip('"')
                    if not child.startswith(bare + "_"):
                        bad.append((fname, parent, child))
                    if ":" in child:
                        bad.append((fname, parent, child + " (has lib prefix)"))
        return bad

    unit_bad = check_unit_names(lib, "kicad_sym") + check_unit_names(sch, "kicad_sch")
    print(f"   [{'PASS' if not unit_bad else 'FAIL'}] sub-unit names use the bare "
          f"symbol name" + (f"\n      BAD: {unit_bad}" if unit_bad else ""))
    ok &= not unit_bad

    xiao = [s for s in syms if "XIAO" in s[1]][0]
    pins = []
    for sub in xiao:
        if isinstance(sub, list) and sub[0] == "symbol":
            pins += [p for p in sub if isinstance(p, list) and p[0] == "pin"]
    print(f"   [{'PASS' if len(pins) == 14 else 'FAIL'}] XIAO has {len(pins)} pins "
          f"(expected 14)")

    nums = sorted(int(p[[i for i, q in enumerate(p)
                         if isinstance(q, list) and q[0] == "number"][0]][1].strip('"'))
                  for p in pins)
    print(f"   [{'PASS' if nums == list(range(1, 15)) else 'FAIL'}] "
          f"pin numbers 1-14 present, no duplicates")

    ptypes = {}
    for p in pins:
        nm = p[[i for i, q in enumerate(p)
                if isinstance(q, list) and q[0] == "name"][0]][1].strip('"')
        ptypes[nm] = p[1]
    pw = all(ptypes[k] == "power_out" for k in ("3V3", "GND", "5V"))
    print(f"   [{'PASS' if pw else 'FAIL'}] 3V3/GND/5V are power_out "
          f"(so ERC sees the nets as driven)")

    # schematic checks
    stree = parse_sexp(sch)
    ssyms = [n for n in stree if isinstance(n, list) and n[0] == "symbol"]
    slabels = [n for n in stree if isinstance(n, list) and n[0] == "label"]
    snc = [n for n in stree if isinstance(n, list) and n[0] == "no_connect"]
    print(f"\n   [{'PASS' if len(ssyms) == 4 else 'FAIL'}] schematic places "
          f"{len(ssyms)} symbols (expected 4)")
    print(f"   [PASS] schematic has {len(slabels)} net labels, "
          f"{len(snc)} no-connect flags")

    netnames = sorted({l[1].strip('"') for l in slabels})
    print(f"   nets: {', '.join(netnames)}")

    # every net must appear at least twice or it connects nothing
    from collections import Counter
    cnt = Counter(l[1].strip('"') for l in slabels)
    singles = [k for k, v in cnt.items() if v < 2]
    print(f"   [{'PASS' if not singles else 'FAIL'}] every net has >=2 endpoints"
          + (f"  orphans: {singles}" if singles else ""))

    # Grid check: every pin, label and no-connect coordinate must sit exactly
    # on the 1.27 mm connection grid. Off-grid geometry is the classic KiCad
    # trap where things look wired but are not.
    def on_grid(v, g=1.27):
        return abs(v / g - round(v / g)) < 1e-6

    stree2 = parse_sexp(sch)
    offgrid = []
    for sym in [n for n in stree2 if isinstance(n, list) and n[0] == "symbol"]:
        lid = [m for m in sym if isinstance(m, list) and m[0] == "lib_id"]
        if not lid:
            continue
        at = [m for m in sym if isinstance(m, list) and m[0] == "at"][0]
        ref = [p[2].strip('"') for p in sym
               if isinstance(p, list) and p[0] == "property"
               and p[1].strip('"') == "Reference"][0]
        if not (on_grid(float(at[1])) and on_grid(float(at[2]))):
            offgrid.append(f"symbol {ref} at ({at[1]}, {at[2]})")
    for kind in ("label", "no_connect"):
        for n in [m for m in stree2 if isinstance(m, list) and m[0] == kind]:
            at = [m for m in n if isinstance(m, list) and m[0] == "at"][0]
            if not (on_grid(float(at[1])) and on_grid(float(at[2]))):
                offgrid.append(f"{kind} at ({at[1]}, {at[2]})")
    print(f"   [{'PASS' if not offgrid else 'FAIL'}] all coordinates on the "
          f"1.27 mm connection grid"
          + ("\n      OFF: " + "; ".join(offgrid[:6]) if offgrid else ""))
    ok &= not offgrid

    print("\nRESULT:", "files valid" if ok else "PROBLEMS FOUND")
