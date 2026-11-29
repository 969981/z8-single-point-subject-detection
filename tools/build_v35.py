#!/usr/bin/env python3
"""Build the v35 Z8 single-point-AF MAIN from an official Nikon Z8 C3.11 MAIN.

Inputs (all in this repo, no Nikon firmware is redistributed):
  data/af0447-spans.json   39 reviewed AF0447 menu/observer span patches
  data/core.bin            Fenestra AF observer resident core (278,310 B)
  data/core-hooks.json     37 core hook words
  data/arena_v35.bin       relocated arena (producer shim + Z9 slice + dual-box E stub)
  data/patches.json        22 patches: 16 code words, toggle hook, mask literals,
                           public version, identity tags

The user must supply:
  --stock-main  re/stock_main.bi  (= re/eg.bin[:81807709])
                SHA256 2b43a31c9de838f84b12416de4348a7004e65be07f853ec56ec2b10f3a8e3853

Output:
  z8-af0447-fenestra-v35.main
  SHA256 52106caeea1eeeb6b63b6d0bdb1ac814f5d2233928d914d78a042fce50bb39a1

Every write is asserted against its preimage; the boot prefix [0,0x40000) must be
unchanged; the result is compared against the known-good SHA256.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

BASE = 0x40160000
MAIN_LEN = 81807709
STOCK_SHA = '2b43a31c9de838f84b12416de4348a7004e65be07f853ec56ec2b10f3a8e3853'
TARGET_SHA = '52106caeea1eeeb6b63b6d0bdb1ac814f5d2233928d914d78a042fce50bb39a1'
CODE_AT = 0x40000            # VA 0x401A0000
ARENA_AT = 0x84000           # VA 0x401E4000
BOOT_END = 0x40000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def die(msg):
    raise SystemExit('ERROR: ' + msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock-main', required=True,
                    help='official Z8 C3.11 MAIN (81,807,709 B)')
    ap.add_argument('--out', default='z8-af0447-fenestra-v35.main')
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

    # 1) 39 AF0447 spans
    spans = json.loads((data / 'af0447-spans.json').read_text())['spans']
    for s in spans:
        off = int(s['file_offset'], 16)
        blob = bytes.fromhex(s['bytes'])
        img[off:off + len(blob)] = blob

    # 2) resident core + 37 hooks
    core = (data / 'core.bin').read_bytes()
    hooks = json.loads((data / 'core-hooks.json').read_text())
    if len(core) != hooks['code_bytes'] or sha(core) != hooks['code_sha256']:
        die('core.bin length/SHA256 differs')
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
    patches = json.loads((data / 'patches.json').read_text())['patches']
    for p in patches:
        off = int(p['file_offset'], 16)
        old = bytes.fromhex(p['old_hex'])
        new = bytes.fromhex(p['new_hex'])
        cur = bytes(img[off:off + len(old)])
        if cur == new:
            continue          # earlier layer already produced this value
        if cur != old:
            die('patch preimage differs: %s @ %s' % (p['name'], p['va']))
        img[off:off + len(new)] = new

    # 5) invariants
    if bytes(img[:BOOT_END]) != boot:
        die('boot prefix changed')
    out = bytes(img)
    print('result SHA256:', sha(out))
    if sha(out) != TARGET_SHA:
        die('result SHA256 differs from the known-good v35 MAIN')
    Path(args.out).write_bytes(out)
    print('written:', args.out, len(out), 'bytes')


if __name__ == '__main__':
    main()
