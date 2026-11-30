#!/usr/bin/env python3
"""Build the v36-lite Z8 single-point-AF MAIN from an official Nikon Z8 C3.11 MAIN.

Same features as v35 (menu, single-point detection box, AF+detection box coexist,
instant checkbox redraw, persistent checkbox), but the resident core is reduced to a
~1.5 KB menu/UI-only core: no PTP, RTOS monitor, Linux agent, module bus, AF observer
or workbench.  The camera therefore has no Fenestra menu and no debug interface.

Inputs (this repo):
  data/af0447-spans-lite.json  39 spans with branch targets into the lite core
  data/core_lite.bin           menu/UI-only resident core (1,552 B)
  data/core-lite-hooks.json    33 hook words
  data/arena_v35.bin           relocated arena (producer shim + Z9 slice + dual-box stub)
  data/patches-lite.json       26 patches (identity tag 04.47.l1)

User supplies:
  --stock-main  re/stock_main.bi  SHA256 2b43a31c...

Output SHA256:
  84c9b6f66dcd33dacfe89fe98ca61249df79e88c8d6b01cbdab727ac73df493f
"""
import argparse
import hashlib
import json
from pathlib import Path

BASE = 0x40160000
MAIN_LEN = 81807709
STOCK_SHA = '2b43a31c9de838f84b12416de4348a7004e65be07f853ec56ec2b10f3a8e3853'
TARGET_SHA = '84c9b6f66dcd33dacfe89fe98ca61249df79e88c8d6b01cbdab727ac73df493f'
CODE_AT = 0x40000
ARENA_AT = 0x84000
BOOT_END = 0x40000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def die(msg):
    raise SystemExit('ERROR: ' + msg)


def apply_patches(img, patches):
    for p in patches:
        off = int(p['file_offset'], 16)
        old = bytes.fromhex(p['old_hex'])
        new = bytes.fromhex(p['new_hex'])
        cur = bytes(img[off:off + len(old)])
        if cur == new:
            continue
        if cur != old:
            die('patch preimage differs: %s @ %s' % (p['name'], p['va']))
        img[off:off + len(new)] = new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock-main', required=True)
    ap.add_argument('--out', default='z8-af0447-fenestra-v36lite.main')
    ap.add_argument('--data', default='data')
    args = ap.parse_args()

    data = Path(__file__).resolve().parent.parent / args.data
    stock = Path(args.stock_main).read_bytes()
    if len(stock) != MAIN_LEN:
        die('stock MAIN length differs: %d' % len(stock))
    if sha(stock) != STOCK_SHA:
        die('stock MAIN SHA256 differs: ' + sha(stock))

    img = bytearray(stock)
    boot = bytes(img[:BOOT_END])

    # 1) 39 AF0447 spans (composed values, branch targets into the lite core)
    for s in json.loads((data / 'af0447-spans-lite.json').read_text())['spans']:
        off = int(s['file_offset'], 16)
        blob = bytes.fromhex(s['bytes'])
        img[off:off + len(blob)] = blob

    # 2) lite core + hooks
    core = (data / 'core_lite.bin').read_bytes()
    hooks = json.loads((data / 'core-lite-hooks.json').read_text())
    if len(core) != hooks['code_bytes'] or sha(core) != hooks['code_sha256']:
        die('core_lite.bin length/SHA256 differs')
    if any(img[CODE_AT:CODE_AT + len(core)]):
        die('core target region is not zero in stock image')
    img[CODE_AT:CODE_AT + len(core)] = core
    for h in hooks['hooks']:
        va = int(h['va'], 16)
        off = va - BASE
        before = bytes.fromhex(h['before'])
        after = bytes.fromhex(h['after'])
        cur = bytes(img[off:off + 4])
        if cur == after:
            continue          # span patch already produced the hook value
        if cur != before:
            die('core hook preimage differs @ %s' % h['va'])
        img[off:off + 4] = after

    # 3) arena
    arena = (data / 'arena_v35.bin').read_bytes()
    if any(img[ARENA_AT:ARENA_AT + len(arena)]):
        die('arena target region is not zero in stock image')
    img[ARENA_AT:ARENA_AT + len(arena)] = arena

    # 4) patches
    apply_patches(img, json.loads((data / 'patches-lite.json').read_text())['patches'])

    # 5) invariants
    if bytes(img[:BOOT_END]) != boot:
        die('boot prefix changed')
    out = bytes(img)
    print('result SHA256:', sha(out))
    if sha(out) != TARGET_SHA:
        die('result SHA256 differs from the known-good v36-lite MAIN')
    Path(args.out).write_bytes(out)
    print('written:', args.out, len(out), 'bytes')


if __name__ == '__main__':
    main()
