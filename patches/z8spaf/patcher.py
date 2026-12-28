"""Subject detection in Single-point AF, for Nikon Z8 C3.11.

The function is South-Bridge's z8-single-point-subject-detection, version v36-lite
(https://github.com/South-Bridge/z8-single-point-subject-detection, GPL-3.0).  Its data is read
from three unmodified files of that project in resources/models, pinned by SHA-256.  Upstream
states that they contain short sequences derived from Nikon firmware.

Differences from v36-lite when it is applied here:
  * Detection in Single-point AF is always on and there is no menu page.  v36-lite adds two pages of
    per-mode ticks whose stored setting starts empty, which means "off" in every AF-area mode.
    Here the mode test uses a constant (MODES): Nikon's own modes plus Single-point AF.  The camera's
    Subject detection setting still turns detection off.  Dynamic-area AF (bits 1-3) is left out: the
    box and focus code of v36-lite act in Single-point AF alone, so its bits have no useful effect.
  * The 1,552-byte core, its 33 hooks and the edits of the Custom Settings tables are left out.  Of
    the block v36-lite writes over the text index of language 35, only the 64 bytes that the
    detection code reads are kept; the toolkit already lets that language share an identical index.
  * The open-gate still capture hook at 40F3E78C moves with the AF code around it to 40F3D814.
  * Version, identity and the four "carrier" words are not written.  The latter reset stored
    settings at every start.
"""
import json
import struct
from pathlib import Path

from patches.z8prores.package import require, sha

BASE = 0x40160000
FILES = {
    'af0447-spans-lite.json': None,
    'patches-lite.json': None,
    'arena_v35.bin': None,
}
SOURCE = 'https://github.com/South-Bridge/z8-single-point-subject-detection'
ARENA, ARENA_BYTES = 0x401E4000, 7600
MODES = 0x7F1                                    # bits 0: Single-point; 4-7: Wide-area; 8-10: 3D, Subject-tracking, Auto-area
READER = 0x40F411F8
BLOCK, KEEP = 0x43279498, (0x4327A9C0, 0x4327AA00)     # jump table and refresh record of the detection code
TEXT_INDEX = 0x4327C6B8                         # where the image names the text index of language 35
SKIP_SPANS = {0x410129FC, 0x4164AA90, 0x44F64954, 0x4327C6B8}     # identity; text index 35 (see apply)
MENU_SPANS = {0x4051852C, 0x405185D8, 0x405187A4, 0x405187AC, 0x405187B0, 0x405187BC, 0x405187C4, 0x4051AB04,
              0x4052EE60, 0x4052EE9C, 0x4052EEAC, 0x4052EEE4, 0x43A99DD8, 0x43A9AE58, 0x44D54FE8,
              0x44D69D08, 0x44D69D30, 0x44D69F48, 0x44D69F70}
SKIP_PATCHES = {'public_version', 'identity_runtime', 'identity_trailer', 'carrier_photo_storage',
                'carrier_photo_aux', 'carrier_video_storage', 'carrier_video_aux'}
TEXT = (0x4032DB00, 0x4032E700)                 # the extended title lookup
Q3_SITE, Q3_NEW, Q3_STORE = 0x40F3E78C, 0x40F3D814, 0xB9037A60
Q3_STUB, Q3_WORDS = 0x408F0000, 10


def branch(at, to):
    delta = to - at
    require(delta % 4 == 0 and -(1 << 27) <= delta < (1 << 27), 'single-point AF: branch out of range')
    return struct.pack('<I', 0x14000000 | ((delta // 4) & 0x3FFFFFF))


def target(at, word):
    require(word >> 26 == 5, 'single-point AF: expected a branch')
    return at + (((word & 0x3FFFFFF) ^ 0x2000000) - 0x2000000) * 4


def always_on(raw, at):
    """The mode test of the detection code, with MODES in place of the stored ticks."""
    old = struct.pack('<II', 0x6A09011F, 0x1A9F114B) + branch(READER+8, 0x40F18DFC) + struct.pack('<I', 0xD503201F)
    new = struct.pack('<III', 0x52800009 | MODES << 5,          # mov  w9, #MODES
                      0x6A09011F, 0x1A9F114B) + branch(READER+12, 0x40F18DFC)  # tst w8, w9 ; csel w11, w10, wzr, ne
    require(raw[READER-at:READER-at+16] == old, 'single-point AF: mode test')
    return raw[:READER-at] + new + raw[READER-at+16:]


def load(folder):
    pins = json.loads((Path(__file__).resolve().parents[2]/'resources/af-layer.json').read_text())['single_point_files']
    out = {}
    for name in FILES:
        path = Path(folder)/name
        require(path.is_file(), f'Missing file {name} in {folder}; download data/{name} from {SOURCE}')
        require(path.stat().st_size == pins[name]['bytes'], f'{name}: wrong length')
        out[name] = path.read_bytes()
        require(sha(out[name]) == pins[name]['sha256'], f'{name}: not the supported version (v36-lite)')
    return out


def layer(eg, files):
    """{address: (new bytes, purpose)} against the stock image."""
    require(eg is not None, 'single-point AF: no image')
    out, seen = {}, set()
    for span in json.loads(files['af0447-spans-lite.json'])['spans']:
        va, new = int(span['va'], 16), bytes.fromhex(span['bytes'])
        require(va == int(span['file_offset'], 16) + BASE, 'single-point AF: span address')
        if va in MENU_SPANS:
            seen.add(va)
            continue
        if va in SKIP_SPANS or TEXT[0] <= va < TEXT[1]:
            continue
        if va == BLOCK:
            va, new = KEEP[0], new[KEEP[0]-BLOCK:KEEP[1]-BLOCK]
        elif va <= READER < va+len(new):
            new = always_on(new, va)
        out[va] = (new, span['purpose'])
    require(seen == MENU_SPANS, 'single-point AF: menu edits')
    for patch in json.loads(files['patches-lite.json'])['patches']:
        if patch['name'] in SKIP_PATCHES:
            continue
        va, new = int(patch['va'], 16), bytes.fromhex(patch['new_hex'])
        require(eg[va-BASE:va-BASE+len(new)].hex() == patch['old_hex'], 'single-point AF: stock bytes of '+patch['name'])
        inside = [k for k, (raw, _) in out.items() if k <= va and va + len(new) <= k + len(raw)]
        if inside:                              # a few patches lie inside a span
            raw = bytearray(out[inside[0]][0])
            raw[va-inside[0]:va-inside[0]+len(new)] = new
            out[inside[0]] = (bytes(raw), out[inside[0]][1])
        else:
            out[va] = (new, patch['name'])
    require(len(files['arena_v35.bin']) == ARENA_BYTES and not any(eg[ARENA-BASE:ARENA-BASE+ARENA_BYTES]),
            'single-point AF: code area')
    out[ARENA] = (files['arena_v35.bin'], 'detection code')
    return out


def apply(img, files):
    """Add the layer to a composed image."""
    parts = layer(img.old, files)
    index, = struct.unpack_from('<Q', img.new, TEXT_INDEX-BASE)
    require(index != BLOCK, 'single-point AF: the text index of language 35 is still in use')
    word, = struct.unpack_from('<I', img.new, Q3_SITE-BASE)
    if img.new[Q3_SITE-BASE:Q3_SITE-BASE+4] != img.old[Q3_SITE-BASE:Q3_SITE-BASE+4]:
        stub = target(Q3_SITE, word)
        copy = bytearray(img.new[stub-BASE:stub-BASE+4*Q3_WORDS])
        words = struct.unpack(f'<{Q3_WORDS}I', copy)
        back = [i for i, w in enumerate(words) if w >> 26 == 5 and target(stub+4*i, w) == Q3_SITE+4]
        require(back == [Q3_WORDS-1] and words[-2] == 0xB9037A68, 'single-point AF: open-gate capture hook')
        copy[-4:] = branch(Q3_STUB+4*back[0], Q3_NEW+4)
        parts[Q3_STUB] = (bytes(copy), 'open-gate still capture hook, moved with the AF code')
        (at, (raw, why)), = [(k, v) for k, v in parts.items() if k <= Q3_NEW < k+len(v[0])]
        raw = bytearray(raw)
        require(struct.unpack_from('<I', raw, Q3_NEW-at)[0] == Q3_STORE, 'single-point AF: new place of the capture hook')
        raw[Q3_NEW-at:Q3_NEW-at+4] = branch(Q3_NEW, Q3_STUB)
        parts[at] = (bytes(raw), why)
        previous = [e for e in img.edits if e['offset'] == Q3_SITE-BASE]
        require(len(previous) == 1 and len(previous[0]['new']) == 4, 'single-point AF: open-gate edit')
        img.edits.remove(previous[0])
        img.new[Q3_SITE-BASE:Q3_SITE-BASE+4] = previous[0]['old']
    for va, (new, why) in sorted(parts.items()):
        old = bytes(img.old[va-BASE:va-BASE+len(new)])
        if old == new:                          # v36-lite lists a few unchanged stock words
            continue
        img.put(va-BASE, new, 'single-point AF: '+why, expect=old)
    return dict(edits=len(parts), modes=hex(MODES), capture_hook_moved=Q3_STUB in parts)
