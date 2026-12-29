"""New functions for a button (Custom settings f2 Custom controls (shooting)), for Nikon Z8 C3.11:
Pre-release capture on/off, and Continuous high-speed, C30, C60 and C120 while the button is held.

Pre-release capture: each press switches the stock setting Pre-release burst (02001C11h: 0 off, 1..3 = 0.3, 0.5, 1 s)
between off and the length used last; 1 s when none was used yet.  The button stores role 68h.  Stock C3.11 has that role
only for video (View assist, g2) and maps it to action 3Eh for all buttons; in photo mode the action does nothing.
Action: 40D3E6C0h, case 3Eh of the button action switch 40D3D674h.  After the stock press test the video branch goes on
as before; in photo mode the new code applies the tests of the stock case (exposure modes and busy flag), does nothing
while the shutter-release button is pressed half-way or fully, and sets 02001C11h through the setter that the other
cases use.  The length to return to is kept as 0x80 | value in LAST, a byte of padding of settings group 1Eh (saved with
the group, not banked, default 0) after the u8 setting 1E55h and the two bytes of z8relbank.

Release mode while held: roles 90h..93h, which stock does not know (its highest is 88h); a camera that goes back to
other firmware leaves such a button without a function.  They use the stock action 27h, Recall shooting functions, which
is active only while the button is held, together with z8rsf, which lets it recall C30, C60 and C120:
  40D4419Ch, 40D35674h  a button setting changed, or the buttons are set up (power on, mode change), and the role is in
             no stock table: the new roles get the action of role 3Dh from the same table, so tables without it (command
             dials) stay without a function;
  40D3E2D8h  press or release: a press stores the value of 06001A92h that the role stands for in BOOST, or 0 for the
             stock role, unless another recall is active already;
  4101553Ch  the settings getter behind every reader of 060017D7h (ticked functions) and 06001A92h (release mode): while
             BOOST is set and the button recall is active, they read as "Release mode only" and BOOST.  Active means the
             button service's current action is 27h, or event 4000012Ch, which the capture service clears a little
             later, is still set.  A recall switched on by Recall shooting functions (hold) is never overridden;
  40ECF0C4h, 40ECF120h  the recall event was set or cleared: the evaluators of the capture service do not call the
             getter, they read a copy of their inputs (A03B98570h, 060017D7h at +34h, 06001A92h at +7Ch) that stock
             refreshes only when a setting changes.  Both words are read again here, under the lock of that copy and
             before the effective values are evaluated.
The stored recall settings are not changed, and the other recalled functions keep the camera's settings.

Menu: the list of functions of a button is page 221h, 119 rows.  The new rows are placed after Photo flicker reduction
and after Recall shooting functions (hold).  Rows and event pointers are copied to free space; the stock table of
(item, role, string, icon) records 42B0E920h stays where it is, because other modules refer to it, and the new
records stand alone.  Six one-word hooks add them where the stock code searches that table or counts its rows.
The names of the five functions are added strings, translated in z8patch/translations.py; the help text and the icons
are Nikon's.
"""
import struct

from patches.z8patch import translations
from patches.z8opengate.a64x import Block
from patches.z8prores.package import require

BASE = 0x40160000
DATA_OFF, DATA_VA = 0x4B13000, 0xA02808000
AT, END = 0x409FC000, 0x409FE000                # zeros; the pre-capture private page follows
ROLE = 0x68                                     # Pre-release capture on/off
FLICKER_ITEM, FLICKER_ROLE = 0x362A, 0x64       # Photo flicker reduction: the row that is copied
RECALL_ITEM, RECALL_ROLE = 0x3283, 0x3D         # Recall shooting functions (while held)
NONE = 0xFFFF
TITLES = 3282                                   # added strings 3282..3286, after those of z8rsf
# (item, role, string, icon, stock item with the same buttons, stock row that follows, help string)
NEW = (
    (0x3370, ROLE, TITLES, 0x160C, FLICKER_ITEM, 43, 0x9F4),
    (0x3CB0, 0x90, TITLES + 1, 0x574, RECALL_ITEM, 49, NONE),
    (0x3CB3, 0x91, TITLES + 2, 0xA53, RECALL_ITEM, 49, NONE),
    (0x2C49, 0x92, TITLES + 3, 0x172A, RECALL_ITEM, 49, NONE),
    (0x2EC8, 0x93, TITLES + 4, 0xA54, RECALL_ITEM, 49, NONE),
)
HELD, HELD_VALUES = 0x90, (2, 11, 13, 12)       # roles 90h..93h: Continuous H, C30, C60, C120 as z8rsf stores them
PAGE = 0xA028BB810                              # page 221h
ROWS, EVENTS, COUNT = 0x43ABB300, 0x43ABC778, 119
RECORDS, RECORD = 0x42B0E920, 24                # stock records; size of a new record

BOOST = 0xA0FFFE014                             # word of the pre-capture private page, after z8rsf.ALLOWED
ID_FUNCTIONS, ID_MODE = 0x060017D7, 0x06001A92
RELEASE_MODE = 1 << 11                          # bit of ID_FUNCTIONS
CURRENT = 0xA0281DFCC + 0x60                    # button service: action that is held, 0 = none
TOGGLED = 0xA0321EF84                           # byte: Recall shooting functions (hold) is on
ACTIVE = 0xA03B9D658                            # event 4000012Ch: recall active
RECALL_ACTION = 0x27

ID_PRE = 0x02001C11
GET, SET = 0x40D52784, 0x40D5276C               # (id) -> value; (id, value)
LAST, DEFAULT = 0xA03D732BB, 3
BUSY, MODE = 0xA0321EF20, 0xA0281E0A8           # read by the stock case
SHUTTER = 0xA03E17AE8                           # body switches: bit 31 half-press, bit 30 full press
DONE, VIDEO = 0x40D3F68C, 0x40D3E6E0            # next event; the stock video branch
INPUTS_LOCK = 0xA03BB1568                       # taken by 40F27104h around the refresh of the evaluators' inputs
LOCK, UNLOCK = 0x40D2C698, 0x40D2C660           # (lock, 1000) -> bit 0: taken; (lock)
REFRESH = 0x40ED3B94                            # (count, IDs): read these inputs again

SITES = {                                       # VA: (stock word, entry label, purpose)
    0x40D3E6D8: (0x7100041F, 'action', 'button action 3Eh in photo mode'),
    0x40D4419C: (0x14000008, 'map', 'button setting: action of the new roles'),
    0x40D35674: (0xB9400360, 'start', 'buttons set up: action of the new roles'),
    0x40D3E2D8: (0x340078BD, 'press', 'button action 27h: release mode of the new roles'),
    0x4101553C: (0x2A0003E8, 'getter', 'settings getter: recall settings while such a button is held'),
    0x40ECF0C4: (0x320007E0, 'begin', 'recall starts: evaluator inputs of the button'),
    0x40ECF120: (0x910033E1, 'end', 'recall ends: evaluator inputs from the settings'),
    0x40534358: (0xB9001FE0, 'grid', 'Custom controls: button icons as for Photo flicker reduction'),
    0x405352C8: (0x2A1F03F6, 'label', 'Custom controls: name of the function'),
    0x405357CC: (0x54000BC0, 'refresh', 'Custom controls: icon of the function'),
    0x40535A54: (0x2A1903E1, 'row', 'function list: rows after the new one'),
    0x40535ACC: (None, 'entry', 'function list: the new row'),
    0x40537E38: (0x8B2052AA, 'select', 'function list: role of the new row'),
}
ZR = SP = 31


def _data(va):
    return va - DATA_VA + DATA_OFF


def _word(link, at, to):
    delta = to - at
    require(delta % 4 == 0 and -(1 << 27) <= delta < (1 << 27), 'button functions: branch out of range')
    return (0x94000000 if link else 0x14000000) | ((delta // 4) & 0x3FFFFFF)


def code(at, records):
    """(bytes, entry labels) of the hooks at `at`; records = the new records, followed by the two setting IDs."""
    b = Block(at)

    def w32(rd, value):
        b.mov_w(rd, value & 0xFFFF)
        b.movk_w16(rd, value >> 16)

    def find(field, missing):
        """x8 = the new record whose word at `field` is w9, else go to `missing`; uses x8, w11, w12."""
        name = f'find_{b.here:x}'
        b.mov_x64(8, records)
        b.mov_w(11, len(NEW))
        b.label(name)
        b.ldr_w(12, 8, field)
        b.cmp_w(12, 9)
        b.b_cond('eq', name + '_hit')
        b.add_xi(8, 8, RECORD)
        b.subs_wi(11, 11, 1)
        b.b_cond('ne', name)
        b.b(missing)
        b.label(name + '_hit')

    # ---- 4101553Ch: w0 = setting ID, x1 = where the value goes; the stock code uses x8..x11 and returns w0 = 1 ----
    b.label('getter')
    b.mov_wr(8, 0)
    w32(9, ID_FUNCTIONS)
    b.cmp_w(8, 9)
    b.b_cond('eq', 'getter_check')
    b.add_wi(9, 9, ID_MODE - ID_FUNCTIONS)
    b.cmp_w(8, 9)
    b.b_cond('eq', 'getter_check')
    b.label('getter_stock')
    b.b(0x41015540)
    b.label('getter_check')
    b.mov_x64(10, BOOST)
    b.ldr_w(10, 10, 0)
    b.cbz_w(10, 'getter_stock')
    b.mov_x64(9, TOGGLED)
    b.ldrb_w(9, 9, 0)
    b.cbnz_w(9, 'getter_stock')
    b.mov_x64(9, CURRENT)
    b.ldr_w(9, 9, 0)
    b.cmp_wi(9, RECALL_ACTION)
    b.b_cond('eq', 'getter_held')
    b.mov_x64(9, ACTIVE)
    b.ldr_w(9, 9, 0)
    b.cbz_w(9, 'getter_stock')
    b.label('getter_held')
    w32(9, ID_MODE)
    b.cmp_w(8, 9)
    b.b_cond('eq', 'getter_value')
    b.mov_w(10, RELEASE_MODE)
    b.label('getter_value')
    b.str_w(10, 1, 0)
    b.mov_w(0, 1)
    b.ret()

    # ---- 40ECF0C4h and 40ECF120h: event 4000012Ch is published; x30 is saved by both functions, x19 is in use ----
    b.label('begin')
    b.bl('inputs')
    b.mov_w(0, 3)
    b.b(0x40ECF0C8)
    b.label('end')
    b.bl('inputs')
    b.raw(0x910033E1)                           # add x1,sp,#0xc
    b.b(0x40ECF124)
    b.label('inputs')
    b.raw(0xA9BF7BF3)                           # stp x19,x30,[sp,#-0x10]!
    b.mov_x64(0, INPUTS_LOCK)
    b.mov_w(1, 1000)
    b.bl(LOCK)
    b.mov_wr(19, 0)
    b.mov_w(0, 2)
    b.mov_x64(1, records + len(NEW) * RECORD)
    b.bl(REFRESH)
    b.tbz_w(19, 0, 'inputs_done')
    b.mov_x64(0, INPUTS_LOCK)
    b.bl(UNLOCK)
    b.label('inputs_done')
    b.raw(0xA8C17BF3)                           # ldp x19,x30,[sp],#0x10
    b.ret()

    # ---- 40D4419Ch: w21 = role, 40D35674h: w0 = role; x11 = table of (role, action), w8 = its length (40D35674h: or 0),
    # the action is 0 so far; x8..x12 are free.  A new role goes on as role 3Dh of the table, x9 = address of its action.
    for name, role, found, missing in (('map', 21, 0x40D441A0, 0x40D441BC), ('start', 0, 0x40D3567C, None)):
        b.label(name)
        b.cbz_w(8, name + '_none')
        b.sub_wi(9, role, HELD)
        b.cmp_wi(9, len(HELD_VALUES))
        b.b_cond('hs', name + '_none')
        b.label(name + '_next')
        b.ldr_w(12, 11, 0)
        b.cmp_wi(12, RECALL_ROLE)
        b.b_cond('ne', name + '_step')
        b.add_xi(9, 11, 4)
        b.b(found)
        b.label(name + '_step')
        b.add_xi(11, 11, 8)
        b.subs_wi(8, 8, 1)
        b.b_cond('ne', name + '_next')
        b.label(name + '_none')
        if missing:
            b.b(missing)
        else:
            b.ldr_w(0, 27, 0)
            b.b(0x40D35678)

    # ---- 40D3E2D8h: w29 = pressed, x21 = button record, setting ID at +8; w19 and x20 are set again for each case ----
    b.label('press')
    b.cbnz_w(29, 'press_down')
    b.b(0x40D3F1EC)
    b.label('press_down')
    b.mov_x64(8, CURRENT)
    b.ldr_w(8, 8, 0)
    b.cbnz_w(8, 'press_done')
    b.ldr_w(0, 21, 8)
    b.bl(GET)
    b.mov_w(9, 0)
    for k, value in enumerate(HELD_VALUES):
        b.cmp_wi(0, HELD + k)
        b.b_cond('ne', f'press_{k}')
        b.mov_w(9, value)
        b.label(f'press_{k}')
    b.mov_x64(8, BOOST)
    b.str_w(9, 8, 0)
    b.label('press_done')
    b.b(0x40D3E2DC)

    # ---- 40D3E6D8h: w0 = 0 photo, 1 video; the stock cases use w0..w8 and call functions here ----
    b.label('action')
    b.cmp_wi(0, 1)
    b.b_cond('ne', 'photo')
    b.b(VIDEO)
    b.label('photo')
    b.ldr_x(8, SP, 0x58)
    b.ldr_w(8, 8, 0)
    b.cbz_w(8, 'mode')
    b.mov_x64(8, BUSY)
    b.ldrb_w(8, 8, 0)
    b.raw(0x12000108)                           # and w8,w8,#1
    b.cbnz_w(8, 'out')
    b.label('mode')
    b.mov_x64(8, MODE)
    b.ldr_w(8, 8, 0)
    b.cmp_wi(8, 16)
    b.b_cond('hi', 'shutter')
    w32(9, 0x145E0)
    b.lsr_wv(9, 9, 8)
    b.raw(0x12000129)                           # and w9,w9,#1
    b.cbnz_w(9, 'out')
    b.label('shutter')
    b.mov_x64(8, SHUTTER)
    b.ldr_w(8, 8, 0)
    b.lsr_wi(8, 8, 30)
    b.cbnz_w(8, 'out')
    w32(0, ID_PRE)
    b.bl(GET)
    b.mov_x64(8, LAST)
    b.cbz_w(0, 'on')
    b.mov_w(1, 0)                               # on -> off; keep the length
    b.cmp_wi(0, 3)
    b.b_cond('hi', 'set')
    b.add_wi(0, 0, 0x80)
    b.strb_w(0, 8, 0)
    b.b('set')
    b.label('on')
    b.ldrb_w(1, 8, 0)
    b.sub_wi(1, 1, 0x80)
    b.sub_wi(9, 1, 1)
    b.cmp_wi(9, 3)
    b.b_cond('lo', 'set')
    b.mov_w(1, DEFAULT)
    b.label('set')
    w32(0, ID_PRE)
    b.bl(SET)
    b.label('out')
    b.b(DONE)

    # ---- 40534358h: w0 = role of the button, kept in [sp,#0x1c] as the search key; w8, w9 are free ----
    b.label('grid')
    b.cmp_wi(0, ROLE)
    b.b_cond('eq', 'grid_new')
    b.sub_wi(8, 0, HELD)
    b.cmp_wi(8, len(HELD_VALUES))
    b.b_cond('hs', 'grid_store')
    b.label('grid_new')
    b.mov_w(0, FLICKER_ROLE)
    b.label('grid_store')
    b.str_w(0, SP, 0x1C)
    b.b(0x4053435C)

    # ---- 405352C8h: no record has the role in [sp,#8]; w22 = string ----
    b.label('label')
    b.mov_w(22, 0)
    b.ldr_w(9, SP, 8)
    find(4, 'label_done')
    b.ldr_w(22, 8, 8)
    b.label('label_done')
    b.b(0x405352CC)

    # ---- 405357CCh: flags of cmn w0,#1 (role in [sp,#0x18] not found); x8 = record at 40535924h ----
    b.label('refresh')
    b.b_cond('eq', 'refresh_miss')
    b.b(0x405357D0)
    b.label('refresh_miss')
    b.ldr_w(9, SP, 0x18)
    find(4, 'refresh_none')
    b.b(0x40535924)
    b.label('refresh_none')
    b.b(0x40535944)

    # ---- 40535A54h: w1 = row of stock record w25 ----
    b.label('row')
    b.mov_wr(1, 25)
    for place in sorted({row[5] for row in NEW}):
        b.cmp_wi(25, place)
        b.b_cond('lo', 'row_done')
        b.add_wi(1, 1, sum(row[5] == place for row in NEW))
    b.label('row_done')
    b.b(0x40535A58)

    # ---- 40535ACCh, after the loop: x19 page, x21 rows, w22 button, w23 its role, w24 item for the cursor, w26 = 4BA7h;
    # w20, x25, x27, w28 and x29 are the loop's own ----
    b.label('entry')
    b.mov_x64(27, records)
    b.mov_w(25, len(NEW))
    b.label('entry_next')
    b.ldr_w(0, 27, 0)
    b.mov_x(1, 21)
    b.bl(0x4039E810)
    b.cbz_x(0, 'entry_done')
    b.mov_wr(1, 26)
    b.bl(0x403F19F0)
    b.mov_x(29, 0)
    b.mov_x(0, 19)
    b.ldr_w(1, 27, 16)
    b.mov_wr(2, 22)
    b.bl(0x405346D8)
    b.raw(0x3100041F)                           # cmn w0,#1
    b.b_cond('eq', 'entry_off')
    b.mov_x(0, 19)
    b.ldr_w(1, 27, 20)
    b.mov_w(2, 0)
    b.bl(0x403B1ED0)
    b.mov_w(28, 0x4000)
    b.mov_w(20, 0)
    b.ldr_w(8, 27, 4)
    b.cmp_w(23, 8)
    b.b_cond('ne', 'entry_icon')
    b.ldr_w(24, 27, 0)
    b.b('entry_icon')
    b.label('entry_off')
    b.mov_w(28, 0x1000)
    b.mov_w(20, 0xFA)
    b.label('entry_icon')
    b.cbz_x(29, 'entry_done')
    for setter in (0x403F625C, 0x403F6254):
        b.mov_x(0, 29)
        b.mov_wr(1, 28)
        b.mov_wr(2, 20)
        b.bl(setter)
    b.label('entry_done')
    b.add_xi(27, 27, RECORD)
    b.subs_wi(25, 25, 1)
    b.b_cond('ne', 'entry_next')
    b.bl(0x403AE0F8)
    b.b(0x40535AD0)

    # ---- 40537E38h: w0 = index of the item in [sp,#0xc], or 0; x21 = table; x10 = record; x9, x11 are set after it ----
    b.label('select')
    b.raw(0x8B2052AA)                           # add x10,x21,w0,uxtw #4
    b.ldr_w(9, SP, 0xC)
    find(0, 'select_done')
    b.mov_x(10, 8)
    b.label('select_done')
    b.mov_x64(8, 0xA032FA148)                   # as before the hook
    b.b(0x40537E3C)
    return b.bytes(), dict(b.labels)


def labels(eg):
    """The names of the new functions in all 36 languages."""
    out = []
    for language in range(36):
        names = translations.functions(language)
        table, blob = (struct.unpack_from('<Q', eg, d + 8 * language)[0] - BASE for d in (0x311C5A0, 0x387AF58))
        first, last = (struct.unpack_from('<i', eg, table + 4 * i)[0] for i in (0, 3136))
        require(set(''.join(names)) <= set(eg[blob + first:blob + last].decode('utf-16le', 'replace')),
                f'button functions: characters of the names in language {language}')
        out.append(names)
    return out


def edits(eg, strings):
    """Byte edits (offset, old, new, purpose) against the stock C3.11 EG."""
    require(strings.add_tail('button-functions', labels(eg)) == list(range(TITLES, TITLES + len(NEW))),
            'button functions: string IDs')
    out = []

    def add(offset, old, new, why):
        require(eg[offset:offset + len(old)] == old, f'button functions: unexpected stock bytes at {offset:#x}')
        out.append(dict(offset=offset, old=old, new=new, purpose='button functions: ' + why))

    page = struct.unpack_from('<4QH', eg, _data(PAGE))
    require(page[2:] == (ROWS, EVENTS, COUNT), 'button functions: stock function list')
    rows = [eg[ROWS - BASE + 44 * i:ROWS - BASE + 44 * (i + 1)] for i in range(COUNT)]
    events = list(struct.unpack_from(f'<{COUNT}Q', eg, EVENTS - BASE))
    items = [struct.unpack_from('<I', row, 24)[0] for row in rows]
    records = [struct.unpack_from('<4I', eg, RECORDS - BASE + 16 * i) for i in range(COUNT)]
    require([r[0] for r in records] == items and not {n[0] for n in NEW} & set(items) and
            not {n[1] for n in NEW} & {r[1] for r in records},
            'button functions: stock records')
    source = items.index(FLICKER_ITEM)
    require([records[i][1] for i in (source, source + 1, 45, 46)] == [FLICKER_ROLE] * 2 + [RECALL_ROLE] * 2 and
            (source, items.index(RECALL_ITEM)) == (41, 45), 'button functions: neighbours of the new rows')
    pattern, event = struct.unpack('<11I', rows[source]), events[source]
    for item, _, title, icon, _, place, text in reversed(NEW):
        row = list(pattern)
        row[0], row[1], row[5], row[6] = title, text, icon, item
        if text == NONE:
            row[2] = NONE
        rows.insert(place, struct.pack('<11I', *row))
        events.insert(place, event)
    listed = [struct.unpack_from('<I', row, 24)[0] for row in rows]

    data = b''.join(rows)
    rows_at, events_at = AT, AT + len(data)
    data += struct.pack(f'<{len(events)}Q', *events)
    record_at = AT + len(data)
    for item, role, title, icon, buttons, _, _ in NEW:
        data += struct.pack('<6I', item, role, title, icon, buttons, listed.index(item))
    data += struct.pack('<2I', ID_FUNCTIONS, ID_MODE)
    code_at = AT + len(data)
    require(rows_at % 8 == events_at % 8 == code_at % 4 == 0, 'button functions: alignment')
    raw, entry = code(code_at, record_at)
    require(code_at + len(raw) <= END, 'button functions: exceeds its area')

    add(AT - BASE, bytes(len(data) + len(raw)), data + raw, 'function list and code')
    add(_data(PAGE) + 16, struct.pack('<QQH', ROWS, EVENTS, COUNT),
        struct.pack('<QQH', rows_at, events_at, len(rows)), 'function list page')
    for va, (word, name, why) in SITES.items():
        if word is None:
            word = _word(True, va, 0x403AE0F8)
        add(va - BASE, struct.pack('<I', word), struct.pack('<I', _word(False, va, entry[name])), why)
    return out
