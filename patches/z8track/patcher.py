"""Install the subject tracking adjustments of z8-extended (see track.c)."""
import struct

from patches.z8prores.package import require

BASE = 0x40160000
CODE, LIMIT = 0x408D0000, 0x408F0000
SITES = {                                       # address: (original target, entry label, purpose)
    0x40FEAEC0: (0x40FF8174, 'track_commit_hook', 'choice of subject and part'),
    0x410EDCDC: (0x41108684, 'track_packet_hook', 'AF target size and position'),
    0x40DFF990: (0x4127A900, 'track_copied_hook', 'AF record after the copy'),
}


def call(at, to):
    return struct.pack('<I', 0x94000000 | (((to-at)//4) & 0x3FFFFFF))


def apply(img, code, entries, shared=()):
    """`shared`: sites that another option owns and that lead here from there."""
    require(CODE + len(code) <= LIMIT, 'subject tracking: code exceeds its area')
    img.put(CODE-BASE, code, 'subject tracking: code', expect=bytes(len(code)))
    for site, (original, name, why) in SITES.items():
        if site in shared:
            continue
        img.put(site-BASE, call(site, entries[name]), 'subject tracking: '+why, expect=call(site, original))
    return dict(code_at=hex(CODE), code_bytes=len(code), sites=[hex(s) for s in SITES])
