# How it works / 实现原理

> Target: Nikon Z8 C 3.11. VA = `0x40160000` + file offset. All patches are in place.

## 1. Single-point AF detection box

Z8's detection engine (DSP firmware) is identical to Z9 5.20/5.30 and is already present. What is missing is the request/producer wiring for mode 1 (single point).

Layers:

| Layer | What we change |
|---|---|
| Mode masks (11 words) | Widen family masks (`0x3878`→`0x387E`, `0x3058`→`0x305A`-family, `0x3018`→`0x301A`-family...) so mode 1 passes the "supported" checks in the AF display/request code. See `data/patches.json`. |
| Seed naturalisation (`0x40E2F7E4`) | `mov w8,#1` → `b 0x40E2F7D0`: the original helper reads byte `0xA0382E890` and writes 5 instead of 1 in single mode. |
| Producer shim (`0x40DFF688`) | `bl 0x40E236B0` → `bl 0x401E4000`: a shim (derived from the Z9 5.30 producer slice) builds the detection request and falls back to the original producer on any precondition failure. |
| Menu gate (core, AF-23) | Reads the photo/video mask; when a mode's checkbox is off, effective types are zeroed ⇒ no detection box when unchecked. |

## 2. AF box + detection box coexistence

The state machine (`0x403851A0`) sets UI state 17/19 for single-point detection. Those states only build the detection list, so the AF point box disappears.

Patch: at `0x403852C4` (`cmp w8,#0x13`) branch into a 96-byte stub in the relocated arena (`0x401E5D50`):

```
if w8 == 0x11 || w8 == 0x13:
    if [x23+0x48] == 1:              ; single-point descriptor
        R[0] = [x23+0xA0]            ; AF rectangle low  (screen coords)
        R[8] = [x23+0xA4]            ; AF rectangle high
        w8 = 6                       ; use the existing combo element handler
cmp w8, #0x13
b 0x403852C8
```

Lessons baked into this patch:

- Use `x23` (current descriptor), **not** the stale global `[0xA03227C50]` — otherwise the AF rectangle is garbage (flicker / solid red frame).
- Do **not** write `R+4`; the bitmap handler fills `R+0x14/0x18` from the state. Writing `R+4` makes the type index 0 and both boxes vanish.
- AF rectangle source must be the screen-coordinate fields `+0xA0/+0xA4`, not the packed geometry in the display struct.

## 3. Checkbox persistence

Problem: the AF mask lived at `0xA02A60668` (initialisation segment). On every boot, `0x4016138C` copies the template `0x44ECB668` over it, so any change is lost.

Solution (borrowed from NikonFirmwarePatch): the factory settings block (group `0x12`, block `0xA03D5BFFC`, stride `0x2D0`, several bank copies) contains aligned gaps that the per-entry default filler never touches. Move the mask into such a gap:

| Item | Old | New |
|---|---|---|
| Mask base (engine + toggle) | `0x0A02A60668` | `0x0A03D49D04` |
| Photo mask | `0x0A02A6066C` | `0x0A03D49D08` |
| Video mask | `0x0A02A60670` | `0x0A03D49D0C` |

Two 8-byte literals are patched (`0x40F41208`, `0x40F414F8`), and the toggle stub's mask constant is updated. **No load code is needed**: the settings subsystem restores the whole block (including gaps) at boot and on resume.

Verified on a real camera: writing markers into the gap survives a battery-pull cold boot.

Toggle stub (`0x401E43E0`, 116 B) does:

1. row refresh (`0x4050A5F8(rowID, newBool)`) so the checkbox redraws immediately;
2. pick carrier ID (`0x02001D76` photo / `0x0200054B` video);
3. native settings transaction: acquire `0x41014524` → record `0x4101438C` → push `0x41014200`;
4. rebuild `x30` and return to `0x40F414F0`.

Additionally, 4 data words point the two "carrier" descriptors at the new mask words (leftover from an earlier attempt; harmless and kept for byte-exact reproduction).

## 4. Arena

7,600 bytes at `0x401E4000` (a zero-filled resident-code hole):

| Offset | Component | Size |
|---|---|---|
| `+0x000` | producer shim (S1) | 924 B |
| `+0x500` | Z9 5.30 producer slice | 6,224 B |
| `+0x1D50` | dual-box E stub (S2) | 96 B |
| `+0x3E0` | toggle refresh/save stub | 116 B |
| `+0x454` | NOP pad | 172 B |

The two entry branches (`0x40DFF688`, `0x403852C4`) point into this arena.

## 5. Build invariants

- `boot` prefix `[0, 0x40000)` must be byte-identical to official;
- result MAIN SHA256 must be `52106cae…39a1`;
- every write asserted against preimage;
- layers tolerate overlap: if a span/hook already produced the target bytes, the later layer skips.
