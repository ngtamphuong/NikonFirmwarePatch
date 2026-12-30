"""Recall shooting functions as an item of the photo shooting menu, for Nikon Z8 C3.11.

Stock opens the page of these settings (state 23Eh) only from the list of functions of a button: Custom settings f2 >
the button > Recall shooting functions.  The settings are the same for all buttons.  This patch adds a second way in.

The photo shooting menu (state 19h) has a row that is never shown, "Disable" (item 2C13h, row 45), between Pixel shift
shooting and Auto capture.  Its counterparts exist and are hidden too: row 45 of MY MENU > Add items > Photo shooting
menu (state 3CBh, item 3DC0h), and record 28h of the table that MY MENU and Recent settings use to find an item, its
state and the page it opens.  The row gets the name and help text of the stock function and opens 23Eh; no code is added.
Two lists of items to hide each lose the row; their first entry, which stays hidden, is written twice.

The recall pages show the name of the button they were opened from.  40535C08h returns "Fn1 button" when the page above
is not one of the three button pages, which never happens in stock; it returns the title of f2 now, whose number the
pages show anyway.  The other uses of
the pages above are safe: 40512930h compares an item ID, and 40538A34h does nothing unless the row is a button.
"""
import struct

from patches.z8patch.image import table_copy
from patches.z8prores.package import require

BASE = 0x40160000
STATES = 79690944                               # EG offset of the menu state records (96 bytes)
DATA_OFF, DATA_VA = 0x4B13000, 0xA02808000
MENU, ADD_LIST, OLD_PAGE, RECALL_PAGE = 0x19, 0x3CB, 0xC5, 0x23E
ROW, ITEM, ADD_ITEM = 45, 0x2C13, 0x3DC0
DISABLE, NAME, HELP, TITLE = 0x43A, 0x616, 0x10A, 0x615         # stock strings; TITLE: Custom controls (shooting)
STRINGS = 0xC40                                 # strings per language; a number past the end hangs the camera
NO_ICON = 0xFFFF
HIDE = ((0x42B27788, 0x2CAA, ITEM), (0x42B23154, 0x3DDE, ADD_ITEM))
RECORDS, RECORD = 0xA02843C00, 0x28             # MY MENU: (item, add item, state, page it opens, 1), 16 bit each
OPENS = (0x286, 0x28B, 0x29F, 0x2AE)            # right, centre press, right (repeat) and OK
NOTHING, OPEN = 0x403B1BA8, 0x40517354          # stock actions: none; as from a button: the settings of the camera itself
VALUE = (0x405DA218, 0xB40000F8, 0x14000007)    # On/Off value of the old row: cbz x24 -> b, so never drawn
CAPTION = (0x40535CC8, 0x52804E20, 0x52800000 | TITLE << 5)     # mov w0,#0x271 -> mov w0,#0x615


def edits(eg):
    """Byte edits (offset, old, new, purpose) against the stock C3.11 EG."""
    out = []
    require(max(DISABLE, NAME, HELP, TITLE) < STRINGS, 'recall settings in the menu: string number')

    def add(offset, old, new, why):
        require(eg[offset:offset + len(old)] == old and len(old) == len(new),
                f'recall settings in the menu: unexpected stock bytes at {offset:#x}')
        out.append(dict(offset=offset, old=old, new=new, purpose='recall settings in the menu: ' + why))

    def data(va):
        return va - DATA_VA + DATA_OFF

    def row(state, item):
        words = struct.unpack_from('<12Q', eg, STATES + 96 * state)
        require(words[0] == state << 16 | 2, 'recall settings in the menu: state record')
        page = struct.unpack_from('<10Q', eg, data(words[10]))
        at = page[2] - BASE + 44 * ROW
        fields = struct.unpack_from('<11I', eg, at)
        require(ROW < page[4] & 0xFFFF and fields[0] == DISABLE and fields[6] == item, 'recall settings in the menu: hidden row')
        return at, fields, struct.unpack_from('<Q', eg, page[3] - BASE + 8 * ROW)[0]

    at, fields, table = row(MENU, ITEM)
    new = list(fields)
    new[0], new[1], new[2], new[5] = NAME, HELP, NAME, NO_ICON
    new[4] = 0x101040                           # as Auto capture: opens a page, shows no value
    add(at, struct.pack('<11I', *fields), struct.pack('<11I', *new), 'row of the photo shooting menu')

    opened = []

    def event(number, action, guard, target):
        if target == OLD_PAGE:
            require(action == NOTHING, 'recall settings in the menu: stock event')
            opened.append(number)
            action, target = OPEN, RECALL_PAGE
        return number, action, guard, target

    require(eg.count(struct.pack('<Q', table)) == 1, 'recall settings in the menu: shared event table')
    old, new = table_copy(eg, table, lambda *r: r, 128), table_copy(eg, table, event, 128)
    require(sorted(opened) == sorted(OPENS), 'recall settings in the menu: stock events')
    add(table - BASE, old, new, 'events of the row')

    at, fields, _ = row(ADD_LIST, ADD_ITEM)
    add(at, struct.pack('<I', DISABLE), struct.pack('<I', NAME), 'row of Add items')
    at = data(RECORDS) + 10 * RECORD
    add(at, struct.pack('<5H', ITEM, ADD_ITEM, MENU, OLD_PAGE, 1), struct.pack('<5H', ITEM, ADD_ITEM, MENU, RECALL_PAGE, 1),
        'MY MENU record')
    for va, kept, shown in HIDE:
        add(va - BASE, struct.pack('<2I', kept, shown), struct.pack('<2I', kept, kept), f'item {shown:X}h is no longer hidden')
    for (va, stock, word), why in ((VALUE, 'the row has no On/Off value'), (CAPTION, 'no button name without a button')):
        add(va - BASE, struct.pack('<I', stock), struct.pack('<I', word), why)
    return out
