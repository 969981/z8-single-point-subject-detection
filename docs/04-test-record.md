# Real-camera test record / 真机测试记录（2026-11-29 ~ 11-30）

Device: Nikon Z8, firmware line reported as `C 4.47` (identity tag `04.47.s8` for v35).

| Build | Changes | Result |
|---|---|---|
| v26 | engine patches + dual-box stub + menu | ✅ single-point detection box; unchecked → none |
| v28 | checkbox redraw fix | ✅ immediate redraw |
| v29 | persistence attempt A (property carrier + dispatch) | ❌ checkbox reset on reboot/sleep |
| v30 | persistence attempt B (settings transaction API) | ❌ still reset |
| v31 | UI-state experiment for HUD icon | ❌ icon still missing (dual box fine) |
| v34 | **mask moved to settings gap** + wrong icon patch | ✅ **persistence works**; ❌ DX indicator blinked |
| **v35** | v34 minus icon patch | ✅ persistence + dual box + refresh; icon missing |
| v36 | icon attempt (part id key) | ❌ no icon |
| v37diag | icon field instrumentation | ❌ disproved the field hypothesis |

## Confirmed on real camera (v35)

1. Menu **A → "a Active subject detection options"** exists (after a16).
2. Check **Single-point AF** → detection box appears and tracks the subject.
3. **AF point box + detection box coexist**, no flicker, no solid red frame.
4. Half-press focus, C1 / dynamic-area / auto-area behave like stock.
5. Unchecking a mode removes its detection (menu mask gate).
6. Checkbox toggling **redraws immediately**.
7. **Persistence**: check → power off → remove battery 10 s → boot → still checked;
   standby → resume → still checked; uncheck → reboot → still unchecked.

## Persistence evidence

With a debug build that allows RAM access, markers written into the settings gaps:

| Address | Written | After battery-pull cold boot |
|---|---|---|
| `0xA03D49D08` | `DEADBEEF` | ✅ retained |
| `0xA03D5C029` | `A5` | ✅ retained |
| `0xA03D5C0AD` | `5A` | ✅ retained |
| old mask `0xA02A6066C` | — | ❌ reset to `0x5F0` |

## Not tested / open

- HUD subject-type icon (see `05-known-issues.md`).
- Video g6 checkbox page.
- A/B settings bank switching.
- "Reset settings" behaviour for the mask gap.
- Long-term stability beyond a few days.
