"""C15, C30, C60 and C120 as the Release mode of Recall shooting functions, for Nikon Z8 C3.11.

Based on upstream PR #72 by jamesphotography (issue #41, item 2), reworked: other stored values, the decision taken once
at the button press, multiple exposure / HDR overlay / interval shooting respected, item IDs that are free in v0.5.4.

Setting 06001A92 (release mode of Recall shooting functions) is 0 Single frame, 1 Continuous L, 2 Continuous H.  The live
continuous kinds (0600010A, effective property 2126h) are 0 CL, 1 CH, 3 C30, 4 C120, 5 C60, 6 C15.  This patch stores
kind + 8 = 11..14.  Stock ignores values above 6 in both rules below, so a camera that goes back to other firmware (or
loads a settings file saved here) keeps the current release mode while the button is active; the menu then shows
Single frame.

Button press: the capture service task (40FB9460h) calls 40ECF018h, which publishes event 4000012Ch (recall active) and
takes a snapshot, event 40000139h: the release mode at the press was C15..C120.  With the snapshot set, stock leaves the
release mode alone, so S, CL and CH are not recalled from a C mode either.  About 130 evaluators then call the two rules
  40ED4744h  effective release mode 2200h,       40ED490Ch  effective continuous kind 2126h
each with its own copy of the inputs.  The decision about a stored C mode is therefore also taken once, at the snapshot
(rsf_press): ALLOWED = 1 and snapshot = 0, or ALLOWED = 0 and snapshot = 1, for the whole time the button is active.
S, CL and CH from a C mode are recalled on the same conditions, with ALLOWED = 0; from S, CL and CH they stay stock.

Stock turns multiple exposure (0700050Eh) and HDR overlay (07000685h) off when a C mode is selected (410E3268h) and stops
the three timed-shooting state machines of the capture service (40FC8C58h).  A recall must not change settings or end a
running series, so while one of them is on or running the C mode is not recalled and the release mode stays as it was.
"""
import struct
from patches.z8opengate.a64x import Block
from patches.z8prores.package import require
from patches.z8rsf import icons

BASE = 0x40160000
DATA_OFF, DATA_VA = 0x4B13000, 0xA02808000
CODE_AT, CODE_END = 0x409FF200, 0x409FF800      # between the RAW recording menu unit and the release-mode bank code
# One word of the pre-capture private page (RAM alias of 0x409FE000, zeros); firmware.c uses its first 16 bytes.
ALLOWED = 0xA0FFFE010
GET = 0x41012C84                                # (id, file, line) -> value
FILE = 0xA02A613A0                              # the file name argument stock uses at 40ECF064h
LINE = 0x71CC
ID_MODE, ID_FUNCTIONS = 0x06001A92, 0x060017D7  # stored release mode; ticked functions, bit 11 = Release mode
BLOCKERS = (0x0700050E, 0x07000685)             # multiple exposure, HDR overlay
# State words of the timed-shooting machines, with the idle test of the stock stop function of each
MACHINE_A = 0xA03BC7628                         # 40FBEC44h: idle when 0 or 4
MACHINES = (0xA03BC8060, 0xA03BC7818)           # 40FC08BCh, 40FBC424h: running when 1..3
FIRST, KINDS = 11, 4                            # stored values 11..14 = kind 3..6 + 8

SAVE_TABLE_TAIL = 0x440F71EC                    # Save current settings: kind 3..6 -> stored value (stock 0)
SITES = {                                       # VA: (stock word, entry label, purpose)
    0x40ECF098: (0x710006DF, 'rsf_press', 'button press: recall to or from a C mode, or keep the release mode'),
    0x40ED4754: (0x7100195F, 'rsf_mode', 'effective release mode of a recalled C mode'),
    0x40ED4924: (0x710004DF, 'rsf_kind', 'effective continuous kind of a recalled C mode'),
    0x405131A4: (0x5282CAD5, 'rsf_icon', 'Recall shooting functions page: release mode icon'),
    0x40515FD8: (0x321F03E9, 'rsf_cursor', 'Release mode page: row of the stored value'),
    0x405178F4: (0x4B090108, 'rsf_ok', 'Release mode page: stored value of the row'),
}
ICON_S, ICON_C15, ICON_C30 = 0x1656, 0x147E, 0x17E3
# Rows 0..2 stay Continuous H, Continuous L, Single frame (40516028h updates the first two by position).
EXTRA = (                                       # (stored value, stock string, icon, item ID)
    (14, 0x0943, ICON_C15, 0x378F),
    (11, 0x0724, ICON_C30, 0x3B87),
    (13, 0x081C, icons.BURST_60, 0x3B8D),
    (12, 0x0725, icons.BURST_120, 0x3B93),
)
# The item ID selects a global "greyed out" byte.  The two pages are never open together and their new rows are never
# greyed out, so they share the four IDs (stock has one such pair, 2AC3h); no more than these are free everywhere.
PAGES = (                                       # (name, page record, stock rows, stock event table pointers)
    ('body controls (state 24Eh)', 0xA028BC620, 0x43AC9628, 0x43AC96B0),
    ('lens and grip controls (state 308h)', 0xA028CC390, 0x43D74004, 0x43D74088),
)
ZR = SP = 31


def _data_off(va):
    return va - DATA_VA + DATA_OFF


def _branch(at, to):
    delta = to - at
    require(delta % 4 == 0 and -(1 << 27) <= delta < (1 << 27), 'recall release modes: branch out of range')
    return struct.pack('<I', 0x14000000 | ((delta // 4) & 0x3FFFFFF))


def code():
    """(bytes, entry labels) of the module at CODE_AT."""
    b = Block(CODE_AT)

    def get(ident):
        b.mov_w(0, ident & 0xFFFF)
        b.movk_w16(0, ident >> 16)
        b.mov_x64(1, FILE)
        b.mov_w(2, LINE)
        b.bl(GET)

    # ---- 40ECF098h: w22 = 2200h, w0 = 2126h before the recall; w20 = event 40000139h; x21, x22 are free here ----
    b.label('rsf_press')
    b.sub_wi(8, 0, 3)
    b.cmp_wi(8, 4)
    b.cset_w(8, 'lo')
    b.cmp_wi(22, 1)
    b.cset_w(22, 'eq')
    b.raw(0x0A0802D6)                           # and w22,w22,w8: the stock snapshot
    b.mov_x64(21, ALLOWED)
    b.str_w(ZR, 21, 0)
    get(ID_FUNCTIONS)
    b.tbz_w(0, 11, 'press_done')
    get(ID_MODE)
    b.sub_wi(8, 0, FIRST)
    b.cmp_wi(8, KINDS)
    b.b_cond('lo', 'press_check')
    b.cbz_w(22, 'press_done')                   # S, CL, CH from S, CL, CH: stock
    b.cmp_wi(0, 2)
    b.b_cond('hi', 'press_done')
    b.label('press_check')
    b.mov_w(22, 1)                              # to or from a C mode: not recalled, unless nothing below is on
    for ident in BLOCKERS:
        get(ident)
        b.cbnz_w(0, 'press_done')
    b.mov_x64(8, MACHINE_A)
    b.ldr_w(8, 8, 0)
    b.raw(0x321E0108)                           # orr w8,w8,#4
    b.cmp_wi(8, 4)
    b.b_cond('ne', 'press_done')
    for machine in MACHINES:
        b.mov_x64(8, machine)
        b.ldr_w(8, 8, 0)
        b.sub_wi(8, 8, 1)
        b.cmp_wi(8, 3)
        b.b_cond('lo', 'press_done')
    b.mov_w(22, 0)
    get(ID_MODE)
    b.sub_wi(8, 0, FIRST)
    b.cmp_wi(8, KINDS)
    b.cset_w(8, 'lo')
    b.str_w(8, 21, 0)
    b.label('press_done')
    b.mov_wr(1, 22)
    b.mov_wr(0, 20)
    b.b(0x40ECF0C0)

    # ---- 40ED4754h: w10 = stored value, w8 = w0 = release mode, w9 used later; w11 is free ----
    b.label('rsf_mode')
    b.sub_wi(11, 10, FIRST)
    b.cmp_wi(11, KINDS)
    b.b_cond('hs', 'mode_stock')
    b.ldrb_w(11, SP, 0x18)                      # recall active
    b.tbz_w(11, 0, 'mode_out')
    b.ldrb_w(11, SP, 0x28)                      # snapshot
    b._rel(lambda pc: 0x3700000B | (b.labels['mode_out'] - pc) // 4 << 5)      # tbnz w11,#0,mode_out
    b.ldr_w(11, SP, 0x30)
    b.tbz_w(11, 11, 'mode_out')
    b.mov_x64(11, ALLOWED)
    b.ldr_w(11, 11, 0)
    b.cbz_w(11, 'mode_out')
    b.mov_w(8, 1)                               # continuous
    b.label('mode_out')
    b.b(0x40ED47A8)
    b.label('mode_stock')
    b.cmp_wi(10, 6)
    b.b(0x40ED4758)

    # ---- 40ED4924h, after the stock tests (active, no snapshot, function ticked): w6 = stored value; w9 is free ----
    b.label('rsf_kind')
    b.sub_wi(9, 6, FIRST)
    b.cmp_wi(9, KINDS)
    b.b_cond('hs', 'kind_stock')
    b.mov_x64(9, ALLOWED)
    b.ldr_w(9, 9, 0)
    b.cbz_w(9, 'kind_keep')
    b.sub_wi(1, 6, FIRST - 3)
    b.b(0x40ED493C)
    b.label('kind_keep')
    b.b(0x40ED4944)
    b.label('kind_stock')
    b.cmp_wi(6, 1)
    b.b(0x40ED4928)

    # ---- 405131A4h: w0 = stored value, not 1 or 2; w21 = icon ----
    b.label('rsf_icon')
    for value, _, icon, _ in EXTRA:
        b.mov_w(21, icon)
        b.cmp_wi(0, value)
        b.b_cond('eq', 'icon_done')
    b.mov_w(21, ICON_S)
    b.label('icon_done')
    b.b(0x405131B8)

    # ---- 40515FD8h: w0 = stored value, x8 = page record; x9 = row ----
    b.label('rsf_cursor')
    for row, (value, *_) in enumerate(EXTRA):
        b.mov_w(9, 3 + row)
        b.cmp_wi(0, value)
        b.b_cond('eq', 'cursor_done')
    b.mov_w(9, 2)
    b.b(0x40515FDC)
    b.label('cursor_done')
    b.b(0x40515FE8)

    # ---- 405178F4h: w9 = row, w8 = 2, w0 = setting; w1 = value to store ----
    b.label('rsf_ok')
    for row, (value, *_) in enumerate(EXTRA):
        b.mov_w(1, value)
        b.cmp_wi(9, 3 + row)
        b.b_cond('eq', 'ok_done')
    b.sub_w(8, 8, 9)
    b.b(0x405178F8)
    b.label('ok_done')
    b.b(0x40517900)

    return b.bytes(), dict(b.labels)


def edits(eg):
    """Byte edits (offset, old, new, purpose) against the stock C3.11 EG."""
    raw, labels = code()
    out = []

    def add(offset, old, new, why):
        require(eg[offset:offset + len(old)] == old, f'recall release modes: unexpected stock bytes at {offset:#x}')
        out.append(dict(offset=offset, old=old, new=new, purpose='recall release modes: ' + why))

    data = bytearray(raw)
    records = []
    for name, page, rows, pointers in PAGES:
        data += bytes(-len(data) % 8)
        stock_rows = eg[rows - BASE:rows - BASE + 3 * 44]
        words = [struct.unpack_from('<11I', stock_rows, 44 * r) for r in range(3)]
        require([w[0] for w in words] == [0x416, 0x417, 0x3C0] and words[2][5] == ICON_S,
                'recall release modes: stock rows')
        rows_at = CODE_AT + len(data)
        data += stock_rows
        for _, label, icon, item in EXTRA:
            row = list(words[2])
            row[0], row[5], row[6] = label, icon, item
            data += struct.pack('<11I', *row)
        data += bytes(-len(data) % 8)
        pointers_at = CODE_AT + len(data)
        tables = struct.unpack_from('<3Q', eg, pointers - BASE)
        data += struct.pack('<7Q', *tables, *[tables[2]] * len(EXTRA))
        records.append((_data_off(page) + 16, struct.pack('<QQH', rows, pointers, 3),
                        struct.pack('<QQH', rows_at, pointers_at, 3 + len(EXTRA)), 'Release mode page, ' + name))
    require(CODE_AT + len(data) <= CODE_END, 'recall release modes: code exceeds its area')
    add(CODE_AT - BASE, bytes(len(data)), bytes(data), 'code, rows and event tables')
    for record in records:
        add(*record)
    add(SAVE_TABLE_TAIL - BASE, bytes(16), struct.pack('<4I', *range(FIRST, FIRST + KINDS)),
        'Save current settings: C30, C120, C60 and C15')
    for va, (word, entry, why) in SITES.items():
        add(va - BASE, struct.pack('<I', word), _branch(va, labels[entry]), why)
    data, sites = icons.module(eg)
    add(icons.AT - BASE, bytes(len(data)), data, 'icons of C60 and C120')
    for va, (word, entry) in sites.items():
        add(va - BASE, struct.pack('<I', word), _branch(va, entry), 'icon accessor: burst 60 and burst 120')
    return out
