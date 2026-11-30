# Known issues / 已知问题

## 0. v36-lite has no Fenestra runtime (by design)

The recommended build (v36-lite) uses a 1,552-byte menu/UI-only core. It has **no** Fenestra
menu, PTP/debug interface, RTOS monitor, Linux agent, module loader or AF observer. Consequences:

- Fenestra Workbench cannot connect (expected);
- the camera menu has no Fenestra/module-management entry;
- everything AF-related (menu, detection box, dual box, redraw, persistence) still works and was
  verified on a real camera.

Use v35 if you need the debug/observer runtime.

## 1. HUD subject-type icon is still missing

Single-point AF works, but the small person/animal/bird icon that normally appears next to the
AF-area-mode icon at the top of the viewfinder (and that is a *static indicator of the configured
subject type*, not of a detected subject) is not drawn in single-point mode.

Tried and disproved (all on real camera):

| Attempt | Result |
|---|---|
| Switch single-point detection UI state to 0x0A | icon still missing |
| Write `D+0x168` with the AF type cache | wrong field: it is the image-area (DX) indicator; caused it to blink |
| Write `D+0x167` via the part-id tables | icon still missing |
| Force-enable page 3 sub-elements 2/3 | either overwritten every frame; when sustained, no icon |
| Force-enable page 41 sub-elements 29/30 | no icon |
| Read back `D+0x167/0x166/S+0x10/D+0x231` in both modes | all zero even in C1 where the icon *is* visible ⇒ that path is not the icon renderer |

Current best lead: the icon is drawn as a separate HUD element / glyph layer (same family as the
`RAW`, `DX`, `ISO`, `3:2` labels), not by the OSD page/sub-element bitmap system. Further work is
needed.

## 2. No default-value fallback

The mask gap is pre-seeded with `0x5F0 / 0x6F0` (the factory defaults) on the test camera, but the
firmware does not initialise the gap on its own. If settings are reset (or you install on a camera
where the gap is zero), the menu may show all modes unchecked; checking a mode once stores it.

A proper fix would initialise the gap on first boot (e.g. check a marker byte and write defaults).

## 3. "Reset settings" behaviour unknown

Whether the factory "reset all settings" clears the mask gap has not been tested.

## 4. A/B settings bank switching

NFP handles bank switching by hooking `0x410162EC`; this project does not. Switching banks may
lose the mask.

## 5. Video g6 page

The same mechanism is wired for video masks (`0xA03D49D0C`), but the video page was not validated
on a real camera.

## 6. Packaging

This repository does not include a packager. You must use the community tools to rebuild and
re-sign the official package. Results depend on the packager version.

## 7. Scope

Only Z8 C 3.11. Do not apply these offsets to other firmware versions.
