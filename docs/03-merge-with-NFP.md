# Merging with NikonFirmwarePatch (NFP) / 与 NFP 固件合并

> Both projects patch the same official Z8 firmware **in place** (no code relocation), so a
> byte-level merge is possible if their write ranges do not overlap.

## 1. Write sets

| Side | Where to get the ranges |
|---|---|
| This project (v35) | `data/patches.json`, `data/af0447-spans.json`, `data/core-hooks.json`, `data/arena_v35.bin`, `data/core.bin` |
| NFP | NFP's own patch list / sources / fxpatch ranges |

Summary of this project's writes relative to the official MAIN:

| Region | Range | Notes |
|---|---|---|
| AF0447 spans | 39 ranges (`data/af0447-spans.json`) | menu/UI/observer, in place |
| Resident core | file `0x40000..0x83F66` (VA `0x401A0000`) | 278,310 B + 37 hook words |
| Arena | file `0x84000..0x85DB0` (VA `0x401E4000`) | 7,600 B, stock zero there |
| Code patches | 26 entries (`data/patches.json`) | masks, entries, toggle hook, literals, identity |
| Boot prefix | **unchanged** | asserted by `tools/build_v35.py` |

## 2. Recommended merge order (A)

1. Start from the official `Z_8_0311.bin` / stock MAIN.
2. Apply **NFP** first (use NFP's own builder), verify NFP-side assertions.
3. Apply this project's layers, but **not** as a raw diff:
   - spans + core + hooks: only if NFP did not already modify the same menu/UI ranges. If NFP
     targets a different firmware version, **do not** reuse these offsets — rebuild the menu
     layer on NFP's base instead.
   - 26 patches: apply one by one; if a preimage no longer matches, stop and rebase manually.
   - arena + toggle stub: check NFP did not write into `0x401E4000..0x401E5DB0` or
     `0x401E43E0..0x401E4500`.
   - mask migration: confirm NFP does not use `0xA03D49D08/0C` for its own settings. NFP is
     known to use gaps `0xA03D5C029/2B/AD/DD/269` (same settings block, different offsets).
   - identity/version: choose one final identity after the merge.
4. Repack with the packager that matches your base version.

## 3. Conflict checklist

- [ ] NFP writes into `0x401A0000..0x401E4000` (resident core)
- [ ] NFP writes into `0x401E4000..0x401E5DB0` (arena) or `0x401E43E0..0x401E4500` (stub)
- [ ] NFP writes any of the 26 patch locations (`data/patches.json`)
- [ ] NFP writes `0x403852C4` / `0x40DFF688` (entry branches)
- [ ] NFP writes `0x40F414DC` (toggle hook)
- [ ] NFP uses `0xA03D49D08/0C` (mask carrier gaps)
- [ ] NFP writes `0x40F41208` / `0x40F414F8` (mask base literals)
- [ ] NFP writes `0x14EAA90` / `MAIN_LEN-9` (identity)
- [ ] NFP writes the boot region (`0x0..0x40000`) — then boot-prefix assertion will fail
- [ ] NFP's package/version gates accept the merged identity tag

## 4. Validation

1. `tools/build_v35.py` style preimage assertions for every layer;
2. boot prefix byte-identical to official;
3. QEMU smoke: stock menu, keys, version page, new menu page;
4. Real camera, incremental:
   - menu entry exists;
   - Single-point AF → detection box + AF box coexist;
   - checkbox refresh;
   - checkbox survives battery-pull reboot;
   - NFP features still work;
   - C1 / dynamic / auto-area regression.

## 5. Notes

- Our v35 is GPL-3.0; NFP has its own license — check compatibility before publishing a
  combined firmware.
- Do **not** combine with the experimental HUD-icon patches from this project's history; they
  were proven wrong (see `docs/05-known-issues.md`).
- The 4 "carrier" data words in `data/patches.json` are leftovers from an earlier persistence
  attempt; they are functionally inert. Drop them only after re-verifying the final SHA
  changes accordingly.
