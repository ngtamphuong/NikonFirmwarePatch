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

Image area: the rule 40ED90D0h (effective area 219Eh) turns every area but FX and DX into FX for C15 and C30, and uses FX
for C120 and DX for C60.  Stock recalls nothing that changes the area, but a recalled C mode does.  On a Z8 the camera
froze when a C mode was recalled right after a CL burst with another area.  With an area other than FX and DX, selected
or in use, C modes are therefore not recalled, and nothing is recalled from them.

Frames in process: in FX too, the camera became slow and stopped taking input when C30 was recalled right after a CL
burst.  Every still capture, C15..C120 included, takes its RAW buffer from pool 39h (4104DEA4h, the only place) and
returns it when the picture is finished.  4104D6CCh is the stock test "every buffer of the pool is free", which stock uses
before it divides the capture memory anew.  Until it is true, the recall to or from a C mode is refused in the same way.

Menu: the stock Release mode page lists Continuous high-speed >, Continuous low-speed > and Single frame.  A fourth row,
"Extended high-speed >" (translated in z8patch/translations.py), opens a page
of its own with 15, 30, 60 and 120 fps, built like the stock Continuous high-speed page (states 24Fh and 309h).  The
two pages use the states 1B1h and 9Eh, stock placeholders that only a hidden "Disable" row could open, as the other new menu pages do.
"""
import struct
from patches.z8patch import translations
from patches.z8opengate.a64x import Block
from patches.z8patch.image import table_copy
from patches.z8prores.package import require

BASE = 0x40160000
DATA_OFF, DATA_VA = 0x4B13000, 0xA02808000
CODE_AT, CODE_END = 0x409FF200, 0x409FF800      # between the RAW recording menu unit and the release-mode bank code
DATA_AT, DATA_END = 0x409FB800, 0x409FC000      # menu pages, behind the pre-capture code in the same 4 KiB
# One word of the pre-capture private page (RAM alias of 0x409FE000, zeros); firmware.c uses its first 16 bytes.
ALLOWED = 0xA0FFFE010
GET = 0x41012C84                                # (id, file, line) -> value
FILE = 0xA02A613A0                              # the file name argument stock uses at 40ECF064h
LINE = 0x71CC
ID_MODE, ID_FUNCTIONS = 0x06001A92, 0x060017D7  # stored release mode; ticked functions, bit 11 = Release mode
BLOCKERS = (0x0700050E, 0x07000685)             # multiple exposure, HDR overlay
AREAS = (0x219E, 0x07000603)                    # image area in use, selected: 0 FX, 1 DX, above 1 the others
POOL_FREE, POOL_RAW = 0x4104D6CC, 0x39         # (pool) -> 1 when all its buffers are free; RAW buffers of still captures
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
    0x40515FD8: (0x321F03E9, 'rsf_cursor', 'Release mode pages: row of the stored value'),
}
# The burst icons with 15, 30, 60 and 120 are those of the stock live view (64x32; most menu icons are 72x36).
ICON_S = 0x1656
# Continuous high-speed and Continuous low-speed get the icons of that size too: stock 72x36 icon -> 64x32 icon.
SPEED_ICONS = {
    0xDB7: 0x85B, 0xDB8: 0x85C, 0xDB9: 0x85D, 0xDBA: 0x85E, 0xDBB: 0x85F, 0xDBC: 0x14BA, 0xDBE: 0x14BB, 0xDB5: 0x14BC,
    0x10BF: 0x14BD, 0x147E: 0xA5A, 0x127E: 0xA6E,       # 1, 2, 3, 4, 5, 6, 8, 10, 12, 15 and 20 fps
}
SPEED_PAGES = ((0x24F, 4), (0x250, 8), (0x309, 4), (0x30A, 8))      # state, rows: high and low speed of both families
SPEED_TABLES = ((0x42B0A5E0, 6), (0x42B0A600, 10))      # icon by stored speed, read by Recall shooting functions only
SPEED_DEFAULTS = ((0x40516090, 1, 0x127E), (0x40516100, 1, 0xDBB), (0x405131AC, 21, 0x127E), (0x405131B4, 21, 0xDBB))
TITLE, FPS_60, FPS_120 = 3279, 3280, 3281       # added strings, see labels()
FPS_15, FPS_30 = 0x722, 0x979                   # stock strings
# The rows of the new pages: (stored value, string, icon, item ID).  The item ID selects a global "greyed out" byte.
# The two families of pages are never open together and these rows are never greyed out, so they share the IDs.  3251h belongs
# to the stock page of state 1B1h, which no longer exists; the others are used nowhere in stock.
EXTRA = (
    (14, FPS_15, 0xA5A, 0x3B87),
    (11, FPS_30, 0xA53, 0x3B8D),
    (13, FPS_60, 0x172A, 0x3B93),
    (12, FPS_120, 0xA54, 0x3251),
)
GROUP_ITEM, GROUP_ROW = 0x378F, 3               # the new row of the Release mode page, after Single frame
STATES = 79690944                               # EG offset of the menu state records (96 bytes)
OPENS = (0x286, 0x28B, 0x29F, 0x2AE)            # right, OK, right (repeat) and tap
STORE = 0x40517804                              # OK action of the stock Continuous high-speed page
NOTHING = 0x403B1BA8                            # action of a row that only opens a page
# The three rows of the placeholder page 1B1h had an event table each (16 events), used by nothing else.  They become
# the tables of the frame rate rows and of the new Release mode row of each family.
DEAD, DEAD_FPS, DEAD_GROUP = 0x1B1, 0, {0x1B1: 1, 0x9E: 2}
# (name, Release mode page, stock state of Continuous high-speed, state of the new page)
FAMILIES = (
    ('body controls (state 24Eh)', 0xA028BC620, 0x24F, 0x1B1),
    ('lens and grip controls (state 308h)', 0xA028CC390, 0x309, 0x9E),
)
ZR = SP = 31


def _data_off(va):
    return va - DATA_VA + DATA_OFF


def _branch(at, to):
    delta = to - at
    require(delta % 4 == 0 and -(1 << 27) <= delta < (1 << 27), 'recall release modes: branch out of range')
    return struct.pack('<I', 0x14000000 | ((delta // 4) & 0x3FFFFFF))


def code(rows_at):
    """(bytes, entry labels) of the module at CODE_AT; rows_at = rows of the new pages."""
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
    for ident in AREAS:
        get(ident)
        b.cmp_wi(0, 1)
        b.b_cond('hi', 'press_done')
    b.mov_w(0, POOL_RAW)
    b.bl(POOL_FREE)
    b.tbz_w(0, 0, 'press_done')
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

    # ---- Refresh callback of the Release mode page: the stock one (icons of the first two rows), then the icon of the
    # new row: the selected frame rate, or none when no C mode is stored.  Icon number 0 is a real picture, so the
    # element is set to mode 0, which draws nothing (4032AE44h), as stock does at 40472F4Ch ----
    b.label('rsf_refresh_set')
    b.raw(0xAA1303E0)                           # mov x0,x19
    b.bl(0x403F61EC)                            # (element, mode, number)
    b.raw(0xA8C17BF3)                           # ldp x19,x30,[sp],#0x10
    b.raw(0xD65F03C0)
    b.label('rsf_refresh')
    b.raw(0xA9BF7BF3)                           # stp x19,x30,[sp,#-0x10]!
    b.raw(0xAA0003F3)                           # mov x19,x0
    b.bl(0x40516028)
    b.raw(0x91006261)                           # add x1,x19,#0x18
    b.mov_w(0, GROUP_ITEM)
    b.bl(0x4039E810)                            # row of the item
    b._rel(lambda pc: 0xB4000000 | (b.labels['refresh_done'] - pc) // 4 << 5)      # cbz x0
    b.mov_w(1, 0x4BA7)
    b.bl(0x403F19F0)                            # its icon
    b._rel(lambda pc: 0xB4000000 | (b.labels['refresh_done'] - pc) // 4 << 5)      # cbz x0
    b.raw(0xAA0003F3)                           # mov x19,x0
    b.mov_w(0, ID_MODE & 0xFFFF)
    b.movk_w16(0, ID_MODE >> 16)
    b.bl(0x403EC398)
    for value, _, icon, _ in EXTRA:
        b.mov_w(2, icon)
        b.cmp_wi(0, value)
        b.b_cond('eq', 'refresh_show')
    b.mov_w(1, 0)
    b.mov_w(2, 0)
    b.b(b.labels['rsf_refresh_set'])
    b.label('refresh_show')
    b.mov_w(1, 1)                               # mode 1: icon
    b.b(b.labels['rsf_refresh_set'])
    b.label('refresh_done')
    b.raw(0xA8C17BF3)                           # ldp x19,x30,[sp],#0x10
    b.raw(0xD65F03C0)

    # ---- 40515FD8h: w0 = stored value, x8 = page record; x9 = row.  The new pages come here through the stock page
    # entry too: their rows are 15, 30, 60, 120 fps, and 15 fps when no C mode is stored ----
    b.label('rsf_cursor')
    b.sub_wi(11, 0, FIRST)
    b.cmp_wi(11, KINDS)
    b.cset_w(11, 'lo')                          # a C mode is stored
    b.ldr_x(9, 8, 16)
    b.mov_x64(10, rows_at)
    b.cmp_x(9, 10)
    b.b_cond('eq', 'cursor_fps')
    b.mov_w(9, GROUP_ROW)
    b.cbnz_w(11, 'cursor_done')
    b.mov_w(9, 2)
    b.b(0x40515FDC)
    b.label('cursor_fps')
    for row, (value, *_) in enumerate(EXTRA):
        b.mov_w(9, row)
        b.cmp_wi(0, value)
        b.b_cond('eq', 'cursor_done')
    b.mov_w(9, 0)
    b.label('cursor_done')
    b.b(0x40515FE8)

    # ---- OK on 15, 30, 60 or 120 fps: x0 = event; row = first visible row + position, as in 405178D8h ----
    b.label('rsf_store')
    b.ldr_x(9, 0, 0)
    b.ldrh_w(10, 9, 0x58)
    b.ldrh_w(9, 9, 0x32)
    b.add_w(9, 9, 10)
    b.mov_w(0, ID_MODE & 0xFFFF)
    b.movk_w16(0, ID_MODE >> 16)
    for row, (value, *_) in enumerate(EXTRA):
        b.mov_w(1, value)
        b.cmp_wi(9, row)
        b.b_cond('eq', 'store_set')
    b.raw(0xD65F03C0)                           # no such row
    b.label('store_set')
    b.b(0x403EC39C)

    return b.bytes(), dict(b.labels)


def labels(eg):
    """The added strings TITLE, FPS_60 and FPS_120 in all 36 languages, from the stock "30 fps"."""
    def text(language, ident):
        table, = struct.unpack_from('<Q', eg, 0x311C5A0 + 8 * language)
        blob, = struct.unpack_from('<Q', eg, 0x387AF58 + 8 * language)
        a, b = struct.unpack_from('<2i', eg, table - BASE + 4 * ident)
        return eg[blob - BASE + a:blob - BASE + b].decode('utf-16le')

    out = []
    for language in range(36):
        fps = text(language, FPS_30)
        require(fps.count('30') == 1 and text(language, FPS_15) == fps.replace('30', '15'),
                'recall release modes: stock frame rate strings')
        name = translations.text(language, translations.HIGH_SPEED)
        table, blob = (struct.unpack_from('<Q', eg, d + 8 * language)[0] - BASE for d in (0x311C5A0, 0x387AF58))
        first, last = (struct.unpack_from('<i', eg, table + 4 * i)[0] for i in (0, 3136))
        require(set(name) <= set(eg[blob + first:blob + last].decode('utf-16le', 'replace')),
                f'recall release modes: characters of the menu name in language {language}')
        out.append([name, fps.replace('30', '60'), fps.replace('30', '120')])
    return out


def edits(eg, strings):
    """Byte edits (offset, old, new, purpose) against the stock C3.11 EG."""
    require(strings.add_tail('recall-release-modes', labels(eg)) == [TITLE, FPS_60, FPS_120],
            'recall release modes: string IDs')
    out = []

    def add(offset, old, new, why):
        require(eg[offset:offset + len(old)] == old, f'recall release modes: unexpected stock bytes at {offset:#x}')
        out.append(dict(offset=offset, old=old, new=new, purpose='recall release modes: ' + why))

    data = bytearray()

    def place(raw):
        data.extend(bytes(-len(data) % 8))
        at = DATA_AT + len(data)
        data.extend(raw)
        return at

    def page_of(state):
        words = struct.unpack_from('<12Q', eg, STATES + 96 * state)
        require(words[0] == state << 16 | 2, 'recall release modes: state record')
        return words[5], words[10], struct.unpack_from('<10Q', eg, _data_off(words[10]))

    def reuse(row, table, why):
        page = page_of(DEAD)[2]
        at = struct.unpack_from('<Q', eg, page[3] - BASE + 8 * row)[0]
        old = table_copy(eg, at, lambda *record: record)
        require(len(old) == len(table) and eg.count(struct.pack('<Q', at)) == 1,
                'recall release modes: placeholder event table')
        records.append((at - BASE, old, table, why))
        return at

    records = []
    # The four frame rate rows, shared by both families: copies of the stock 20 fps row
    stock = page_of(FAMILIES[0][2])[2]
    fps_row = list(struct.unpack_from('<11I', eg, stock[2] - BASE))
    require(fps_row[0] == 0x721 and fps_row[4] == 0x101001, 'recall release modes: stock 20 fps row')
    rows = b''
    for _, label, icon, item in EXTRA:
        fps_row[0], fps_row[5], fps_row[6] = label, icon, item
        rows += struct.pack('<11I', *fps_row)
    rows_at = place(rows)
    raw, entry = code(rows_at)
    require(CODE_AT + len(raw) <= CODE_END, 'recall release modes: code exceeds its area')

    stored = []

    def store_event(event, action, guard, target):
        if action == STORE:
            stored.append(event)
            action = entry['rsf_store']
        return event, action, guard, target

    fps_table = reuse(DEAD_FPS, table_copy(eg, struct.unpack_from('<Q', eg, stock[3] - BASE)[0], store_event),
                      'events of the frame rate rows')
    require(sorted(stored) == [0x286, 0x28B, 0x2AE], 'recall release modes: stock 20 fps events')
    fps_pointers = place(struct.pack('<4Q', *[fps_table] * 4))

    for name, page, sample, state in FAMILIES:
        callbacks, _, record = page_of(sample)
        # The page behind the new row: layout with the new title, events and callbacks of Continuous high-speed
        layout = eg[record[1] - BASE:record[2] - BASE]
        title = [i for i in range(0, len(layout), 4) if struct.unpack_from('<I', layout, i)[0] == 0x416]
        require(len(title) == 1, 'recall release modes: stock page title')
        layout = bytearray(layout)
        struct.pack_into('<I', layout, title[0], TITLE)
        layout_at = place(layout)
        require(record[4] & 0xFFFF == len(EXTRA) and record[0] == 0x80001018, 'recall release modes: stock page')
        page_at = place(struct.pack('<10Q', record[0], layout_at, rows_at, fps_pointers, *record[4:]))
        entry_at, leave, common, valid, refresh = struct.unpack_from('<5Q', eg, _data_off(callbacks))
        require(eg[refresh - BASE:refresh - BASE + 4] == struct.pack('<I', 0xD65F03C0),
                'recall release modes: stock page refresh')
        listed = struct.unpack_from('<12Q', eg, STATES + 96 * (sample - 1))
        require(listed[10] == page, 'recall release modes: stock Release mode state')
        # Entry callback of the Release mode page: 40515FBCh, which sets the cursor from the stored value (rsf_cursor)
        list_callbacks = struct.unpack_from('<5Q', eg, _data_off(listed[5]))
        entry_at = list_callbacks[0]
        require(eg[list_callbacks[4] - BASE:list_callbacks[4] - BASE + 4] == _branch(list_callbacks[4], 0x40516028),
                'recall release modes: stock Release mode refresh')
        records.append((_data_off(listed[5]) + 32, struct.pack('<Q', list_callbacks[4]),
                        struct.pack('<Q', entry['rsf_refresh']), 'Release mode page refresh, ' + name))
        callbacks_at = place(struct.pack('<5Q', entry_at, leave, common, valid, refresh))
        # The placeholder state
        old_callbacks, old_page, old = page_of(state)
        dead = [struct.unpack_from('<I', eg, old[2] - BASE + 44 * i)[0] for i in range(old[4] & 0xFFFF)]
        require(len(set(dead)) == 1, 'recall release modes: placeholder state')
        at = STATES + 96 * state
        records.append((at + 40, struct.pack('<Q', old_callbacks), struct.pack('<Q', callbacks_at),
                        f'state {state:X}h callbacks, {name}'))
        records.append((at + 80, struct.pack('<Q', old_page), struct.pack('<Q', page_at),
                        f'state {state:X}h page, {name}'))

        # The Release mode page: a fourth row that opens it
        listing = struct.unpack_from('<10Q', eg, _data_off(page))
        stock_rows = eg[listing[2] - BASE:listing[2] - BASE + 3 * 44]
        words = [list(struct.unpack_from('<11I', stock_rows, 44 * i)) for i in range(3)]
        require([w[0] for w in words] == [0x416, 0x417, 0x3C0] and listing[4] & 0xFFFF == 3,
                'recall release modes: stock rows')
        group = words[0]
        group[0], group[6] = TITLE, GROUP_ITEM          # no icon number, as stock: the refresh callback sets it
        tables = struct.unpack_from('<3Q', eg, listing[3] - BASE)
        opened = []

        def open_event(event, action, guard, target):
            if event in OPENS:
                require(target in (sample, 0x68D), 'recall release modes: stock row events')
                opened.append(event)
                return event, NOTHING, guard, state
            return event, action, guard, target

        table = reuse(DEAD_GROUP[state], table_copy(eg, tables[0], open_event), 'events of the new row, ' + name)
        require(sorted(opened) == sorted(OPENS), 'recall release modes: stock row events')
        list_rows = place(stock_rows + struct.pack('<11I', *group))
        pointers = place(struct.pack('<4Q', *tables, table))
        records.append((_data_off(page) + 16, struct.pack('<QQH', listing[2], listing[3], 3),
                        struct.pack('<QQH', list_rows, pointers, 4), 'Release mode page, ' + name))
    # Icons of Continuous high-speed and low-speed: their pages, the rows that open them and the main page
    for state, count in SPEED_PAGES:
        page = page_of(state)[2]
        require(page[4] & 0xFFFF == count, 'recall release modes: stock speed page')
        for i in range(count):
            at = page[2] - BASE + 44 * i + 20
            icon, = struct.unpack_from('<I', eg, at)
            records.append((at, struct.pack('<I', icon), struct.pack('<I', SPEED_ICONS[icon]),
                            f'state {state:X}h icon of row {i}'))
    for va, count in SPEED_TABLES:
        icons = struct.unpack_from(f'<{count}I', eg, va - BASE)
        records.append((va - BASE, struct.pack(f'<{count}I', *icons),
                        struct.pack(f'<{count}I', *[SPEED_ICONS[i] for i in icons]), 'icons by speed'))
    for va, register, icon in SPEED_DEFAULTS:
        records.append((va - BASE, *[struct.pack('<I', 0x52800000 | i << 5 | register)
                                     for i in (icon, SPEED_ICONS[icon])], 'icon of an unknown speed'))
    require(DATA_AT + len(data) <= DATA_END, 'recall release modes: pages exceed their area')
    add(CODE_AT - BASE, bytes(len(raw)), raw, 'code')
    add(DATA_AT - BASE, bytes(len(data)), bytes(data), 'menu pages')
    for record in records:
        add(*record)
    add(SAVE_TABLE_TAIL - BASE, bytes(16), struct.pack('<4I', *range(FIRST, FIRST + KINDS)),
        'Save current settings: C30, C120, C60 and C15')
    for va, (word, name, why) in SITES.items():
        add(va - BASE, struct.pack('<I', word), _branch(va, entry[name]), why)
    return out
