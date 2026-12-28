"""Menu icons "burst 60" and "burst 120" for C60 and C120.

Stock has the burst icon with 15 (147Eh) and 30 (17E3h), not with 60 or 120.  Both are put together at build time from
stock 72 x 36 icons: the burst mark of 17E3h, the digits of C74h ("card 60") and the narrow digits of BB7h ("1/1250").
The PNG encoder below uses one fixed-Huffman block, so the result does not depend on the zlib version.

The new numbers 7140h and 7141h lie above the stock table (6242 records), as those of z8opengate (7000h..) and z8area
(7110h..7127h + 6).  The two stock accessors are hooked where a number that is not in the table arrives, behind the hooks
of those patches:
  4032DC84h  accessor 4032DC64h (x0 = &number, x1 = out: u16 flags, +4 u32 bytes, +10h u64 PNG); w8 = number
  4032DD68h  accessor 4032DD34h (w0 = number, x1 = out u32 bytes, x2 = out u64 PNG)
"""
import struct, zlib
from patches.z8opengate.a64x import Block
from patches.z8prores.package import require

BASE = 0x40160000
AT, END = 0x409FD000, 0x409FE000                # after the pre-capture code, below its private page
TABLE, COUNT = 0x431D96D0, 6242
BURST_60, BURST_120 = 0x7140, 0x7141
W, H = 72, 36
BURST, CARD_60, SHUTTER_1250 = 0x17E3, 0xC74, 0xBB7
# (source icon, first column, last column + 1, column in the new icon)
PARTS = {
    BURST_60: ((BURST, 0, 36, 0), (CARD_60, 38, 72, 38)),
    BURST_120: ((BURST, 0, 36, 0), (SHUTTER_1250, 22, 30, 37), (SHUTTER_1250, 34, 46, 47), (SHUTTER_1250, 60, 72, 60)),
}
SITE_REF, WORD_REF = 0x4032DC84, 0x2A1F03E8     # mov w8,wzr
SITE_VAL, WORD_VAL = 0x4032DD68, 0x6B08017F     # cmp w11,w8


def _record(eg, number):
    flags, _, size, _, png = struct.unpack_from('<HHIQQ', eg, TABLE - BASE + 24 * number)
    return flags, eg[png - BASE:png - BASE + size]


def _decode(png):
    """Rows of an 8-bit greyscale, non-interlaced PNG."""
    require(png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBBBBB', png[16:29]) == (W, H, 8, 0, 0, 0, 0),
            'recall release modes: unexpected stock icon format')
    at, packed = 8, b''
    while at < len(png):
        size = int.from_bytes(png[at:at + 4], 'big')
        if png[at + 4:at + 8] == b'IDAT':
            packed += png[at + 8:at + 8 + size]
        at += 12 + size
    raw, rows, up = zlib.decompress(packed), [], bytearray(W)
    for y in range(H):
        kind, row = raw[y * (W + 1)], bytearray(raw[y * (W + 1) + 1:(y + 1) * (W + 1)])
        for x in range(W):
            a, b, c = row[x - 1] if x else 0, up[x], up[x - 1] if x else 0
            pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
            row[x] = (row[x] + (0, a, b, (a + b) // 2, a if pa <= pb and pa <= pc else b if pb <= pc else c)[kind]) & 255
        rows.append(bytes(row))
        up = row
    return rows


def _deflate(data):
    """zlib stream with one fixed-Huffman block and greedy matches."""
    bits, count = 0, 0

    def put(value, size):                       # least significant bit first
        nonlocal bits, count
        bits |= value << count
        count += size

    def code(value, size):                      # Huffman codes: most significant bit first
        put(int(format(value, f'0{size}b')[::-1], 2), size)

    def symbol(s):
        if s < 144: code(0x30 + s, 8)
        elif s < 256: code(0x190 + s - 144, 9)
        elif s < 280: code(s - 256, 7)
        else: code(0xC0 + s - 280, 8)

    lengths, base = [], 3                       # (base, extra bits) of the symbols 257..284
    for s in range(28):
        extra = max(0, s // 4 - 1)
        lengths.append((base, extra))
        base += 1 << extra
    distances, base = [], 1
    for s in range(30):
        extra = max(0, s // 2 - 1)
        distances.append((base, extra))
        base += 1 << extra
    put(1, 1)
    put(1, 2)
    at = 0
    while at < len(data):
        best, where = 0, 0
        for back in range(1, at + 1):
            n = 0
            while n < 257 and at + n < len(data) and data[at + n] == data[at + n - back]:
                n += 1
            if n > best:
                best, where = n, back
        if best < 4:
            symbol(data[at])
            at += 1
            continue
        for table, value, emit in ((lengths, best, lambda s: symbol(257 + s)), (distances, where, lambda s: code(s, 5))):
            s = max(i for i, (first, _) in enumerate(table) if first <= value)
            emit(s)
            put(value - table[s][0], table[s][1])
        at += best
    symbol(256)
    return b'\x78\x9c' + bits.to_bytes((count + 7) // 8, 'little') + struct.pack('>I', zlib.adler32(data))


def _encode(rows):
    raw = b''.join(b'\0' + row for row in rows)
    packed = _deflate(raw)
    require(zlib.decompress(packed) == raw, 'recall release modes: icon encoding')
    out = b'\x89PNG\r\n\x1a\n'
    for kind, body in ((b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 0, 0, 0, 0)), (b'IDAT', packed), (b'IEND', b'')):
        out += struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    return out


def compose(eg, number):
    """PNG of a new icon."""
    rows = [bytearray(W) for _ in range(H)]
    for source, first, last, to in PARTS[number]:
        part = _decode(_record(eg, source)[1])
        for y in range(H):
            rows[y][to:to + last - first] = part[y][first:last]
    return _encode([bytes(row) for row in rows])


def module(eg):
    """(bytes at AT, {site: (stock word, entry)})."""
    flags = _record(eg, BURST)[0]
    images = [compose(eg, number) for number in (BURST_60, BURST_120)]

    def build(places):
        b = Block(AT)

        def outputs(size_reg, size_at, png_reg, png_at, number_reg, miss):
            for number, png, place in zip((BURST_60, BURST_120), images, places):
                b.mov_w(16, number)                 # x16: x8..x11 are in use at the second site
                b.raw(0x6B10001F | number_reg << 5)             # cmp number,w16
                b.b_cond('ne', f'{miss}_{number}')
                b.mov_w(16, len(png))
                b.str_w(16, size_reg, size_at)
                b.mov_x64(16, place)
                b.raw(0xF9000010 | png_at // 8 << 10 | png_reg << 5)     # str x16,[png_reg,#png_at]
                b.b(miss + '_hit')
                b.label(f'{miss}_{number}')

        b.label('by_reference')
        outputs(1, 4, 1, 0x10, 8, 'ref')
        b.mov_wr(8, 31)
        b.b(SITE_REF + 4)
        b.label('ref_hit')
        b.mov_w(16, flags)
        b.raw(0x79000030)                                       # strh w16,[x1]
        b.raw(0xD65F03C0)
        b.label('by_value')
        outputs(1, 0, 2, 0, 0, 'val')
        b.raw(WORD_VAL)
        b.b(SITE_VAL + 4)
        b.label('val_hit')
        b.raw(0xD65F03C0)
        return b.bytes(), dict(b.labels)

    size = (len(build([AT + 0x800] * 2)[0]) + 7) & ~7
    places = [AT + size, AT + size + ((len(images[0]) + 7) & ~7)]
    raw, labels = build(places)
    require(len(raw) <= size, 'recall release modes: icon code size')
    data = raw.ljust(size, b'\0') + images[0].ljust(places[1] - places[0], b'\0') + images[1]
    require(AT + len(data) <= END, 'recall release modes: icons exceed their area')
    return data, {SITE_REF: (WORD_REF, labels['by_reference']), SITE_VAL: (WORD_VAL, labels['by_value'])}
