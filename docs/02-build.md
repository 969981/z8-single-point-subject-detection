# Build & flash / 构建与刷写

> You must provide the official Nikon Z8 C 3.11 update yourself.
> This repository does **not** contain firmware, keys or signing material.

## 0. Inputs

| Item | Requirement |
|---|---|
| Official update | `Z_8_0311.bin`, 99,051,117 B, SHA256 `d67413c2ede6b9ce8887175f20700bd9fbad2a973a4820968c45503d15d80d96` |
| Decrypted EG | `eg.bin`, 81,807,711 B, SHA256 `f85e0138e2f5e660ece8560de62e0d12cb795e0e14983e50f20b61dce906c46c` |
| Stock MAIN | `eg.bin[:81807709]`, SHA256 `2b43a31c9de838f84b12416de4348a7004e65be07f853ec56ec2b10f3a8e3853` |

Decryption/repacking is done with the community **nikon-fw-key-tool** (separate project).
Do not use any other firmware version: every offset here is bound to C 3.11.

## 1. Build the patched MAIN

Recommended (no Fenestra runtime, 1,552-byte menu/UI-only core):

```bash
python3 tools/build_v36lite.py --stock-main stock_main.bi --out z8-af0447-fenestra-v36lite.main
```

Expected output:

```
result SHA256: 84c9b6f66dcd33dacfe89fe98ca61249df79e88c8d6b01cbdab727ac73df493f
```

Full Fenestra runtime (debug build, 278,310-byte core with PTP/observer):

```bash
python3 tools/build_v35.py --stock-main stock_main.bi --out z8-af0447-fenestra-v35.main
```

Expected output:

```
result SHA256: 52106caeea1eeeb6b63b6d0bdb1ac814f5d2233928d914d78a042fce50bb39a1
```

The script:

1. verifies the input SHA256;
2. applies 39 spans (`data/af0447-spans.json`);
3. writes the core (`data/core.bin`) at `0x401A0000` and 37 hook words;
4. writes the arena (`data/arena_v35.bin`) at `0x401E4000`;
5. applies 26 patches (`data/patches.json`);
6. asserts boot prefix unchanged and the final SHA256.

You can stop here if you only want to inspect/audit; the MAIN is not bootable alone.

## 2. Repack into an upgrade package

The official package is a signed container. Repacking requires the community packager from
`nikon-fw-key-tool` / `NikonFirmwarePatch` tooling. General recipe (same length, EG replaced):

1. Take the official `Z_8_0311.bin`.
2. Rebuild the EG = `patched MAIN` + the official EG's last 2 bytes
   (`eg.bin[81807709:81807711]`) → 81,807,711 B.
3. Replace the EG payload inside the package with the rebuilt EG.
4. Recompute the container checksum/signature fields with the packager
   (this is metadata, not boot code).
5. Verify: package length must remain 99,051,117 B; module list unchanged; the
   non-target modules (`ex2070_030000.bi`, `_tpj01_0210.bin`, `vr2070_010100.bi`,
   `li2070_0311b0.bi`) byte-identical to official.

Expected packaged result for v36-lite (identity tag `04.47.l1`):

```
Z_8_0447.bin  99,051,117 B
SHA256 8f993d2ae2f28e3b9ffe7d8b43dc15f2928ea85beeb68f42004c9e80e5462bd3
```

Expected packaged result for v35 (identity tag `04.47.s8`):

```
Z_8_0447.bin  99,051,117 B
SHA256 7a345cf935e580a4dc3879c18f56e0e26207e3fb7d6ed99dcea3b8603904b9e8
```

> If you change the identity tags (see `data/patches.json`, entries `identity_runtime`,
> `identity_trailer`, `public_version`), the package hash will differ.

## 3. Flash

1. Copy the repacked `.bin` to the card root as `Z_8_0447.bin` (or keep the original name the
   updater expects).
2. Camera → Setup → Firmware version → Update.
3. After reboot, the version page should show `C 4.47`.
4. Menu: photo **A** (focus) → after item a16 → **"a Active subject detection options"**.
   Check **Single-point AF**.

## 4. QEMU smoke test (recommended before flashing)

Run the patched firmware in QEMU with the Z8 board model used by the community:

- boot to the stock menu;
- arrow keys / OK work;
- firmware version page reachable;
- the new menu page is reachable;
- checkbox toggling redraws immediately.

Only real-camera testing can validate AF behaviour and persistence.

## 5. Rollback

- Flash the official `Z_8_0311.bin` again (recommended), or any previously known-good build.
- If the camera hangs: power off, remove the battery for ~10 s, boot again.
- Do not put old WLM modules from other firmware lines into `FENESTRA\` on the card.
