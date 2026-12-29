"""Install Bird AF Boost: the bird code of z8-extended with both of its networks in the image.

  - the finder (BIRDFIND) takes the place of Nikon's Birds network, which has the same size;
  - the examiner (BIRDEXAM) lies in the unused space behind the second block of the program, and
    the start-up copy of that block becomes longer to take it along;
  - the second accelerator gets one more program, which runs networks like the examiner;
  - six calls lead to the code (see bird_entry.c).

Nikon's networks for the second accelerator are not touched.
"""
import json
from pathlib import Path
import struct

from patches.z8prores.package import require, sha

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x40160000
STATE, CODE, LIMIT = 0x408F1000, 0x408F2000, 0x40910000
MAGIC = 0x4246504E                              # port/nfp_state.h
STOCK_PACKET = 0x41108684
PACKET_SITE = 0x410EDCDC                        # shared with subject tracking
SITES = {                                       # address: (original target, entry label, purpose)
    0x40FE9E8C: (0x40FEEDF4, 'nfp_bird_hits', 'hits of the finder'),
    0x4103C954: (0x410B4ECC, 'z8_bird_window', 'window of the next look'),
    0x40E11440: (0x40E0F660, 'z8_bird_lens', 'order to the lens'),
    PACKET_SITE: (STOCK_PACKET, 'nfp_bird_packet', 'subject for AF and the frame'),
    0x40E9A540: (0x40CD7AD8, 'nfp_bird_picture', 'picture of the live view'),
    0x40FE86D0: (0x40D2B8B8, 'nfp_bird_core2', 'start of the second accelerator'),
}
FILES = {                                       # length, SHA-256 of the published files
    'BIRDFIND.BIN': (1543790, 'cd2a44c3965b6a6f5eca720b28194cf28fa92a8b2339193443a6a7964de100de'),
    'BIRDEXAM.BIN': (1455408, '52ee1a036913483bfb2e076f8e11887a65ef9761c4cc5e7d7e791c8972e6b23f'),
}
WRAPPER = 64                                    # in front of the finder in its file
EXAM = 0x412A4000                               # port/nfp_state.h
# End of the start-up copy of the second program block: 412A31F4, then the end of the examiner.
COPY = ((0x41184D4C, 0xD2800009, 0), (0x41184D54, 0xF2A00009, 16))
COPY_OLD, COPY_NEW = 0x412A31F4, 0x41408000
FIRST_COPY = 0x41184D8C                         # end of the first block, see z8patch/shared.py

# The program of the second accelerator, an ELF file inside the image.
CORE2_AT, CORE2_BYTES = 0x1635120, 0x57BD08
CORE2_STOCK = 'c7787ceda602a291dea500b778aefa682a20a7c6345363d33a3b24fa3bfd041f'
CORE2_NEW = 'd93ddd5152ae26edb9a140a403f0b9f0eef98ae471dfcf7a84d3892522b84d15'
CORE2_CODE = 'upstream/core2-slot35.bin'
CORE2_CODE_SHA = 'f34eb90ba69e4cee94b04cee35f720a775a93367596938b301f2b8195a26fe15'
HEADERS, SLOTS, ENTRIES = 0x48BFE0, 0x468EB4, (0x42124500, 0x42126000)


def load(folder):
    out = {}
    for name, (size, digest) in FILES.items():
        path = Path(folder)/name
        require(path.is_file(), f'Missing model file {name} in {folder}')
        raw = path.read_bytes()
        require(len(raw) == size and sha(raw) == digest, f'{name}: not the supported version of this model')
        out[name] = raw
    return out


def call(at, to):
    return struct.pack('<I', 0x94000000 | (((to-at)//4) & 0x3FFFFFF))


def core2(elf):
    """z8-extended's patch_elf2.py: the program headers move to make room for one more segment."""
    require(len(elf) == CORE2_BYTES and sha(bytes(elf)) == CORE2_STOCK, 'bird AF boost: program of the second accelerator')
    text = (Path(__file__).parent/CORE2_CODE).read_bytes()
    require(sha(text) == CORE2_CODE_SHA, 'bird AF boost: added program')
    new, code = bytearray(elf), HEADERS+12*32
    new[HEADERS:code-32] = new[52:404]
    new[52:404] = bytes(352)
    struct.pack_into('<8I', new, code-32, 1, code, ENTRIES[0], ENTRIES[0], len(text), len(text), 5, 32)
    struct.pack_into('<II', new, 28, HEADERS, 0)
    struct.pack_into('<H', new, 44, 12)
    struct.pack_into('<HH', new, 48, 0, 0)
    struct.pack_into('<II', new, SLOTS, *ENTRIES)
    new[code:code+len(text)] = text
    require(sha(bytes(new)) == CORE2_NEW, 'bird AF boost: changed program of the second accelerator')
    return [(at, bytes(new[at:end])) for at, end in ((28, 404), (SLOTS, SLOTS+8), (HEADERS, code+len(text)))]


def apply(img, code, entries, files, after=STOCK_PACKET):
    """`after`: where the subject packet goes when the boost has nothing to say about it."""
    say = 'bird AF boost: '
    eg = bytes(img.new)
    require(CODE+len(code) <= LIMIT, say+'code exceeds its area')
    word = [struct.unpack_from('<I', eg, FIRST_COPY-BASE+4*i)[0] for i in range(2)]
    require(word[0] >> 21 == 0x694 and word[1] >> 21 == 0x795, say+'start-up copy of the first block')
    require((word[1] >> 5 & 0xFFFF) << 16 | (word[0] >> 5 & 0xFFFF) >= CODE+len(code), say+'the first block does not reach the code')
    state = struct.pack('<IIQ', MAGIC, 0, after).ljust(CODE-STATE, b'\0')
    img.put(STATE-BASE, state, say+'state', expect=bytes(len(state)))
    img.put(CODE-BASE, code, say+'code', expect=bytes(len(code)))
    for site, (original, name, why) in SITES.items():
        img.put(site-BASE, call(site, entries[name]), say+why, expect=call(site, original))

    bird = next(r for r in json.loads((ROOT/'resources/subject-models.json').read_text())['models'] if r['subject'] == 'birds')
    at, finder = int(bird['address'], 16)-BASE, files['BIRDFIND.BIN'][WRAPPER:]
    require(len(finder) == bird['bytes'] and sha(eg[at:at+len(finder)]) == bird['stock_sha256'], say+'Birds network')
    img.put(at, finder, say+'finder (BIRDFIND.BIN)', expect=eg[at:at+len(finder)])

    exam = files['BIRDEXAM.BIN']
    require(COPY_OLD <= EXAM and EXAM+len(exam) <= COPY_NEW, say+'place of the examiner')
    require(not any(eg[COPY_OLD-BASE:COPY_NEW-BASE]), say+'the space behind the program is in use')
    img.put(EXAM-BASE, exam, say+'examiner (BIRDEXAM.BIN)', expect=bytes(len(exam)))
    for site, form, shift in COPY:
        old, new = (struct.pack('<I', form | (end >> shift & 0xFFFF) << 5) for end in (COPY_OLD, COPY_NEW))
        img.put(site-BASE, new, say+'end of the start-up copy', expect=old)

    elf = eg[CORE2_AT:CORE2_AT+CORE2_BYTES]
    for at, new in core2(elf):
        img.put(CORE2_AT+at, new, say+'program of the second accelerator', expect=elf[at:at+len(new)])
    return dict(code_at=hex(CODE), code_bytes=len(code), state_at=hex(STATE), after=hex(after), sites=[hex(s) for s in SITES])
