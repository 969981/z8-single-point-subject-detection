# Dynamic-area AF (S/M/L) subject detection — research status / 动态区域 AF 侦测研究进展

**Status: experimental, real-camera verified, NOT yet merged into the v35 / v36-lite builds.**
**状态：实验性，真机已验证，尚未合并进 v35 / v36-lite 构建。**

> Everything below targets **official Z8 C 3.11** only. `VA = 0x40160000 + file_offset`.
> 以下内容仅针对官方 Z8 C 3.11；地址换算 `VA = 0x40160000 + 文件偏移`。

---

## 1. What this covers

This note records the work that made the **detection box appear in Dynamic-area AF (S / M / L)**,
on top of the single-point detection work already shipped in this repository.

Summary of the current experimental module (Fenestra WLM):

| Feature | Status |
|---|---|
| Dynamic-area AF S + subject | ✅ detection box appears, tracks subject |
| Dynamic-area AF M + subject | ✅ detection box appears |
| Dynamic-area AF L + subject | ✅ detection box appears (face-level box; see §6) |
| Native dynamic AF frame **and its assist points preserved** while the detection box is shown | ✅ |
| Detection box clears when the subject leaves | ✅ |
| Single-point AF dual box (existing feature) | ✅ regression OK |
| C1 area AF + subject (factory feature) | ✅ regression OK |

The module is a Fenestra runtime module (card `FENESTRA/af_detect.wlm`), not a firmware patch.
It cannot be used on v36-lite (no Fenestra runtime); use a v35-style base to reproduce.

---

## 2. Why dynamic modes had no detection box

Flow (simplified, all addresses stock C3.11):

```
AF mode getter -> UI state machine -> prim handler -> record list -> submit -> draw
```

1. **Mode code**: single = 1, **dynamic S/M/L all report mode = 2** (subtype is separate), C1 = 12.
2. **Detection publish path** `0x40DB56E0` contains three mode masks that reject mode 2:
   `0x387A / 0x385A / 0x301A`. The Z9 5.30 counterpart uses `0x387E / 0x385E / 0x301E`
   (additional bit = mode 2). Without this, detection candidates are never published, so
   `D+0xAC/B0` / list items stay zero.
3. **AF-23 valid-type gate** at `0x40F18DE8` tests `1 << mode` against mask `0x305A`
   (bits {1,3,4,6,12,13}); mode 2 is not included, so the valid-type result is cleared to 0
   (`9C5C=1`). This is the direct reason dynamic modes did not even reach `A14=5`.
4. **Display state routing**: dynamic S/M/L use native UI states **2 / 3 / 4**, handled by
   `0x403803EC` (AF point + up to 8 assist points, kinds 6). Routing them to combo state 6
   (the single-point fix) *does* show the detection box but **destroys the assist points**.
   Correct approach: keep states 2/3/4 and append the detection records at the tail of the
   native dynamic handler.

---

## 3. Patches used by the experimental module

New relative to this repository's current v35/v36 patch set (see `data/patches.json`):

| # | VA | file_offset | old (stock) | new | meaning |
|---|---|---|---|---|---|
| D1 | `0x40DB588C` | `0xC5588C` | `0x52870F41` (`mov w1,#0x387A`) | `0x52870FC1` (`#0x387E`) | publish gate: allow mode 2 |
| D2 | `0x40DB58D0` | `0xC558D0` | `0x52870B49` (`#0x385A`) | `0x52870BC9` (`#0x385E`) | same |
| D3 | `0x40DB5C28` | `0xC55C28` | `0x52860349` (`#0x301A`) | `0x528603C9` (`#0x301E`) | same |
| D4 | `0x40F18DE8` | `0xDB8DE8` | `0x52860B09` (`#0x3058`) → repo line currently `0x52860B49` (`#0x305A`) | `0x52860BC9` (`#0x305E`) | AF-23 valid-type gate: allow mode 2 |
| D5 | `0x40E3E698` | `0xCDE698` | `0x52860B0B` (`#0x3058`) → repo line currently `0x52860B4B` (`#0x305A`) | `0x52860BCB` (`#0x305E`) | detection request gate: allow mode 2 |
| D6 | `0x40F2CB34` | `0xDCCB34` | `0x121F006A` | `0x121F046A` | flags merge (A14 bit2 → `D+0x98`) |
| D7 | `0x40E2F7D8` | `0xCCF7D8` | `0x360000C0` | `0x14000001` | **experimental**: force seed write 5 (necessity not yet isolated; try without it after D1–D6) |

Existing patches reused (already in `data/patches.json`): producer shim redirect
(`0x40DFF688`), mode masks `0x4042C044 / 0x40DB64B4 / 0x40DFC6B8 / 0x40E2CC14 /
0x40F2CC68 / 0x40F2D450 / 0x40F2D7CC / 0x40F2ED7C / 0x40FDBC7C`, branch `0x40F2CB70`,
`0x4102FEE4`) and the seed naturalization `0x40E2F7E4`.

### Display append (module-only for now)

The experimental module adds one hook at **`0x40380470`** (tail of the native dynamic prim
handler `0x403803EC`):

- if `R+0x324` (detection item count) == 0 → reproduce the original state mapping (group kind 6);
- else → call the native list builder **`0x403805BC`** with
  `R=0x0A03227884`, `x0=R`, `w1=<current record count>`, `w2=7`, `x3=<out>` to append
  detection records (kind 7), then set group header kind 7 / subtype `[x21+0x244]`
  and jump to the common tail `0x40380574`;
- while calling the builder, temporarily write **`R+0x14 = 5`** and restore it afterwards.
  Reason: the submit path (`0x403809F0`) dispatches per-record by `+0xC kind`, and the kind-7
  handler appends primitives using the record `+8` type byte; that type is generated from
  `0x403806A4(style=R+0xc, category)`, where the category comes from `R+0x14` (last item) /
  `R+0x1c` (others). In native states 2/3/4 `R+0x14 = 0`, giving type `0x00` (draws nothing);
  temporary 5 gives `0x06/0x19` and the boxes render.

The single-point dual-box state patch (`0x403852C4`: state 17/19 → 6 + fill `R[0]/R[8]`) must
**not** be applied to dynamic modes.

---

## 4. Test record (Z8 C 3.11, real camera)

| Build | What changed | Dynamic S/M/L result |
|---|---|---|
| v3/v5 | gates only | no detection box |
| v8 | +D1–D6 (+D7) | detection box appears in S/M/L; but dynamic AF frame replaced by single-point style |
| v9 | drop state-6 routing; append at `0x40380470` | records appended correctly (count 9→10) but not rendered (type 0) |
| **v10** | + temporary `R+0x14=5` during append | **detection box + native dynamic AF frame + assist points together** |

v10 module: `experimental/af_detect-dynmode-v10.wlm`
size **12,346 B**, SHA256 **`3e16bfa60050d183f14b7912776cdf4cedfcabfcf06742ab477ff682ffd62d4b`**.

---

## 5. Reproduction (experimental)

1. Use a Z8 C3.11 base with the Fenestra runtime (v35-style build, module loader present).
2. Copy `experimental/af_detect-dynmode-v10.wlm` to the card as `FENESTRA/af_detect.wlm`.
3. Cold boot, photo mode, Dynamic-area AF (S/M/L), subject detection = people.
4. Expect: native dynamic AF frame + assist points **and** the subject detection box together.

This module also contains the single-point dual-box behaviour, so single-point and C1 can be
used as regression checks.

---

## 6. Open items

1. **Granularity of the L box**: on the same scene, C1 (factory) gives an **eye-level** small box,
   S/M give eye-level boxes, but L gives a **face-level** box. Geometry written by the engine
   (`D+0xAC/B0`: C1 454 / S 461 / L 472) is almost identical; the difference is in the detection
   list items (`R+0x24`: S 36×40 vs L 100×112). Hypothesis: dynamic L requests a larger ROI
   category and the detector returns a coarser box. **Needs a Z9 5.30/5.80 reference test**
   (dynamic L + people): if Z9 is also face-level, this is natural; if Z9 is eye-level, the
   dynamic-L detection request ROI needs to be adjusted.
2. **Patch trimming**: D7 (forced seed write) is experimental; try building without it. The seed
   inject hook (`0x40DB0B74`) was measured as a no-op on dynamic S (`calls=471, writes=0,
   pre=post=5`), but single-point may still rely on it.
3. **Per-mode menu integration**: this repository's menu masks are at `0xA03D49D08 / 0xA03D49D0C`.
   Dynamic detection uses the shared mode code 2, so per-subtype (S/M/L) enable behaviour must be
   verified after the menu build applies these patches.
4. **Firmware integration**: the display append currently lives in the Fenestra module arena.
   Moving it into the v35/v36 build needs an arena/relocation decision; the seven D-patches above
   are ordinary 4-byte in-place words and can be added to `data/patches.json` when integrating.
5. **Regression**: dynamic S/M/L no-subject, face-enter/leave, AF-ON press/release, wide-area /
   auto-area / 3D, video single-point — only part of this was tested with the module.

---

## 7. Warnings

- Experimental; not part of the released v35/v36-lite builds yet.
- Addresses are only valid for official **Z8 C 3.11**.
- Same rules as the main project: never modify the boot region, keep the official update for
  rollback, flash at your own risk.
