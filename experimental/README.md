# Experimental artifacts / 实验性产物

Files here are **not** part of the released v35 / v36-lite builds.
此目录下的文件**不属于**已发布的 v35 / v36-lite 构建。

## af_detect-dynmode-v10.wlm

Fenestra runtime module that enables **subject detection in Dynamic-area AF (S/M/L)**
in addition to single-point AF, while keeping the native dynamic AF frame and its assist points.

- Size: **12,346 B**
- SHA256: **`3e16bfa60050d183f14b7912776cdf4cedfcabfcf06742ab477ff682ffd62d4b`**
- Target: Nikon **Z8 C 3.11** with a **Fenestra runtime base** (v35-style; it will not work on
  v36-lite because v36-lite has no module loader).
- Install: copy to the card as `FENESTRA/af_detect.wlm`, cold boot.
- Mechanism and the stock patch words it is built on: see `docs/06-dynamic-area.md`.

Notes / 注意:

- Experimental and unfinished; see open items in `docs/06-dynamic-area.md`.
- Contains the single-point dual-box behaviour too — use single-point and C1 as regression checks.
- Do not flash anything with this file; it is a runtime card module, not a firmware image.
